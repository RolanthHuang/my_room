// Shared physical coordinates for both cameras and all collision tests.
const {sin,cos,abs,hypot,min,max,PI}=Math;
const clamp=(x,a,b)=>min(b,max(a,x));
const angle=x=>Math.atan2(sin(x),cos(x));
const limits={minX:-2.095,maxX:2.095,minZ:-4.535,maxZ:3.477};
export const headHeight=1.62;
// Blend over one stride at the raised sliding track.
export function floorHeight(x,z){
  if(x< -1.35&&z>2.57)return .013;
  if(z> -2.36)return 0;
  const sill=clamp(1-abs(z+2.707)/.347,0,1);
  return .099*sill*sill*(3-2*sill)-.027*clamp((-z-2.707)/.28,0,1)
}
export function navigation(blocks) {
  const height={'書桌':.81,'床':1.16,'椅子':.9,'打開的冰箱門':1.25,'冰箱':1.5,'茶幾':.51,'電視前三層木架':1.51,'衣帽架底座':1.81};
  const obstacles=blocks.map(b=>({...b,h:height[b.name]??(b.name?2.35:.79)}));
  obstacles.push(
    // Open right sliding door, closed left leaves, curtain stacks and the service balcony.
    {minX:-2.3,maxX:-.071,minZ:-2.831,maxZ:-2.561,h:2.65},
    {minX:.749,maxX:2.3,minZ:-2.831,maxZ:-2.561,h:2.65},
    {minX:-2.3,maxX:-1.733,minZ:-4.7,maxZ:-2.715,h:2.65},
    {minX:1.598,maxX:2.3,minZ:-4.7,maxZ:-2.715,h:2.65},
    {minX:-1.726,maxX:-1.096,minZ:-4.386,maxZ:-3.743,h:1.0},
    {minX:-.180,maxX:1.38,minZ:-4.295,maxZ:-3.66,h:1.27},
    {minX:1.37,maxX:1.75,minZ:.96,maxZ:1.234,h:1.13},
    {minX:-2.13,maxX:-1.99,minZ:-1.47,maxZ:-.53,h:1.87},
    {minX:.1,maxX:.96,minZ:3.215,maxZ:3.48,h:.085},
    {minX:-1.823,maxX:-1.57,minZ:2.01,maxZ:2.39,h:1.31},
    {minX:1.43,maxX:2.13,minZ:1.86,maxZ:3.06,h:2.14},
    {minX:-1.765,maxX:-1.377,minZ:3.055,maxZ:3.41,h:.11}
  );
  const radius=.233;
  function clear(x,z,r=radius,y=0){
    if(x<limits.minX+r||x>limits.maxX-r||z<limits.minZ+r||z>limits.maxZ-r||y>2.292)return false;
    for(const b of obstacles){
      if(y>b.h+r)continue;
      const dx=x-clamp(x,b.minX,b.maxX),dz=z-clamp(z,b.minZ,b.maxZ);
      if(dx*dx+dz*dz<r*r)return false
    }
    return true
  }
  function stand(x,z){
    if(clear(x,z))return {x,z};
    // A close-up may be shot closer to furniture than a standing visitor can fit.
    for(let r=.01;r<.85;r+=.01)for(let i=0;i<32;i++){
      let a=i*PI/16,xx=x+r*sin(a),zz=z+r*cos(a);
      if(clear(xx,zz))return {x:xx,z:zz}
    }
    return {x:-.4,z:1.4}
  }
  function move(p,dx,dz){
    const n=max(1,Math.ceil(hypot(dx,dz)/.023));
    for(let i=0;i<n;i++){
      if(clear(p.x+dx/n,p.z))p.x+=dx/n;
      if(clear(p.x,p.z+dz/n))p.z+=dz/n;
    }
  }
  function cast(p,az,d,shoulder,up){
    const result={x:p.x,y:1.285,z:p.z};
    const dx=d*sin(az)+shoulder*cos(az),dz=d*cos(az)-shoulder*sin(az);
    const n=Math.ceil(hypot(dx,dz,up)/.026);
    for(let i=1;i<=n;i++){
      const u=i/n,x=p.x+dx*u,z=p.z+dz*u,y=1.285+up*u;
      if(!clear(x,z,.091,y))break;
      result.x=x;result.z=z;result.y=y
    }
    result.reach=hypot(result.x-p.x,result.z-p.z);return result
  }
  function follow(p,yaw,pitch,distance,aspect){
    const d=distance*clamp(1.47/aspect,.95,1.17),boom=clamp(.23-pitch*1.26,-.265,.9);
    const shoulder=.34*clamp(aspect/1.42,.45,1);
    let c=cast(p,yaw,d,shoulder,boom);
    // Raise the lens in a confined corner. Shortening the boom alone would put it inside the head.
    if(c.reach<1.1)c=cast(p,yaw,d,shoulder,boom+(.93-boom)*clamp((1.1-c.reach)*1.6,0,1));
    if(c.reach<1.08){
      // Pull up just above the shoulder if a wall leaves no room behind the visitor.
      // Re-test the full sight line from the torso, including a raised boom over low furniture.
      const lift=clamp((1.12-c.reach)/.7,0,1);
      const rise=.745+(boom-.45)*.35+.23*lift;
      const next=cast(p,yaw,Math.max(.12,c.reach-.027),shoulder*.67,Math.min(.986,rise));
      c=next;
    }
    if(Math.hypot(c.reach,c.y-1.68)<.377){
      // If a pillar cuts the return obliquely, keep the lens above the visitor's crown.
      c=cast(p,yaw,.109,.036,.934)
    }
    return c
  }
  function smooth(p,current,desired,dt){
    if(!current)return desired;
    const a=1-Math.exp(-dt*16),x=current.x+(desired.x-current.x)*a,y=current.y+(desired.y-current.y)*a,z=current.z+(desired.z-current.z)*a;
    const az=Math.atan2(x-p.x,z-p.z),d=hypot(x-p.x,z-p.z);
    if(d<.25||abs(angle(az-Math.atan2(desired.x-p.x,desired.z-p.z)))>1.6)return desired;
    const limited=cast(p,az,d,0,y-1.285);
    return Math.hypot(limited.reach,limited.y-1.68)<.33||limited.reach<.26||limited.reach<d-.035?desired:limited
  }
  return {clear,stand,move,follow,smooth}
}
