"""Reference-based garment and sneaker study, with a mapped original shirt graphic.
Meshes are reusable, rigid local-space garment components; not a full-body skin.
"""
from pathlib import Path
import numpy as np, math, json,base64,struct
from scipy.interpolate import PchipInterpolator
from PIL import Image,ImageFilter
R=Path(__file__).parent
parts=[]
def add(name,v,f,uv,color,tex=None):
    v=np.asarray(v,np.float32);f=np.asarray(f,np.uint16).reshape(-1,3);n=np.zeros_like(v);fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for i in range(3):np.add.at(n,f[:,i],fn)
    n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-8)
    parts.append((name,v,n,np.asarray(uv,np.float32),f.flatten(),color,tex))
def faces(rows,cols,flip=False):
    a=[]
    for j in range(rows-1):
        for i in range(cols-1):
            v=j*cols+i;b=v+cols;a.extend([(v,b,v+1),(v+1,b,b+1)] if flip else [(v,v+1,b),(v+1,b+1,b)])
    return a
# Authored profile of the shirt: broad shoulders, loose hem, shallow collar.
profile=np.array([[-.274,0,.0],[-.268,.232,.145],[-.244,.263,.166],[-.150,.272,.181],[-.045,.280,.190],[.060,.300,.195],[.137,.308,.181],[.204,.286,.149],[.246,.192,.117],[.268,.112,.088],[.277,.102,.080],[.280,.0,.0]])
f=[PchipInterpolator(profile[:,0],profile[:,j]) for j in [1,2]]
yvals=np.linspace(-.274,.28,75);theta=np.linspace(-np.pi,np.pi,113);v=[];uv=[]
for j,y in enumerate(yvals):
    w,z=[float(a(y)) for a in f]
    for i,t in enumerate(theta):
        x=w*np.sin(t);q=np.cos(t);fold=(.006*np.sin(t*7+y*13)+.005*np.sin(t*4-y*30))*(max(0,1-abs(y)/.26));depth=(z+fold)*np.sign(q)*abs(q)**.52
        v.append([x,y,depth]);uv.append([i/(len(theta)-1),j/(len(yvals)-1)])
add('shirt_shell',v,faces(len(yvals),len(theta)),uv,'#ffffff','character-shirt')
# Texture directly maps the real printed rectangle to the curved garment, not a floating plane.
W,H=1024,768;Y,X=np.mgrid[0:H,0:W];u=X/(W-1);t=(u*2-1)*np.pi;y=.28-(Y/(H-1))*.554;w=f[0](y);x=w*np.sin(t);rng=np.random.default_rng(42);c=np.zeros((H,W,3))+[42,39,41];c+=((np.sin(t*7+y*13)*2+np.sin(t*4-y*30)*1.5)+rng.normal(0,.6,(H,W)))[...,None];
source=Image.open(R/'assets/shirt-print.jpg').convert('RGB').resize((512,512),Image.Resampling.LANCZOS);tex=np.array(source);sx=np.clip(((x+.148)/.296*511).astype(int),0,511);sy=np.clip(((.110-y)/.290*511).astype(int),0,511);mask=(abs(x)<.148)&(y<.110)&(y>-.180)&(np.cos(t)>.2);c[mask]=tex[sy[mask],sx[mask]];Image.fromarray(np.uint8(np.clip(c,0,255))).save(R/'assets/character-shirt.jpg',quality=95)
# Sneakers use a rounded footprint with separate midsole, upper and toe panel. Long axis +Z.
# For each cross section: z, width, bottom, top. Feet local origin is the ankle.
sections=np.array([[-.14,0,-.075,-.075],[-.126,.065,-.086,.034],[-.09,.100,-.090,.061],[-.025,.105,-.090,.075],[.052,.106,-.090,.067],[.119,.112,-.090,.039],[.174,.102,-.087,.014],[.207,.065,-.080,-.004],[.218,0,-.067,-.067]])
f2=[PchipInterpolator(sections[:,0],sections[:,j]) for j in [1,2,3]]
for name,kind,col in [('sneaker_upper','upper','#e8ddcb'),('sneaker_sole','sole','#c5bdb1')]:
    v=[];uv=[];zz=np.linspace(-.14,.218,60);tt=np.linspace(0,2*np.pi,73)
    for j,z in enumerate(zz):
        width,bot,top=[float(fn(z)) for fn in f2]
        if kind=='sole':top=bot+.034*(1 if width>.02 else width/.02);width*=1.025
        else:bot+=.028*(1 if width>.02 else width/.02)
        mid=(top+bot)*.5;h=max(0,(top-bot)*.5)
        for i,t in enumerate(tt):
            c=np.cos(t);s=np.sin(t);v.append([width*c,mid+h*np.sign(s)*abs(s)**.66,z]);uv.append([i/(len(tt)-1),j/(len(zz)-1)])
    # cross-section along Z, theta increasing CCW => outward radial using reversed grid winding
    add(name,v,faces(len(zz),len(tt)),uv,col)
