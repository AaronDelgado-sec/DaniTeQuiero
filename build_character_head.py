"""Photo-derived head study; not a full body rig or a claimed exact likeness.
Generates a reusable skinned GLB with a blink morph and the same GLB embedded in JS.
"""
from pathlib import Path
import numpy as np, math, json, struct, base64, io
from scipy.interpolate import PchipInterpolator
from PIL import Image
R=Path(__file__).parent
parts=[]
# Horizontal cross sections of the sculpt, from chin to crown: y, half-width,
# forward depth, rear depth. Chosen using the illustrated jaw and skull silhouette.
# Cross-sections traced from frontal reference (width) and approximated from oblique reference (depth).
# Units are local to the head; posterior surfaces cannot be recovered exactly from these photos.
# Profile photograph (823 x 1128): manually sampled visible contour in pixel
# coordinates; different camera poses prevent a metrically exact reconstruction.
# Map crown and chin to the frontal-reference height, and use the ear region as depth origin.
side_front=np.array([[250,365],[280,516],[320,581],[370,620],[430,642],[480,651],[510,666],[540,649],[566,658],[595,685],[624,718],[638,704],[655,677],[680,672],[700,683],[720,676],[742,665],[768,657],[793,664],[817,660],[836,642],[842,625]],float)
side_back=np.array([[250,365],[270,282],[310,213],[360,174],[430,151],[500,147],[570,158],[630,182],[690,226],[735,314],[780,430],[817,535],[842,625]],float)
# Preserve frontal landmark registration; derive depth separately from the profile.
profile=np.array([[-.315,0.,.216,.216],[-.300,.071,.151,-.081],[-.270,.117,.169,-.119],[-.220,.158,.172,-.147],[-.165,.180,.171,-.168],[-.092,.190,.174,-.180],[-.010,.198,.170,-.198],[.070,.202,.163,-.210],[.145,.200,.171,-.217],[.221,.209,.169,-.212],[.283,.180,.151,-.180],[.329,.143,.120,-.148],[.365,.082,.068,-.095],[.379,.025,.013,-.025],[.381,0.,-.076,-.076]])
side_y=lambda y:250+(.381-y)*592/.696
front_interp=PchipInterpolator(side_front[:,0],side_front[:,1]);back_interp=PchipInterpolator(side_back[:,0],side_back[:,1])
for row in profile:
    py=side_y(row[0]); row[2]=(front_interp(py)-430)*.00110; row[3]=(back_interp(py)-430)*.00110
# Prevent near-cap reversal and avoid extrapolating across the neck.
profile[:,3]=np.minimum(profile[:,3],profile[:,2])

interp=[PchipInterpolator(profile[:,0],profile[:,j]) for j in range(1,4)]
def sections(y):return [float(f(np.clip(y,-.315,.381))) for f in interp]
def gauss(x,y,cx,cy,sx,sy):return np.exp(-((x-cx)/sx)**2-((y-cy)/sy)**2)
def relief(x,y):
    a=abs(x)
    z=-.027*gauss(a,y,.089,.051,.056,.031)+.014*gauss(a,y,.090,.100,.071,.023)
    z+=.018*gauss(a,y,.126,-.035,.059,.056)-.013*gauss(a,y,.154,-.118,.035,.060)
    z+=.032*gauss(x,y,0,.002,.025,.076)+.046*gauss(x,y,0,-.071,.037,.039)
    z+=.025*gauss(a,y,.030,-.083,.019,.016)+.012*gauss(x,y,0,-.156,.057,.024)
    z-=.010*gauss(a,y,.023,-.102,.011,.009)-.005*gauss(x,y,0,-.125,.012,.024)
    z+=.012*gauss(x,y,0,-.187,.063,.023)+.015*gauss(x,y,0,-.245,.071,.040)
    return z
