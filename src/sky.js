import * as T from 'three'
import {random} from './geo.js'
export function atmosphere(scene){
  const sun=new T.DirectionalLight(0xffd29b,2.32),ambient=new T.HemisphereLight(0xfff4ff,0xffcbbe,1.44)
  sun.castShadow=true;sun.shadow.mapSize.set(2048,2048)
  Object.assign(sun.shadow.camera,{near:.1,far:245,left:-53,right:53,top:53,bottom:-53})
  sun.shadow.normalBias=.045;sun.shadow.bias=-.00028
  scene.add(sun,sun.target,ambient)
  const sky=new T.Mesh(new T.SphereGeometry(950,48,24),new T.ShaderMaterial({
    side:T.BackSide,depthWrite:false,fog:false,
    uniforms:{lightDir:{value:new T.Vector3()},phase:{value:0}},
    vertexShader:`varying vec3 viewDir;
    void main(){viewDir=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader:`varying vec3 viewDir; uniform vec3 lightDir;uniform float phase;
    float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.547);}
    float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
      return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),mix(hash(i+vec2(0.,1.)),hash(i+1.),f.x),f.y);}
    void main(){
      vec3 d=normalize(viewDir);float y=max(0.,d.y);
      float l=max(0.,dot(d,lightDir));
      vec3 horizon=mix(vec3(1.,.73,.52),vec3(.99,.875,.75),phase);
      vec3 high=mix(vec3(.29,.52,.75),vec3(.12,.56,.86),phase);
      vec3 mid=mix(vec3(1.,.63,.55),vec3(.58,.84,.94),phase);
      vec3 col=mix(horizon,mid,smoothstep(0.,.21,y));
      col=mix(col,high,smoothstep(.08,.62,y));
      vec2 p=d.xz/(y+.025)*vec2(1.7,3.1);
      float f=noise(p)*.58+noise(p*2.)*.24+noise(p*5.)*.13+noise(p*15.)*.05;
      col=mix(col,mix(vec3(1.,.775,.66),vec3(1.,.98,.92),phase),smoothstep(.53,.7,f)*smoothstep(.02,.22,y)*.91);
      col+=vec3(1.,.72,.41)*(.24*pow(l,6.)+.42*pow(l,62.)+.38*pow(l,240.));
      col=mix(col,vec3(1.,1.,.92),smoothstep(.9983,.99855,l));
      float a=atan(d.x,d.z);
      for(int i=0;i<3;i++){
        float k=float(i);float ridge=noise(vec2(a*6.,k))*0.062+noise(vec2(a*25.,k))*.013+noise(vec2(a*100.,k))*.004+.037-.025*k;
        col=mix(col,mix(vec3(.69,.53,.59),vec3(.50,.54,.60),phase)+.038*k,step(y,ridge)*.46);
      }
      gl_FragColor=vec4(col,1.);
    }`
  }))
  sky.renderOrder=-2;scene.add(sky)
  scene.fog=new T.FogExp2(0xfab697,.0045)
  const rng=random(656)
  const positions=new Float32Array(180*9),colors=[]
  const palette=[0xe87723,0xd44a21,0xf7b23a,0xeec15a].map(k=>new T.Color(k))
  const leaves=Array.from({length:180},()=>{
    const c=palette[Math.floor(rng()*4)]
    for(let i=0;i<3;i++)colors.push(c.r,c.g,c.b)
    return [rng()*65,rng()*16,rng()*65,rng()*6.28]
  })
  const geometry=new T.BufferGeometry()
  geometry.setAttribute('position',new T.BufferAttribute(positions,3))
  geometry.setAttribute('color',new T.Float32BufferAttribute(colors,3))
  const fall=new T.Mesh(geometry,new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide}))
  fall.frustumCulled=false;scene.add(fall)
  function mode(day){
    sky.material.uniforms.phase.value=+day
    const dir=sky.material.uniforms.lightDir.value
    dir.set(-.69,day?.79:.245,-.72).normalize()
    ambient.color.set(day?0xddefff:0xfff2f9)
    ambient.groundColor.set(day?0xd8d1b5:0xf7c1b7)
    sun.color.set(day?0xfff3dc:0xffd19b)
    scene.fog.color.set(day?0xc2d7df:0xf6b190)
    scene.fog.density=day?.0043:.0046
  }
  mode(false)
  return {mode,update(camera,t,ground){
    const {x,y,z}=camera.position
    sky.position.copy(camera.position)
    const tx=Math.round(x/3)*3,tz=Math.round(z/3)*3
    sun.target.position.set(tx,y-2,tz);sun.position.set(tx-66,y+(sky.material.uniforms.phase.value?99:47),tz-65)
    for(let i=0;i<leaves.length;i++){
      const [a,b,c,ang]=leaves[i],k=i*9,theta=t*2.4+ang
      const u=a+t*.76+Math.sin(theta)+32,v=c+Math.cos(theta*.37)+32
      const xx=u+Math.ceil((x-u-32.5)/65)*65,zz=v+Math.ceil((z-v-32.5)/65)*65
      const yy=ground(xx,zz)+((b-t*.96)%16+16)%16
      const dx=.088*Math.cos(theta),dz=.088*Math.sin(theta)
      positions.set([xx-dx,yy,zz-dz,xx+dx,yy-.03,zz+dz,xx-dz,yy+.093*Math.cos(theta*2),zz+dx],k)
    }
    geometry.attributes.position.needsUpdate=true
  }}
}
