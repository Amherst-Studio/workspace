import * as T from 'three'
import {random,clamp} from './geo.js'

const colors=new Map()
function rgb(c){
  if(!colors.has(c))colors.set(c,new T.Color(c))
  return colors.get(c)
}
const ico=new T.IcosahedronGeometry(1,0).attributes.position.array
const sphere=new T.IcosahedronGeometry(1,1).attributes.position.array
export const matte=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide})
matte.shadowSide=T.DoubleSide
// Combine the fixed parts of a neighborhood into a single vertex-colored mesh.
export class Model {
  constructor(){this.pos=[];this.col=[];this.frame()}
  frame(x=0,y=0,z=0,r=0){this.x=x;this.y=y;this.z=z;this.c=Math.cos(r);this.s=Math.sin(r);return this}
  point(x,y,z){return [this.x+x*this.c-z*this.s,this.y+y,this.z+x*this.s+z*this.c]}
  vert(x,y,z,c,f=1){
    this.pos.push(this.x+x*this.c-z*this.s,this.y+y,this.z+x*this.s+z*this.c)
    this.col.push(c.r*f,c.g*f,c.b*f)
  }
  tri(a,b,c,color){const m=rgb(color);this.vert(...a,m);this.vert(...b,m);this.vert(...c,m)}
  quad(a,b,c,d,color){this.tri(a,b,c,color);this.tri(c,d,a,color)}
  box(x,y,z,w,h,d,color){
    const a=x-w/2,b=x+w/2,l=z-d/2,r=z+d/2,u=y+h/2,v=y-h/2
    this.quad([a,u,l],[a,u,r],[b,u,r],[b,u,l],color)
    this.quad([a,v,r],[a,v,l],[b,v,l],[b,v,r],color)
    this.quad([a,v,l],[a,v,r],[a,u,r],[a,u,l],color)
    this.quad([b,v,r],[b,v,l],[b,u,l],[b,u,r],color)
    this.quad([a,v,r],[b,v,r],[b,u,r],[a,u,r],color)
    this.quad([b,v,l],[a,v,l],[a,u,l],[b,u,l],color)
  }
  rod(a,b,r,s,color,steps=6){
    const v=new T.Vector3(...b).sub(new T.Vector3(...a)).normalize()
    const u=new T.Vector3(Math.abs(v.x)<.9?1:0,Math.abs(v.x)<.9?0:1,0).cross(v).normalize()
    const w=v.clone().cross(u)
    let last,prev
    for(let i=0;i<=steps;i++){
      const ang=i*Math.PI*2/steps
      const dir=u.clone().multiplyScalar(Math.cos(ang)).addScaledVector(w,Math.sin(ang)).toArray()
      const A=a.map((q,k)=>q+dir[k]*r),B=b.map((q,k)=>q+dir[k]*s)
      if(i){this.tri(last,A,B,color);if(s)this.tri(last,B,prev,color)}
      last=A;prev=B
    }
  }
  ball(x,y,z,w,h,d,color,round=false,rand=null){
    const vs=round?sphere:ico,c=rgb(color)
    let f
    for(let i=0;i<vs.length;i+=3){
      if(i%9===0)f=rand?.83+.3*rand():1
      this.vert(x+vs[i]*w,y+vs[i+1]*h,z+vs[i+2]*d,c,f*(.87+vs[i+1]*.13))
    }
  }
  finish(material=matte){
    const g=new T.BufferGeometry()
    g.setAttribute('position',new T.Float32BufferAttribute(this.pos,3))
    g.setAttribute('color',new T.Float32BufferAttribute(this.col,3))
    g.computeVertexNormals()
    const m=new T.Mesh(g,material);m.castShadow=m.receiveShadow=true
    return m
  }
}
export function label(text,w,h,bg='#234836',color='#fff5cf',pixels=512){
  const el=document.createElement('canvas');el.width=pixels;el.height=Math.round(pixels*h/w)
  const ctx=el.getContext('2d')
  ctx.fillStyle=bg;ctx.fillRect(0,0,el.width,el.height)
  ctx.strokeStyle=color;ctx.lineWidth=el.height*.028;ctx.strokeRect(5,5,el.width-10,el.height-10)
  ctx.fillStyle=color;ctx.font='bold '+Math.round(el.height*.56)+'px Arial';ctx.textAlign='center';ctx.textBaseline='middle'
  ctx.fillText(text,el.width/2,el.height*.54,el.width*.9)
  const map=new T.CanvasTexture(el);map.colorSpace=T.SRGBColorSpace;map.anisotropy=4
  const mesh=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map,side:T.DoubleSide}))
  mesh.userData={text,w,h,bg,color}
  return mesh
}
export function vehicle(paint='#df332b'){
  const car=new T.Group(),body=new Model()
  const black='#191b27',glass='#243544',metal='#c3c6b9',trim='#343341'
  // Cross sections run from the nose to the tail, with flared shoulders and a tapered greenhouse.
  function shell(rows,color){
    let prev
    for(const [z,w,y0,y1,tw] of rows){
      const p=[[-w*.94,y0,z],[-w,y0+.12,z],[-w,y1-.095,z],[-tw,y1,z],[tw,y1,z],[w,y1-.095,z],[w,y0+.12,z],[w*.94,y0,z]]
      if(prev)for(let i=0;i<p.length;i++)body.quad(prev[i],prev[(i+1)%8],p[(i+1)%8],p[i],color)
      else for(let i=1;i<p.length-1;i++)body.tri(p[0],p[i],p[i+1],color)
      prev=p
    }
    for(let i=1;i<prev.length-1;i++)body.tri(prev[0],prev[i+1],prev[i],color)
  }
  shell([[-2.34,.87,.22,.64,.77],[-2.06,.98,.19,.79,.86],[-1.45,1.01,.19,.87,.86],[-.84,.965,.19,.86,.86],[.66,.973,.19,.87,.86],[1.37,1.04,.19,.93,.92],[2.13,1,.21,.9,.91],[2.25,.94,.24,.85,.89]],paint)
  shell([[-.97,.855,.78,.92,.78],[-.22,.767,.8,1.39,.68],[.66,.76,.81,1.38,.68],[1.47,.873,.82,.97,.8]],glass)
  body.box(0,1.386,.225,1.41,.055,.94,paint)
  for(const s of [-1,1]){
    body.rod([.87*s,.88,-1.01],[.71*s,1.392,-.23],.047,.044,paint)
    body.rod([.87*s,.91,1.53],[.71*s,1.393,.66],.12,.055,paint)
    body.rod([.8*s,.86,.42],[.731*s,1.37,.38],.052,.046,black)
    body.box(s*.953,.604,.12,.052,.038,3.7,trim)
    body.box(s*.984,.223,.05,.065,.103,2.07,black)
    body.box(s*.977,.752,.435,.035,.045,.24,metal)
    body.box(s*.947,.963,-.6,.28,.108,.154,paint)
    body.box(s*.971,.955,-.516,.199,.066,.022,glass)
    body.box(s*.64,.686,-2.315,.45,.075,.097,'#ffe4b3')
    body.box(s*.643,.69,2.257,.552,.194,.045,black)
    body.box(s*.622,.685,2.287,.464,.12,.025,'#950c15')
    body.box(s*.835,.687,2.288,.096,.12,.025,'#ff7428')
    body.box(s*.594,.687,2.304,.376,.049,.012,'#ff4532')
    body.box(s*.657,.267,2.25,.244,.131,.138,metal)
    body.box(s*.657,.267,2.322,.194,.077,.008,black)
    body.box(s*.7,.958,2.075,.064,.166,.16,black)
    body.box(s*.939,1.063,2.045,.034,.141,.29,paint)
    body.box(s*.771,.914,1.72,.017,.022,.43,trim)
  }
  body.box(0,1.052,2.062,1.87,.073,.25,paint)
  body.box(0,.55,2.25,1.88,.052,.105,black)
  body.box(0,.216,2.15,1.82,.093,.14,black)
  body.box(0,.667,2.263,.708,.2,.041,trim)
  for(let i=0;i<5;i++)body.box(0,1.337-i*.068,.76+i*.13,1.366+i*.04,.026,.072,trim)
  body.box(0,.328,-2.342,1.72,.17,.036,black)
  const enamel=new T.MeshPhongMaterial({vertexColors:true,side:T.DoubleSide,shininess:22,specular:0x53423a})
  enamel.onBeforeCompile=shader=>{
    shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',`
      float fresnel=pow(1.-max(dot(normal,normalize(vViewPosition)),0.),2.8);
      outgoingLight+=vec3(.64,.31,.19)*fresnel*.46;
      if(diffuseColor.b>diffuseColor.r*1.8)outgoingLight+=vec3(.25,.21,.24)*smoothstep(.4,.87,normal.y);
      #include <opaque_fragment>`)
  }
  body.box(0,.412,2.27,1.75,.11,.06,'#a52223')
  body.box(0,.26,2.229,1.74,.118,.094,black)
  body.box(0,.811,2.259,1.77,.012,.035,'#ff7a4a')
  body.box(0,.9,2.05,1.54,.014,.06,'#f75939')
  for(const s of [-1,1]){
    body.box(s*.802,.765,2.288,.097,.02,.031,'#ffc67b')
    body.box(s*.59,.598,2.288,.588,.024,.016,'#c5a489')
    for(let i=0;i<4;i++)body.box(s*(.455+i*.089),.681,2.315,.013,.115,.012,black)
  }
  car.add(body.finish(enamel))
  const plate=label('AMHERST',.477,.164,'#fff3ce','#992a37',256)
  plate.position.set(0,.676,2.29);car.add(plate)
  const brakes=new T.Group()
  for(const s of [-1,1]){
    const led=new T.Mesh(new T.BoxGeometry(.403,.085,.009),new T.MeshBasicMaterial({color:0xff3430}))
    led.position.set(.593*s,.688,2.319);brakes.add(led)
  }
  car.add(brakes);car.userData.brakes=brakes
  const wheels=[]
  for(const s of [-1,1])for(const z of [-1.464,1.405]){
    const wheel=new T.Group()
    function ring(r,w,offset,color){
      const m=new T.Mesh(new T.CylinderGeometry(r,r,w,24),new T.MeshStandardMaterial({color,roughness:.54,metalness:.25}))
      m.rotation.z=Math.PI/2;m.position.x=s*offset;m.castShadow=true;wheel.add(m)
    }
    ring(.361,.273,0,'#171723');ring(.249,.282,.007,metal);ring(.211,.29,.012,black)
    const hub=new Model()
    for(let i=0;i<7;i++)hub.rod([s*.166,0,0],[s*.162,Math.cos(i*.898)*.21,Math.sin(i*.898)*.21],.035,.022,metal)
    wheel.add(hub.finish());ring(.069,.085,.145,trim)
    wheel.position.set(.904*s,.36,z);wheels.push(wheel);car.add(wheel)
  }
  car.userData.wheels=wheels
  // Soft contact patch under the chassis.
  const canvas=document.createElement('canvas');canvas.width=canvas.height=64
  const ctx=canvas.getContext('2d'),grad=ctx.createRadialGradient(32,32,9,32,32,32)
  grad.addColorStop(0,'#120b18dc');grad.addColorStop(1,'#120b1800')
  ctx.fillStyle=grad;ctx.fillRect(0,0,64,64)
  const shade=new T.Mesh(new T.PlaneGeometry(4.2,7.6),new T.MeshBasicMaterial({map:new T.CanvasTexture(canvas),transparent:true,depthWrite:false}))
  shade.rotation.x=-Math.PI/2;shade.position.y=.062;car.add(shade)
  return car
}
export function walker(){
  const p=new T.Group(),m=new Model()
  m.box(0,1.134,0,.46,.64,.29,'#cc4728')
  m.ball(0,1.43,.086,.26,.13,.185,'#ab3427')
  m.box(0,1.19,.205,.33,.463,.2,'#25364d')
  m.box(0,1.09,.309,.25,.16,.045,'#886642')
  m.ball(0,1.621,0,.173,.211,.169,'#a56a47',true)
  m.ball(0,1.732,.032,.182,.136,.171,'#30202a',true)
  p.add(m.finish())
  const limbs=[]
  for(const s of [-1,1]){
    for(const arm of [false,true]){
      const l=new Model()
      l.box(0,-.326,0,.158,arm?.61:.8,.176,arm?'#ce4825':'#253050')
      if(arm)l.ball(0,-.656,0,.083,.12,.089,'#af6948')
      else l.box(0,-.765,-.047,.184,.14,.31,'#e6dac1')
      const o=l.finish();o.position.set(s*(arm?.298:.127),arm?1.366:.833,0)
      limbs.push(o);p.add(o)
    }
  }
  p.userData.limbs=limbs;return p
}