# A dense profile guide preserves the nose/lips/chin outline between section rows.
# Smooth craniofacial envelope, separated from local nose and mouth relief.
# Broad depth is derived from the lateral silhouette; local corrections never move an entire ring.
face_envelope=PchipInterpolator([-.315,-.300,-.270,-.220,-.165,-.092,-.010,.070,.145,.221,.283,.329,.365,.379,.381],[.214,.238,.240,.244,.234,.222,.222,.226,.228,.214,.170,.106,.020,-.058,-.071])
def front(x,y):
    rx,_,b=sections(y); f=float(face_envelope(y));b=min(b,f)
    c=(f+b)/2;r=(f-b)/2;ratio=np.clip(x/max(rx,.0001),-.9999,.9999)
    radial=max(0,1-ratio*ratio)**.43
    z=c+r*radial+relief(x,y)*radial
    # Profile constrains nose projection, while lips, cheeks and eye sockets retain independent shapes.
    z+=.020*gauss(x,y,0,-.061,.032,.039)*radial
    return float(z)

def point(y,th):
    rx,f,b=sections(y); f=float(face_envelope(y)); b=min(b,f); x=rx*math.sin(th); c=(f+b)*.5; r=(f-b)*.5; co=math.cos(th)
    z=front(x,y) if co>=0 else c-r*abs(co)**.80
    # seam is at side rather than stretched out into the orbit
    if 0<=co<.08:z=c+(z-c)*(co/.08)
    return [x,y,z]
def normals(v,faces):
    v=np.asarray(v,float); f=np.asarray(faces,int).reshape(-1,3); n=np.zeros_like(v); fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for i in range(3):np.add.at(n,f[:,i],fn)
    return n/np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-8)
def add(name,v,f,uv=None,color='#f3b18a',texture=None,closed=None):
    v=np.array(v,np.float32); f=np.array(f,np.uint16).reshape(-1,3)
    uv=np.zeros((len(v),2),np.float32) if uv is None else np.array(uv,np.float32)
    n=normals(v,f).astype(np.float32)
    parts.append(dict(name=name,p=v,n=n,uv=uv,idx=f.flatten(),color=color,texture=texture,closed=np.array(closed,np.float32) if closed is not None else None))
def grid_faces(rows,cols,flip=False):
    f=[]
    for j in range(rows-1):
        for i in range(cols-1):
            a=j*cols+i;b=a+cols; f.extend([(a,b,a+1),(a+1,b,b+1)] if flip else [(a,a+1,b),(a+1,b+1,b)])
    return f
# Surface follows the reference-specific cross sections. Top and bottom use small closed caps.
N,M=128,100;v=[];uv=[]
for j,y in enumerate(np.linspace(-.315,.381,M+1)):
    for i in range(N+1):
        th=-math.pi+2*math.pi*i/N;v.append(point(y,th));uv.append([i/N,j/M])
f=grid_faces(M+1,N+1)
# outward normals: at front dtheta right, dy up -> outward z.
add('sculpt_head',v,f,uv,'#ffffff','character-skin')
# Hair cap conforms to the same scalp; hairline angular across forehead/temples, fade behind.
def hairline(th):
    a=abs(math.atan2(math.sin(th),math.cos(th)))
    return float(np.interp(a,[0,.36,.66,.9,1.14,1.43,1.72,2.1,2.55,math.pi],[.276,.282,.290,.270,.193,.085,.045,-.025,-.065,-.095]))
v=[];uv=[];hn=96;hm=46
for j in range(hm+1):
    q=j/hm
    for i in range(hn+1):
        th=-math.pi+2*math.pi*i/hn; y=hairline(th)+(.381-hairline(th))*q
        x,_,z=point(y,th); thickness=(.0008+.004*(math.sin(q*math.pi/2)**.8))
        # continuous short-cropped silhouette, slightly squared crown
        v.append([x+math.sin(th)*thickness*(1-q*.5),y+.0035*q**1.4,z+math.cos(th)*thickness*(1-q*.5)]);uv.append([i/hn,q])
