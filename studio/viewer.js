import * as T from 'three';
const $=id=>document.getElementById(id);
const clamp=T.MathUtils.clamp;
const {shots,still,atlas,groups,barriers}=window.daylight;
const names={window:'午後窗景',all:'房間全景',linen:'床邊織物',mochi:'兩人座',corner:'轉角單人座',detail:'扶手細節'};
const keys=Object.keys(names),photo=$('photo'),cv=$('view'),held=new Set();
let hintTimer;
let selected=0,live=false,loaded=false,loading=false,renderer,scene,camera,baseFov,yaw=0,pitch=0;
let zoom=1,pan=[0,0],touch=null,lastTick=0,raf,dirty=false,statusTimer;
const stats={mode:'still',ready:false,frames:0,triangles:0,errors:[]};
function diagnostic(){
  Object.assign(stats,{mode:live?'3d':'still',shot:keys[selected],ready:loaded,zoom,eye:camera?.position.toArray(),yaw,pitch});
  $('diagnostic').textContent=JSON.stringify(stats);
}
function status(msg,ms=0){
  clearTimeout(statusTimer);$('status').hidden=!msg;$('status').textContent=msg;
  if(ms)statusTimer=setTimeout(()=>status(''),ms);
}
function fail(err){
  stats.errors.push(String(err));console.error(err);mode(false);
  status('3D 載入失敗，請用支援 WebGL 2 的瀏覽器開啟。',6000);diagnostic();
}
function transform(){
  const narrow=matchMedia('(max-width:750px)').matches;
  const w=$('stage').clientWidth,h=$('stage').clientHeight,ar=shots[keys[selected]][4];
  const fit=Math.min(w/ar,h),cover=Math.max(w/ar,h);
  // Fit the complete frame initially. Double-tap or zoom for a close inspection.
  const fill=narrow&&zoom>1?Math.max(zoom,cover/fit):zoom;
  const dx=Math.max(0,(ar*fit*fill-w)*.5),dy=Math.max(0,(fit*fill-h)*.5);
  pan=[clamp(pan[0],-dx,dx),clamp(pan[1],-dy,dy)];
  photo.style.transform='translate3d('+pan[0]+'px,'+pan[1]+'px,0) scale('+fill+')';
  photo.classList.add('fit');photo.classList.toggle('close',zoom>1);
  $('zoom').hidden=live||zoom>1;$('reset').hidden=!live&&zoom===1;diagnostic();
}
function fit(){zoom=1;pan=[0,0];transform()}
function magnify(){zoom=zoom>1?1:2.05;transform()}
function select(n){
  selected=(n+keys.length)%keys.length;
  const id=keys[selected];$('name').textContent=names[id];$('counter').textContent='0'+(selected+1)+' / 0'+keys.length;
  [...$('film').children].forEach((el,i)=>el.setAttribute('aria-pressed',i===selected));
  photo.src=still[id];photo.alt=names[id];fit();held.clear();
  if(live&&loaded)preset();diagnostic();
}
keys.forEach((key,i)=>{
  const b=document.createElement('button'),im=new Image();
  im.src=still[key];im.alt='';b.append(im);b.title=names[key];b.setAttribute('aria-label',names[key]);b.onclick=()=>select(i);$('film').append(b);
});
$('prev').onclick=()=>select(selected-1);$('next').onclick=()=>select(selected+1);
$('zoom').onclick=magnify;$('reset').onclick=()=>live?preset():fit();
$('expand').onclick=()=>{
  const full=document.body.classList.toggle('immersive');
  $('expand').title=full?'顯示介面 · Esc 返回':'隱藏介面 · Esc 返回';
  $('expand').setAttribute('aria-label',full?'顯示介面':'隱藏介面');resize();
};
photo.onpointerdown=e=>{photo.setPointerCapture(e.pointerId);touch={x:e.clientX,y:e.clientY,ox:pan[0],oy:pan[1]}};
photo.onpointermove=e=>{if(touch&&zoom>1){pan=[touch.ox+e.clientX-touch.x,touch.oy+e.clientY-touch.y];transform()}};
photo.onpointerup=e=>{if(!touch)return;const dx=e.clientX-touch.x,dy=e.clientY-touch.y;
  if(Math.abs(dx)>50&&zoom===1)select(selected+(dx>0?-1:1));
  else if(Math.hypot(dx,dy)<6){if(zoom===1){const b=$('stage').getBoundingClientRect();pan=[2*(b.x+b.width/2-e.clientX),2*(b.y+b.height/2-e.clientY)]}magnify()}
  touch=null;
};
photo.onpointercancel=()=>touch=null;
photo.onwheel=e=>{e.preventDefault();zoom=clamp(zoom*Math.exp(-.002*e.deltaY),1,4);transform()};
$('stills').onclick=()=>mode(false);$('live').onclick=()=>mode(true);
async function mode(next){
  if(loading)return;
  held.clear();touch=null;
  if(next&&!loaded){
    loading=true;status('正在載入日光與材質…');
    try{await init();loaded=true}catch(err){loading=false;fail(err);return}
    loading=false;status('');
  }
  live=next;$('frame').hidden=next;cv.hidden=!next;
  $('stills').setAttribute('aria-pressed',!next);$('live').setAttribute('aria-pressed',next);
  $('hint').hidden=$('pad').hidden=!next;
  clearTimeout(hintTimer);
  if(next)hintTimer=setTimeout(()=>$('hint').hidden=true,4100);
  fit();if(next)preset();diagnostic();
}
const vert=`
attribute vec3 lightField;
varying vec3 P,N,L;
varying vec2 U;
void main(){
 P=position; N=normal; L=lightField; U=uv;
 gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
}`;
const frag=`
uniform vec3 base;
uniform sampler2D oak,oakN,linen,clothN,walnut,sofa;
uniform float metal,rough,tiling,emission;
uniform int type;
varying vec3 P,N,L;
varying vec2 U;
float sat(float x){return clamp(x,0.,1.);}
float noise(vec2 s){vec3 q=fract(s.xyx*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float windowLobe(vec3 dir,float r) {
 float t=(-2.71-P.z)/min(-.0001,dir.z);
 vec2 at=(P.xy+dir.xy*t)-vec2(-.12,1.13);
 vec2 dist=abs(at)-vec2(.75,1.);
 float edge=.01+r*(.23+t*.37);
 vec2 mask=1.-smoothstep(vec2(-edge),vec2(edge),dist);
 return mask.x*mask.y*step(.0,t)*step(dir.z,-.001);
}
void main(){
 vec3 view=normalize(cameraPosition-P);
 vec3 n=normalize(N);if(dot(n,view)<0.)n=-n;
 vec2 uv=U*tiling;
 vec3 diffuse=base;float sheen=0.;
 vec3 nn=vec3(0.,0.,1.);
 float grain=noise(gl_FragCoord.xy);
 if(type==1||type==2){
   vec3 g=texture2D(oak,uv).rgb;
   diffuse*=mix(vec3(dot(g,vec3(.2126,.7152,.0722))),g,.75)*1.08;
   nn=texture2D(oakN,uv).xyz*2.-1.;
   nn.xy*=.45;
 }else if(type==3){
   diffuse*=texture2D(walnut,uv).rgb;
 }else if(type>=4&&type<=8){
   float f=texture2D(linen,uv).g;
   diffuse*=mix(.76,1.21,smoothstep(.22,.49,f));
   nn=texture2D(clothN,uv).xyz*2.-1.;
   nn.xy*=.42;
   if(type==5)diffuse*=mix(vec3(1.),texture2D(sofa,uv).rgb,.59);
   if(type==6)diffuse*=mix(vec3(.47),vec3(1.),smoothstep(.46,.48,fract(uv.x)))*mix(vec3(.47),vec3(1.),smoothstep(.46,.48,fract(uv.y)));
   if(type==7)diffuse*=1.+.067*sin(121.*uv.y)*sat(1.-fwidth(uv.y)*35.);
   diffuse*=1.+(grain-.5)*(type==5?.19:.065);
   sheen=.115;
 }
 vec3 tangent=normalize(cross(n,abs(n.y)>.965?vec3(0.,0.,1.):vec3(0.,1.,0.)));
 n=normalize(n+nn.x*tangent+nn.y*cross(tangent,n));
 vec3 reflected=reflect(-view,n);
 float fres=pow(1.-sat(dot(n,view)),5.);
 vec3 rad=max(L,vec3(.008));float illumination=dot(rad,vec3(.299,.587,.114));
 vec3 F=mix(vec3(.035),diffuse,metal);
 float soft=windowLobe(reflected,rough);
 vec3 ambientSpec=vec3(.87,.926,1.0)*soft*min(2.8,illumination*3.+.21);
 vec3 spec=(F+(1.-F)*fres)*(ambientSpec*(1.-rough*.82)+rad*.24);
 if(type==2){
   float gloss=windowLobe(reflected,.57);
   spec+=gloss*vec3(.17,.196,.22)*smoothstep(.045,.55,illumination);
 }
 vec3 color=diffuse*(rad+emission)*(1.-.48*metal)+spec+rad*sheen*(.14+fres*.85);
 color*=vec3(1.036,.999,.956);
 if(type==10)color=max(color,base*.10+spec);
 if(type==11)color=base*2.2+spec;
 if(type==12)color=vec3(.016,.019,.021)+ambientSpec*.31;
 gl_FragColor=vec4(max(vec3(0.),color),1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 gl_FragColor.rgb=(gl_FragColor.rgb-.47)*1.115+.47+(grain-.5)*.005;
}`;
const kinds={oak:1,shelf:1,tile:2,walnut:3,fabric:4,mochi:5,plaid:6,twill:7,pique:7};
const v3=a=>new T.Vector3(...a);
async function init(){
  renderer=new T.WebGLRenderer({canvas:cv,antialias:true,powerPreference:'high-performance',alpha:false});
  renderer.setPixelRatio(Math.min(devicePixelRatio,2));renderer.toneMapping=T.AgXToneMapping;renderer.toneMappingExposure=1.18;
  scene=new T.Scene();camera=new T.PerspectiveCamera(61,1,.012,75);camera.rotation.order='YXZ';
  const loader=new T.TextureLoader(),maps={};
  await Promise.all(Object.entries(atlas).map(async([key,url])=>{
    const tex=await loader.loadAsync(url);
    if(!key.endsWith('N'))tex.colorSpace=T.SRGBColorSpace;
    tex.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy());tex.wrapS=tex.wrapT=T.RepeatWrapping;
    maps[key]={value:tex};
  }));
  const sky=maps.sky.value;sky.mapping=T.EquirectangularReflectionMapping;
  scene.background=sky;scene.backgroundIntensity=3.55;scene.backgroundRotation.y=-Math.PI/2;
  const zipped=Uint8Array.from(atob(window.daylight.gz),c=>c.charCodeAt(0));
  const stream=new Blob([zipped]).stream().pipeThrough(new DecompressionStream('gzip'));
  const bytes=new Uint8Array(await new Response(stream).arrayBuffer());
  let at=0;
  function read(count,stride,Type){
    let a=new Type(count*stride),u=new Uint8Array(a.buffer),width=stride*Type.BYTES_PER_ELEMENT;
    for(let j=0;j<width;j++)for(let k=j;k<u.length;k+=width)u[k]=bytes[at++];
    for(let j=stride;j<a.length;j++)a[j]+=a[j-stride];
    return a;
  }
  for(const g of groups){
    const geo=new T.BufferGeometry(),n=g.n;
    const p=read(n,3,Int16Array),nor=read(n,3,Int8Array),u=read(n,2,Int16Array),rgb=read(n,3,Uint8Array),faces=read(g.count,1,Uint32Array);
    const points=new Float32Array(p.length),tex=new Float32Array(u.length),lights=new Float32Array(rgb.length);
    for(let i=0;i<p.length;i++){points[i]=p[i]/8e3;lights[i]=(2**(rgb[i]/38)-1)/8}
    for(let i=0;i<u.length;i++)tex[i]=u[i]/4096;
    geo.setAttribute('position',new T.BufferAttribute(points,3));
    geo.setAttribute('normal',new T.BufferAttribute(nor,3,true));
    geo.setAttribute('uv',new T.BufferAttribute(tex,2));
    geo.setAttribute('lightField',new T.BufferAttribute(lights,3));
    geo.setIndex(new T.BufferAttribute(faces,1));
    let type=kinds[g.kind]||0;
    if(g.name==='陽台霧面夾膠')type=11;
    if(g.name==='關機螢幕')type=12;
    if(g.metal>.56)type=10;
    const m=new T.ShaderMaterial({vertexShader:vert,fragmentShader:frag,side:T.DoubleSide,uniforms:{
      ...maps,type:{value:type},base:{value:v3(g.color)},rough:{value:g.rough},metal:{value:g.metal},tiling:{value:g.scale},emission:{value:g.glow}
    }});
    const mesh=new T.Mesh(geo,m);mesh.name=g.name;scene.add(mesh);stats.triangles+=g.count/3;
  }
  if(at!==bytes.length)throw Error('Incomplete mesh data');
  // Permanent return behind the millimetre seams of the two existing window-wall corners.
  const joinery=new T.MeshBasicMaterial({color:0x88775f});
  for(const side of [-1,1]){
    const corner=new T.Mesh(new T.BoxGeometry(.075,2.64,.065),joinery);
    corner.position.set(2.126*side,1.32,-2.708);scene.add(corner);
  }
  const glass=new T.Mesh(new T.PlaneGeometry(1.78,2.08),new T.MeshBasicMaterial({color:0xcedce0,opacity:.036,transparent:true,depthWrite:false}));
  glass.position.set(-.12,1.14,-2.699);scene.add(glass);
  renderer.debug.onShaderError=(gl,p,v,f)=>{stats.errors.push(gl.getProgramInfoLog(p),gl.getShaderInfoLog(v),gl.getShaderInfoLog(f));diagnostic()};
  await renderer.compileAsync(scene,camera);
  if(stats.errors.length)throw Error('Shader setup failed');
}
function preset(){
  const [p,t,lens,,ar]=shots[keys[selected]];
  const f=v3(t).sub(v3(p)).normalize();yaw=Math.atan2(-f.x,-f.z);pitch=Math.asin(f.y);
  camera.position.set(...p);baseFov=360/Math.PI*Math.atan(18/lens/ar);
  resize();
}
function resize(){
  transform();if(!live||!loaded)return;
  const w=$('stage').clientWidth,h=$('stage').clientHeight;
  renderer.setSize(w,h,false);camera.aspect=w/h;
  camera.fov=clamp(360/Math.PI*Math.atan(Math.tan(baseFov*Math.PI/360)*Math.max(1,Math.min(1.7,shots[keys[selected]][4]/camera.aspect))),22,85);
  camera.updateProjectionMatrix();draw();
}
function draw(){dirty=true;if(!raf)raf=requestAnimationFrame(tick)}
function safe(x,z){
  const r=.137;
  return Math.abs(x)<1.96&&z>-2.32&&z<3.31&&!barriers.some(b=>x>b.minX-r&&x<b.maxX+r&&z>b.minZ-r&&z<b.maxZ+r);
}
function tick(now){
  const dt=Math.min(.052,(now-lastTick)*.001||.016);lastTick=now;raf=0;
  if(!live||!loaded)return;
  if(held.size){
    const f=Number(held.has('w'))-Number(held.has('s')),s=Number(held.has('d'))-Number(held.has('a'));
    const speed=dt*.96/Math.max(1,Math.hypot(f,s));
    let p=camera.position;
    const x=p.x+(-Math.sin(yaw)*f+Math.cos(yaw)*s)*speed,z=p.z+(-Math.cos(yaw)*f-Math.sin(yaw)*s)*speed;
    if(safe(x,p.z))p.x=x;
    if(safe(p.x,z))p.z=z;
    p.y+=Math.min(1,dt*4)*(1.62-p.y);
    dirty=true;
  }
  if(dirty){
    camera.rotation.set(pitch,yaw,0,'YXZ');renderer.render(scene,camera);stats.frames++;dirty=false;diagnostic();
  }
  if(held.size)draw();
}
cv.onpointerdown=e=>{$('hint').hidden=true;cv.setPointerCapture(e.pointerId);touch={x:e.clientX,y:e.clientY,a:yaw,b:pitch}};
cv.onpointermove=e=>{
  if(!touch||!live)return;
  const speed=.0039*Math.min(1,camera.fov/50);yaw=touch.a-(e.clientX-touch.x)*speed;
  pitch=clamp(touch.b-(e.clientY-touch.y)*speed,-1.5,1.49);draw();
};
cv.onpointerup=cv.onpointercancel=()=>touch=null;
cv.onwheel=e=>{e.preventDefault();camera.fov=clamp(camera.fov+e.deltaY*.035,20,88);camera.updateProjectionMatrix();draw()};
const move={arrowleft:'a',arrowright:'d',arrowup:'w',arrowdown:'s',w:'w',a:'a',s:'s',d:'d'};
window.addEventListener('keydown',e=>{
  const k=e.key.toLowerCase();
  if(k==='escape'){
    if(document.body.classList.contains('immersive'))$('expand').click();
    else if(live)mode(false);else fit();
    return;
  }
  if(e.metaKey||e.ctrlKey||e.altKey)return;
  if(!live&&['arrowleft','arrowright'].includes(k)){e.preventDefault();select(selected+(k==='arrowleft'?-1:1))}
  if(live&&move[k]){e.preventDefault();$('hint').hidden=true;held.add(move[k]);draw()}
  if(/^[1-6]$/.test(k))select(Number(k)-1);
});
window.addEventListener('keyup',e=>held.delete(move[e.key.toLowerCase()]));
window.addEventListener('blur',()=>{held.clear();touch=null});
for(const b of document.querySelectorAll('[data-go]')){
  b.onpointerdown=e=>{e.preventDefault();b.setPointerCapture(e.pointerId);held.add(b.dataset.go);b.classList.add('pressed');draw()};
  b.onpointercancel=b.onlostpointercapture=b.onpointerup=()=>{held.delete(b.dataset.go);b.classList.remove('pressed')};
}
new ResizeObserver(resize).observe($('stage'));
select(0);
