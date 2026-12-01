from PIL import Image, ImageDraw
import numpy as np
from scipy.ndimage import label, binary_fill_holes
from pathlib import Path
import sys
root=Path(__file__).parent
sources=sys.argv[1:] or [str(root/'assets/chica-original.png'),str(root/'assets/chico-original.png')]
# polygons and joint pivots in original image space. Separate limbs preserve reference art.
rigs=[{
 'arms':[([(388,585),(459,597),(479,700),(468,844),(464,940),(420,964),(360,930),(354,855),(367,725)],(435,625)), ([(762,599),(824,611),(848,733),(852,891),(822,958),(772,956),(754,914),(757,780),(740,694)],(785,634))],
 'legs':[([(470,896),(612,894),(615,1027),(591,1146),(616,1218),(454,1218),(444,1130),(464,1020)],(536,930)), ([(614,896),(753,889),(771,1026),(795,1146),(793,1219),(626,1219),(630,1118),(613,1027)],(683,930))],
 'body':[(348,540),(896,540),(906,892),(754,931),(628,946),(469,937),(340,905)], 'head':[(290,40),(925,40),(925,605),(854,746),(810,806),(732,774),(683,643),(629,550),(540,540),(468,625),(395,749),(303,750)]},
 {'arms':[([(355,533),(447,529),(480,657),(481,741),(482,820),(446,859),(400,807),(364,731),(346,658)],(419,565)), ([(737,543),(810,552),(844,650),(839,755),(813,838),(766,866),(748,803),(752,712),(729,640)],(780,579))],
 'legs':[([(443,831),(608,830),(619,1010),(581,1138),(590,1245),(382,1245),(388,1167),(424,1000)],(527,875)), ([(606,833),(773,829),(790,991),(827,1149),(864,1245),(649,1245),(650,1160),(618,1009)],(692,875))],
 'body':[(397,457),(762,457),(801,590),(778,856),(702,913),(559,904),(453,870),(417,675)], 'head':[(401,0),(852,0),(854,455),(754,506),(594,520),(500,453),(399,359)]}]
S=0.075; W=H=128; cx=64; baseline=115
for i,(p,rig) in enumerate(zip(sources,rigs)):
 name=['chica','chico'][i]; raw=Image.open(p).convert('RGB'); raw.save(root/f'assets/{name}-original.png')
 a=np.array(raw); bg=(a.min(2)>218)&((a.max(2).astype(int)-a.min(2))<24); labs,n=label(bg); edge=np.unique(np.r_[labs[0],labs[-1],labs[:,0],labs[:,-1]]); edge=edge[edge!=0]; transparent=np.isin(labs,edge); alpha=np.where(transparent,0,255).astype('uint8'); rgba=raw.convert('RGBA'); rgba.putalpha(Image.fromarray(alpha)); rgba.save(root/f'assets/{name}-transparent.png')
 bbox=rgba.getbbox(); mid=(bbox[0]+bbox[2])/2; bottom=bbox[3]
 def pt(x,y):return (round(cx+(x-mid)*S),round(baseline+(y-bottom)*S))
 def layer(poly):
  mask=Image.new('L',raw.size); ImageDraw.Draw(mask).polygon(poly,fill=255); ar=np.minimum(np.array(mask),alpha); img=raw.convert('RGBA'); img.putalpha(Image.fromarray(ar)); img=img.resize((round(raw.width*S),round(raw.height*S)),Image.Resampling.NEAREST); out=Image.new('RGBA',(W,H)); out.alpha_composite(img,pt(0,0)); return out
 arms=[(layer(p),pt(*q)) for p,q in rig['arms']]; legs=[(layer(p),pt(*q)) for p,q in rig['legs']]; body=layer(rig['body']); head=layer(rig['head'])
 full=Image.new('RGBA',(W,H)); full.alpha_composite(rgba.resize((round(raw.width*S),round(raw.height*S)),Image.Resampling.NEAREST),pt(0,0))
 def frame(la=(0,0),aa=(0,0),bob=0,tilt=0,duck=False):
  out=Image.new('RGBA',(W,H));
  for j in [1,0]: out.alpha_composite(legs[j][0].rotate(la[j],Image.Resampling.NEAREST,center=legs[j][1]))
  out.alpha_composite(body)
  for j in [1,0]: out.alpha_composite(arms[j][0].rotate(aa[j],Image.Resampling.NEAREST,center=arms[j][1]))
  out.alpha_composite(head)
  if tilt: out=out.rotate(tilt,Image.Resampling.NEAREST,center=(64,85))
  if duck:
   sm=out.resize((W,round(H*.73)),Image.Resampling.NEAREST); out=Image.new('RGBA',(W,H)); out.alpha_composite(sm,(0,31))
  if bob: shifted=Image.new('RGBA',(W,H)); shifted.alpha_composite(out,(0,bob));out=shifted
  return out
 import math
 seq={}
 seq['idle']=[full,frame(bob=-1),full,frame(bob=1)]
 for mode,amp in [('walk',17),('run',33)]:
  seq[mode]=[frame((amp*math.sin(k*math.pi/4),-amp*math.sin(k*math.pi/4)),(-amp*.7*math.sin(k*math.pi/4),amp*.7*math.sin(k*math.pi/4)),round(-3*abs(math.sin(k*math.pi/4))),-5 if mode=='run' else -2) for k in range(8)]
 seq['jump']=[frame((22,-24),(-35,25),-2,-7),frame((35,-35),(-55,45),-4,-6),frame((20,-20),(-35,25),-2,-3)]
 seq['fall']=[frame((-16,20),(35,-30),0,3),frame((-8,15),(25,-20),0,2)]
 seq['duck']=[frame((15,-18),(10,-10),duck=True),frame((-15,18),(-10,10),duck=True)]
 seq['hurt']=[frame((-10,10),(25,-25),0,12),frame((0,0),(15,-15),0,-9)]
 seq['celebrate']=[frame((8,-8),(125,-125),-k) for k in [0,5,8,3]]
 seq['hug']=[frame((0,0),(0,-v),0) for v in [0,25,55,80]]
 seq['victory']=seq['celebrate']
 sheet=Image.new('RGBA',(8*W,len(seq)*H)); import json
 meta={}
 for row,(mode,frames) in enumerate(seq.items()):
  meta[mode]={'row':row,'count':len(frames)}
  for col,f in enumerate(frames):sheet.alpha_composite(f,(col*W,row*H))
 sheet.save(root/f'assets/{name}-sprites.png',optimize=True)
 (root/f'assets/{name}-sprites.json').write_text(json.dumps(meta))