add('buzzcut_fade',v,grid_faces(hm+1,hn+1),uv,'#ffffff','character-hair')
# Surface patches with actual depth. Eye rims wrap onto the face; white/iris are curved.
def patch(name,center,rx,ry,color,shape='oval',lift=.009,bulge=.0,angle=0,blink=False,texture=None):
    cx,cy=center; p=[]; closed=[]; uv=[]; rings=12; seg=64
    for j in range(rings+1):
        r=j/rings
        for i in range(seg+1):
            a=2*math.pi*i/seg; ux=math.cos(a)*rx*r; uy=math.sin(a)*ry*r
            if shape=='almond':uy*=.70+.30*abs(math.sin(a))
            x=cx+ux*math.cos(angle)-uy*math.sin(angle); y=cy+ux*math.sin(angle)+uy*math.cos(angle)
            z=front(x,y)+lift+bulge*(1-r*r)
            p.append([x,y,z]);uv.append([.5+math.cos(a)*r*.5,.5+math.sin(a)*r*.5])
            # closed eye converges onto a slightly curved eyelid seam; iris compresses with eyelids.
            yy=cy+ux*math.sin(angle)-.008+uy*.07;closed.append([x,yy,front(x,yy)+lift*.8+bulge*.08])
    add(name,p,grid_faces(rings+1,seg+1,True),uv,color,texture,closed=closed if blink else None)
# Curved strips follow sculpt instead of floating above the head.
def strip(name,pts,widths,color,depth=.009,blink_center=None):
    pts=np.array(pts); t=np.linspace(0,1,len(pts)); interp2=[PchipInterpolator(t,pts[:,i]) for i in range(2)]; wi=PchipInterpolator(t,widths);v=[];cl=[];uv=[]
    for j,q in enumerate(np.linspace(0,1,65)):
        x,y=[float(a(q)) for a in interp2]; tangent=np.array([a.derivative()(q) for a in interp2]); tangent/=max(np.linalg.norm(tangent),1e-8); side=np.array([-tangent[1],tangent[0]])
        for i,s in enumerate(np.linspace(-1,1,7)):
            px,py=np.array([x,y])+side*float(wi(q))*s; z=front(px,py)+depth+.002*(1-s*s);v.append([px,py,z]);uv.append([q,i/6]);
            yy=py if blink_center is None else blink_center+(py-blink_center)*.09-.008;cl.append([px,yy,front(px,yy)+depth+.002*(1-s*s)])
    f=grid_faces(65,7,True)
    # determine winding for x/y plane independently of traversal direction
    p=np.asarray(v);tri=p[np.asarray(f)[100]]
    if np.cross(tri[1]-tri[0],tri[2]-tri[0])[2]<0:f=[(a,c,b) for a,b,c in f]
    add(name,v,f,uv,color,closed=cl if blink_center is not None else None)
# A curved patch carries each actual photographed iris, sclera and eyelid opening.
# UVs are projected onto the photo atlas. Morph closure shrinks the opening, exposing the inpainted skin beneath.
for side,cx,cy,angle in [('L',-.089,.047,.015),('R',.089,.044,-.035)]:
    start=len(parts)
    patch(side+'_eye',(cx,cy),.044,.016,'#ffffff','almond',.003,.009,angle,True,'character-eye')
    part=parts[-1]; part['uv'][:,0]=(260+part['p'][:,0]/.00104)/509; part['uv'][:,1]=1-(27+(.381-part['p'][:,1])/.00104)/749
# Facial hair, brow asymmetry, lips and cheek mark come directly from the reference texture.
# Closed ear volumes, inclined forward; the inner surface contains a conchal recess and rim.
for k in [-1,1]:
    v=[];uv=[];rings=48;seg=64
    for j in range(rings+1):
        phi=math.pi*j/rings;r=math.sin(phi); dep=math.cos(phi)
        for i in range(seg+1):
            a=2*math.pi*i/seg; u=.044*r*math.cos(a)*(1+.12*math.sin(a)); y=-.012+.076*r*math.sin(a)
            h=(.022*dep if dep<0 else .015*dep+.012*math.exp(-((r-.80)/.15)**2)-.010*math.exp(-((r-.23)/.33)**2)+.007*math.exp(-((r-.49)/.12)**2)*(.6+.4*math.sin(a)))
            x=k*(.194+u*.48+h*.88);z=-.015-u*.88+h*.48
            v.append([x,y,z]);uv.append([i/seg,j/rings])
    f=grid_faces(rings+1,seg+1,k<0);n=normals(v,f);a=np.asarray(v)-[k*.194,-.012,-.015]
    if np.sum(n*a)<0:f=[(i,l,j) for i,j,l in f]
    add(('L' if k<0 else 'R')+'_ear',v,f,uv,'#c38f72')
