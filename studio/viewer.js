import * as T from 'three';
import {makeWalker} from './walker.js';
import {navigation,headHeight,floorHeight} from './walk.mjs';
import {roomOptics} from './optics.js';
const $=id=>document.getElementById(id);
const clamp=T.MathUtils.clamp;
const {shots,still,atlas,groups,barriers}=window.daylight;
const names={window:'午後窗景',all:'房間全景',linen:'床邊織物',mochi:'兩人座',corner:'轉角單人座',detail:'扶手細節',reverse:'窗邊回望',entry:'玄關衣架',desk:'書桌暖光',storage:'衣櫥與床',media:'電視與木架',threshold:'浴室門廊',balcony:'生活陽台',outside:'三樓窗外',street:'對街與巷口'};
const keys=Object.keys(names),photo=$('photo'),cv=$('view'),held=new Set();
const nav=navigation(barriers);
const probes={guest:{value:new T.Vector3(0,0,0)},roomFront:{value:null},roomBack:{value:null},reflectRoom:{value:false}};
let hintTimer,walker,optics,third=false,avatarYaw=0,point,armDistance=2.22,boom=null;
let focus=2,blur=.56,walking=false,requested=0,frameLens=0;
const normalizeAngle=x=>Math.atan2(Math.sin(x),Math.cos(x));
let selected=0,live=false,loaded=false,loading=false,renderer,scene,camera,baseFov,yaw=0,pitch=0;
let zoom=1,pan=[0,0],touch=null,lastTick=0,raf,dirty=false,statusTimer;
const stats={mode:'still',ready:false,frames:0,triangles:0,errors:[]};
function diagnostic(){
  Object.assign(stats,{mode:live?(third?'third':'first'):'still',point,avatarYaw,reach:boom?.reach,shot:keys[selected],ready:loaded,zoom,eye:camera?.position.toArray(),yaw,pitch});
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
  const id=keys[selected];$('name').textContent=names[id];$('counter').textContent=String(selected+1).padStart(2,'0')+' / '+keys.length;
  [...$('film').children].forEach((el,i)=>el.setAttribute('aria-pressed',i===selected));
  const strip=$('film'),item=strip.children[selected];
  if(item.offsetLeft<strip.scrollLeft+4||item.offsetLeft+item.offsetWidth>strip.scrollLeft+strip.clientWidth-4)strip.scrollLeft=item.offsetLeft-(strip.clientWidth-item.offsetWidth)/2;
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
$('stills').onclick=()=>mode(0);$('live').onclick=()=>mode(1);$('third').onclick=()=>mode(2);
$('switch').onclick=()=>mode(third?1:2);
async function mode(value){
  requested=Number(value);
  if(loading)return;
  held.clear();touch=null;
  if(requested&&!loaded){
    loading=true;status('準備室內光影與材質…');
    try{await init();loaded=true}catch(err){loading=false;fail(err);return}
    loading=false;status('');
  }
  const wasLive=live;
  live=!!requested;third=requested===2;boom=null;
  $('frame').hidden=live;cv.hidden=!live;
  ['stills','live','third'].forEach((id,i)=>$(id).setAttribute('aria-pressed',requested===i));
  $('switch').hidden=!live;$('switch').textContent=third?'第一人稱':'第三人稱';
  $('hint').hidden=$('pad').hidden=!live;
  clearTimeout(hintTimer);
  if(live)hintTimer=setTimeout(()=>$('hint').hidden=true,3650);
  fit();
  if(live){
    walker.root.visible=third;
    if(!wasLive)preset();
    else{
      if(third){avatarYaw=yaw}
      resize()
    }
  }
  diagnostic()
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
varying vec3 P,N,L;
varying vec2 U;
uniform vec3 base,guest;
uniform samplerCube roomFront,roomBack;
uniform bool reflectRoom;
vec3 roomSample(vec3 r,float roughness){
 vec3 signR=mix(vec3(-1.),vec3(1.),step(vec3(0.),r));
 vec3 dst=(mix(vec3(-2.116,0.,-2.67),vec3(2.116,2.64,3.49),step(vec3(0.),r))-P)/(signR*max(abs(r),vec3(.0001)));
 vec3 hit=P+r*max(.0,min(min(dst.x,dst.y),dst.z));
 float level=clamp(roughness*6.9,1.,6.7);
 vec3 a=textureLod(roomBack,hit-vec3(-.36,1.41,-1.24),level).rgb;
 vec3 b=textureLod(roomFront,hit-vec3(-.16,1.43,2.12),level).rgb;
 return min(mix(a,b,smoothstep(-.65,1.9,P.z)),vec3(3.55));
}
uniform sampler2D oak,oakN,linen,clothN,walnut,sofa;
uniform float metal,rough,tiling,emission;
uniform int type;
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
 float grain=noise(floor(uv*657.));
 if(type==1||type==2){
   vec3 g=texture2D(oak,uv).rgb;
   diffuse*=mix(vec3(dot(g,vec3(.2126,.7152,.0722))),g,.75)*1.08;
   nn=texture2D(oakN,uv).xyz*2.-1.;
   nn.xy*=type==2?.29:.47;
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
   diffuse*=1.+(grain-.5)*(type==5?.28:.091)*sat(1.-length(fwidth(uv))*118.);
   sheen=.115;
 }
 vec3 a=dFdx(P),b=dFdy(P);
 vec2 du=dFdx(uv),dv=dFdy(uv);
 vec3 tx=cross(b,n),ty=cross(n,a);
 vec3 t=tx*du.x+ty*dv.x,bt=tx*du.y+ty*dv.y;
 float norm=inversesqrt(max(1.e-25,max(dot(t,t),dot(bt,bt))));
 n=normalize(n+norm*(nn.x*t+nn.y*bt));
 vec3 reflected=reflect(-view,n);
 float fres=pow(1.-sat(dot(n,view)),5.);
 vec3 rad=max(L,vec3(.008));float illumination=dot(rad,vec3(.299,.587,.114));
 vec3 F=mix(vec3(.035),diffuse,metal);
 float soft=windowLobe(reflected,rough);
 vec3 ambientSpec=vec3(.87,.926,1.0)*soft*min(2.8,illumination*3.+.21);
 vec3 spec=(F+(1.-F)*fres)*(ambientSpec*(1.-rough*.82)+rad*.24);
 if(P.z> -3.0&&reflectRoom&&(metal>.04||rough<.58||type==2)){
   vec3 env=roomSample(reflected,rough);
   vec3 glossF=F+(1.-F)*fres;
   float damp=1.-rough*.78;
   spec=mix(spec,glossF*(env*damp+.055*rad),metal>.04?.82:.63);
   if(type==2)spec+=env*.022;
 }
 if(type==9){
   float stroke=noise(vec2(floor(P.y*1030.),floor((P.x+P.z)*4.)));
   diffuse*=.975+.046*stroke;
 }
 if(type==2){
   diffuse*=vec3(1.06,.96,.892);
   float gloss=windowLobe(reflected,.57);
   spec+=gloss*vec3(.133,.155,.18)*smoothstep(.045,.55,illumination);
   if(P.y<-.0002||abs(N.y)<.88)spec*=.19;
 }
 vec3 color=diffuse*(rad+emission)*(1.-.48*metal)+spec+rad*sheen*(.14+fres*.85);
 color*=vec3(1.06,1.003,.933);
 if(type==7&&P.x>.71&&P.x<1.23&&P.z>1.077&&P.z<1.63&&P.y<.9){
   vec3 sleeve=vec3(.275,.24,.203)*(.52+.28*max(-n.x,0.)+.40*max(n.y,0.)+.22*max(-n.z,0.));
   color=max(color,(diffuse+.013)*sleeve+spec*.23);
 }
 if(P.x>-1.845&&P.x< -1.807&&P.z>.956&&P.z<1.494&&P.y>1.296&&P.y<1.864){
   color=diffuse*vec3(.356,.303,.227)+min(spec,vec3(.011));
 }
 if(type==10&&P.z> -3.0)color=max(color,base*.083+spec*.73);
 if(type==11)color=base*1.68+spec*.48;
 if(type==13)color=mix(color,base*vec3(.31,.27,.211)*(.66+.27*P.y)+spec*.46,.51);
 if(type==12)color=vec3(.016,.019,.021)+ambientSpec*.31;
 // Fill light for facades, shutters and small parts. The narrow strips in the
 // window grilles are often fully occluded at every baked corner.
 if(P.z< -5.){
    float skySide=.70+.29*n.y+.16*n.z;
    vec3 fill=vec3(.94,1.,1.09)*max(skySide,.22);
    vec3 lit=max(rad,fill*.47);
    float haze=smoothstep(18.,68.,-P.z);
    color=diffuse*(lit+emission)*vec3(1.02,.995,.962)+min(spec,vec3(.085));
    if(type==14){
      float sky=.083+.072*(.5+.5*reflected.y);
      color=mix(color,vec3(.65,.81,.94)*sky,.64);
    }
    color+=vec3(.009,.011,.016)+vec3(.018,.021,.029)*haze;
    color*=.965+.05*noise(floor(P.xy*71.));
 }else if(P.z< -2.84){
    if(type==15)color=mix(color,base*vec3(.57,.665,.69),.48);
    if(type==16)color=max(color,.83*base+.022);
    if(type==7||type==4)color=max(color,diffuse*vec3(.32,.48,.50));
    if(type==17)color*=.874+.192*noise(floor(P.xz*431.));
 }
 // Approximate the moving visitor's occlusion of window light and nearby diffuse bounce.
 if(guest.z>.5&&P.y<1.75&&P.z> -4.62){
    vec2 foot=P.xz-guest.xy;
    float reach=max(0.,1.66-P.y);
    vec2 light=vec2(.428,.904);
    float along=clamp(dot(foot,light),.0,reach*1.97);
    vec2 edge=foot-light*along;
    float sun=exp(-dot(edge,edge)/(.022+.018*along));
    float vicinity=exp(-dot(foot,foot)/.142)*(.56+.39*sat(dot(n.xz,-foot)*2.));
    color*=1.-.23*vicinity-.46*sun*smoothstep(.895,2.25,illumination)*smoothstep(.0,.19,reach);
 }
 gl_FragColor=vec4(max(vec3(0.),color),1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 #ifdef TONE_MAPPING
  gl_FragColor.rgb=(gl_FragColor.rgb-.47)*1.11+.47;
 #endif
}`;
const kinds={ceramic:9,oak:1,shelf:1,tile:2,walnut:3,fabric:4,mochi:5,plaid:6,twill:7,pique:7};
const v3=a=>new T.Vector3(...a);
async function init(){
  renderer=new T.WebGLRenderer({canvas:cv,antialias:true,powerPreference:'high-performance',alpha:false});
  renderer.setPixelRatio(Math.min(Math.max(devicePixelRatio,1.5),2));renderer.toneMapping=T.AgXToneMapping;renderer.toneMappingExposure=1.125;
  scene=new T.Scene();camera=new T.PerspectiveCamera(61,1,.027,115);camera.rotation.order='YXZ';
  const loader=new T.TextureLoader(),maps={};
  await Promise.all(Object.entries(atlas).map(async([key,url])=>{
    const tex=await loader.loadAsync(url);
    if(!key.endsWith('N'))tex.colorSpace=T.SRGBColorSpace;
    tex.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy());tex.wrapS=tex.wrapT=T.RepeatWrapping;
    maps[key]={value:tex};
  }));
  scene.background=new T.Color().setRGB(4.52,6.37,8.28);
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
    for(let i=0;i<p.length;i++){points[i]=p[i]/(g.precision||8000);lights[i]=(2**(rgb[i]/38)-1)/8}
    for(let i=0;i<u.length;i++)tex[i]=u[i]/4096;
    // Separate the coincident plaster and aluminium layers by a 1 mm reveal.
    if(g.name==='陽極鋁框'&&g.precision>5000){
      for(let i=0;i<points.length;i+=3){
        if(points[i+1]>2.18&&points[i+2]<-2.66)points[i+2]+=.001
      }
    }
    // Allow the 2 mm grout to sit proud of the tile after integer quantization.
    if(g.name==='陽台磚縫'){
      for(let i=0;i<points.length;i+=3){
        if(points[i+1]<-.025)points[i+1]+=.0014;
        else if(Math.abs(points[i])>1.59&&points[i+2]>-4.526)points[i]-=.0014*Math.sign(points[i]);
        else if(points[i+2]<-4.53)points[i+2]+=.0012;
      }
    }
    if(g.name==='暖白漆'){
      for(let i=0;i<points.length;i+=3){
        if(points[i+1]>2.196&&points[i+2]<-2.67&&Math.abs(points[i])<2.115){
          const k=Math.min(1,Math.max(0,(points[i+1]-2.195)*10));
          for(let j=0;j<3;j++)lights[i+j]=lights[i+j]*(.28+.72*k)+[.30,.25,.193][j]*(1-k)*.72
        }
      }
    }
    geo.setAttribute('position',new T.BufferAttribute(points,3));
    geo.setAttribute('normal',new T.BufferAttribute(nor,3,true));
    geo.setAttribute('uv',new T.BufferAttribute(tex,2));
    geo.setAttribute('lightField',new T.BufferAttribute(lights,3));
    geo.setIndex(new T.BufferAttribute(faces,1));
    let type=kinds[g.kind]||0;
    if(g.name==='陽台霧面夾膠')type=11;
    if(g.name==='關機螢幕')type=12;
    if(g.name==='玄關烤漆')type=13;
    if(g.metal>.56)type=10;
    if(g.name.startsWith('映天窗玻璃'))type=14;
    if(g.name==='舊扇葉')type=15;
    if(g.name==='陽台磚縫')type=16;
    if(g.name==='止滑磚')type=17;
    const m=new T.ShaderMaterial({vertexShader:vert,fragmentShader:frag,side:T.DoubleSide,uniforms:{
      ...maps,...probes,type:{value:type},base:{value:v3(g.color)},rough:{value:g.rough},metal:{value:g.metal},tiling:{value:g.scale},emission:{value:g.glow}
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
  const glass=new T.Mesh(new T.PlaneGeometry(.84,2.05),new T.MeshBasicMaterial({color:0xcedce0,opacity:.036,transparent:true,depthWrite:false}));
  glass.position.set(-.57,1.14,-2.699);scene.add(glass);
  renderer.debug.onShaderError=(gl,p,v,f)=>{stats.errors.push(gl.getProgramInfoLog(p),gl.getShaderInfoLog(v),gl.getShaderInfoLog(f));diagnostic()};
  await renderer.compileAsync(scene,camera);
  optics=roomOptics(renderer,scene,camera,probes);
  walker=makeWalker(scene,maps);
  await renderer.compileAsync(scene,camera);
  if(stats.errors.length)throw Error('Shader setup failed');
}
function preset(){
  const [p,t,lens,stop,ar]=shots[keys[selected]];
  const f=v3(t).sub(v3(p));focus=f.length();f.normalize();
  blur=clamp(lens*lens/(stop*focus*52),.45,8.5);yaw=Math.atan2(-f.x,-f.z);pitch=Math.asin(f.y);
  point=nav.stand(p[0],p[2]);point.y=p[1];avatarYaw=yaw;boom=null;
  walking=false;armDistance=2.22;frameLens=0;
  baseFov=360/Math.PI*Math.atan(18/lens/ar);
  resize();
}
function updateLens(){
  const ar=shots[keys[selected]][4];
  const outdoors=['street','balcony','outside'].includes(keys[selected]);
  const coverage=outdoors&&!walking?Math.max(.80,ar/camera.aspect):Math.max(1,ar/camera.aspect);
  const f=360/Math.PI*Math.atan(Math.tan(baseFov*Math.PI/360)*Math.min(1.87,coverage));
  camera.fov=third?clamp(61+6*(1.42-camera.aspect),55,76):clamp((walking?Math.max(f,60):f)+frameLens,20,88);
  camera.updateProjectionMatrix()
}
function resize(){
  transform();if(!live||!loaded)return;
  const w=$('stage').clientWidth,h=$('stage').clientHeight;
  if(!w||!h)return;
  const ratio=Math.min(Math.max(devicePixelRatio,1.5),2,Math.sqrt(5300000/(w*h)),4300/w,3700/h);
  if(ratio!==renderer.getPixelRatio())renderer.setPixelRatio(ratio);
  renderer.setSize(w,h,false);camera.aspect=w/h;
  optics.resize(Math.max(1024,cv.width),Math.max(1024/camera.aspect,cv.height));
  updateLens();draw()
}
function draw(){dirty=true;if(!raf)raf=requestAnimationFrame(tick)}
function tick(now){
  const dt=now-lastTick>200?1/60:Math.min(.064,(now-lastTick)*.001||.016);lastTick=now;raf=0;
  if(!live||!loaded)return;
  let more=false,step=0;
  const f=Number(held.has('w'))-Number(held.has('s')),s=Number(held.has('d'))-Number(held.has('a'));
  if(f||s){
    const speed=dt*1.04/Math.hypot(f,s),x=point.x,z=point.z;
    nav.move(point,(-Math.sin(yaw)*f+Math.cos(yaw)*s)*speed,(-Math.cos(yaw)*f-Math.sin(yaw)*s)*speed);
    step=Math.hypot(point.x-x,point.z-z);
    if(!walking){walking=true;frameLens=0;updateLens()}
    if(step>1.e-5)avatarYaw+=normalizeAngle(Math.atan2(x-point.x,z-point.z)-avatarYaw)*(1-Math.exp(-dt*15));
    dirty=true;
  }
  const eyeLevel=headHeight+floorHeight(point.x,point.z);
  if(walking&&Math.abs(point.y-eyeLevel)>.0001){
    point.y+=(eyeLevel-point.y)*(1-Math.exp(-dt*8));more=true
  }
  if(dirty||more){
    if(third){
      const target=nav.follow(point,yaw,pitch,armDistance,camera.aspect);
      boom=nav.smooth(point,boom,target,dt);
      camera.position.set(boom.x,boom.y,boom.z);
      const reach=boom.reach,k=clamp((reach-.42)/1.48,0,1);
      // Look beyond the shoulders at the balcony, especially with the door behind the visitor.
      const outdoor=T.MathUtils.smoothstep(-point.z,2.74,3.025);
      const off=(.198*k+.215*(1-k))*clamp(camera.aspect,.49,1);
      const ahead=.18*k+(.33+.45*clamp((reach-.27)/.38,0,1))*(1-k)**2+outdoor*k*(1-k)*.85+outdoor*(1-k)*.154;
      camera.lookAt(point.x+off*Math.cos(yaw)-ahead*Math.sin(yaw),
        1.04+(1-k)*.203+clamp((pitch+.2)*.55,-.29,.44)*k+outdoor*(.024+.189*k+clamp(pitch*.45,-.32,.29)),
        point.z-off*Math.sin(yaw)-ahead*Math.cos(yaw));
      if(Math.hypot(boom.x-target.x,boom.z-target.z,boom.y-target.y)>.003)more=true;
      if(walker.pose(point,avatarYaw,normalizeAngle(yaw-avatarYaw),step,dt,step>.0001))more=true;
    }else{
      camera.position.set(point.x,point.y,point.z);
      camera.rotation.set(pitch,yaw,0,'YXZ')
    }
    probes.guest.value.set(point.x,point.z,third?1:0);
    optics.draw(third?boom.reach:focus,third||walking?0:blur);
    stats.frames++;dirty=false;diagnostic()
  }
  if(held.size||more)draw()
}
cv.onpointerdown=e=>{$('hint').hidden=true;cv.setPointerCapture(e.pointerId);touch={x:e.clientX,y:e.clientY,a:yaw,b:pitch}};
cv.onpointermove=e=>{
  if(!touch||!live)return;
  const speed=clamp(3.45/cv.clientWidth,.0039,.0095)*Math.min(1,camera.fov/50);yaw=touch.a-(e.clientX-touch.x)*speed;
  pitch=clamp(touch.b-(e.clientY-touch.y)*speed,third?-.95:-1.5,third?.65:1.49);if(!third)blur=.26;draw();
};
cv.onpointerup=cv.onpointercancel=()=>touch=null;
cv.onwheel=e=>{e.preventDefault();if(third)armDistance=clamp(armDistance+e.deltaY*.0034,.86,2.92);else{frameLens=clamp(frameLens+e.deltaY*.035,-baseFov+21,66);updateLens()}draw()};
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
  if(/^[0-9]$/.test(k))select((Number(k)||10)-1);
  if(k==='['||k===']')select(selected+(k==='['?-1:1));
  if(k==='v'&&!e.repeat)mode(third?1:2);
  if(k==='r'&&live)preset();
  if(k==='f'&&!e.repeat)$('expand').click();
});
window.addEventListener('keyup',e=>held.delete(move[e.key.toLowerCase()]));
window.addEventListener('blur',()=>{held.clear();touch=null});
for(const b of document.querySelectorAll('[data-go]')){
  b.onpointerdown=e=>{e.preventDefault();b.setPointerCapture(e.pointerId);held.add(b.dataset.go);b.classList.add('pressed');draw()};
  b.onpointercancel=b.onlostpointercapture=b.onpointerup=()=>{held.delete(b.dataset.go);b.classList.remove('pressed')};
}
new ResizeObserver(resize).observe($('stage'));
select(1);
// Shareable entry points. Manual first/third-person switches always retain world position.
async function fromLink(){
  if(['#balcony','#outside','#street'].includes(location.hash)){
    select(keys.indexOf(location.hash.slice(1)));await mode(1);return
  }
  if(location.hash==='#photo'){select(keys.indexOf('outside'));mode(0);return}
  if(location.hash!=='#third'&&location.hash!=='#first'){mode(0);return}
  await mode(location.hash==='#third'?2:1);
  if(live){
    select(1);point={x:-.427,y:headHeight,z:1.195};yaw=-.111;avatarYaw=yaw;pitch=-.241;
    walking=true;boom=null;updateLens();draw()
  }
}
addEventListener('hashchange',fromLink);
if(location.hash)fromLink()
