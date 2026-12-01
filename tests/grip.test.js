'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');global.window=global;
const ctx=new Proxy({measureText:t=>({width:t.length*11}),createLinearGradient:()=>({addColorStop(){}})},{get:(o,k)=>o[k]||(()=>{}),set:(o,k,v)=>(o[k]=v,true)});global.document={createElement:()=>({getContext:()=>ctx})};for(const f of ['webgl3d','conversation','character-head','character-grip','character-clothes','scene3d'])eval(fs.readFileSync('src/'+f+'.js','utf8'));
Bedroom3D.Scene.prototype.faceArt=function(){return null}; const scene=new Bedroom3D.Scene({texture:()=>({}),upload(){}},{});const {geometry,pt}=History3D;let meshes={};let minimum=Infinity,fail=[];let total=0;
function local(m,p){let d=p.map((v,i)=>v-m[12+i]);return [0,1,2].map(j=>d.reduce((s,v,i)=>s+v*m[j*4+i],0)/[0,1,2].reduce((s,i)=>s+m[j*4+i]**2,0));}
function distance(v){let q=v.map((a,i)=>Math.abs(a)-[.09,.155,.021][i]);return Math.hypot(...q.map(a=>Math.max(0,a)))+Math.min(0,Math.max(...q));}
for(let sample=0;sample<121;sample++){scene.objects=[];scene.character([-2.12,0,2.52],sample%2?0:.1,1,false,true,false,0,false,sample*.12);let m=scene.phoneMatrix;assert(m);for(let o of scene.objects.filter(o=>o.grip)){let g=o.dynamic||(meshes[o.kind]??=geometry(o.kind));for(let i=0;i<g.v.length;i+=8){let v=local(m,pt(o.m,[...g.v.slice(i,i+3)]).slice(0,3));let d=distance(v);minimum=Math.min(minimum,d);if(d<-.0002&&fail.length<5)fail.push({sample,kind:o.kind,v,d});total++;}}}
console.log({samples:121,vertices:total,minimum,fail});assert.equal(fail.length,0,'Grip mesh penetrates conservative phone bounding box');
