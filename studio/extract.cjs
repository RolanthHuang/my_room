// Read the production scene's actual transforms at build time. No DOM, scene edits or photo uploads.
const fs=require('node:fs'),assert=require('node:assert/strict'),esbuild=require('esbuild');
const source=fs.readFileSync('src/room.js','utf8');
const sub=(a,b)=>{const i=source.indexOf(a),j=source.indexOf(b,i);assert(i>=0&&j>i);return source.slice(i,j)};
const code=[
 sub("import * as THREE","const sqmPerPing"),
 "import {createSofaLayout} from './sofa-layout.js';",
 `const root=new THREE.Group(),wallGroups=[],colliders=[],scene=new THREE.Scene();
 const material=(color,roughness,metalness)=>new THREE.MeshStandardMaterial({color,roughness:roughness||.65,metalness:metalness||0});
 const clothMat=material,contact=()=>null;
 const mats=Object.fromEntries('floor wall trim gray grout white wood woodDark black metal door bedding curtain'.split(' ').map(n=>[n,Object.assign(material('#cccccc'),{name:n})]));`,
 sub('function box(','const[shadowC'),
 sub('const W=','const windowFrameMat='),
 sub('const windowFrameMat=','const glassMat='),
 sub('// Measured bed','// Separate cloth'),
 "const bedShadow=null;obstacle('床',b.x,b.z,b.length,b.width);",
 sub('// Both replacement','const screenMat='),
 "const screenMat=material('#24262b');",
 sub("box('電視螢幕'","// Recessed ceiling").replace('createWoodenShelf()','createWoodenShelf({woodMap:new THREE.Texture()})'),
 `const sofas=createSofaLayout(W); root.add(sofas.holder);root.updateMatrixWorld(true);
 export {root,sofas,MODEL,colliders,THREE};`
].join('\n');
fs.mkdirSync('cache',{recursive:true});
esbuild.buildSync({stdin:{contents:code,resolveDir:process.cwd()+'/src'},bundle:true,platform:'node',format:'cjs',outfile:'cache/scene.cjs',loader:{'.jpg':'empty'}});
global.document={createElementNS:()=>({addEventListener(){},removeEventListener(){}})};
const {root,sofas,MODEL,colliders,THREE:T}=require('../cache/scene.cjs');
let offset=0,meshes=[],data=[];
function put(a){const bytes=Buffer.from(a.buffer,a.byteOffset,a.byteLength);data.push(bytes);const k=offset;offset+=bytes.length;return k}
const bounds=o=>new T.Box3().setFromObject(o,true);
const snap=o=>{const b=bounds(o);return {center:b.getCenter(new T.Vector3).toArray(),size:b.getSize(new T.Vector3).toArray()}};
const locked={};
for(const n of ['床墊','床基座','地板','窗鋁框左','浴室門板','MOCHI 兩人座','MOCHI 轉角單人','書桌桌面','衣櫥','電視與入口間嵌牆柱','小桌子後方嵌牆柱','胡桃木圓邊桌','三層木架','單一冰箱','門旁木製衣帽架'])locked[n]=snap(root.getObjectByName(n));
function near(a,b){assert(Math.abs(a-b)<.00001,`${a} != ${b}`)}
near(locked['床墊'].center[2]-.76-bounds(root.getObjectByName('窗鋁框左')).max.z,1.95);
near(bounds(root.getObjectByName('浴室門板')).min.z-bounds(root.getObjectByName('窗鋁框左')).max.z,6.18);
for(const [name,expected] of Object.entries({'床墊':[1.105,.42,.035,1.88,.34,1.52],'MOCHI 兩人座':[1.6,.385,-1.66,.99,.77,1.92],'MOCHI 轉角單人':[-1.62,.385,.36,.95,.77,.95],'胡桃木圓邊桌':[.95,.25,-1.55,.5,.50,.5]})){
 const {center,size}=locked[name];[...center,...size].forEach((v,i)=>name==='胡桃木圓邊桌'?assert(Math.abs(v-expected[i])<.0021):near(v,expected[i]));
}
root.traverse(o=>{
 if(!o.isMesh)return;
 const g=o.geometry.clone().applyMatrix4(o.matrixWorld),a=g.attributes, n=a.position.count;
 const idx=Uint32Array.from(g.index?.array||Array.from({length:n},(_,i)=>i));
 const parents=[];for(let p=o.parent;p;p=p.parent)if(p.name)parents.unshift(p.name);
 meshes.push({name:o.name,parents,material:o.material.name,rgb:o.material.color.toArray(),n,tri:idx.length/3,p:put(a.position.array),nor:put(a.normal.array),uv:put(a.uv.array),idx:put(idx)});
});
fs.writeFileSync('cache/geometry.bin',Buffer.concat(data));
fs.writeFileSync('cache/geometry.json',JSON.stringify({MODEL,locked,colliders,meshes}));
fs.writeFileSync('cache/dimensions.json',JSON.stringify(locked,null,2));
console.log('Production transforms checked. Meshes:',meshes.length);
