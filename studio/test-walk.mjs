import {navigation,floorHeight} from './walk.mjs';
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
const require=createRequire(import.meta.url);
const geometry=require('../cache/geometry.json'),shots=require('../cache/shots.json');
const blocks=geometry.colliders.slice();
for(const name of ['MOCHI 兩人座','MOCHI 轉角單人']){
  const {center:[x,,z],size:[w,,d]}=geometry.locked[name];
  blocks.push({minX:x-w/2,maxX:x+w/2,minZ:z-d/2,maxZ:z+d/2})
}
const nav=navigation(blocks),distances={},angles=[-1.3,-.36,0,.4,.85];
let probes=0,minEye=Infinity;
function check(p,yaw,pitch,dist,aspect,prev){
  const aim=nav.follow(p,yaw,pitch,dist,aspect);
  const lens=nav.smooth(p,prev,aim,1/60);
  assert(nav.clear(lens.x,lens.z,.0909,lens.y));
  assert(Number.isFinite(lens.reach));
  const d=Math.hypot(lens.x-p.x,lens.y-1.68,lens.z-p.z);
  minEye=Math.min(d,minEye);
  for(let k=1;k<=12;k++){
    const q=k/12;
    assert(nav.clear(p.x+(lens.x-p.x)*q,p.z+(lens.z-p.z)*q,.071,1.285+(lens.y-1.285)*q))
  }
  probes++;
  return lens
}
assert.equal(Object.keys(shots).length,15);
for(const [name,[[x,,z]]] of Object.entries(shots)){
  const p=nav.stand(x,z);
  assert(nav.clear(p.x,p.z));
  distances[name]=Math.round(Math.hypot(x-p.x,z-p.z)*100);
  assert(distances[name]<10);
  for(const pitch of angles)for(const aspect of [.56,1.58,2.29]){
    let last;
    for(let i=0;i<72;i++)last=check(p,i*Math.PI/36,pitch,2.22,aspect,last)
  }
}
for(let x=-1.86;x<=1.86;x+=.15)for(let z=-4.24;z<3.24;z+=.132){
  if(!nav.clear(x,z))continue;
  for(let i=0;i<16;i++){
    const p={x,z},a=i*Math.PI/8;
    const prev=check(p,a,.24,2.92,1.58);
    nav.move(p,Math.sin(a)*.38,Math.cos(a)*.38);
    assert(nav.clear(p.x,p.z));
    check(p,a-.21,-.23,.86,.68,prev)
  }
}
const point={x:-.42,z:3.12};
nav.move(point,0,-6.1);assert(point.z< -2.2);
nav.move(point,0,6.1);assert(point.z>3.2);
assert(!nav.clear(.41,0)&&!nav.clear(-1.28,.24)&&!nav.clear(1.5,-1.8));
assert(!nav.clear(1.55,2.33)&&!nav.clear(-1.99,1.2)&&!nav.clear(1.41,1.2));
assert.equal(floorHeight(.31,-2.707),.099);
assert.equal(floorHeight(-.41,-4.21),-.027);
assert.equal(floorHeight(.27,-2.2),0);
const visit={x:.325,z:-1.8};
for(const [dx,dz] of [[0,-1.45],[-.81,0],[0,-.96]]){
  nav.move(visit,dx,dz);assert(nav.clear(visit.x,visit.z))
}
assert(visit.z< -4.19 && visit.x<-.46);
nav.move(visit,0,-2);assert(visit.z> -4.32);
nav.move(visit,0,1.05);nav.move(visit,.81,0);nav.move(visit,0,1.45);
assert(visit.z> -1.82);
assert(!nav.clear(-.58,-2.72)&&!nav.clear(.5,-4)&&!nav.clear(-1.34,-4));
assert(minEye>.325);
const report={passed:true,probes,minHeadDistance:Math.round(minEye*1000)/1000,standOffsetCm:distances,walkedMainAisleBothWays:true,walkedBalconyBothWays:true};
console.log(report);
fs.writeFileSync('cache/walk-check.json',JSON.stringify(report,null,2)+'\n');
