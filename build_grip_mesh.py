"""Build a continuous mesh for the phone grip, in phone-local coordinates.
The hand is sculpted as a blended implicit surface; its anatomical envelope is
clipped against an expanded body collider and tested independently in the scene.
"""
from pathlib import Path
import numpy as np,json,base64,struct
from skimage.measure import marching_cubes
from scipy.interpolate import PchipInterpolator
import trimesh
R=Path(__file__).parent
step=.0026;lo=np.array([.005,-.535,-.175]);hi=np.array([.420,.055,.140]);N=np.ceil((hi-lo)/step).astype(int)+1
xyz=np.stack(np.meshgrid(*(lo[i]+np.arange(N[i])*step for i in range(3)),indexing='ij'),axis=-1).astype(np.float32)
def ell(c,r):
    p=xyz-np.array(c);r=np.array(r);k0=np.linalg.norm(p/r,axis=-1);k1=np.linalg.norm(p/(r*r),axis=-1);return k0*(k0-1)/np.maximum(k1,1e-8)
def capsule(a,b,r0,r1):
    a=np.array(a);b=np.array(b);d=b-a;t=np.clip(np.sum((xyz-a)*d,axis=-1)/np.dot(d,d),0,1);p=xyz-a-t[...,None]*d;return np.linalg.norm(p,axis=-1)-(r0+(r1-r0)*t)
def smoothmin(a,b,k=.003):
    h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
# Palm and forearm are a single surface, with a continuous tapered wrist.
heel=np.array([.139,-.143,.038]); wrist=np.array([.168,-.195,.021]); axis=(wrist-heel)/np.linalg.norm(wrist-heel)
f=ell([.119,-.095,.041],[.025,.052,.021]); f=smoothmin(f,ell([.133,-.128,.040],[.028,.034,.023]),.007)
f=smoothmin(f,ell(heel,[.026,.028,.022]),.006)
f=smoothmin(f,capsule(heel,wrist,.023,.022),.005)
# Anatomical forearm: wrist narrower, belly enlarges progressively toward elbow.
# Distances in phone-local units, multiplied by .78 in the runtime scene.
# Single smooth radius field, no succession of bulbous capsule ends.
lengths=np.array([-.030,0,.045,.105,.177,.245,.301,.348,.365]); radii=np.array([.024,.022,.026,.041,.054,.064,.059,.038,0.001]);
a=xyz-wrist; d=np.sum(a*axis,axis=-1); dc=np.clip(d,lengths[0],lengths[-1]);
side=np.cross(axis,[0,0,1.]);side/=np.linalg.norm(side);other=np.cross(axis,side)
r=PchipInterpolator(lengths,radii)(dc); x=np.sum(a*side,axis=-1);z=np.sum(a*other,axis=-1)
arm=np.sqrt(x*x+(z/.86)**2+(d-dc)**2)-r
f=smoothmin(f,arm,.008)
# Four separate digits along the rear surface; gently curl in toward phone center.
for i in range(4):
    y=[-.126,-.097,-.068,-.039][i];end=[.065,.038,.025,.043][i];r=[.0087,.0100,.0105,.0096][i]
    pts=[[.119,y-.008,.043],[.103,y,.043],[.079,y+.006,.036],[end,y+.010,.032]]
    for j in range(3): f=smoothmin(f,capsule(pts[j],pts[j+1],r*(1-.055*j),r*(1-.075*(j+1))),.004 if j==0 else .002)
# Thumb is opposed to fingers, tucked against the side of the phone, not erect.
f=smoothmin(f,ell([.117,-.092,.020],[.016,.027,.017]),.005)
pts=[[.120,-.100,.018],[.107,-.080,-.008],[.099,-.064,-.032],[.080,-.052,-.033],[.062,-.046,-.031]]
rr=[.012,.011,.010,.0095,.0085]
for j in range(4):f=smoothmin(f,capsule(pts[j],pts[j+1],rr[j],rr[j+1]),.0035)
# Keep a submillimetre safety margin relative to the conservative test collider.
q=np.abs(xyz)-np.array([.09,.155,.021]);sd=np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(np.max(q,axis=-1),0);f=np.maximum(f,.0016-sd)
v,faces,_,_=marching_cubes(f,level=0,spacing=(step,)*3,allow_degenerate=False);v+=lo
mesh=trimesh.Trimesh(v,faces,process=True);trimesh.smoothing.filter_taubin(mesh, lamb=.45, nu=.48, iterations=10);
# Preserve exact safety clearance after smoothing.
verts=mesh.vertices.copy(); half=np.array([.09,.155,.021]); q=np.abs(verts)-half; sd=np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(np.max(q,axis=-1),0); bad=sd<.0016;
for vi in np.flatnonzero(bad):
    vq=verts[vi]; j=int(np.argmax(np.abs(vq)-half)); vq[j]=np.sign(vq[j])*(half[j]+.0016);
