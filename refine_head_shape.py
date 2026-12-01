"""Local anatomical deformation of existing GLB; retains UVs, textures, rig and blink.
Usage: python refine_head_shape.py <base-head.glb> [project directory]
Reference outlines manually estimated from the supplied frontal/profile photos; no absolute scale inferred.
"""
from pathlib import Path
import sys,struct,json,base64
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
R=Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).parent
old=Path(sys.argv[1]).read_bytes(); length=struct.unpack_from('<I',old,12)[0];doc=json.loads(old[20:20+length]); buf=bytearray(old[28+length:]);
def arr(i):
 a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']];return np.frombuffer(buf,dtype={5126:'<f4',5123:'<u2'}[a['componentType']],count=a['count']*{'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
head=arr(doc['meshes'][0]['primitives'][0]['attributes']['POSITION']).copy().reshape(101,129,3); ys=head[:,64,1]; lo,hi=float(ys[0]),float(ys[-1]);
# Width ratios from frontal photo, normalized in displayed image coordinates (crown=544, chin=1137).
# Preserve maximum width and near-original height; reshape temples, cheeks and jaw individually.
front_rows=np.array([[544,0],[552,45],[560,77],[580,121],[600,140],[625,161],[650,174],[680,180],[700,181],[725,178],[750,175],[775,171],[800,165],[825,161],[850,159],[875,158],[900,156],[925,154],[950,149],[975,145],[1000,139],[1025,128],[1050,118],[1075,103],[1100,86],[1120,66],[1130,45],[1137,0]],float)
fy=hi-(front_rows[:,0]-544)/593*(hi-lo)
width=PchipInterpolator(fy[::-1],((front_rows[:,1]/181*.209)**2)[::-1])
# Reference profile coordinates: relative depth from ear region, not an absolute physical measurement.
profile=np.array([[250,365],[270,480],[280,516],[320,581],[370,620],[430,642],[480,651],[510,666],[540,649],[566,658],[595,685],[624,718],[638,704],[655,677],[680,672],[700,683],[720,676],[742,665],[768,657],[793,664],[817,660],[836,642],[842,625]],float)
py=250+(hi-ys)/(hi-lo)*592
mid=head[:,64,2]; oldwidth=np.max(head[:,:,0],axis=1); back=head[:,0,2];
target=PchipInterpolator(profile[:,0],profile[:,1])(np.clip(py,250,842)); desired=(target-430)*.001074
# Remove low-frequency envelope errors without creating horizontal ridges or flattening anatomical details.
delta=gaussian_filter1d(desired-mid,1.8,mode='nearest')*.70
# Leave the inferior attachment and crown poles fixed in depth, change the face locally.
edge=np.maximum(0,np.sin(np.pi*np.clip((ys-lo)/(hi-lo),0,1)))**.45; delta*=edge
oldw=PchipInterpolator(ys,np.maximum(oldwidth,1e-6)**2); oldmid=PchipInterpolator(ys,mid);oldback=PchipInterpolator(ys,back); df=PchipInterpolator(ys,delta)
def warp(v):
 v=np.asarray(v,dtype=float); x,y,z=v.T; yy=np.clip(y,lo,hi); w=np.sqrt(np.maximum(oldw(yy),1e-10));tw=np.sqrt(np.maximum(width(yy),0));
 # Blend out toward the ear; the eyes, nose, lips and brow remain registered to the existing UVs.
 a=np.clip(abs(x)/w,0,1); blend=.65-.25*np.exp(-((yy+.13)/.16)**2);scale=1+(tw/np.maximum(w,1e-6)-1)*(.18+.82*a*a)*blend; scale=np.clip(scale,.65,1.35)
 # Craniofacial rather than global scaling: broad jaw and temporal shape vary by x,y,z.
 nx=x*scale+np.sign(x)*.006*a**3*np.exp(-((yy+.18)/.12)**2)*np.exp(-((z-.045)/.15)**2)
 c=(oldmid(yy)+oldback(yy))/2; q=np.clip((z-c)/np.maximum(oldmid(yy)-c,.015),0,1)
 # Local projection fades over the cheeks and ears, preserving the occipital contour.
 nz=z+df(yy)*q*q*(1-.28*a*a)
 # Increase temporal/occipital fullness above the ears, not at neck anchor.
 posterior=np.clip((c-z)/np.maximum(c-oldback(yy),.015),0,1)
 nz-=.012*np.exp(-((yy-.19)/.12)**2)*posterior**2
 # Local downward adjustment of the lateral mandibular angle reduces the straight wedge.
 # The chin and existing neck transform remain in place; nearby skull geometry is adjusted.
 ny=y-.030*np.exp(-((yy+.15)/.095)**2)*a**3*np.exp(-((z+.065)/.105)**2)
 # Expand the inferior occipital/mandibular base toward its unchanged cervical anchor.
 nz-=.024*np.exp(-((yy+.215)/.075)**2)*posterior**2
 # Broaden the front of the cheekbone, rather than the entire skull ring.
 nz+=.018*np.exp(-((yy+.035)/.085)**2)*np.exp(-((z-.095)/.09)**2)*a*a
 # A slightly less tall crown, keeping the facial/neck anchors unchanged.
 ny-=.017*np.clip((yy-.15)/(.381-.15),0,1)**2
 return np.column_stack((nx,ny,nz)).astype('<f4')

def normals(v,f):
 n=np.zeros_like(v,dtype=float);fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);
 for i in range(3):np.add.at(n,f[:,i],fn)
 # Merge coincident UV-seam normals, not vertices; preserve all UV/morph indices.
 _,ind=np.unique(np.round(v,6),axis=0,return_inverse=True); nn=np.zeros((ind.max()+1,3));np.add.at(nn,ind,n);n=nn[ind];lens=np.linalg.norm(n,axis=1);return (n/np.maximum(lens[:,None],1e-10)).astype('<f4'),lens
for m in doc['meshes']:
 p=m['primitives'][0];a=p['attributes'];pos=arr(a['POSITION']);original=pos.copy();new=warp(original)
 if m['name']=='sculpt_head':
  # At the two poles use one point so the cranial surface has no tiny open seam.
  for sl in [slice(0,129),slice(-129,None)]:new[sl]=new[sl].mean(axis=0)
 if p.get('targets'):
  d=arr(p['targets'][0]['POSITION']);d[:]=warp(original+d.copy())-new
 pos[:]=new; n,lens=normals(new,arr(p['indices']).reshape(-1,3));norm=arr(a['NORMAL']);n[lens<1e-12]=norm[lens<1e-12];norm[:]=n
 doc['accessors'][a['POSITION']].update(min=new.min(0).tolist(),max=new.max(0).tolist())
 print(m['name'],len(new),'max deformation',float(np.linalg.norm(new-original,axis=1).max()))
doc['asset']['generator']='DaniTeQuiero local anatomical head shape refinement';js=json.dumps(doc,separators=(',',':')).encode();js+=b' '*((-len(js))%4);buf+=b'\0'*((-len(buf))%4);glb=struct.pack('<4sII',b'glTF',2,12+8+len(js)+8+len(buf))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+buf
(R/'modelos/personaje-cabeza-estudio.glb').write_bytes(glb)
import re
runtime=R/'src/character-head.js'; text=runtime.read_text();text,n=re.subn(r"atob\('[A-Za-z0-9+/=]+'\)",lambda _:"atob('"+base64.b64encode(glb).decode()+"')",text,count=1);assert n==1;runtime.write_text(text.replace('Generated by build_character_head.py','Generated by build_character_head.py and refine_head_shape.py'))
