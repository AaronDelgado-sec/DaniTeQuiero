'use strict';
window.Bedroom3D=(()=>{
const {trs,mm,pt,basis,hex,add,sub,mul,unit,cross,sweep}=History3D;const mix=(a,b,t)=>a+(b-a)*t, lerp=(a,b,t)=>a.map((v,i)=>mix(v,b[i],t)),smooth=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)};
const clamp=x=>Math.max(0,Math.min(1,x));
// Cervical patch: top attachment is sampled from the unchanged cranial mesh
// along its inferior surface. Units are the character's existing model units.
const neckAttachmentY=[-0.114376,-0.117737,-0.12104,-0.124697,-0.128676,-0.133046,-0.137706,-0.142467,-0.147152,-0.15156,-0.155399,-0.158602,-0.161128,-0.163125,-0.164527,-0.165464,-0.165804,-0.165464,-0.164529,-0.163125,-0.161134,-0.158604,-0.155401,-0.151562,-0.147156,-0.14248,-0.137713,-0.13305,-0.128688,-0.124698,-0.121032,-0.117718,-0.11436,-0.111481,-0.108321,-0.104918,-0.101321,-0.097696,-0.09437,-0.091097,-0.088321,-0.085889,-0.083902,-0.082217,-0.0809,-0.079873,-0.079145,-0.07868,-0.078563,-0.07868,-0.079145,-0.079873,-0.080899,-0.082214,-0.083901,-0.08588,-0.088317,-0.091083,-0.09437,-0.097695,-0.101328,-0.104932,-0.108368,-0.11153];
function cervicalMesh(collar,head){
 const N=64,R=32,rows=[],v=[],idx=[];
 const transform=(m,p)=>pt(m,p).slice(0,3);
 for(let j=0;j<=R;j++){
  const t=j/R, row=[];
  for(let i=0;i<N;i++){
   const a=i*2*Math.PI/N,c=Math.cos(a),s=Math.sin(a),front=Math.max(0,s),back=Math.max(0,-s);
   // Broad buried base; taper at the collar, with front and rear distinct.
   const A=transform(collar,[.116*c,.210+.012*back,-.008+(s>=0?.091:.092)*s]);
   const B=transform(collar,[(.079+.004*Math.cos(2*a))*c,.300+.012*back,-.013+(s>=0?.066:.079)*s]);
   // The submandibular edge slopes upward toward the mastoid/nape.
   const x=.082*c,z=-.025+(s>=0?.126:.096)*s,y=neckAttachmentY[i];
   const D=transform(head,[x,y+.020,z]);
   const C=transform(head,[.077*c,y-.045,z-.006*front+.006*back]);
   const u=1-t;
   let p=add(add(mul(A,u*u*u),mul(B,3*u*u*t)),add(mul(C,3*u*t*t),mul(D,t*t*t)));
   // Subtle paired cervical muscle relief, no sharp bands or exaggerated ridges.
   const ridge=.0032*Math.sin(Math.PI*t)**2*Math.exp(-(((Math.abs(c)-.66)/.21)**2))*front;
   p[0]+=Math.sign(c)*ridge*.7;p[2]+=ridge;
   row.push(p);
  }rows.push(row);
 }
 for(let j=0;j<=R;j++)for(let i=0;i<=N;i++){
  const k=i%N,p=rows[j][k],du=sub(rows[j][(k+1)%N],rows[j][(k+N-1)%N]),dv=sub(rows[Math.min(R,j+1)][k],rows[Math.max(0,j-1)][k]);
  const n=unit(cross(dv,du));v.push(...p,...n,i/N,j/R);
 }
 for(let j=0;j<R;j++)for(let i=0;i<N;i++){const a=j*(N+1)+i,b=a+N+1;idx.push(a,b,a+1,b,b+1,a+1);}
 // End caps stay inside garment/skull; they prevent open surfaces when inspected.
 for(const j of [0,R]){const center=rows[j].reduce((a,p)=>add(a,mul(p,1/N)),[0,0,0]),ci=v.length/8;const n=unit(sub(rows[j][0],rows[j===0?1:R-1][0]));v.push(...center,...n,.5,j/R);for(let i=0;i<N;i++){const a=j*(N+1)+i;idx.push(...(j===0?[ci,a,a+1]:[ci,a+1,a]));}}
 return {v:new Float32Array(v),idx:new Uint16Array(idx)};
}
const gripWrist=[.168,-.195,.021],gripAxis=unit(sub(gripWrist,[.139,-.143,.038]));
function bendGrip(target){const dot=(a,b)=>a.reduce((n,x,i)=>n+x*b[i],0),v=new Float32Array(DaniGripAsset.v),ax=cross(gripAxis,target),sin=Math.hypot(...ax),cos=Math.max(-1,Math.min(1,dot(gripAxis,target)));if(sin<1e-6)return DaniGripAsset;let u=mul(ax,1/sin),angle=Math.atan2(sin,cos);function rot(p,a){return add(add(mul(p,Math.cos(a)),mul(cross(u,p),Math.sin(a))),mul(u,dot(u,p)*(1-Math.cos(a))));}for(let i=0;i<v.length;i+=8){let p=sub([v[i],v[i+1],v[i+2]],gripWrist),d=dot(p,gripAxis);if(d<=0)continue;let a=angle*smooth(d/.115);v.set(add(gripWrist,rot(p,a)),i);v.set(unit(rot([v[i+3],v[i+4],v[i+5]],a)),i+3);}return {v,idx:DaniGripAsset.idx};}