mesh.vertices=verts;mesh.fix_normals();parts=mesh.split(only_watertight=False);assert len(parts)==1,[(len(p.vertices),len(p.faces)) for p in parts];assert mesh.is_watertight;assert len(mesh.vertices)<65536
v=np.asarray(mesh.vertices,np.float32);n=np.asarray(mesh.vertex_normals,np.float32);idx=np.asarray(mesh.faces,np.uint16).flatten();uv=np.zeros((len(v),2),np.float32)
# Actual GLB used at runtime; static grip study, not a fully articulated hand rig.
buf=bytearray();views=[];access=[]
def acc(a,typ,component=5126,target=34962):
    while len(buf)%4:buf.append(0)
    off=len(buf);a=np.asarray(a,dtype='<u2' if component==5123 else '<f4');data=a.tobytes();buf.extend(data);views.append({'buffer':0,'byteOffset':off,'byteLength':len(data),'target':target});d={'bufferView':len(views)-1,'componentType':component,'count':len(a),'type':typ}
    if typ=='VEC3' and len(access)==0:d.update(min=a.min(0).tolist(),max=a.max(0).tolist())
    access.append(d);return len(access)-1
attrs={'POSITION':acc(v,'VEC3'),'NORMAL':acc(n,'VEC3'),'TEXCOORD_0':acc(uv,'VEC2')};ix=acc(idx,'SCALAR',5123,34963)
g={'asset':{'version':'2.0','generator':'DaniTeQuiero continuous grip study'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'name':'PhoneGripRight','mesh':0}],'meshes':[{'primitives':[{'attributes':attrs,'indices':ix,'material':0}]}],'materials':[{'name':'skin','pbrMetallicRoughness':{'baseColorFactor':[.95,.70,.54,1],'roughnessFactor':.83,'metallicFactor':0},'doubleSided':True}],'buffers':[{'byteLength':len(buf)}],'bufferViews':views,'accessors':access}
j=json.dumps(g,separators=(',',':')).encode();j+=b' '*((-len(j))%4);buf+=b'\0'*((-len(buf))%4);glb=struct.pack('<4sII',b'glTF',2,12+8+len(j)+8+len(buf))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf
(R/'modelos'/'mano-agarre-estudio.glb').write_bytes(glb)
js="""'use strict';\n// Generated by build_grip_mesh.py; same GLB data as the editable asset.\nwindow.DaniGripAsset=(()=>{let raw=atob('"""+base64.b64encode(glb).decode()+"""'),b=Uint8Array.from(raw,c=>c.charCodeAt(0)),length=new DataView(b.buffer).getUint32(12,true),doc=JSON.parse(new TextDecoder().decode(b.subarray(20,20+length))),base=28+length;function read(i){let a=doc.accessors[i],v=doc.bufferViews[a.bufferView],T=a.componentType===5123?Uint16Array:Float32Array;return new T(b.buffer,base+v.byteOffset,a.count*({SCALAR:1,VEC2:2,VEC3:3}[a.type]));}let p=read(0),n=read(1),uv=read(2),idx=read(3),v=new Float32Array(p.length/3*8);for(let i=0;i<p.length/3;i++){v.set(p.subarray(i*3,i*3+3),i*8);v.set(n.subarray(i*3,i*3+3),i*8+3);v.set(uv.subarray(i*2,i*2+2),i*8+6);}return {v,idx};})();\n"""
(R/'src'/'character-grip.js').write_text(js)
print('Continuous grip:',len(v),'vertices',len(idx)//3,'triangles,',len(parts),'connected mesh')

# Also regenerate the independent relaxed/desk hand and its click morph.
import subprocess,sys
subprocess.run([sys.executable,str(R/"build_free_hand.py")],check=True)
