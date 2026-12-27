const fs=require('node:fs'),esbuild=require('esbuild'),vm=require('node:vm'),zlib=require('node:zlib'),assert=require('node:assert/strict'),{execFileSync}=require('node:child_process');
const read=p=>fs.readFileSync(p,'utf8'),url=f=>'data:image/jpeg;base64,'+fs.readFileSync(f).toString('base64');
const {locked,colliders}=JSON.parse(read('cache/geometry.json'));
for(const k of ['MOCHI 兩人座','MOCHI 轉角單人']){
  const {center:[x,y,z],size:[w,h,d]}=locked[k];
  colliders.push({minX:x-w/2,maxX:x+w/2,minZ:z-d/2,maxZ:z+d/2});
}
const shots=JSON.parse(read('cache/shots.json')),groups=JSON.parse(read('cache/groups.json')),atlas={},still={};
const gz=fs.readFileSync('cache/scene.gz');
const bytecode=zlib.gunzipSync(gz);
let ptr=0;
for(const name of ['陽台霧面夾膠','採光罩','通風扇烤漆','遠方外牆','止滑磚','外牆磁磚2','路面']){
 assert(groups.some(g=>g.name===name),name);
}
assert(groups.some(g=>g.name==='陽極鋁框'&&g.precision===8000));
for(const {n,count,precision} of groups){
 assert(precision>=370&&precision<=8000);
 ptr+=16*n;
 let index=0;
 for(let i=0;i<count;i++){
  const delta=bytecode[ptr+i]+(bytecode[ptr+count+i]<<8)+(bytecode[ptr+count*2+i]<<16)+(bytecode[ptr+count*3+i]<<24);
  index+=delta;assert(index>=0&&index<n);
 }
 ptr+=4*count;
}
assert.equal(ptr,bytecode.length);
for(const k of Object.keys(shots)){
  let f='cache/'+k+'-2560.png';
  if(process.argv.includes('--draft')&&!fs.existsSync(f))f='cache/'+k+'-880.png';
  if(!process.argv.includes('--draft')){
    const image=fs.readFileSync(f);
    assert.equal(image.readUInt32BE(16),2560,k);
    assert(Math.abs(2560/image.readUInt32BE(20)-shots[k][4])<.001,k)
  }
  execFileSync('ffmpeg',['-loglevel','error','-i',f,'-pix_fmt','yuvj444p','-q:v','2','-y','cache/'+k+'.jpg']);
  still[k]=url('cache/'+k+'.jpg');
}
for(const k of ['oak','oakN','clothN','linen','sofa','walnut'])atlas[k]=url('cache/web/'+k+'.jpg');
const app=esbuild.buildSync({entryPoints:['studio/viewer.js'],bundle:true,minify:true,format:'iife',write:false,target:'es2020'}).outputFiles[0].text.replace(/<\/script/gi,'<\\/script');
new vm.Script(app);
const data='window.daylight='+JSON.stringify({gz:gz.toString('base64'),groups,atlas,still,shots,barriers:colliders});
let page=read('studio/study.html').replace('/*DATA*/',()=>data).replace('/*APP*/',()=>app+'\n/* '+read('licenses/three-MIT.txt')+'\n'+read('studio/credits.txt')+'*/');
fs.mkdirSync('cache/preview',{recursive:true});
fs.writeFileSync('cache/preview/index.html',page);console.log('Stored self-contained HTML',page.length,'bytes');
