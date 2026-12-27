import * as T from 'three';
import {Reflector} from 'three/addons/objects/Reflector.js';

// Sample the furnished scene itself. Probes are captured once, before the visitor and TV overlay.
export function roomOptics(renderer,scene,camera,bindings){
  const hdr=!!renderer.extensions.has('EXT_color_buffer_float');
  const cubes=[];
  for(const position of [[-.36,1.41,-1.24],[-.16,1.43,2.12]]){
    const rt=new T.WebGLCubeRenderTarget(256,{
      type:hdr?T.HalfFloatType:T.UnsignedByteType,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter
    });
    const eye=new T.CubeCamera(.023,115,rt);
    eye.position.set(...position);eye.update(renderer,scene);cubes.push(rt.texture)
  }
  bindings.roomBack.value=cubes[0];bindings.roomFront.value=cubes[1];bindings.reflectRoom.value=true;
  if(hdr){
    const source=Reflector.ReflectorShader;
    const shader={...source,fragmentShader:`
      uniform sampler2D tDiffuse;
      varying vec4 vUv;
      void main(){
        vec2 p=vUv.xy/vUv.w;
        vec2 o=vec2(.0022,.003);
        vec3 light=texture2D(tDiffuse,p).rgb*.36;
        light+=.16*(texture2D(tDiffuse,p+o).rgb+texture2D(tDiffuse,p-o).rgb+texture2D(tDiffuse,p+vec2(o.x,-o.y)).rgb+texture2D(tDiffuse,p+vec2(-o.x,o.y)).rgb);
        gl_FragColor=vec4(vec3(.0045,.0052,.0061)+clamp(light,0.,4.)*vec3(.018,.021,.023),1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`};
    const screen=new Reflector(new T.PlaneGeometry(.856,.499),{textureWidth:512,textureHeight:384,multisample:0,shader,clipBias:.0001});
    screen.rotation.y=Math.PI/2;screen.position.set(-2.0072,1.513,-1);scene.add(screen)
  }
  if(!hdr)return {draw(){renderer.render(scene,camera)},resize(){}};
  // Linear HDR pass with depth-aware contact shading and lens blur before display conversion.
  const rt=new T.WebGLRenderTarget(1,1,{type:T.HalfFloatType,depthTexture:new T.DepthTexture(1,1,T.UnsignedIntType),samples:0});
  const scene2=new T.Scene(),ortho=new T.OrthographicCamera(-1,1,1,-1,0,1);
  const u={radiance:{value:rt.texture},depthMap:{value:rt.depthTexture},pixel:{value:new T.Vector2()},lens:{value:new T.Vector4()},focus:{value:new T.Vector2()}};
  const pass=new T.ShaderMaterial({
    uniforms:u,depthTest:false,depthWrite:false,vertexShader:`
      varying vec2 st;
      void main(){st=uv;gl_Position=vec4(position.xy,0.,1.);}`,
    fragmentShader:`
      uniform sampler2D radiance,depthMap;
      uniform vec2 pixel,focus;
      uniform vec4 lens;
      varying vec2 st;
      float depth(vec2 uv){
        float z=texture2D(depthMap,uv).r;
        return lens.x*lens.y/(lens.y-z*(lens.y-lens.x));
      }
      float nearMask(float z){return smoothstep(.002,.046,z)*(1.-smoothstep(.075,.245,z));}
      void main(){
        vec3 col=texture2D(radiance,st).rgb;
        float d=depth(st);
        float amount=0.;
        vec2 stepAO=pixel*clamp(.027*lens.z/d,1.7,24.);
        vec2 axis=vec2(.39,.114);
        for(int i=0;i<7;i++){
          vec2 delta=stepAO*axis;
          float a=d-depth(st+delta),b=d-depth(st-delta);
          amount+=(nearMask(a)+nearMask(b))*smoothstep(.002,.039,a+b);
          axis=mat2(.374,.927,-.927,.374)*axis*1.19;
        }
        // Edge treatment follows high contrast contours without blurring the fabric pattern.
        vec3 n=texture2D(radiance,st+vec2(0.,pixel.y)).rgb;
        vec3 s=texture2D(radiance,st-vec2(0.,pixel.y)).rgb;
        vec3 e=texture2D(radiance,st+vec2(pixel.x,0.)).rgb;
        vec3 w=texture2D(radiance,st-vec2(pixel.x,0.)).rgb;
        vec3 local=(n+s+w+e)*.25;
        float edge=length(local-col)/(.12+length(col));
        col=mix(col,local,.36*smoothstep(.24,.73,edge));
        col+=clamp((col-local)*.18,vec3(-.025),vec3(.025));
        float coc=min(6.,abs(1.-focus.x/max(.26,d))*focus.y);
        if(coc>.48){
          vec2 v=vec2(.86,.51);
          float sum=1.;
          vec3 c=col;
          for(int i=0;i<12;i++){
            vec2 p=st+v*pixel*coc*sqrt((float(i)+.5)/12.);
            float h=depth(p);
            float k=smoothstep(-.26,-.045,h-d);
            c+=texture2D(radiance,p).rgb*k;
            sum+=k;v=mat2(-.73737,.67549,-.67549,-.73737)*v;
          }
          col=mix(col,c/sum,smoothstep(.48,1.32,coc));
        }
        col*=1.-min(.195,amount*.034);
        vec2 q=st-.5;
        col*=1.016-.118*dot(q,q);
        gl_FragColor=vec4(max(vec3(.00001),col),1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        gl_FragColor.rgb=(gl_FragColor.rgb-.47)*1.113+.47;
        float grain=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
        gl_FragColor.rgb+=(grain-.5)*.005;
      }`
  });
  const quad=new T.Mesh(new T.PlaneGeometry(2,2),pass);quad.frustumCulled=false;scene2.add(quad);
  return {
    resize(w,h){
      const factor=Math.min(1,Math.sqrt(5200000/(w*h)),4200/w,3500/h);
      const tw=Math.max(2,Math.round(w*factor)),th=Math.max(2,Math.round(h*factor));
      rt.setSize(tw,th);u.pixel.value.set(1/tw,1/th)
    },
    draw(distance,aperture){
      u.lens.value.set(camera.near,camera.far,rt.height*.5/Math.tan(camera.fov*Math.PI/360),0);
      u.focus.value.set(distance,aperture*rt.width/1500);
      renderer.setRenderTarget(rt);renderer.render(scene,camera);renderer.setRenderTarget(null);
      renderer.render(scene2,ortho)
    }
  }
}