const B=[-2.12,0,2.73], S=[-2.12,0,3.35], D=[1.98,0,2.04];
const route=[S, [.83,0,3.35],[.83,0,1.85],[1.98,0,1.85]];
const lengths=route.slice(1).map((v,i)=>Math.hypot(...sub(v,route[i]))), total=lengths.reduce((a,b)=>a+b,0);
function routeAt(d){d=Math.max(0,Math.min(total,d));for(let i=0;i<lengths.length;i++){if(d<=lengths[i]||i===lengths.length-1)return lerp(route[i],route[i+1],clamp(d/lengths[i]));d-=lengths[i];}}
function yawAt(d){let a=routeAt(d-.16),b=routeAt(d+.16);return Math.atan2(b[0]-a[0],b[2]-a[2]);}
function toLocal(p,yaw,v){let a=sub(v,p),c=Math.cos(yaw),s=Math.sin(yaw);return [a[0]*c-a[2]*s,a[1],a[0]*s+a[2]*c];}
function kneeIK(hip,ankle){let v=sub(ankle,hip),dist=Math.hypot(...v),d=Math.min(.789,Math.max(.05,dist)),dir=unit(v),forward=[0,0,1],bend=unit(sub(forward,mul(dir,dir[2]))),a=.40,b=.39,along=(a*a-b*b+d*d)/(2*d),height=Math.sqrt(Math.max(0,a*a-along*along));return add(add(hip,mul(dir,along)),mul(bend,height));}
function motion(phase,q,t){
 let m={p:B.slice(),yaw:0,hip:.715,lean:.29,seat:1,phone:1,store:0,walk:false,desk:0,chair:2.04,feet:[[-.27,.10,.40],[.27,.10,.40]],time:phase==='bed'?t:8};
 const feetStand=[[-.16,.10,.06],[.16,.10,.06]],feetSit=[[-.16,.10,.35],[.16,.10,.35]];
 if(phase==='phoneIn'||phase==='phoneOut')m.time=8;
 if(phase==='store'){m.store=smooth(q);m.time=8;m.phone=q<.94?1:0;}
 if(phase==='stand'){let a=smooth(q);m.phone=0;m.store=1;m.hip=mix(.715,.90,a);m.lean=.29*(1-a)+.34*Math.sin(Math.PI*a);m.seat=1-a;m.p=lerp(B,S,a);m.yaw=Math.PI/2*smooth((q-.65)/.35);let startFeet=[[-2.39,.10,3.13],[-1.85,.10,3.13]];m.feet=startFeet.map((v,i)=>toLocal(m.p,m.yaw,lerp(v,add(S,[0,.10,(i===0?1:-1)*.16]),smooth((q-.35)/.65))));m.time=8;}
 if(phase==='walk'){let d=q*total;m.phone=0;m.store=1;m.walk=true;m.hip=.90+.014*Math.sin(d/.47*Math.PI*2)*smooth(d/.30)*smooth((total-d)/.30);m.lean=.035;m.seat=0;m.p=routeAt(d);m.yaw=yawAt(d);m.feet=[-1,1].map((k,i)=>{let stride=.60,offset=i*.30,cycle=(d+offset)/stride,n=Math.floor(cycle),u=cycle-n,a=n*stride-offset,b=a+stride;let swing=u>.58? smooth((u-.58)/.42):0;let at=lerp(routeAt(a+.12),routeAt(b+.12),swing),ya=yawAt(a+.12+(b-a)*swing);at=add(at,[k*.16*Math.cos(ya),.10+(u>.58?.085*Math.sin(Math.PI*swing):0),-k*.16*Math.sin(ya)]);let local=toLocal(m.p,m.yaw,at),edge=smooth(d/.25)*smooth((total-d)/.30);return lerp(feetStand[i],local,edge);});m.time=8+d*1.9;}
 if(phase==='sit'){m.phone=0;m.store=1;m.seat=0;m.hip=.90;m.lean=.035;m.p=route.at(-1).slice();m.yaw=mix(Math.PI/2,0,smooth(q/.12));m.chair=mix(2.04,2.37,smooth((q-.12)/.20));m.grab=smooth((q-.06)/.09)*(1-smooth((q-.32)/.10));m.yaw=mix(m.yaw,Math.PI,smooth((q-.34)/.20));let a=smooth((q-.54)/.26),roll=smooth((q-.82)/.18);m.seat=a;m.hip=mix(.90,.735,a);m.lean=.035+.30*Math.sin(a*Math.PI)+.10*a;m.p=[1.98,0,mix(1.85,2.37,a)-.33*roll];m.chair-=.33*roll;m.feet=feetStand.map((v,i)=>lerp(v,feetSit[i],a));m.desk=smooth((q-.87)/.13);m.time=8;}
 if(['first','monitor','look','click','enter'].includes(phase)){m.p=D.slice();m.yaw=Math.PI;m.hip=.735;m.lean=.135;m.seat=1;m.phone=0;m.store=1;m.desk=1;m.feet=feetSit;m.time=8;}
 return m;
}
const colorCache={};const C=c=>colorCache[c]|| (colorCache[c]=hex(c));
class Scene{constructor(renderer,imgs){this.r=renderer;this.static=[];this.objects=this.static;this.tex={};for(let k of ['window','poster','dream','bedcloth','contact','avatar'])if(imgs[k])this.tex[k]=renderer.texture(imgs[k]);this.chatCanvas=document.createElement('canvas');this.chatCanvas.width=960;this.chatCanvas.height=1600;this.chat=this.chatCanvas.getContext('2d');this.phoneTex=renderer.texture(this.chatCanvas);this.menuCanvas=document.createElement('canvas');this.menuCanvas.width=960;this.menuCanvas.height=540;this.menuTex=renderer.texture(this.menuCanvas);this.roseTex=renderer.texture(imgs['shirt-print']||this.roseArt());this.hairTex=renderer.texture(this.hairArt());this.headTextures={};for(const k of ['character-skin','character-hair','character-eye','character-shirt'])if(imgs[k])this.headTextures[k]=renderer.texture(imgs[k]);this.buildRoom();this.chatTexture(HistoryMessages,imgs,0);}
obj(kind,m,c,tex=null,emit=0,noShadow=false,hide=false){this.objects.push({kind,m,color:C(c),tex,emit,noShadow,hide});}
surface(name,points,radii,c,base,depth=1,fold=0){this.obj(name,base,c);this.objects.at(-1).dynamic=sweep(points,radii,depth,fold,/^(neckSkin|forearm)/.test(name));}
shape(k,p,s,c,ry=0,rx=0,rz=0,parent=null,tex=null,emit=0,noShadow=false,hide=false){let m=trs(p,s,ry,rx,rz);this.obj(k,parent?mm(parent,m):m,c,tex,emit,noShadow,hide);return m;}
b(p,s,c,ry=0){return this.shape('box',p,s,c,ry)}rbox(p,s,c,ry=0){return this.shape('round',p,s,c,ry)}s(p,s,c,ry=0,rx=0,rz=0){return this.shape('sphere',p,s,c,ry,rx,rz)}plane(p,s,c,tex,ry=0,rx=0,emit=.1){return this.shape('plane',p,[...s,1],c,ry,rx,0,null,tex,emit,true);}
rod(a,b,w,c,kind='cylinder',parent=null,d=w){let y=unit(sub(b,a)),x=unit(cross(Math.abs(y[2])>.94?[1,0,0]:[0,0,1],y)),z=cross(x,y),m=basis(lerp(a,b,.5),x,y,z,[w,Math.hypot(...sub(b,a)),d]);this.obj(kind,parent?mm(parent,m):m,c);}
roseArt(){let c=document.createElement('canvas');c.width=128;c.height=144;let x=c.getContext('2d');x.fillStyle='#d5c3a9';x.fillRect(0,0,128,144);x.strokeStyle='#30282d';x.lineWidth=4;x.beginPath();x.moveTo(63,123);x.quadraticCurveTo(76,80,62,54);x.stroke();for(let i=0;i<5;i++){x.save();x.translate(64,85+i*5);x.rotate(i%2?-.8:.8);x.fillStyle='#30282d';x.beginPath();x.ellipse(i%2?-13:13,0,17,5,0,0,Math.PI*2);x.fill();x.restore();}for(let i=0;i<13;i++){let a=i*2.4,r=7+i*.95;x.fillStyle=i%2?'#30282d':'#786457';x.beginPath();x.ellipse(62+Math.cos(a)*r*.5,42+Math.sin(a)*r*.5,r,7,a,0,Math.PI*2);x.fill();}x.fillStyle='#30282d';x.font='bold 8px monospace';x.textAlign='center';x.fillText('✦  THE ROSE  ✦',64,14);return c;}
faceArt(closed){
 // The artwork is painted in a frontal reference plane then transferred onto the curved head UVs.
 // No billboard or sprite: silhouette, head depth, ears, hair and nose remain actual 3D geometry.
 const c=document.createElement('canvas');c.width=768;c.height=768;const x=c.getContext('2d');x.fillStyle='#f2b48a';x.fillRect(0,0,768,768);
 const shape=(d,fill)=>{x.fillStyle=fill;x.fill(new Path2D(d));},ellipse=(cx,cy,rx,ry,col)=>{x.fillStyle=col;x.beginPath();x.ellipse(cx,cy,rx,ry,0,0,Math.PI*2);x.fill();};
 for(let k of [-1,1]){x.save();x.translate(384,0);x.scale(k,1);
 // Dark, angled eyebrows and long tapered upper eyelid, inspired by the original illustration.
 shape('M 49 308 L 94 294 Q 126 289 153 300 L 211 321 L 194 332 L 154 319 L 89 310 L 52 320 Z','#573c31');
 shape('M 54 329 Q 114 312 170 329 L 217 356 Q 183 337 158 339 L 72 346 Z','#805a43');
 if(!closed){shape('M 54 368 Q 106 343 169 355 L 221 379 Q 200 420 140 426 Q 84 421 54 368 Z','#32262a');
 shape('M 63 376 Q 118 359 169 369 L 207 382 Q 186 415 140 418 Q 90 415 63 376 Z','#f5e8dc');
 ellipse(132,393,35,34,'#4c5762');ellipse(131,395,23,26,'#20242c');ellipse(120,382,9,8,'#fff8ec');ellipse(147,413,5,4,'#a8b8c2');
 shape('M 53 360 Q 108 333 170 347 Q 201 356 221 379 L 213 391 Q 181 366 164 366 Q 103 351 64 377 Z','#292125');
 }else{shape('M 57 385 Q 133 421 214 381 Q 173 430 128 424 Q 82 420 57 385 Z','#3c2927');}
 let blush=x.createRadialGradient(184,466,0,184,466,38);blush.addColorStop(0,'#d58c70aa');blush.addColorStop(1,'#d58c7000');ellipse(184,466,38,28,blush);x.restore();}
 shape('M 359 440 Q 387 424 411 451 L 421 474 Q 391 488 361 476 Z','#d5936f');shape('M 366 459 Q 386 450 402 459 Q 388 467 366 459 Z','#c18165');
 // Subtle facial hair, short serious mouth, mole on left cheek.
 shape('M 331 505 Q 350 484 380 493 L 384 499 L 353 506 Z','#a77b60');shape('M 388 499 Q 416 487 438 505 L 413 506 Z','#a77b60');
 shape('M 329 521 Q 384 505 437 521 Q 410 528 384 522 Q 356 523 329 526 Z','#9c6154');shape('M 350 530 Q 385 532 420 528 Q 389 542 350 530 Z','#e0a07e');
 for(let i=0;i<36;i++){let px=337+(i*37%95),py=558+(i*13%31);ellipse(px,py,1.3,1.8,'#976d55');}ellipse(211,467,8,7,'#b66f5c');
 const pixels=x.getImageData(0,0,768,768).data,uv=document.createElement('canvas');uv.width=1024;uv.height=640;const uctx=uv.getContext('2d'),img=uctx.createImageData(1024,640);for(let j=0;j<640;j++){let t=j/639,ph=t*Math.PI,y=Math.cos(ph);for(let i=0;i<1024;i++){let th=i/1023*Math.PI*2,rawX=Math.sin(ph)*Math.cos(th),z=Math.sin(ph)*Math.sin(th),jaw=.80+.20*Math.max(0,Math.min(1,(y+.75)/1.15)),sx=Math.max(0,Math.min(767,Math.round((.5+rawX*jaw*.5)*767))),sy=Math.max(0,Math.min(767,Math.round((.5-y*.5-.015*(1-y*y))*767))),a=(j*1024+i)*4,b=(sy*768+sx)*4,f=Math.max(0,Math.min(1,(z-.23)/.25));for(let n=0;n<3;n++)img.data[a+n]=[242,180,138][n]*(1-f)+pixels[b+n]*f;img.data[a+3]=255;}}uctx.putImageData(img,0,0);return uv;
}
hairArt(){let c=document.createElement('canvas');c.width=1024;c.height=512;let x=c.getContext('2d'),g=x.createLinearGradient(0,0,0,512);g.addColorStop(0,'#70513e');g.addColorStop(.55,'#664733');g.addColorStop(.77,'#92684c');g.addColorStop(.94,'#c39372');g.addColorStop(1,'#e2ab83');x.fillStyle=g;x.fillRect(0,0,1024,512);let seed=731;let rand=()=>{seed=(seed*1664525+1013904223)>>>0;return seed/4294967296};for(let i=0;i<32000;i++){let px=rand()*1024,py=rand()*512;x.fillStyle=rand()<.52?'#33251b35':'#d0a07e35';x.beginPath();x.ellipse(px,py,.55+rand()*.65,1+rand()*1.7,-.22,0,Math.PI*2);x.fill();}return c;}
buildRoom(){let b=this.b.bind(this),r=this.rbox.bind(this),s=this.s.bind(this);b([0,-.08,2.7],[8,.15,5.5],'#785039');for(let i=0;i<20;i++)for(let j=0;j<4;j++)b([-3.8+i*.4,.005,j*1.35+.68+(i%2)*.08],[.393,.014,1.34],['#946747','#9d704f','#a77957','#855c43'][((i*3+j)%4)]);b([0,1.7,-.08],[8,3.4,.16],'#77768c');b([-4,1.7,2.7],[.16,3.4,5.5],'#68677c');b([4,1.7,2.7],[.16,3.4,5.5],'#777184');b([0,.09,.04],[8,.18,.09],'#b0a59e');b([-3.92,.09,2.7],[.09,.18,5.5],'#b0a59e');b([0,3.44,2.7],[8,.1,5.5],'#4b465a');this.static[this.static.length-1].noShadow=true;
// Bed, mattress, sheet, folded blanket and pillow (all volumetric meshes).
r([-2.12,.22,1.52],[2.12,.33,2.72],'#49343c');r([-2.12,.48,1.52],[2.02,.19,2.63],'#d2c3b4');r([-2.12,.60,.56],[1.68,.22,.59],'#e1d1bb');r([-2.12,.60,1.48],[1.92,.13,1.15],'#b5a8b2');for(let i=0;i<9;i++)r([-2.12,.65,1.08+i*.108],[1.88,.045,.10],i%2?'#7b819e':'#8c91ab');b([-2.12,.53,.20],[2.14,.91,.12],'#4e3a40');for(let x of [-3.02,-1.22])for(let z of [.32,2.68])b([x,.11,z],[.12,.22,.14],'#3b2d32');
// Window, separate frame, blind slats, distant city texture.
b([-.55,2.02,.025],[1.75,1.82,.13],'#b8b2ae');b([-.55,2.02,.10],[1.55,1.62,.07],'#273550');this.plane([-.55,2.02,.144],[1.46,1.53],'#ffffff',this.tex.window,0,0,.65);for(let i=0;i<12;i++)b([-.55,2.83-i*.068,.18],[1.5,.052,.045],'#4c526e');for(let x of [-1.34,.24])b([x,2.02,.17],[.09,1.72,.09],'#c4bcb6');b([-.55,1.17,.23],[1.78,.09,.22],'#b7b0aa');for(let i=0;i<13;i++)r([.05+i*.074,.56,.19],[.058,.76,.14],'#c5b9ab');
// Memories on the wall and frame geometry.
b([-2.63,2.14,.055],[1.54,1.05,.06],'#273f78');this.plane([-2.63,2.14,.093],[1.49,1.00],'#ffffff',this.tex.poster,0,0,.2);b([-3.65,2.05,.07],[.42,.97,.05],'#4c4150');this.plane([-3.65,2.05,.102],[.4,.94],'#ffffff',this.tex.dream,0,0,.3);
// Dresser at far right, individually modeled drawers and handles.
r([3.18,.66,.50],[1.25,1.29,.82],'#955937');for(let i=0;i<3;i++){r([3.18,.28+i*.38,.93],[1.16,.33,.09],'#b1764a');r([3.18,.30+i*.38,.995],[.49,.045,.07],'#b9a2a3');}r([3.18,1.32,.5],[1.34,.09,.92],'#bf8a58');
// Shelf on the left wall, book and trailing plant detail.
b([-3.79,2.83,1.02],[.35,.10,1.20],'#c6b5aa');for(let i=0;i<5;i++)b([-3.77,3.00,1.01+i*.075],[.26,.24,.062],['#64495a','#455274','#a67b57'][i%3]);this.shape('cylinder',[-3.72,2.98,.61],[.22,.21,.23],'#b5a08a');for(let i=0;i<7;i++){let p=[-3.63+.04*Math.sin(i),2.93-i*.09,.62+.08*Math.cos(i)];this.s(p,[.11,.10,.08],'#586f43',i*.3);}
// Desk faces rear wall; keyboard and independent mouse buttons.
b([1.98,1.03,.82],[2.05,.105,1.18],'#b48460');for(let x of [1.06,2.88])for(let z of [.30,1.33])b([x,.51,z],[.10,1.02,.10],'#694a3e');b([2.0,.95,.27],[1.88,.13,.09],'#654a43');
r([1.98,1.64,.52],[1.38,.83,.09],'#292735');b([1.98,1.64,.575],[1.27,.715,.025],'#151523');r([1.98,1.21,.51],[.13,.28,.13],'#3c3845');r([1.98,1.105,.64],[.55,.055,.35],'#4b4651');this.monitorCorners=[[1.345,1.9975,.591],[2.615,1.9975,.591],[2.615,1.2825,.591],[1.345,1.2825,.591]];
r([1.76,1.106,1.13],[.90,.055,.34],'#282632');for(let i=0;i<13;i++)for(let j=0;j<4;j++)r([1.35+i*.066,1.142,1.01+j*.078],[.057,.027,.063],j===3&&i>3&&i<9?'#5e5262':'#48404e');r([2.62,1.088,1.13],[.43,.018,.40],'#544456');r([2.62,1.14,1.13],[.17,.105,.27],'#33303c');
// Shelf, books and picture frames, decorative plants.
b([2.15,2.75,.28],[2.85,.13,.56],'#d2bfaa');for(let i=0;i<11;i++){let h=.30+(i*7%5)*.045;b([.95+i*.084,2.82+h/2,.27],[.067,h,.32],['#744a62','#34445b','#a67850','#b3a68d','#493e57'][i%5]);b([.95+i*.084,2.88,.434],[.055,.035,.01],'#d0b095');}for(let [x,y,w,h] of [[2.10,3.00,.38,.35],[2.55,3.06,.40,.48],[3.02,3.12,.49,.59]]){b([x,y,.27],[w,h,.075],'#352b31');this.plane([x,y,.314],[w-.065,h-.065],'#ffffff',this.tex.avatar,0,0,.15);}
for(let [x,y,z] of [[.78,2.82,.27],[3.35,1.37,.46],[1.18,1.08,.42]]){this.shape('cylinder',[x,y+.10,z],[.23,.20,.23],'#b9a18b');for(let i=0;i<9;i++){let a=i*2.4,tip=[x+Math.cos(a)*.18,y+.31+(i%3)*.06,z+Math.sin(a)*.16];this.rod([x,y+.17,z],tip,.025,'#485a38');s(tip,[.15,.075,.09],i%2?'#63764a':'#87915b',a,0,.4);}}
// Articulated desk lamp.
r([2.88,1.37,.45],[.22,.06,.22],'#50404a');this.rod([2.88,1.4,.45],[2.95,1.92,.44],.035,'#41333b');this.rod([2.95,1.92,.44],[2.71,2.08,.58],.035,'#41333b');this.shape('cylinder',[2.71,2.08,.58],[.28,.15,.28],'#3c3039');this.shape('cylinder',[2.71,2.0,.58],[.23,.018,.23],'#ffe0a2',0,0,0,null,null,1);b([3.91,1.4,1.0],[.12,2.55,1.05],'#78503b');
}
chair(z=2.04){let x=1.98;this.rbox([x,.53,z],[.69,.13,.65],'#302b38');this.rbox([x,.99,z+.29],[.67,.82,.16],'#34303d');this.rbox([x,1.46,z+.29],[.44,.24,.14],'#36313c');for(let k of [-1,1]){this.b([x+k*.34,.71,z],[.065,.33,.08],'#302b38');this.rbox([x+k*.34,.88,z],[.14,.065,.37],'#443a45');}this.shape('cylinder',[x,.28,z],[.105,.43,.105],'#554e57');for(let i=0;i<5;i++){let a=i*2*Math.PI/5,end=[x+.36*Math.cos(a),.12,z+.36*Math.sin(a)];this.rod([x,.13,z],end,.07,'#3c3540');this.s(end,[.12,.12,.12],'#27232d');}}
character(p,yaw,seat,walk,phoneOn,deskPose,press,hideHead,time,pose=null){let base=trs(p,[1,1,1],yaw),skin='#c49474',dark='#29262d',hair='#684630',shirt='#222023',pants='#25242a';let o=(k,at,sz,c,ry=0,rx=0,rz=0,pa=base,tex=null,emit=0,hide=false)=>this.shape(k,at,sz,c,ry,rx,rz,pa,tex,emit,false,hide),limb=(a,b,w,c,d=w)=>{this.rod(a,b,w,c,'round',base,d);};let hipY=pose?.hip??mix(.90,.715,seat),bob=pose?0:Math.sin(time*2.2)*.005,lean=pose?.lean??(.23*seat);let hip=[0,hipY+bob,0],torso=[0,hipY+.25+bob,.12*seat];o('round',hip,[.48,.29,.37],pants);const garment=DaniClothesAsset[0],garmentM=mm(base,trs(torso,[1,1,1],0,lean));this.obj('daniShirt',garmentM,garment.color,this.headTextures[garment.texture]);this.objects.at(-1).dynamic=garment;// Head and neck share a local pivot; bridge the actual collar and skull underside.
const headPitch=phoneOn?mix(.33,.10,smooth((pose?.store||0)*1.3)):deskPose?.06:lean*.35;
const headLocal=trs([0,hipY+.742+bob,.015+lean*.48],[1,1,1],0,headPitch),neck=mm(base,headLocal);
// The patch blends two local coordinate frames, leaving head and garment unchanged.
this.obj('neckSkin',base,'#c59474');
this.objects.at(-1).dynamic=cervicalMesh(trs(torso,[1,1,1],0,lean),headLocal);
// The reference-derived GLB is loaded once; its real sculpted surfaces replace the old head and painted eyes.
const blink=Math.max(0,1-Math.abs((time+1.6)%4.7-2.2)/.095);
for(const part of DaniHeadAsset.parts){this.obj('daniHead_'+part.name,mm(neck,trs([0,0,0],[.585,.54,.56])),part.color,this.headTextures[part.texture]||null,0,hideHead,hideHead);this.objects.at(-1).dynamic=DaniHeadAsset.mesh(part,blink);}
// Necklace follows the garment transform, rather than floating in a separate body coordinate system.
for(let k of [-1,1]){let chain=[[k*.091,.254,.099],[k*.098,.195,.158],[k*.072,.125,.192],[k*.035,.079,.208],[0,.057,.210]];for(let i=1;i<chain.length;i++)this.rod(chain[i-1],chain[i],.005,'#d9d3ca','cylinder',garmentM);}
o('round',[0,.023,.214],[.009,.061,.008],'#e9dfd1',0,0,0,garmentM);o('round',[0,.035,.219],[.033,.009,.009],'#eee5d8',0,0,0,garmentM);
for(let k of [-1,1])this.rod([k*.022,hipY+.035,.151],[k*.024,hipY-.10,.164],.015,'#e1d8ce','cylinder',base);
for(let k of [-1,1]){let i=k<0?0:1,thigh=[k*.145,hipY-.045+bob,0],foot=pose?pose.feet[i]:[k*.17,.10,mix(.06,.35,seat)],knee=kneeIK(thigh,foot);this.surface('trouser'+k,[thigh,lerp(thigh,knee,.46),knee,lerp(knee,foot,.60),foot],[.143,.157,.148,.135,.117],pants,base,1.04,.065);for(const part of DaniClothesAsset.slice(1)){this.obj('daniShoe'+k+'_'+part.name,mm(base,trs(foot)),part.color);this.objects.at(-1).dynamic=part;}}
let wristL,wristR;
if(phoneOn){
 // The device is the reference frame for both grips: all finger contact targets are in its local space.
 // Body half-extents: .09,.155,.018. Palm is outside x; fingers lie on the rear (+z), thumbs on front (-z).
 const st=pose?.store||0, put=smooth((st-.27)/.67),center=lerp([0,hipY+.31,.61],[.25,hipY-.115,.12],put), tilt=mix(.82+.012*Math.sin(time*1.25),-.12,put), local=trs(center,[.78,.78,.78],mix(0,-.3,put),tilt,mix(0,.12,put)),m=mm(base,local);
 const L=v=>pt(local,v).slice(0,3), world=v=>pt(m,v).slice(0,3), hand=(kind,a,sz,c,ry=0,rx=0,rz=0)=>o(kind,a,sz,c,ry,rx,rz,m);
 o('round',[0,0,0],[.18,.31,.036],'#27232d',0,0,0,m);o('round',[0,0,-.015],[.171,.302,.010],'#17171d',0,0,0,m);
 o('plane',[0,0,-.021],[.157,.279,1],st>.18?'#131319':'#ffffff',Math.PI,0,0,m,st>.18?null:this.phoneTex,st>.18?0:1);
 o('round',[0,.145,-.021],[.045,.008,.002],'#25232c',0,0,0,m);
 o('round',[-.048,.108,.020],[.072,.078,.009],'#423b45',0,0,0,m);
 for(let [x,y] of [[-.067,.129],[-.067,.093],[-.030,.111]]){hand('sphere',[x,y,.028],[.023,.023,.012],'#181820');hand('sphere',[x,y,.034],[.012,.012,.003],'#677c91');}hand('sphere',[-.030,.139,.027],[.010,.010,.005],'#e1d7c6');
 hand('round',[.092,.060,0],[.005,.042,.012],'#746b76');hand('round',[-.092,.042,0],[.005,.062,.012],'#746b76');
 // Continuous swept mesh for each finger; no exposed sphere joints or disconnected digits.
 for(let k of [-1,1]){
  let release=k<0?smooth((st-.10)/.30):smooth((st-.86)/.12),offset=[k*.18*release,0,0];
  if(k<0&&st>.30){const w=L(add([k*.168,-.195,.021],offset)),goal=[-.40,hipY+.065,.27],delta=sub(goal,w),blend=smooth((st-.30)/.40),inv=[0,1,2].map(j=>(delta[0]*local[j*4]+delta[1]*local[j*4+1]+delta[2]*local[j*4+2])/(.78*.78));offset=add(offset,mul(inv,blend));}
  const handM=mm(m,trs(offset));
  const at=v=>L(add(v,offset)),wrist=at([k*.168,-.195,.021]),heel=at([k*.139,-.143,.038]),axis=unit(sub(wrist,heel)),shoulder=[k*.25,hipY+.39+bob,.12*seat];
  const desired=unit(lerp(axis,unit(sub([k*(k<0?.39:.30),hipY+.15,.12],wrist)),smooth(put*2.5)));
  const toGrip=v=>[k*(v[0]*local[0]+v[1]*local[1]+v[2]*local[2])/.78,(v[0]*local[4]+v[1]*local[5]+v[2]*local[6])/.78,(v[0]*local[8]+v[1]*local[9]+v[2]*local[10])/.78];
  // The proximal forearm must never bend back into the device. Resolve
  // the elbow in the same constrained direction as the deformed mesh.
  const raw=toGrip(desired),safe=unit([Math.max(.13,raw[0]),Math.min(-.46,raw[1]),raw[2]]),e=unit([0,1,2].map(j=>(k*safe[0]*local[j]+safe[1]*local[4+j]+safe[2]*local[8+j])/.78)),elbow=add(wrist,mul(e,.301*.78));
  this.surface('sleeve'+k,[shoulder,lerp(shoulder,elbow,.48),lerp(shoulder,elbow,.85)],[.102,.103,.091],shirt,base,1.06,.022);
  const tr=mm(handM,trs([0,0,0],[k,1,1]));this.obj('continuousGrip'+k,tr,skin);
  this.objects.at(-1).dynamic=put>0?bendGrip(safe):DaniGripAsset;this.objects.at(-1).grip=true;

 }
 this.phonePos=world([0,0,-.022]);this.phoneCorners=[[-.0785,.1395,-.022],[.0785,.1395,-.022],[.0785,-.1395,-.022],[-.0785,-.1395,-.022]].map(world);this.phoneMatrix=m;
 }else{
 let d=pose?.desk??(deskPose?1:0),swing=walk?.13*Math.sin(time*5.5):0;wristL=lerp([.30,hipY-.09,-swing+.06],[.22,1.205,.79],d);wristR=lerp([-.30,hipY-.09,swing+.06],[-.64,1.225,.80],d);if(pose?.grab){let target=toLocal(p,yaw,[1.64,.915,pose.chair-.09]);wristR=lerp(wristR,target,pose.grab);}
 for(let [k,w] of [[-1,wristR],[1,wristL]]){let shoulder=[k*.25,hipY+.39+bob,.12*seat],elbow=lerp([k*.30,hipY+.11,w[2]*.45],[k*.34,1.20,.40],d);this.surface('sleeve'+k,[shoulder,lerp(shoulder,elbow,.48),lerp(shoulder,elbow,.78)],[.108,.109,.098],shirt,base,1.06,.025);const handAngle=(1-d)*Math.PI*.47;const handLocal=trs(w,[k===-1?1:-1,1,1],0,handAngle);const handM=mm(base,handLocal);const heel=pt(handLocal,[0,0,-.070]).slice(0,3),heelBack=pt(handLocal,[0,0,-.112]).slice(0,3);this.surface('forearm'+k,[lerp(shoulder,elbow,.65),elbow,lerp(elbow,heelBack,.52),heelBack,heel],[.081,.075,.056,.032,.024],skin,base,.84,0);this.obj('anatomicalHand'+k,handM,skin);this.objects.at(-1).dynamic=DaniFreeHand.mesh(k===-1?press*d:0);}

 this.phonePos=null;this.phoneMatrix=null;
 }

}
chatTexture(messages,imgs,count){let x=this.chat,w=480,h=800;x.setTransform(2,0,0,2,0,0);let g=x.createLinearGradient(0,0,0,h);g.addColorStop(0,'#98237e');g.addColorStop(1,'#371044');x.fillStyle=g;x.fillRect(0,0,w,h);x.fillStyle='#ffffff12';for(let i=0;i<6;i++){x.font=`${80+i*11}px sans-serif`;x.fillText('♥',(i*137)%w,100+i*135);}x.font='22px system-ui';let lines=[{story:true,height:178,side:'me'}];for(let i=0;i<count;i++){let [side,text,quote,meta,kind]=messages[i];function wrap(t,max=335){let out=[],line='';for(let word of (t||'').split(' ')){let trial=line?line+' '+word:word;if(x.measureText(trial).width>max&&line){out.push(line);line=word}else line=trial;}if(line)out.push(line);return out;}let out=wrap(text),quoted=quote?wrap(quote):[],metaText=meta||(quote?(side==='her'?'Te ha respondido':'Has respondido'):''),msgHeight=kind==='contact'?210:Math.max(48,out.length*28+24),header=(metaText?25:0)+(quoted.length?quoted.length*25+18:0);lines.push({side,out,height:msgHeight+header,msgHeight,kind,quoted,metaText});}let top=Math.min(75,h-45-lines.reduce((n,l)=>n+l.height+12,0));for(let l of lines){if(l.story){x.font='18px system-ui';x.fillStyle='#e7b5dd';x.textAlign='right';x.fillText('Has respondido a su historia',w-18,top+18);x.textAlign='left';x.fillStyle='#ce93c7';x.beginPath();x.roundRect(w-140,top+29,122,142,12);x.fill();if(imgs.butterfly)x.drawImage(imgs.butterfly,w-125,top+56,92,92);top+=l.height+12;continue;}x.font='22px system-ui';let right=l.side==='me',ww=l.kind?190:Math.min(365,Math.max(94,...[...l.out,...l.quoted].map(s=>x.measureText(s).width+32))),left=right?w-18-ww:47;if(l.metaText){x.font='17px system-ui';x.fillStyle='#e7b5dd';x.fillText(l.metaText,left,top+18);top+=25;}if(l.quoted.length){let qh=l.quoted.length*25+18;x.fillStyle='#33162f';x.beginPath();x.roundRect(left,top,ww,qh,12);x.fill();x.fillStyle='#d5add0';x.font='18px system-ui';l.quoted.forEach((s,i)=>x.fillText(s,left+12,top+22+i*25,ww-24));top+=qh;}if(!right&&imgs.avatar){x.save();x.beginPath();x.arc(24,top+l.msgHeight-17,15,0,Math.PI*2);x.clip();x.drawImage(imgs.avatar,9,top+l.msgHeight-32,30,30);x.restore();}x.fillStyle=right?'#ff2791':'#60265f';x.beginPath();x.roundRect(left,top,ww,l.msgHeight,17);x.fill();if(l.kind==='contact'&&imgs.contact)x.drawImage(imgs.contact,left+4,top+4,ww-8,l.msgHeight-8);else{x.fillStyle='white';x.font='22px system-ui';l.out.forEach((s,i)=>x.fillText(s,left+16,top+31+i*28));}top+=l.msgHeight+12;}x.fillStyle='#30102b';x.fillRect(0,0,w,54);x.fillStyle='#fff';x.font='bold 20px system-ui';x.fillText('Nuestra primera conversación',14,34);this.r.upload(this.phoneTex,this.chatCanvas);}

menuTexture(){let x=this.menuCanvas.getContext('2d'),cv=document.getElementById('game'),stage=document.getElementById('stage'),panel=document.querySelector('#overlay .panel.menu');x.imageSmoothingEnabled=false;x.drawImage(cv,0,0,960,540);x.fillStyle='#17122455';x.fillRect(0,0,960,540);if(panel){let sr=stage.getBoundingClientRect(),r=panel.getBoundingClientRect(),sx=960/sr.width,sy=540/sr.height;let rect=(el)=>{let b=el.getBoundingClientRect();return [(b.left-sr.left)*sx,(b.top-sr.top)*sy,b.width*sx,b.height*sy]};let p=rect(panel);x.fillStyle='#282038';x.fillRect(...p);x.strokeStyle='#b4879d';x.lineWidth=2;x.strokeRect(...p);for(let el of panel.querySelectorAll('.eyebrow,h1,p,button')){let a=rect(el),cs=getComputedStyle(el),fs=parseFloat(cs.fontSize)*sy;x.font=`${cs.fontWeight} ${fs}px ${cs.fontFamily}`;x.fillStyle=cs.color;x.textAlign='center';x.textBaseline='middle';if(el.tagName==='BUTTON'){x.fillStyle=cs.backgroundColor;x.fillRect(...a);x.strokeStyle=cs.borderColor;x.lineWidth=1;x.strokeRect(...a);x.fillStyle=cs.color;}let ls=el.innerText.split('\n'),lh=fs*1.10;ls.forEach((s,i)=>x.fillText(s,a[0]+a[2]/2,a[1]+a[3]/2+(i-(ls.length-1)/2)*lh,a[2]-5));}}this.r.upload(this.menuTex,this.menuCanvas);}
frame(phase,t,q,imgs,count){this.objects=this.static.slice();let m=motion(phase,q,t),press=phase==='click'?Math.max(0,1-Math.abs(t-1.1)/.32):0,head=false,cam={p:[.6,2.45,5.2],t:[-.8,1.30,1.6],fov:61};
let near=[-3.08,1.47,4.43],nearT=[-2.12,.96,2.94],wide=[-.25,2.20,4.95],wideT=[-1.10,1.14,2.95],eye=[1.98,1.522,1.90],mon=[1.98,1.64,.591],mouse=[2.62,1.17,1.13],deskCam=[.37,2.10,3.05],deskT=[1.98,1.04,2.12];
if(phase==='ready'||phase==='bed'){cam.p=lerp(cam.p,near,q);cam.t=lerp(cam.t,nearT,q);cam.fov=mix(61,58,q);}if(['phoneIn','phoneOut','store'].includes(phase)){cam.p=near.slice();cam.t=nearT.slice();cam.fov=58;}if(phase==='stand'){cam.p=lerp(near,wide,q);cam.t=lerp(nearT,wideT,q);cam.fov=mix(58,61,q);}if(phase==='walk'){cam.p=lerp(wide,deskCam,q);cam.t=lerp(wideT,deskT,q);}if(phase==='sit'){cam.p=deskCam;cam.t=deskT;}if(['first','monitor','look','click','enter'].includes(phase)){head=phase!=='first'||q>.82;cam.p=eye.slice();cam.t=mon.slice();cam.fov=65;if(phase==='first'){let mid=[1.12,1.68,1.98];cam.p=q<.65?lerp(deskCam,mid,smooth(q/.65)):lerp(mid,eye,smooth((q-.65)/.35));cam.t=lerp(deskT,mon,q);cam.fov=mix(61,65,q);}if(phase==='look'){cam.t=lerp(mon,mouse,q);cam.p=lerp(eye,[2.07,1.512,1.88],q);}if(phase==='click'){cam.p=[2.07,1.512,1.88];cam.t=mouse;}if(phase==='enter'){let a=smooth(q/.35),b=smooth((q-.35)/.65);cam.p=lerp(lerp([2.07,1.512,1.88],eye,a),[1.98,1.64,1.135],b);cam.t=lerp(mouse,mon,a);cam.fov=mix(65,67,b);}}
this.chair(m.chair);this.character(m.p,m.yaw,m.seat,m.walk,!!m.phone,m.desk>0,press,head,m.time,m);this.rbox([2.58,1.188-press*.012,1.086],[.075,.026,.13],'#49424e');this.rbox([2.665,1.188,1.086],[.075,.026,.13],'#49424e');this.shape('cylinder',[2.621,1.20,1.10],[.033,.036,.039],'#817383');
if(phase==='phoneIn'||phase==='phoneOut'){let c=this.phonePos,screenNormal=unit(sub(pt(this.phoneMatrix,[0,0,-1]).slice(0,3),pt(this.phoneMatrix,[0,0,0]).slice(0,3))),end=add(c,mul(screenNormal,.16*.78)),mid=add(c,[-.62,.55,-.15]),f=phase==='phoneIn'?q:1-q;cam.p=f<.6?lerp(near,mid,smooth(f/.6)):lerp(mid,end,smooth((f-.6)/.4));cam.t=lerp(nearT,c,smooth(f/.75));cam.fov=mix(58,54,f);let key=phase==='phoneOut'?count:0;if(this.chatKey!==key){this.chatTexture(HistoryMessages,imgs,key);this.chatKey=key;}}
let stamp=performance.now();if(!this.menuReady||(['first','monitor','look','click','enter','sit','walk'].includes(phase)&&stamp-(this.lastMenu||0)>55)){this.menuTexture();this.menuReady=true;this.lastMenu=stamp;}this.plane([1.98,1.64,.592],[1.27,.715],'#ffffff',this.menuTex,0,0,1);this.r.render(this.objects,cam,this.phonePos);return {phone:this.phoneCorners,monitor:this.monitorCorners,stats:this.r.stats};}
}
return {Scene,motion,kneeIK};})();
