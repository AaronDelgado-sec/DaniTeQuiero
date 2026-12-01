'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');global.window=global;
const ctx=new Proxy({measureText:t=>({width:t.length*11}),createLinearGradient:()=>({addColorStop(){}})},{get:(o,k)=>o[k]||(()=>{}),set:(o,k,v)=>(o[k]=v,true)});global.document={createElement:()=>({getContext:()=>ctx})};for(const f of ['webgl3d','conversation','character-head','character-grip','character-clothes','scene3d'])eval(fs.readFileSync('src/'+f+'.js','utf8'));
Bedroom3D.Scene.prototype.faceArt=function(){return null}; const scene=new Bedroom3D.Scene({texture:()=>({}),upload(){}},{});const {geometry,pt,sub,cross}=History3D;let count=0,triangles=0,meshCount=0,fail=[],meshes={};
function local(m,p){let d=p.map((v,i)=>v-m[12+i]);return [0,1,2].map(j=>d.reduce((s,v,i)=>s+v*m[j*4+i],0)/[0,1,2].reduce((s,i)=>s+m[j*4+i]**2,0));}
// SAT triangle against a conservative box, shrinking the boundary by 0.2 mm to ignore touching.
function intersects(a,b,c,h=[.0898,.1548,.0208]){
 for(let k=0;k<3;k++)if(Math.min(a[k],b[k],c[k])>h[k]||Math.max(a[k],b[k],c[k])< -h[k])return false;
 let e=[sub(b,a),sub(c,b),sub(a,c)],axes=[cross(e[0],e[1])];for(let v of e)for(let ax of [[1,0,0],[0,1,0],[0,0,1]])axes.push(cross(v,ax));
 for(let v of axes){if(Math.hypot(...v)<1e-10)continue;let r=h.reduce((n,x,i)=>n+x*Math.abs(v[i]),0),d=[a,b,c].map(p=>p.reduce((n,x,i)=>n+x*v[i],0));if(Math.min(...d)>r||Math.max(...d)<-r)return false;}return true;
}
for(let phase of ['bed','phoneIn','phoneOut','store','stand','walk','sit','first','monitor','look','click','enter'])for(let i=0;i<=30;i++){
 let q=i/30,m=Bedroom3D.motion(phase,q,q*8);scene.objects=[];scene.character(m.p,m.yaw,m.seat,m.walk,!!m.phone,m.desk>0,phase==='click'?q:0,false,m.time,m);let keys=new Set();
 for(let o of scene.objects.filter(o=>o.dynamic)){let g=o.dynamic;assert(!keys.has(o.kind));keys.add(o.kind);assert(g.v.every(Number.isFinite));assert(g.idx.every(j=>Number.isInteger(j)&&j>=0&&j<g.v.length/8));meshCount++;}
 if(m.phone){let inv=scene.phoneMatrix;for(let o of scene.objects.filter(o=>o.grip||o.kind.startsWith('forearm'))){let g=o.dynamic|| (meshes[o.kind]??=geometry(o.kind)),p=[];const a=local(inv,pt(o.m,[0,0,0]).slice(0,3)),x=sub(local(inv,pt(o.m,[1,0,0]).slice(0,3)),a),y=sub(local(inv,pt(o.m,[0,1,0]).slice(0,3)),a),z=sub(local(inv,pt(o.m,[0,0,1]).slice(0,3)),a);for(let k=0;k<g.v.length;k+=8){let X=g.v[k],Y=g.v[k+1],Z=g.v[k+2];p.push([a[0]+x[0]*X+y[0]*Y+z[0]*Z,a[1]+x[1]*X+y[1]*Y+z[1]*Z,a[2]+x[2]*X+y[2]*Y+z[2]*Z]);}for(let k=0;k<g.idx.length;k+=3){triangles++;const a=p[g.idx[k]],b=p[g.idx[k+1]],c=p[g.idx[k+2]];if((a[0]>.0898&&b[0]>.0898&&c[0]>.0898)||(a[0]<-.0898&&b[0]<-.0898&&c[0]<-.0898)||(a[1]>.1548&&b[1]>.1548&&c[1]>.1548)||(a[1]<-.1548&&b[1]<-.1548&&c[1]<-.1548)||(a[2]>.0208&&b[2]>.0208&&c[2]>.0208)||(a[2]<-.0208&&b[2]<-.0208&&c[2]<-.0208))continue;if(intersects(a,b,c)&&fail.length<20)fail.push({phase,q,kind:o.kind});}}}
 count++;
}
console.log(JSON.stringify({poses:count,dynamicMeshes:meshCount,triangles,fail},null,2));assert.equal(fail.length,0,'Phone main box intersects tested surfaces');
