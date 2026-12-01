"""Export an editable scene snapshot; not a skeletal-animation GLB."""
from pathlib import Path
import subprocess,json,base64,io
import numpy as np
import trimesh
from PIL import Image
root=Path(__file__).resolve().parents[1]
code="const fs=require('fs');global.window=global;eval(fs.readFileSync('src/webgl3d.js','utf8'));let out={};for(let k of ['box','round','sphere','cylinder','plane','head','hair','torso','palm','gripFinger','gripThumb','capsule']){let g=History3D.geometry(k);out[k]={v:[...g.v],idx:[...g.idx]};}console.log(JSON.stringify(out));"
meshes=json.loads(subprocess.check_output(['node','-e',code],cwd=root))
D=json.loads((root/'capturas/3d-bedroom.json').read_text());sc=trimesh.Scene();known={}
for i,o in enumerate(D['objects']):
 if o['hide']:continue
 key=(o['kind'],tuple(o['color']),o['tex'],o['emit']);name=known.get(key)
 if name is None:
  name=f"mesh_{len(known)}_{o['kind']}";known[key]=name;g=o.get('dynamic') or meshes[o['kind']];v=np.array(g['v']).reshape(-1,8);faces=np.array(g['idx']).reshape(-1,3)
  color=np.array([*o['color'],1.]);image=None
  if o['tex'] is not None and D['tx'][o['tex']]:image=Image.open(io.BytesIO(base64.b64decode(D['tx'][o['tex']].split(',')[1]))).convert('RGBA')
  mat=trimesh.visual.material.PBRMaterial(baseColorFactor=color,baseColorTexture=image,metallicFactor=0,roughnessFactor=.85,doubleSided=True)
  mesh=trimesh.Trimesh(vertices=v[:,:3],faces=faces,vertex_normals=v[:,3:6],visual=trimesh.visual.texture.TextureVisuals(uv=v[:,6:8],material=mat),process=False);sc.geometry[name]=mesh
 sc.graph.update(frame_to=f'obj_{i:03d}_{o["kind"]}',frame_from=sc.graph.base_frame,matrix=np.array(o['m']).reshape(4,4).T,geometry=name)
(root/'modelos').mkdir(exist_ok=True);path=root/'modelos/dormitorio-personaje-pose.glb';path.write_bytes(sc.export(file_type='glb'));loaded=trimesh.load(path);print('GLB reabierto:',len(loaded.geometry),'mallas únicas,',len(loaded.graph.nodes_geometry),'instancias;',path.stat().st_size,'bytes')