# Lace panel and stitched bands conform to shoe's upper curve (taper to toe).
for i in range(6):
    z=-.025+i*.020;rx=.075-.003*i;top=float(f2[2](z))+.002;v=[];uv=[]
    for j,q in enumerate(np.linspace(-1,1,25)):
        for k,r in enumerate(np.linspace(0,2*np.pi,13)):
            y=top-.020*q*q;v.append([q*rx,y+.004*np.cos(r),z+.0035*np.sin(r)+.004*q*(1 if i%2 else -1)]);uv.append([j/24,k/12])
    add('lace_'+str(i),v,faces(25,13,True),uv,'#f1e7d7')
# Export GLB and embed actual geometry into game (same binary source).
buf=bytearray();views=[];access=[];mats=[];meshes=[];nodes=[];images=[];textures=[]
def view(data,target=None):
    while len(buf)%4:buf.append(0)
    off=len(buf);buf.extend(data);d={'buffer':0,'byteOffset':off,'byteLength':len(data)}
    if target:d['target']=target
    views.append(d);return len(views)-1
def acc(a,typ,component=5126,target=34962,limits=False):
    a=np.asarray(a,dtype='<u2' if component==5123 else '<f4');d={'bufferView':view(a.tobytes(),target),'componentType':component,'count':len(a),'type':typ}
    if limits:d.update(min=a.min(0).tolist(),max=a.max(0).tolist())
    access.append(d);return len(access)-1
for name,v,n,uv,ix,col,tex in parts:
    rgb=[int(col[i:i+2],16)/255 for i in [1,3,5]];m={'name':col+'|'+(tex or ''),'pbrMetallicRoughness':{'baseColorFactor':rgb+[1],'roughnessFactor':.9,'metallicFactor':0},'doubleSided':True}
    if tex:
        images.append({'mimeType':'image/jpeg','bufferView':view((R/'assets'/f'{tex}.jpg').read_bytes())});textures.append({'source':len(images)-1});m['pbrMetallicRoughness']['baseColorTexture']={'index':len(textures)-1}
    mats.append(m);uv[:,1]=1-uv[:,1];p={'attributes':{'POSITION':acc(v,'VEC3',limits=True),'NORMAL':acc(n,'VEC3'),'TEXCOORD_0':acc(uv,'VEC2')},'indices':acc(ix,'SCALAR',5123,34963),'material':len(mats)-1};meshes.append({'name':name,'primitives':[p]});nodes.append({'name':name,'mesh':len(meshes)-1})
g={'asset':{'version':'2.0','generator':'DaniTeQuiero clothing study'},'scene':0,'scenes':[{'nodes':list(range(len(nodes)))}],'nodes':nodes,'meshes':meshes,'materials':mats,'images':images,'textures':textures,'buffers':[{'byteLength':len(buf)}],'bufferViews':views,'accessors':access};j=json.dumps(g,separators=(',',':')).encode();j+=b' '*((-len(j))%4);buf+=b'\0'*((-len(buf))%4);glb=struct.pack('<4sII',b'glTF',2,12+8+len(j)+8+len(buf))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf
(R/'modelos'/'vestimenta-estudio.glb').write_bytes(glb)
js="""'use strict';\nwindow.DaniClothesAsset=(()=>{let raw=atob('"""+base64.b64encode(glb).decode()+"""'),b=Uint8Array.from(raw,c=>c.charCodeAt(0)),length=new DataView(b.buffer).getUint32(12,true),doc=JSON.parse(new TextDecoder().decode(b.subarray(20,20+length))),base=28+length;function read(i){let a=doc.accessors[i],v=doc.bufferViews[a.bufferView],T=a.componentType===5123?Uint16Array:Float32Array;return new T(b.buffer,base+v.byteOffset,a.count*({SCALAR:1,VEC2:2,VEC3:3}[a.type]));}return doc.meshes.map(m=>{let p=m.primitives[0],a=p.attributes,P=read(a.POSITION),n=read(a.NORMAL),uv=read(a.TEXCOORD_0),idx=read(p.indices),v=new Float32Array(P.length/3*8),[color,texture]=doc.materials[p.material].name.split('|');for(let i=0;i<P.length/3;i++){v.set(P.subarray(i*3,i*3+3),i*8);v.set(n.subarray(i*3,i*3+3),i*8+3);v[i*8+6]=uv[i*2];v[i*8+7]=1-uv[i*2+1];}return {name:m.name,color,texture,v,idx};});})();\n"""
(R/'src'/'character-clothes.js').write_text(js)
print(len(parts),'garment and shoe meshes',len(glb),'bytes')
