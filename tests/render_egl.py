"""Independent native OpenGL ES 3 verification of the same meshes/shaders. Not a browser test."""
import ctypes as C,os,json,re,base64,io,sys,subprocess
from pathlib import Path
import numpy as np
from PIL import Image
os.environ.setdefault('EGL_PLATFORM','surfaceless');os.environ.setdefault('LIBGL_ALWAYS_SOFTWARE','1')
root=Path(__file__).resolve().parents[1]; E=C.CDLL('libEGL.so.1'); P=C.c_void_p; I=C.c_int; U=C.c_uint; F=C.c_float

def bind(n,r,*a):
 f=getattr(E,n);f.restype=r;f.argtypes=list(a);return f
getdisplay=bind('eglGetDisplay',P,P);init=bind('eglInitialize',I,P,P,P);bindapi=bind('eglBindAPI',I,U);choose=bind('eglChooseConfig',I,P,P,P,I,P);surface=bind('eglCreatePbufferSurface',P,P,P,P);context=bind('eglCreateContext',P,P,P,P,P);current=bind('eglMakeCurrent',I,P,P,P,P);getproc=bind('eglGetProcAddress',P,C.c_char_p)
def ints(*a):return (I*len(a))(*a)
d=getdisplay(None);a=I();b=I();assert init(d,C.byref(a),C.byref(b));assert bindapi(0x30A0);cfg=P();cnt=I();assert choose(d,ints(0x3033,1,0x3040,0x40,0x3024,8,0x3023,8,0x3022,8,0x3025,24,0x3038),C.byref(cfg),1,C.byref(cnt)) and cnt.value;W,H=960,540;s=surface(d,cfg,ints(0x3057,W,0x3056,H,0x3038));ctx=context(d,cfg,None,ints(0x3098,3,0x3038));assert current(d,s,s,ctx)
def gl(n,r,*args):return C.CFUNCTYPE(r,*args)(getproc(n.encode()))
funcs={}
def f(n,r,*args):funcs[n]=gl('gl'+n,r,*args);globals()[n]=funcs[n]
for n,r,types in [('GetString',C.c_char_p,[U]),('CreateShader',U,[U]),('ShaderSource',None,[U,I,P,P]),('CompileShader',None,[U]),('GetShaderiv',None,[U,U,P]),('GetShaderInfoLog',None,[U,I,P,P]),('CreateProgram',U,[]),('AttachShader',None,[U,U]),('LinkProgram',None,[U]),('GetProgramiv',None,[U,U,P]),('GetProgramInfoLog',None,[U,I,P,P]),('UseProgram',None,[U]),('GetUniformLocation',I,[U,C.c_char_p]),('UniformMatrix4fv',None,[I,I,C.c_ubyte,P]),('Uniform3fv',None,[I,I,P]),('Uniform1i',None,[I,I]),('Uniform1f',None,[I,F]),('GenVertexArrays',None,[I,P]),('BindVertexArray',None,[U]),('GenBuffers',None,[I,P]),('BindBuffer',None,[U,U]),('BufferData',None,[U,C.c_ssize_t,P,U]),('EnableVertexAttribArray',None,[U]),('VertexAttribPointer',None,[U,I,U,C.c_ubyte,I,P]),('GenTextures',None,[I,P]),('BindTexture',None,[U,U]),('TexImage2D',None,[U,I,I,I,I,I,U,U,P]),('TexParameteri',None,[U,U,I]),('ActiveTexture',None,[U]),('GenFramebuffers',None,[I,P]),('BindFramebuffer',None,[U,U]),('FramebufferTexture2D',None,[U,U,U,U,I]),('DrawBuffers',None,[I,P]),('ReadBuffer',None,[U]),('CheckFramebufferStatus',U,[U]),('Enable',None,[U]),('Disable',None,[U]),('Viewport',None,[I,I,I,I]),('Clear',None,[U]),('ClearColor',None,[F,F,F,F]),('DrawElements',None,[U,I,U,P]),('ReadPixels',None,[I,I,I,I,U,U,P]),('GetError',U,[])]:f(n,r,*types)
print('Native GL:',GetString(0x1F02),GetString(0x1F01),flush=True)
def gen(fn):x=U();fn(1,C.byref(x));return x.value
def program(v,fr):
 p=CreateProgram()
 for typ,src in [(0x8B31,v),(0x8B30,fr)]:
  sh=CreateShader(typ);buf=C.c_char_p(src.encode());ShaderSource(sh,1,C.byref(buf),None);CompileShader(sh);ok=I();GetShaderiv(sh,0x8B81,C.byref(ok));msg=C.create_string_buffer(8192);GetShaderInfoLog(sh,8192,None,msg);assert ok.value,msg.value;AttachShader(p,sh)
 LinkProgram(p);ok=I();GetProgramiv(p,0x8B82,C.byref(ok));msg=C.create_string_buffer(8192);GetProgramInfoLog(p,8192,None,msg);assert ok.value,msg.value;return p
