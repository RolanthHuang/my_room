import * as T from 'three';
import {floorHeight} from './walk.mjs';
const {sin,cos,PI,max,min}=Math, tau=PI*2;
const V=(...a)=>new T.Vector3(...a);
function add(parent,object,x=0,y=0,z=0){parent.add(object);object.position.set(x,y,z);return object}
function pivot(parent,...p){return add(parent,new T.Group(),...p)}
function ball(parent,material,p,size,ratio=28){
  const o=add(parent,new T.Mesh(new T.SphereGeometry(1,ratio,ratio*.7|0),material),...p);
  o.scale.set(...size);return o;
}
function welt(parent,m,points,r,loop=false,n=30){
  const curve=new T.CatmullRomCurve3(points.map(p=>V(...p)),loop);
  return add(parent,new T.Mesh(new T.TubeGeometry(curve,n,r,6,loop),m))
}
// Closed cross-sections in metres. Catmull-Rom profiles keep shoulders, cuffs and knees continuous.
function cut(parent,m,rings,wrinkle=0,phase=0,slices=40,rows=rings.length*3){
  const p=[],uv=[],idx=[];
  const profile=new T.CatmullRomCurve3(rings.map(([y,x,z])=>V(x,y,z)),false,'catmullrom',.36);
  const line=new T.CatmullRomCurve3(rings.map(([y,x,z,d=0,a=0])=>V(a,y,d)),false,'catmullrom',.36);
  for(let j=0;j<=rows;j++){
    const t=j/rows,R=profile.getPoint(t),O=line.getPoint(t);
    for(let i=0;i<=slices;i++){
      const a=tau*i/slices,x=cos(a),z=sin(a);
      const f=wrinkle*sin(PI*t)*(.38*sin(7*a+2*t+phase)+.28*sin(11*a-6*t+sin(4*t))+.47*sin(17*t+3*sin(a*3+phase))+.33*sin(35*t+2*cos(2*a+phase)));
      p.push(O.x+(R.x+f)*x,R.y+.35*f,O.z+(R.z+f)*z);uv.push(i/slices*2.4,t*2.1);
      if(i<slices&&j<rows){const a0=j*(slices+1)+i,b0=a0+slices+1;idx.push(a0,b0,a0+1,a0+1,b0,b0+1)}
    }
  }
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(idx);g.computeVertexNormals();
  const normal=g.attributes.normal;
  for(let i=0;i<normal.count;i+=slices+1){
    const v=V().fromBufferAttribute(normal,i).add(V().fromBufferAttribute(normal,i+slices)).normalize();
    normal.setXYZ(i,...v);normal.setXYZ(i+slices,...v)
  }
  return add(parent,new T.Mesh(g,m))
}
function ring(parent,m,y,w,d,z=0,r=.002){
  welt(parent,m,Array.from({length:28},(_,j)=>[w*cos(tau*j/28),y,z+d*sin(tau*j/28)]),r,true,42)
}
function contactShadow(parent,w,h,alpha){
  const m=new T.ShaderMaterial({
    vertexShader:'varying vec2 st;void main(){st=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:'varying vec2 st;uniform float opacity;void main(){float d=dot(st,st);gl_FragColor=vec4(.073,.04,.018,opacity*exp(-3.7*d)*(1.-smoothstep(.56,1.,d)));}',
    uniforms:{opacity:{value:alpha}},transparent:true,depthWrite:false
  });
  const obj=add(parent,new T.Mesh(new T.PlaneGeometry(w,h),m));obj.rotation.x=-PI/2;return obj
}
export function makeWalker(scene,maps){
  const root=pivot(scene);root.name='訪客';root.visible=false;
  const figure=pivot(root),torso=pivot(figure),head=pivot(torso,0,.572,-.016);
  const hemi=add(scene,new T.HemisphereLight(0xfff5e5,0xe5c4a5,1.05));
  const key=add(scene,new T.DirectionalLight(0xfff0df,1.7),-.9,3.5,-2.56);
  const fill=add(scene,new T.DirectionalLight(0xffedd7,.48),1.9,2.5,2.4);
  key.target=torso;fill.target=torso;
  const material=(c,r=.74,metalness=0)=>new T.MeshStandardMaterial({color:c,roughness:r,metalness});
  // Shade the cloth in the occluded folds, under the arms and below the hood.
  function drape(m) {
    m.onBeforeCompile=shader=>{
      shader.vertexShader='varying vec3 drapePoint;\n'+shader.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n drapePoint=position;');
      shader.fragmentShader='varying vec3 drapePoint;\n'+shader.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
        vec3 a=drapePoint;
        float hood=1.-smoothstep(.62,1.19,length((a-vec3(0.,.4,.14))*vec3(6.1,7.7,12.)));
        float arm=smoothstep(.129,.184,abs(a.x))*(1.-smoothstep(.34,.474,a.y));
        float hem=1.-smoothstep(.015,.084,a.y);
        diffuseColor.rgb*=1.-.37*hood-.34*arm-.09*hem;`);
    };
    return m
  }
  const cloth=(c,r=.8,b=.22)=>{
    const m=material(c,r);m.normalMap=maps.clothN.value;m.normalScale.set(b,b);m.side=T.DoubleSide;return m
  };
  const cotton=cloth(0xe3daca),rib=cloth(0xcfbfa9),cuff=cloth(0xe8decb),seam=cloth(0xb5a792),denim=cloth(0x3f4847),stitch=cloth(0x58605b),sock=cloth(0xa69c8a),sole=material(0x665242);
  const skin=material(0xd7976e,.64),blush=material(0xc48360),brow=material(0x412822),hair=material(0x2a201d,.56),lip=material(0x995044),eye=material(0x2b211c),gold=material(0xc19758,.3,.56);
  const streaks=[0x352620,0x251b1a,0x443128,0x2d211d,0x38271e].map(x=>material(x,.5));
  cut(torso,skin,[[.437,.062,.054,0],[.512,.055,.052,-.002],[.597,.047,.051,-.009],[.661,.055,.05,-.012]]);
  cut(torso,denim,[[-.075,.06,.065],[-.059,.131,.093],[.012,.169,.127,.014],[.081,.158,.109,.008],[.14,.142,.103]],.003);
  cut(torso,drape(cotton.clone()),[[.022,.163,.134,.013],[.056,.18,.143,.012],[.09,.182,.15,.015],[.134,.172,.144,.015],[.252,.163,.125,.012],[.342,.179,.138,-.004],[.393,.197,.132,.001],[.443,.206,.112,.008],[.474,.188,.104],[.496,.131,.089],[.511,.068,.071]],.009,1,64,51);
  cut(torso,rib,[[.018,.16,.129,.015],[.025,.172,.138,.017],[.059,.175,.143,.015],[.066,.173,.138,.015]],.002);
  ring(torso,cuff,.026,.173,.138,.017,.002);
  // Folded hood, bound edge and neckline.
  cut(torso,cotton,[[.28,.026,.021,.154],[.316,.096,.041,.141],[.369,.15,.05,.14],[.434,.166,.056,.109],[.497,.127,.076,.07],[.537,.095,.08,.021],[.531,.072,.062,.011]],.009,5,64);
  for(const s of [-1,1]){
    welt(torso,rib,[[0,.292,.175],[s*.088,.319,.185],[s*.147,.395,.156],[s*.138,.469,.115],[s*.101,.509,.027],[s*.053,.507,-.072],[0,.479,-.095]],.008);
    welt(torso,cuff,[[0,.302,.178],[s*.086,.327,.187],[s*.139,.414,.154],[s*.099,.516,.025],[s*.048,.514,-.075],[0,.482,-.102]],.004);
    welt(torso,rib,[[s*.026,.49,-.096],[s*.043,.449,-.108],[s*.04,.385,-.139],[s*.043,.32+s*.013,-.143]],.0031);
    ball(torso,gold,[s*.043,.32+s*.013,-.143],[.004,.012,.004],12);
  }
  welt(torso,seam,[[0,.294,.177],[.002,.355,.19],[0,.393,.193],[0,.46,.157],[0,.513,.128]],.0016);
  cut(head,skin,[[-.008,.014,.032,-.042],[.007,.042,.049,-.04],[.043,.067,.071,-.022],[.085,.078,.09,-.009],[.119,.079,.093,-.004],[.163,.076,.088,0],[.2,.063,.066,0],[.217,.028,.032],[.218,0,0]],0,0,48);
  ball(head,skin,[0,.074,-.097],[.012,.017,.012]);
  ball(head,lip,[0,.043,-.091],[.019,.004,.004]);
  ball(head,hair,[0,.142,.021],[.092,.114,.101]);
  ball(head,hair,[0,.103,.056],[.084,.081,.077]);
  for(const s of [-1,1]){
    ball(head,skin,[s*.077,.076,.001],[.015,.027,.018]);
    ball(head,blush,[s*.083,.076,.001],[.009,.018,.014]);
    ball(head,gold,[s*.084,.055,.001],[.005,.006,.005]);
    ball(head,eye,[s*.032,.09,-.092],[.010,.0045,.004]).rotation.y=-s*.32;
    welt(head,brow,[[s*.014,.108,-.096],[s*.037,.113,-.088],[s*.055,.109,-.073]],.0024);
    welt(head,hair,[[s*.012,.215,-.051],[s*.058,.187,-.068],[s*.076,.142,-.049],[s*.083,.09,-.028],[s*.078,.051,-.022]],.008);
    for(let i=0;i<13;i++){
      const j=i/12;
      welt(head,streaks[i%5],[[s*.016,.23-.06*j,-.048-.033*j],[s*(.048+.022*j),.225-.09*j,-.035],[s*(.078+.012*j),.175-.10*j,.023],[s*.061,.146-.077*j,.093],[s*.02,.155-.048*j,.128]],.0028+.0009*sin(i),false,19)
    }
  }
  // Loose, swept low knot and fine wisps at the nape.
  ball(head,hair,[0,.14,.141],[.068,.064,.058]);
  for(let j=0;j<18;j++){
    const a=tau*j/18;
    welt(head,streaks[j%5],Array.from({length:10},(_,k)=>{
      const b=k*PI/9,ang=a-.6+b*.61,r=.053*sin(b)+.005;
      return [cos(ang)*r,.14+sin(ang)*r,.139+.051*cos(b)]
    }),.0095,false,20);
  }
  for(let i=-6;i<=6;i++){
    const t=i/6;
    welt(head,streaks[(i+6)%5],[[.048*t,.21,-.05],[.054*t,.256-.021*t*t,.022],[.054*t,.228-.02*t*t,.092],[.041*t,.18,.131]],.004)
  }
  const limbs=[];
  for(const s of [-1,1]){
    const arm=pivot(torso,s*.188,.424,.002),elbow=pivot(arm,0,-.279,0),hand=pivot(elbow,0,-.243,-.006);
    cut(arm,cotton,[[-.323,.046,.048],[-.297,.065,.063],[-.258,.069,.072],[-.16,.073,.08],[-.064,.079,.085],[-.005,.075,.084],[.031,.056,.063,.004,-s*.015],[.05,.02,.025,.004,-s*.034]],.005,s);
    cut(elbow,cotton,[[-.237,.038,.041],[-.218,.052,.054],[-.186,.059,.064],[-.101,.062,.067],[-.023,.067,.073],[.032,.055,.057]],.006,2*s);
    cut(elbow,rib,[[-.249,.033,.036],[-.245,.038,.038],[-.208,.044,.047],[-.2,.042,.043]],.002);
    ring(elbow,cuff,-.239,.04,.04);
    ball(hand,skin,[0,-.034,0],[.024,.05,.037]);
    ball(hand,skin,[-s*.012,-.032,-.035],[.014,.033,.014]).rotation.x=.37;
    for(let i=0;i<4;i++)ball(hand,skin,[-s*.005,-.083+.003*i,-.021+i*.015],[.011,.036-.003*i,.009],14).rotation.z=-s*.17;
    const thigh=pivot(figure,s*.091,0,0),shin=pivot(thigh,0,-.424,0),foot=pivot(shin,0,-.423,0);
    cut(thigh,denim,[[-.455,.065,.065],[-.42,.071,.075],[-.336,.074,.079],[-.18,.083,.09],[-.074,.09,.108,.008],[.006,.09,.118,.014],[.062,.081,.107,.011]],.004,s);
    cut(shin,denim,[[-.397,.053,.064],[-.38,.066,.069],[-.325,.067,.074,.007],[-.16,.077,.082,.015],[-.09,.073,.075,.009],[0,.069,.074],[.038,.061,.063]],.005,s);
    ring(shin,stitch,-.379,.067,.07,.002,.0023);
    welt(thigh,stitch,[[s*.087,0,.016],[s*.089,-.116,.011],[s*.076,-.314,0],[s*.071,-.413,.002]],.0015);
    ball(foot,sock,[0,-.016,-.022],[.044,.061,.066]);
    ball(foot,sock,[0,-.034,-.055],[.048,.043,.112]);
    cut(foot,sole,[[-.078,.04,.106,-.057],[-.076,.055,.12,-.057],[-.058,.058,.123,-.057],[-.05,.054,.117,-.057],[-.05,0,0,-.057]]);
    ball(foot,rib,[0,-.033,-.106],[.056,.046,.079]);
    ring(foot,cuff,-.055,.056,.12,-.057,.002);
    limbs.push({s,arm,elbow,thigh,shin,foot,shade:contactShadow(root,.32,.52,.66)})
  }
  const contact=contactShadow(root,1.01,1.18,.39);
  const falloff=contactShadow(root,.78,1.82,.32);
  let stride=0,blend=0;
  function pose(point,heading,spin,distance,dt,active){
    const x=point.x,z=point.z,base=floorHeight(x,z);
    root.position.set(x,base,z);root.rotation.y=heading;
    contact.position.set(0,.001,0);falloff.position.set(-.36*sin(heading),.001,.36*cos(heading));falloff.rotation.z=-heading;
    stride+=distance/1.02;
    blend=active?Math.min(1,blend+dt*7):Math.max(0,blend-dt*6.8);
    const a=tau*stride,up=.91+(-.006*cos(a*2)-.014)*blend;
    figure.position.set(.009*sin(a)*blend,up,0);
    torso.rotation.set(-.041-.026*blend,.096*cos(a)*blend,-.018*sin(a)*blend);
    head.rotation.set(.035,Math.max(-.57,Math.min(.57,spin))-.063*cos(a)*blend,.021);
    for(const {s,arm,elbow,thigh,shin,foot,shade} of limbs){
      const t=(stride+(s>0?.5:0))%1,k=max(0,2*t-1),lift=sin(k*PI)**1.6*blend;
      const step=(t<.5?t*2:1-k*k*(3-2*k))-.5;
      const dz=.51*step*blend+.026*s*(1-blend),dy=up-.078-lift*.11;
      const length=Math.hypot(dz,dy),bend=Math.acos(min(1,length/.847));
      thigh.rotation.x=Math.atan2(-dz,dy)+bend;shin.rotation.x=-2*bend;
      foot.rotation.x=-thigh.rotation.x-shin.rotation.x-.21*lift*cos(k*PI);
      foot.rotation.y=-s*.066;
      arm.rotation.z=s*(.065+.019*blend);
      arm.rotation.x=-.10+.59*step*blend;elbow.rotation.x=.24+.15*lift;
      shade.position.set(s*.091,.0018,dz-.061);shade.material.uniforms.opacity.value=.65-.52*lift;
    }
    key.intensity=1.27+Math.max(0,1.32-z)*.58;hemi.intensity=.94+.51*max(0,1-z*.55);
    return blend>0
  }
  return {root,pose}
}