# Photo-derived texture study: no raw photo shipped, but the visible face texture is personally recognizable.
# Source paths are supplied explicitly when rebuilding; original photos are not copied into the distribution.
import cv2,sys
photo=Image.open(sys.argv[1]).convert('RGB').crop((250,590,760,1340))
ref=np.asarray(photo).copy(); rng=np.random.default_rng(42)
# Remove only the two eye openings from the skin texture so the curved eye patches can blink.
mask=np.zeros(ref.shape[:2],np.uint8)
for poly in [[(126,344),(142,330),(172,327),(203,333),(222,345),(200,358),(172,359),(144,354)],[(301,346),(319,334),(347,330),(373,335),(391,346),(372,359),(345,361),(319,356)]]:
    cv2.fillPoly(mask,[np.array(poly,np.int32)],255)
mask=cv2.dilate(mask,np.ones((5,5),np.uint8));skinref=cv2.inpaint(ref,mask,7,cv2.INPAINT_TELEA)
W,H=1024,1024; yy,xx=np.mgrid[0:H,0:W];u=xx/(W-1);q=1-yy/(H-1);theta=(u*2-1)*np.pi;y=-.315+q*.696
rx=interp[0](y);x=rx*np.sin(theta);px=(260+x/.00104).astype(np.float32);py=(27+(.381-y)/.00104).astype(np.float32)
# Blend toward estimated skin away from camera-visible facial surface, excluding the background.
frontness=np.clip((np.cos(theta)-.10)/.55,0,1);frontness=frontness**.65
sample=cv2.remap(skinref,px,py,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(float)
# Mask the actual visible skin silhouette to prevent light wall pixels leaking into cheeks.
visible=np.zeros(ref.shape[:2],np.uint8)
cv2.fillPoly(visible,[np.array([(257,102),(115,113),(77,166),(75,306),(80,400),(83,479),(102,543),(130,595),(171,651),(211,690),(261,700),(313,690),(348,656),(381,604),(410,552),(428,486),(439,410),(441,307),(430,173),(394,130)],np.int32)],255)
visible=cv2.GaussianBlur(cv2.erode(visible,np.ones((13,13),np.uint8)),(31,31),0)
frontness*=cv2.remap(visible,px,py,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT).astype(float)/255

# Edge-preserving smoothing: retain photographed brows, cheek mark, lips and facial hair.
smoothed=cv2.bilateralFilter(skinref,9,16,7).astype(float)
soft=cv2.remap(smoothed.astype(np.float32),px,py,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
sample=sample*.60+soft*.40
# Remove broad uneven photographic illumination while preserving local likeness detail.
illum=cv2.GaussianBlur(sample.astype(np.float32),(0,0),35)
sample=np.clip(sample+(np.array([196,148,116])-illum)*.22,0,255)
base=np.zeros((H,W,3))+[196,148,116];base+=rng.normal(0,.28,(H,W,1));tone=base*(1-frontness[...,None])+sample*frontness[...,None]
Image.fromarray(np.uint8(np.clip(tone,0,255))).save(R/'assets/character-skin.jpg',quality=96)
# Very short hair, with the original photographed front hairline; lateral/back texture estimated.
line=np.interp(abs(theta),[0,.36,.66,.9,1.14,1.43,1.72,2.1,2.55,math.pi],[.276,.282,.290,.270,.193,.085,.045,-.025,-.065,-.095]);hy=line+(.381-line)*q;hx=interp[0](hy)*np.sin(theta)
hpx=(260+hx/.00104).astype(np.float32);hpy=(27+(.381-hy)/.00104).astype(np.float32)
hsample=cv2.remap(ref,hpx,hpy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(float)
fade=np.clip(q*3.1,0,1);fade=fade*fade*(3-2*fade);hair=(1-fade[...,None])*np.array([196,148,116])+fade[...,None]*np.array([78,61,48]);hair+=rng.normal(0,4,(H,W,1))*fade[...,None]
# Avoid sampling the background at the crown and blend only the visible hair pixels.
weight=np.clip((np.cos(theta)-.3)/.6,0,1)*np.clip((q-.10)/.3,0,1)*np.clip((.97-q)/.10,0,1);hair=hair*(1-weight[...,None])+hsample*weight[...,None]
Image.fromarray(np.uint8(np.clip(hair,0,255))).save(R/'assets/character-hair.jpg',quality=96)
eyeatlas=np.zeros_like(ref)+[196,148,116];eyeatlas[320:369,121:227]=ref[320:369,121:227];eyeatlas[320:370,296:396]=ref[320:370,296:396];Image.fromarray(eyeatlas.astype(np.uint8)).save(R/'assets/character-eye.jpg',quality=96)
# GLB serializer. The head has a real skin and one root joint; the eye meshes contain
# actual blend shapes with a blink clip. This is intentionally a HEAD asset, not a full rig.
buf=bytearray();views=[];access=[];mats=[];meshes=[];nodes=[{'name':'HeadRoot','children':[1]}, {'name':'HeadJoint'}];images=[];textures=[];samplers=[{'magFilter':9729,'minFilter':9729,'wrapS':33071,'wrapT':33071}]
def view(data,target=None):
    while len(buf)%4:buf.append(0)
    off=len(buf);buf.extend(data);d={'buffer':0,'byteOffset':off,'byteLength':len(data)}
    if target:d['target']=target
    views.append(d);return len(views)-1
def acc(a,typ,component=5126,target=None,limits=False):
    a=np.asarray(a,dtype={5126:'<f4',5123:'<u2'}[component]);d={'bufferView':view(a.tobytes(),target),'componentType':component,'count':len(a),'type':typ}
    if limits:d.update(min=a.min(axis=0).reshape(-1).tolist(),max=a.max(axis=0).reshape(-1).tolist())
    access.append(d);return len(access)-1
def mat(p):
    col=[int(p['color'][i:i+2],16)/255 for i in (1,3,5)];d={'name':p['color']+'|'+(p['texture'] or ''),'pbrMetallicRoughness':{'baseColorFactor':col+[1],'roughnessFactor':.83,'metallicFactor':0},'doubleSided':True}
    if p['texture']:
        t=p['texture']; existing=next((i for i,v in enumerate(images) if v.get('name')==t),None)
        if existing is None:
            existing=len(images);images.append({'name':t,'mimeType':'image/jpeg','bufferView':view((R/'assets'/f'{t}.jpg').read_bytes())});textures.append({'source':existing,'sampler':0})
        d['pbrMetallicRoughness']['baseColorTexture']={'index':existing}
    mats.append(d);return len(mats)-1
channels=[];anims=[];time=acc(np.array([0.,1.8,1.92,2.03,4.0],np.float32),'SCALAR',limits=True);weights=acc(np.array([0.,0.,1.,0.,0.],np.float32),'SCALAR');ibm=acc(np.eye(4,dtype=np.float32).reshape(1,16),'MAT4')
for p in parts:
    n=len(p['p']); joints=np.zeros((n,4),np.uint16);w=np.zeros((n,4),np.float32);w[:,0]=1
    # glTF UV top-down; runtime converts to existing OpenGL bottom-up convention.
    uv=p['uv'].copy();uv[:,1]=1-uv[:,1]
    prim={'attributes':{'POSITION':acc(p['p'],'VEC3',target=34962,limits=True),'NORMAL':acc(p['n'],'VEC3',target=34962),'TEXCOORD_0':acc(uv,'VEC2',target=34962),'JOINTS_0':acc(joints,'VEC4',5123,34962),'WEIGHTS_0':acc(w,'VEC4',target=34962)},'indices':acc(p['idx'],'SCALAR',5123,34963),'material':mat(p)}
    mesh={'name':p['name'],'primitives':[prim]}
    if p['closed'] is not None:
        prim['targets']=[{'POSITION':acc(p['closed']-p['p'],'VEC3',target=34962)}];mesh['weights']=[0.];mesh['extras']={'targetNames':['blink']}
    meshes.append(mesh);node=len(nodes);nodes.append({'name':p['name'],'mesh':len(meshes)-1,'skin':0});nodes[0]['children'].append(node)
    if p['closed'] is not None:channels.append({'sampler':0,'target':{'node':node,'path':'weights'}})
# Head rotation clip uses real joint keyframes, independent of game pose controller.
rot=acc(np.array([[0,0,0,1],[math.sin(.025),0,0,math.cos(.025)],[0,0,0,1],[-math.sin(.02),0,0,math.cos(.02)],[0,0,0,1]],np.float32),'VEC4');
anim={'name':'HeadStudy_BlinkAndNod','samplers':[{'input':time,'output':weights,'interpolation':'LINEAR'},{'input':time,'output':rot,'interpolation':'LINEAR'}],'channels':channels+[{'sampler':1,'target':{'node':1,'path':'rotation'}}]}
g={'asset':{'version':'2.0','generator':'DaniTeQuiero photographic head study'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':nodes,'meshes':meshes,'skins':[{'name':'HeadStudyRig','joints':[1],'skeleton':1,'inverseBindMatrices':ibm}],'animations':[anim],'materials':mats,'textures':textures,'images':images,'samplers':samplers,'accessors':access,'bufferViews':views,'buffers':[{'byteLength':len(buf)}]}
j=json.dumps(g,separators=(',',':')).encode();j+=b' '*((-len(j))%4);buf+=b'\0'*((-len(buf))%4);glb=struct.pack('<4sII',b'glTF',2,12+8+len(j)+8+len(buf))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf
(R/'modelos'/'personaje-cabeza-estudio.glb').write_bytes(glb)
# Actual GLB used by the game. A narrow, explicit loader reads the glTF mesh/target buffers.
js="""'use strict';\n// Generated by build_character_head.py; the GLB is the actual runtime source.\nwindow.DaniHeadAsset=(()=>{\nconst raw=atob('"""+base64.b64encode(glb).decode()+"""');const bytes=Uint8Array.from(raw,c=>c.charCodeAt(0)),dv=new DataView(bytes.buffer),length=dv.getUint32(12,true),doc=JSON.parse(new TextDecoder().decode(bytes.subarray(20,20+length))),base=28+length;\nfunction read(id){let a=doc.accessors[id],v=doc.bufferViews[a.bufferView],n={SCALAR:1,VEC2:2,VEC3:3,VEC4:4,MAT4:16}[a.type],T=a.componentType===5123?Uint16Array:Float32Array;return new T(bytes.buffer,base+v.byteOffset+(a.byteOffset||0),a.count*n);}\nconst parts=doc.meshes.map(m=>{let p=m.primitives[0],a=p.attributes,positions=read(a.POSITION),normals=read(a.NORMAL),uv=read(a.TEXCOORD_0),idx=read(p.indices),morph=p.targets?read(p.targets[0].POSITION):null,v=new Float32Array(positions.length/3*8),[color,texture]=doc.materials[p.material].name.split('|');for(let i=0;i<positions.length/3;i++){v.set(positions.subarray(i*3,i*3+3),i*8);v.set(normals.subarray(i*3,i*3+3),i*8+3);v[i*8+6]=uv[i*2];v[i*8+7]=1-uv[i*2+1];}return {name:m.name,color,texture,v,idx,morph};});\nfunction mesh(part,blink){if(!part.morph||blink<=0)return {v:part.v,idx:part.idx};let v=new Float32Array(part.v);for(let i=0;i<v.length/8;i++)for(let j=0;j<3;j++)v[i*8+j]+=part.morph[i*3+j]*blink;return {v,idx:part.idx};}\nreturn {parts,mesh,doc};})();\n"""
(R/'src'/'character-head.js').write_text(js)
print(len(parts),'head meshes;',sum(len(p['p']) for p in parts),'vertices;',len(glb),'GLB bytes')
