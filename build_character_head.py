"""Authored reference-derived head study; not a full body rig or a claimed exact likeness.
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
profile=np.array([[-.315,.026,.097,-.038],[-.300,.115,.188,-.105],[-.268,.174,.225,-.155],[-.220,.233,.245,-.205],[-.165,.282,.263,-.247],[-.092,.314,.273,-.281],[-.010,.325,.264,-.302],[.070,.326,.259,-.315],[.145,.327,.258,-.319],[.221,.321,.249,-.314],[.283,.290,.219,-.289],[.329,.236,.163,-.240],[.365,.143,.092,-.152],[.379,.035,.020,-.040],[.381,0.,-.007,-.007]])
interp=[PchipInterpolator(profile[:,0],profile[:,j]) for j in range(1,4)]
def sections(y):return [float(f(np.clip(y,-.315,.381))) for f in interp]
def gauss(x,y,cx,cy,sx,sy):return np.exp(-((x-cx)/sx)**2-((y-cy)/sy)**2)
def front(x,y):
    rx,f,b=sections(y); c=(f+b)/2; r=(f-b)/2
    ratio=np.clip(x/max(rx,.0001),-.9999,.9999); z=c+r*(1-ratio*ratio)**.32
    # Recessed orbital sockets, raised brow, cheek and nose; not a painted sphere.
    a=abs(x)
    z+=-.031*gauss(a,y,.140,-.025,.105,.065)+.023*gauss(a,y,.14,.067,.115,.032)
    z+=.025*gauss(a,y,.208,-.104,.094,.076)
    z+=.027*gauss(x,y,0,-.076,.047,.085)+.040*gauss(x,y,0,-.132,.057,.044)
    z+=.018*gauss(a,y,.039,-.139,.027,.022)+.014*gauss(x,y,0,-.194,.093,.030)
    z+=.018*gauss(x,y,0,-.264,.110,.038)
    # taper sculpt corrections near lateral seam
    return float(c+(z-c)*(1 if abs(ratio)<.84 else (1-(abs(ratio)-.84)*2.0)))
def point(y,th):
    rx,f,b=sections(y); x=rx*math.sin(th); c=(f+b)*.5; r=(f-b)*.5; co=math.cos(th)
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
    return float(np.interp(a,[0,.36,.66,.9,1.14,1.43,1.72,2.1,2.55,math.pi],[.137,.142,.162,.116,.016,-.075,-.096,-.130,-.155,-.166]))
v=[];uv=[];hn=96;hm=46
for j in range(hm+1):
    q=j/hm
    for i in range(hn+1):
        th=-math.pi+2*math.pi*i/hn; y=hairline(th)+(.381-hairline(th))*q
        x,_,z=point(y,th); thickness=(.0015+.011*(math.sin(q*math.pi/2)**.8))
        # continuous short-cropped silhouette, slightly squared crown
        v.append([x+math.sin(th)*thickness*(1-q*.5),y+.013*q**1.4,z+math.cos(th)*thickness*(1-q*.5)]);uv.append([i/hn,q])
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
for k in [-1,1]:
    side='L' if k<0 else 'R'; cx=k*.137; cy=-.021; ang=k*.205
    # Narrower, angled almond eyes. Iris is a texture of the curved eyeball, clipped by its actual outline.
    patch(side+'_eye_outline',(cx,cy),.094,.039,'#382421','almond',.006,.010,ang,True)
    patch(side+'_eyeball',(cx,cy-.005),.084,.030,'#ffffff','almond',.011,.020,ang,True,'character-eye')
    strip(side+'_upper_lid',[(k*.043,-.043),(k*.085,.004),(k*.151,.017),(k*.202,.011),(k*.231,-.010)],[.001,.008,.009,.006,.001],'#332321',.018,cy)
    strip(side+'_lower_lid',[(k*.051,-.041),(k*.091,-.055),(k*.154,-.053),(k*.203,-.034),(k*.228,-.017)],[.001,.002,.003,.002,.001],'#bd795d',.014,cy)
    strip(side+'_brow',[(k*.050,.040),(k*.081,.054),(k*.134,.075),(k*.185,.084),(k*.229,.074)],[.008,.015,.017,.013,.003],'#492e23',.005)
# mouth, subtle mustache, nostrils, beauty mark. Nose itself is integrated into the head sculpt.
for k in [-1,1]:
    patch(('L' if k<0 else 'R')+'_nostril',(k*.033,-.151),.017,.006,'#a0644d',lift=.001,angle=k*.24)
    strip(('L' if k<0 else 'R')+'_moustache',[(k*.008,-.180),(k*.035,-.173),(k*.061,-.182),(k*.078,-.193)],[.001,.005,.006,.001],'#b27e61',.002)
strip('mouth_upper',[(-.074,-.219),(-.040,-.210),(0,-.207),(.040,-.211),(.071,-.222)],[.001,.006,.007,.006,.001],'#a96a5a',.003)
strip('mouth_lower',[(-.057,-.222),(-.025,-.228),(.020,-.229),(.056,-.225)],[.001,.004,.005,.001],'#e09a7e',.003)
patch('cheek_mark',(-.218,-.122),.009,.008,'#b36a58',lift=.002)
# Closed ear volumes, inclined forward; the inner surface contains a conchal recess and rim.
for k in [-1,1]:
    v=[];uv=[];rings=48;seg=64
    for j in range(rings+1):
        phi=math.pi*j/rings;r=math.sin(phi); dep=math.cos(phi)
        for i in range(seg+1):
            a=2*math.pi*i/seg; u=.076*r*math.cos(a); y=-.052+.109*r*math.sin(a)
            h=(.039*dep if dep<0 else .026*dep+.021*math.exp(-((r-.76)/.19)**2)-.018*math.exp(-(r/.42)**2))
            x=k*(.305+u*.48+h*.88);z=.015-u*.88+h*.48
            v.append([x,y,z]);uv.append([i/seg,j/rings])
    f=grid_faces(rings+1,seg+1,k<0);n=normals(v,f);a=np.asarray(v)-[k*.305,-.052,.015]
    if np.sum(n*a)<0:f=[(i,l,j) for i,j,l in f]
    add(('L' if k<0 else 'R')+'_ear',v,f,uv,'#e6a079')
# Generate smooth material maps from the authored surface. No eyes/nose/brows painted on skull.
from PIL import ImageFilter
W,H=1024,512; yy,xx=np.mgrid[0:H,0:W];u=xx/(W-1);q=1-yy/(H-1);theta=(u*2-1)*np.pi;y=-.315+q*.696
rng=np.random.default_rng(42);frontness=np.maximum(0,np.cos(theta));tone=np.zeros((H,W,3))+[246,179,133];blush=np.exp(-((abs(theta)-.67)/.33)**2-((y+.115)/.075)**2)*frontness;tone+=blush[...,None]*np.array([6,-13,-10]); beard=np.exp(-((y+.264)/.043)**2)*frontness*.18;tone=tone*(1-beard[...,None])+np.array([123,95,78])*beard[...,None];tone+=rng.normal(0,.65,(H,W,1));Image.fromarray(np.uint8(np.clip(tone,0,255))).save(R/'assets/character-skin.jpg',quality=95)
# Fade and short capillary strokes, rather than a solid helmet colour.
fade=np.clip(q*3.0,0,1);fade=fade*fade*(3-2*fade);hair=(1-fade[...,None])*np.array([220,156,111])+fade[...,None]*np.array([112,77,50]);
coarse=np.array(Image.fromarray(np.uint8(rng.uniform(0,255,(90,180)))).resize((W,H),Image.Resampling.BICUBIC),float)/255-.5
noise=rng.normal(0,3,(H,W));stipple=np.sin(xx*.53+yy*.22)*np.sin(yy*.65);hair+=(noise+stipple*4+coarse*30)[...,None]*fade[...,None];Image.fromarray(np.uint8(np.clip(hair,0,255))).save(R/'assets/character-hair.jpg',quality=95)
# Curved eye mesh uses a proper iris material, naturally clipped by the actual eyelids.
W2,H2=512,256;Y,X=np.mgrid[0:H2,0:W2];ex=(X/(W2-1)-.5)*.168;ey=(.5-Y/(H2-1))*.060;rr=np.sqrt((ex+.004)**2+(ey+.007)**2);ang=np.arctan2(ey+.007,ex+.004)
eye=np.zeros((H2,W2,3))+[242,229,217];iris=rr<.032;inner=np.clip((.032-rr)/.006,0,1);iriscol=np.zeros_like(eye)+[70,84,97];iriscol+=(np.sin(ang*41+rr*90)*4+np.sin(ang*73)*2)[...,None];eye=np.where(iris[...,None],iriscol*(.54+.46*inner[...,None]),eye);eye[rr<.019]=[23,29,36];eye[((ex+.015)**2+(ey-.002)**2)<.006**2]=[255,248,235];eye[((ex-.006)**2+(ey+.019)**2)<.0025**2]=[190,204,217];Image.fromarray(np.uint8(np.clip(eye,0,255))).save(R/'assets/character-eye.jpg',quality=97)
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
g={'asset':{'version':'2.0','generator':'DaniTeQuiero head study'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':nodes,'meshes':meshes,'skins':[{'name':'HeadStudyRig','joints':[1],'skeleton':1,'inverseBindMatrices':ibm}],'animations':[anim],'materials':mats,'textures':textures,'images':images,'samplers':samplers,'accessors':access,'bufferViews':views,'buffers':[{'byteLength':len(buf)}]}
j=json.dumps(g,separators=(',',':')).encode();j+=b' '*((-len(j))%4);buf+=b'\0'*((-len(buf))%4);glb=struct.pack('<4sII',b'glTF',2,12+8+len(j)+8+len(buf))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf
(R/'modelos'/'personaje-cabeza-estudio.glb').write_bytes(glb)
# Actual GLB used by the game. A narrow, explicit loader reads the glTF mesh/target buffers.
js="""'use strict';\n// Generated by build_character_head.py; the GLB is the actual runtime source.\nwindow.DaniHeadAsset=(()=>{\nconst raw=atob('"""+base64.b64encode(glb).decode()+"""');const bytes=Uint8Array.from(raw,c=>c.charCodeAt(0)),dv=new DataView(bytes.buffer),length=dv.getUint32(12,true),doc=JSON.parse(new TextDecoder().decode(bytes.subarray(20,20+length))),base=28+length;\nfunction read(id){let a=doc.accessors[id],v=doc.bufferViews[a.bufferView],n={SCALAR:1,VEC2:2,VEC3:3,VEC4:4,MAT4:16}[a.type],T=a.componentType===5123?Uint16Array:Float32Array;return new T(bytes.buffer,base+v.byteOffset+(a.byteOffset||0),a.count*n);}\nconst parts=doc.meshes.map(m=>{let p=m.primitives[0],a=p.attributes,positions=read(a.POSITION),normals=read(a.NORMAL),uv=read(a.TEXCOORD_0),idx=read(p.indices),morph=p.targets?read(p.targets[0].POSITION):null,v=new Float32Array(positions.length/3*8),[color,texture]=doc.materials[p.material].name.split('|');for(let i=0;i<positions.length/3;i++){v.set(positions.subarray(i*3,i*3+3),i*8);v.set(normals.subarray(i*3,i*3+3),i*8+3);v[i*8+6]=uv[i*2];v[i*8+7]=1-uv[i*2+1];}return {name:m.name,color,texture,v,idx,morph};});\nfunction mesh(part,blink){if(!part.morph||blink<=0)return {v:part.v,idx:part.idx};let v=new Float32Array(part.v);for(let i=0;i<v.length/8;i++)for(let j=0;j<3;j++)v[i*8+j]+=part.morph[i*3+j]*blink;return {v,idx:part.idx};}\nreturn {parts,mesh,doc};})();\n"""
(R/'src'/'character-head.js').write_text(js)
print(len(parts),'head meshes;',sum(len(p['p']) for p in parts),'vertices;',len(glb),'GLB bytes')
