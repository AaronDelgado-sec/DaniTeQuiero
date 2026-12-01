'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');global.window=global;
const ctx=new Proxy({measureText:t=>({width:t.length*11}),createLinearGradient:()=>({addColorStop(){}})},{get:(o,k)=>o[k]||(()=>{}),set:(o,k,v)=>(o[k]=v,true)});global.document={createElement:()=>({getContext:()=>ctx})};for(const f of ['webgl3d','conversation','character-head','character-grip','character-clothes','scene3d'])eval(fs.readFileSync('src/'+f+'.js','utf8'));
Bedroom3D.Scene.prototype.faceArt=function(){return null}; const scene=new Bedroom3D.Scene({texture:()=>({}),upload(){}},{});const {geometry,pt,sub,cross}=History3D;let count=0,triangles=0,meshCount=0,fail=[],meshes={};
function local(m,p){let d=p.map((v,i)=>v-m[12+i]);return [0,1,2].map(j=>d.reduce((s,v,i)=>s+v*m[j*4+i],0));}
// SAT triangle against a conservative box, shrinking the boundary by 0.2 mm to ignore touching.
function intersects(a,b,c,h=[.0898,.1548,.0208]){
 for(let k=0;k<3;k++)if(Math.min(a[k],b[k],c[k])>h[k]||Math.max(a[k],b[k],c[k])< -h[k])return false;
 let e=[sub(b,a),sub(c,b),sub(a,c)],axes=[cross(e[0],e[1])];for(let v of e)for(let ax of [[1,0,0],[0,1,0],[0,0,1]])axes.push(cross(v,ax));
 for(let v of axes){if(Math.hypot(...v)<1e-10)continue;let r=h.reduce((n,x,i)=>n+x*Math.abs(v[i]),0),d=[a,b,c].map(p=>p.reduce((n,x,i)=>n+x*v[i],0));if(Math.min(...d)>r||Math.max(...d)<-r)return false;}return true;
}
for(let phase of ['bed','phoneIn','phoneOut','store','stand','walk','sit','first','monitor','look','click','enter'])for(let i=0;i<=30;i++){
 let q=i/30,m=Bedroom3D.motion(phase,q,q*8);scene.objects=[];scene.character(m.p,m.yaw,m.seat,m.walk,!!m.phone,m.desk>0,phase==='click'?q:0,false,m.time,m);let keys=new Set();
 for(let o of scene.objects.filter(o=>o.dynamic)){let g=o.dynamic;assert(!keys.has(o.kind));keys.add(o.kind);assert(g.v.every(Number.isFinite));assert(g.idx.every(j=>Number.isInteger(j)&&j>=0&&j<g.v.length/8));meshCount++;}
 if(m.phone){let inv=scene.phoneMatrix;for(let o of scene.objects.filter(o=>o.grip||o.kind.startsWith('forearm'))){let g=o.dynamic|| (meshes[o.kind]??=geometry(o.kind)),p=[];for(let k=0;k<g.v.length;k+=8)p.push(local(inv,pt(o.m,Array.from(g.v.slice(k,k+3))).slice(0,3)));for(let k=0;k<g.idx.length;k+=3){triangles++;if(intersects(p[g.idx[k]],p[g.idx[k+1]],p[g.idx[k+2]])&&fail.length<20)fail.push({phase,q,kind:o.kind});}}}
 count++;
}
console.log(JSON.stringify({poses:count,dynamicMeshes:meshCount,triangles,fail},null,2));assert.equal(fail.length,0,'Phone main box intersects tested surfaces');