src=(root/'src/webgl3d.js').read_text();shaders=[re.search(r'\b'+n+r'=`(.*?)`',src,re.S).group(1) for n in ['vert','frag','sv','sf']];pr=program(*shaders[:2]);dp=program(*shaders[2:]);print('Both GLSL ES 3.00 programs compiled and linked.',flush=True)
def loc(p,n):return GetUniformLocation(p,n.encode())
def matrix(p,n,m):arr=np.array(m,dtype='float32').flatten();UniformMatrix4fv(loc(p,n),1,0,arr.ctypes.data)
def vec(p,n,v):a=np.array(v,dtype='float32');Uniform3fv(loc(p,n),1,a.ctypes.data)
def unit(x):return x/np.linalg.norm(x)
def view(p,t):p=np.array(p);t=np.array(t);z=unit(p-t);x=unit(np.cross([0,1,0],z));y=np.cross(z,x);return np.array([list(x)+[-x@p],list(y)+[-y@p],list(z)+[-z@p],[0,0,0,1]])
def persp(fov,a,n=.015,f=35):s=1/np.tan(np.deg2rad(fov/2));return np.array([[s/a,0,0,0],[0,s,0,0],[0,0,(f+n)/(n-f),2*f*n/(n-f)],[0,0,-1,0]])
def ortho(w,h,n,f):return np.array([[2/w,0,0,0],[0,2/h,0,0],[0,0,-2/(f-n),-(f+n)/(f-n)],[0,0,0,1]])
lvp=(ortho(11,10,.1,18)@view([-2,6,6],[0,0,2])).T
node="const fs=require('fs');global.window=global;eval(fs.readFileSync('src/webgl3d.js','utf8'));let out={};for(let k of ['box','round','sphere','cylinder','plane','head','hair','torso','palm','gripFinger','gripThumb','capsule']){let g=History3D.geometry(k);out[k]={v:[...g.v],idx:[...g.idx]};}console.log(JSON.stringify(out));"
meshes=json.loads(subprocess.check_output(['node','-e',node],cwd=root));vaos={}
for k,m in meshes.items():
 vao=gen(GenVertexArrays);BindVertexArray(vao);v=np.array(m['v'],dtype='float32');i=np.array(m['idx'],dtype='uint16');vb=gen(GenBuffers);BindBuffer(0x8892,vb);BufferData(0x8892,v.nbytes,v.ctypes.data,0x88E4)
 for idx,n,off in [(0,3,0),(1,3,12),(2,2,24)]:EnableVertexAttribArray(idx);VertexAttribPointer(idx,n,0x1406,0,32,P(off))
 ib=gen(GenBuffers);BindBuffer(0x8893,ib);BufferData(0x8893,i.nbytes,i.ctypes.data,0x88E4);vaos[k]=(vao,len(i))
def texture(im=None):
 t=gen(GenTextures);BindTexture(0x0DE1,t);a=np.array(im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).convert('RGBA') if im else Image.new('RGBA',(1,1),'white'));TexImage2D(0x0DE1,0,0x1908,a.shape[1],a.shape[0],0,0x1908,0x1401,a.ctypes.data)
 for k,v in [(0x2801,0x2601),(0x2800,0x2601),(0x2802,0x812F),(0x2803,0x812F)]:TexParameteri(0x0DE1,k,v)
 return t
shadow=gen(GenTextures);BindTexture(0x0DE1,shadow);TexImage2D(0x0DE1,0,0x81A6,1024,1024,0,0x1902,0x1405,None)
for k,v in [(0x2801,0x2600),(0x2800,0x2600),(0x2802,0x812F),(0x2803,0x812F)]:TexParameteri(0x0DE1,k,v)
fb=gen(GenFramebuffers);BindFramebuffer(0x8D40,fb);FramebufferTexture2D(0x8D40,0x8D00,0x0DE1,shadow,0);DrawBuffers(1,ints(0));ReadBuffer(0);assert CheckFramebufferStatus(0x8D40)==0x8CD5;Enable(0x0B71)
def dynamic_vao(m):
 vao=gen(GenVertexArrays);BindVertexArray(vao);v=np.array(m['v'],dtype='float32');i=np.array(m['idx'],dtype='uint16');vb=gen(GenBuffers);BindBuffer(0x8892,vb);BufferData(0x8892,v.nbytes,v.ctypes.data,0x88E4)
 for idx,n,off in [(0,3,0),(1,3,12),(2,2,24)]:EnableVertexAttribArray(idx);VertexAttribPointer(idx,n,0x1406,0,32,P(off))
 ib=gen(GenBuffers);BindBuffer(0x8893,ib);BufferData(0x8893,i.nbytes,i.ctypes.data,0x88E4);return vao,len(i)
for path in sorted((root/'capturas').glob('3d-*.json')):
 if len(sys.argv)>1 and path.stem not in sys.argv[1:]: continue
 D=json.loads(path.read_text());cam=D['cam'];objects=D['objects'];
 for o in objects:
  if o.get('dynamic'):vaos[o['kind']]=dynamic_vao(o['dynamic'])
 ActiveTexture(0x84C0);tex=[texture(Image.open(io.BytesIO(base64.b64decode(v.split(',')[1])))) if v else texture() for v in D['tx']];white=texture();vp=(persp(cam['fov'],W/H)@view(cam['p'],cam['t'])).T
 BindFramebuffer(0x8D40,fb);Viewport(0,0,1024,1024);Clear(0x100);UseProgram(dp);matrix(dp,'VP',lvp)
 for o in objects:
  if o['noShadow'] or o['kind']=='plane':continue
  vao,n=vaos[o['kind']];BindVertexArray(vao);matrix(dp,'M',o['m']);DrawElements(4,n,0x1403,None)
 BindFramebuffer(0x8D40,0);Viewport(0,0,W,H);ClearColor(.09,.08,.14,1);Clear(0x4100);UseProgram(pr);matrix(pr,'VP',vp);matrix(pr,'LVP',lvp);vec(pr,'phone',D['phone'] or [0,0,0]);Uniform1f(loc(pr,'phonePower'),.15 if D['phone'] else 0);ActiveTexture(0x84C1);BindTexture(0x0DE1,shadow);Uniform1i(loc(pr,'shadow'),1);Uniform1i(loc(pr,'tex'),0);ActiveTexture(0x84C0)
 for o in sorted(objects,key=lambda o:bool(o.get('screenOverlay'))):
  if o['hide']:continue
  if o.get('screenOverlay'): Disable(0x0B71)
  else: Enable(0x0B71)
  vao,n=vaos[o['kind']];BindVertexArray(vao);matrix(pr,'M',o['m']);vec(pr,'color',o['color']);Uniform1i(loc(pr,'textured'),int(o['tex'] is not None));Uniform1f(loc(pr,'emit'),o['emit']);BindTexture(0x0DE1,tex[o['tex']] if o['tex'] is not None else white);DrawElements(4,n,0x1403,None)
 Enable(0x0B71);data=np.zeros((H,W,4),dtype='uint8');ReadPixels(0,0,W,H,0x1908,0x1401,data.ctypes.data);err=GetError();assert not err,hex(err);Image.fromarray(data[::-1]).convert('RGB').save(path.with_suffix('.png'));print('Rendered',path.name,len(objects),'meshes; no GL errors',flush=True)
