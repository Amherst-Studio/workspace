import {landmarks} from './landmarks.js'
import * as T from 'three'
import {Model,label,matte} from './models.js'
import {random,roadWidth,short,mix,size,inside,clamp} from './geo.js'

const leaves=['#d54f26','#e67e25','#e9ac30','#ad3930','#f09521','#c23a23','#cf7023','#89922f','#747d34','#ea5925','#ffb32e']
const plaster=['#d7cdaf','#6b97a4','#d2a16b','#dee3cf','#a4b6a5','#b66a51','#a0a9b2','#eaca89']
const dark='#303444',cream='#fff2ce'
const pick=(r,list)=>list[Math.floor(r()*list.length)]
const polygon=(ctx,p)=>{
  ctx.beginPath();ctx.moveTo(p[0],p[1])
  for(let k=2;k<p.length;k+=2)ctx.lineTo(p[k],p[k+1])
}
function sign(group,text,x,y,z,rotation,w=3,h=.56,bg){
  const s=label(text,w,h,bg)
  s.position.set(x,y,z);s.rotation.y=-rotation;group.add(s)
}
export function tree(m,r,x,y,z,h,pine,detail){
  m.frame(x,y,z,r()*6.28)
  const w=h*(.18+r()*.105)
  const trunk=pick(r,['#563d36','#4b3633','#694533'])
  m.rod([0,-.5,0],[0,h*.63,0],h*.023,h*.009,trunk,6)
  if(pine){
    for(let j=0;j<4;j++)m.rod([0,h*(.22+j*.145),0],[0,h*(.67+j*.133),0],w*(1-j*.17),0,['#23453a','#2d5843','#35664a','#487752'][j],9)
    return
  }
  const c=pick(r,leaves)
  m.ball(0,.764*h,0,w*1.13,.29*h,w,c,detail,r)
  for(let j=0;j<5;j++){
    const u=Math.cos(j*2.4)*w*.73,v=Math.sin(j*2.4)*w*.73,cy=h*(.53+r()*.23)
    if(j%2===0)m.rod([0,h*.32,0],[u,cy,v],h*.011,.035,trunk,4)
    m.ball(u,cy,v,w*.76,h*(.16+r()*.09),w*.77,c,false,r)
  }
}
export function house(m,b,g,ground,r,hedges=true){
  const [x,z,width,depth,rot,levels,id]=b
  const w=width/2,d=depth/2,h=(levels||((width<11||r()>.64)?1:2))*2.72+.53
  const color=id==='Homestead'?'#f1b951':id==='175'?'#c8d6cb':pick(r,plaster),trim=pick(r,['#274044','#713e3b','#36425a'])
  const roof=pick(r,['#49404a','#45434a','#55505a','#6b554b']),peak=h+clamp(d*.7,1.65,4.1)
  m.frame(x,ground(x,z),z,b.facing??rot)
  m.box(0,-.75,0,width+.07,2,depth+.07,'#8c877e')
  m.box(0,h/2,0,width,h,depth,color)
  for(const s of [-1,1]){
    m.tri([s*w,h,-d],[s*w,h,d],[s*w,peak,0],color)
    const a=w+.36,l=(d+.42)*s
    m.quad([-a,h-.13,l],[a,h-.13,l],[a,peak+.14,0],[-a,peak+.14,0],roof)
    m.box(0,h-.12,l,width+.73,.2,.15,cream)
    for(const t of [-1,1]){
      m.rod([a*t,h-.13,l],[a*t,peak+.14,0],.119,.12,cream,4)
      m.box(w*t,h*.5,d*s,.175,h,.18,cream)
    }
    const n=Math.max(3,Math.floor(width/3.65)|1)
    for(let j=0;j<n;j++){
      const u=(j+.5)*width/n-w
      for(let k=0;k<(h>5?2:1);k++){
        const y=k*2.72+1.95
        if(!k&&Math.abs(u)<.05){
          m.box(0,1.39,(d+.014)*s,1.46,2.57,.14,cream)
          m.box(0,1.3,(d+.104)*s,1.16,2.42,.092,trim)
          m.box(0,1.97,(d+.164)*s,.8,.72,.02,'#f2c489')
          continue
        }
        m.box(u,y,d*s,1.53,1.65,.15,cream)
        m.box(u,y,(d+.09)*s,1.3,1.42,.061,r()>.8?'#ffc675':'#42536a')
        m.box(u,y,(d+.126)*s,.067,1.49,.05,cream)
        m.box(u,y,(d+.126)*s,1.3,.072,.05,cream)
        for(const t of [-1,1])m.box(u+t*.94,y,d*s,.357,1.59,.14,trim)
      }
    }
    for(const t of [-1,1]) {
      m.box(w*s,1.9,t*d*.55,.14,1.7,1.42,cream)
      m.box((w+.079)*s,1.9,t*d*.55,.058,1.49,1.19,'#445970')
    }
    m.box(s*w,h+.78,0,.15,.82,.82,cream)
    m.box(s*(w+.09),h+.78,0,.08,.64,.64,dark)
  }
  m.box(-w*.62,peak-.68,-.81,1.16,3.7,1.04,'#935041')
  m.box(-w*.62,peak+1.1,-.81,1.31,.25,1.19,'#652f29')
  if(b.stoop){
    m.box(0,.084,d+.18,2.02,.27,.57,'#8a8179')
    m.box(0,.251,d+.14,2.08,.114,.54,'#b5aba0')
    m.box(0,2.88,d+.16,2.42,.14,.61,cream)
    m.box(0,2.976,d+.183,2.51,.09,.68,roof)
    for(const s of [-1,1])m.rod([s*.94,2.36,d+.05],[s*.94,2.82,d+.405],.053,.053,cream,5)
    return
  }
  m.box(0,2.92,d+.87,4.55,.26,2.27,roof)
  m.box(0,.05,d+.95,4.61,.53,2.24,'#ac9a83')
  for(const s of [-1,1]){
    m.box(1.92*s,1.51,d+1.81,.2,2.75,.2,cream)
    if(hedges)for(let j=0;j<4;j++)m.ball((2.75+j*.96)*s,.59,d+.9,1.19,.67+r()*.72,1.05,pick(r,['#4f652e','#596c2d','#354d2d']))
  }
  // Mailbox at the road-facing end of the front walk.
  if(b.drive){
    const [ex,ez]=b.drive
    const u=ex-2.38*Math.cos(b.facing),v=ez-2.38*Math.sin(b.facing)
    m.frame(u,ground(u,v),v,b.facing)
    m.box(0,.56,0,.15,1.23,.15,'#bd9669')
    m.box(0,1.19,0,.48,.35,.59,trim)
    m.box(.253,1.36,0,.045,.3,.07,'#e13828')
    m.box(.255,1.49,.05,.045,.11,.2,'#e13828')
    if(id&&id!=='Homestead')sign(g,id,u,ground(u,v)+1.18,v,b.facing,.43,.185,trim),g.children.at(-1).position.add(new T.Vector3(-Math.sin(b.facing)*.3,0,Math.cos(b.facing)*.3))
  }
}
export function building(m,b,g,ground,r,schoolBase=null){
  const [x,z,w,d,angle,levels,name,p]=b
  const library=name.includes('Du Bois Library'),school=name.includes('School')||Math.hypot(x-156,z-300)<3||Math.hypot(x-176,z-1024)<4
  const wildwood=schoolBase && x===156.4 && z===299.5
  const h=library?7:Math.min(42,(levels||(school?2:w>30?3:2))*3.58+.4)
  const shade=school?'#be7656':name==='Dickinson Homestead'?'#e6ba63':pick(r,['#af6650','#bc7b58','#9f5746','#ba9880','#9b5948','#e3c8a0'])
  let base=ground(x,z)
  if(school)base=schoolBase?schoolBase(x,z):base+1.12
  const pts=[]
  m.frame(0,base,0)
  for(let i=0;i<p.length;i+=2){
    const u=p[i],v=p[i+1],a=p[(i+2)%p.length],c=p[(i+3)%p.length]
    pts.push(new T.Vector2(u,v))
    const len=Math.hypot(u-a,v-c),n=Math.floor(len/3.3)
    m.quad([u,-5,v],[u,h,v],[a,h,c],[a,-5,c],shade)
    if(wildwood)continue // The Mac model has continuous window bays and its own entry.
    m.frame((a+u)/2,base,(v+c)/2,Math.atan2(c-v,a-u))
    m.box(0,h,0,len+.15,.38,.39,'#d4b895')
    if(school&&len>3){
      m.box(0,h-.38,0,len,.22,.37,'#5e4848')
      m.box(0,.44,0,len,.28,.35,'#947164')
    }
    for(let f=1.92;f<h-1;f+=3.58){
      for(let j=0;j<n;j++){
        const px=(j+.5)*len/n-len/2
        m.box(px,f,0,school?2.75:1.62,1.85,.12,r()>.79?'#ffce84':'#34495b')
        m.box(px,f-.97,0,school?2.92:1.9,.14,.25,'#e3c99e')
        if(school){
          m.box(px,f,0,.09,1.86,.16,'#c9bcaa')
          m.box(px,f+.3,0,2.8,.08,.17,'#bfad96')
        }
      }
    }
    if(school&&len>9){
      m.box(0,2.84,0,5.8,.28,2.95,'#78443d')
      m.box(0,.86,0,3.6,3.48,.41,'#334053')
      for(const t of [-1,0,1])m.box(t*1.63,1,0,.13,3.2,.46,'#ecd8b9')
      for(const t of [-1,1])for(const f of [-1,1])m.box(t*2.4,1.06,f*1.27,.2,3.35,.2,'#e6d5bd')
    }
    if(Math.hypot(x+403,z-1460)<300&&len>5&&!school){
      const cover=pick(r,['#893337','#284b44','#a47242','#30485b'])
      m.box(0,3.18,0,len*.9,.47,2.89,cover)
      m.box(0,1.39,0,1.63,3.12,.38,'#2e3f53')
    }
    m.frame(0,base,0)
  }
  const roof=pts.map(q=>[q.x,h,q.y])
  for(const [a,c,d] of T.ShapeUtils.triangulateShape(pts,[]))m.tri(roof[a],roof[c],roof[d],wildwood?'#c1c1b9':'#61606a')
  m.frame(x,base,z,angle)
  if(library){
    m.box(0,43,0,31,86,30,'#9b513b')
    for(let j=-12;j<=12;j+=4){
      m.box(j,43,0,1,84,30.15,dark);m.box(0,43,j,31.15,84,1,dark)
    }
    m.box(0,86,0,32,1,31,cream)
  }
  if(name.includes('Chapel')||name.includes('Town Hall')){
    const red=name.includes('Town Hall')
    m.box(0,h+4,0,6,15,6,red?'#aa5941':cream)
    m.box(0,h+10,0,6.5,.65,6.5,cream)
    m.rod([0,h+10,0],[0,h+22,0],5.3,0,red?'#4f5249':dark,4)
    for(const s of [-1,1]){
      m.ball(s*3.03,h+7,0,.16,1.84,1.84,cream,true)
      m.box(s*3.19,h+7,0,.08,.14,2.6,dark)
    }
  }
}
const paint={lake:'#3898a7',sand:'#e8c787',lot:'#777177',field:'#83aa52',farm:'#b8a250',park:'#8d9c45'}
export function texture(cell,geo,x,z,r,resolution=768,survey=null,surfaceWidth=roadWidth,trails=null){
  const el=document.createElement('canvas');el.width=el.height=resolution
  const ctx=el.getContext('2d',{willReadFrequently:true})
  const scale=el.width/size
  ctx.scale(scale,scale);ctx.translate(-x,-z)
  ctx.fillStyle='#929b43';ctx.fillRect(x,z,size,size)
  for(let i=0;i<(resolution===768?130:0);i++){
    ctx.fillStyle=r()<.5?'#767e322a':'#cfb74724'
    ctx.beginPath();ctx.arc(x+r()*size,z+r()*size,r()*10,0,Math.PI*2);ctx.fill()
  }
  const a=[...cell.areas].sort((a,b)=>Number(a[0]==='lake')-Number(b[0]==='lake'))
  for(const [k,p] of a){
    polygon(ctx,p);ctx.fillStyle=paint[k];ctx.fill()
    if(k==='lake'){ctx.closePath();ctx.lineWidth=3.5;ctx.strokeStyle='#b3aa68';ctx.stroke()}
    if(k==='field'){ctx.closePath();ctx.lineWidth=.35;ctx.strokeStyle='#e9deac';ctx.stroke()}
  }
  const streets=[...cell.roads].sort((a,b)=>a[1]-b[1])
  ctx.lineCap=ctx.lineJoin='round'
  for(const b of cell.homes){
    const [u,v,w,d,rot,,,,]=b
    if(b[7].length)continue
    if(!b.facing){
      const q=geo.nearest(u,v,0)
      if(!q||q.d>70)continue
      b.facing=rot+((q.x-u)*-Math.sin(rot)+(q.z-v)*Math.cos(rot)<0?Math.PI:0)
      const dx=q.x-u,dz=q.z-v,fac=1-(roadWidth(q.t)/2+1.64)/q.d
      b.drive=[u+dx*fac,v+dz*fac,q.x,q.z]
    }
    if(!b.drive)continue
    if(survey)continue
    ctx.lineWidth=3.45;ctx.strokeStyle='#a69882';ctx.beginPath();ctx.moveTo(u,v);ctx.lineTo(b.drive[2],b.drive[3]);ctx.stroke()
  }
  for(let pass=0;pass<3;pass++)for(const [name,t,p] of streets){
    let w=surfaceWidth(t,name,p)
    if(Array.isArray(w)){
      if(!w.every(n=>n===w[0])){
        if(pass===2)continue
        // Variable-width tangent strips with round joins. Paint a single
        // union so anti-aliasing does not leave seams between segments.
        const radius=k=>w[k/2]/2+(pass===0?.23:0)
        ctx.beginPath()
        for(let k=2;k<p.length;k+=2){
          const x=p[k-2],z=p[k-1],dx=p[k]-x,dz=p[k+1]-z,d=Math.hypot(dx,dz)
          if(!d)continue
          const a=radius(k-2),b=radius(k),u=-dz/d,v=dx/d
          ctx.moveTo(x-u*a,z-v*a);ctx.lineTo(p[k]-u*b,p[k+1]-v*b)
          ctx.lineTo(p[k]+u*b,p[k+1]+v*b);ctx.lineTo(x+u*a,z+v*a);ctx.closePath()
        }
        for(let k=0;k<p.length;k+=2){
          const r=radius(k)
          ctx.moveTo(p[k]+r,p[k+1]);ctx.arc(p[k],p[k+1],r,0,2*Math.PI)
        }
        ctx.fillStyle=pass===0?'#726e5b':'#595665';ctx.fill()
        continue
      }
      w=w[0]
    }
    if(pass===2&&(survey||t<2))continue
    polygon(ctx,p)
    if(pass===0){
      ctx.strokeStyle=t>=1?(survey?'#726e5b':'#c6b39b'):'#a9997c';ctx.lineWidth=w+(t>=1?(survey ? .46 : 1.13):.56);ctx.stroke()
    }else if(pass===1){
      ctx.strokeStyle=t>=0?'#595665':t===-1?'#918079':'#cdb58d';ctx.lineWidth=w;ctx.stroke()
    }else{
      ctx.strokeStyle='#eeb353';ctx.lineWidth=.49;ctx.stroke();ctx.lineWidth=.17;ctx.strokeStyle='#635659';ctx.stroke()
    }
  }
  if(trails){
    for(const [points,w] of [[trails.beach545329497,3.5],[trails.lester154417094,1.58]]){
      ctx.strokeStyle='#c6ad80';ctx.lineWidth=w;ctx.beginPath()
      for(let j=0;j<points.length;j++){
        let [a,b]=points[j]
        if(!j&&w>3){a+=1.54;b-=6.1}
        if(w<2&&Math.abs(a+387.5)<.1)continue
        if(j===0||w<2&&j===4)ctx.moveTo(a,b)
        else ctx.lineTo(a,b)
      }
      ctx.stroke()
    }
  }else if(Math.abs(x+177)<size+50&&Math.abs(z+2863)<size+50){
    ctx.strokeStyle='#d7b97e';ctx.lineWidth=3.7;ctx.beginPath();ctx.moveTo(-177,-2845)
    ctx.bezierCurveTo(-178,-2863,-169,-2867,-180,-2893);ctx.stroke()
  }
  for(const n of cell.crossings){
    if(survey||Math.hypot(n.x+380,n.z-1570)>580)continue
    for(const e of n.edges){
      if(e.t<1)continue
      const a=Math.atan2(e.to.z-n.z,e.to.x-n.x)
      ctx.save();ctx.translate(n.x,n.z);ctx.rotate(a)
      ctx.fillStyle='#f5efdf';const w=roadWidth(e.t)
      for(let k=-w/2+.42;k<w/2-.22;k+=.94)ctx.fillRect(7.3,k,2.42,.45)
      ctx.restore()
    }
  }
  // Paint broken flecks of fallen leaves, concentrated at the curb.
  if(resolution===768)for(const [,t,p] of streets){
    if(t<1)continue
    for(let j=2;j<p.length;j+=2){
      const u=p[j-2],v=p[j-1],dx=p[j]-u,dz=p[j+1]-v,len=Math.hypot(dx,dz)||.01
      if(Math.max(u,p[j])<x-8||Math.min(u,p[j])>x+size+8||Math.max(v,p[j+1])<z-8||Math.min(v,p[j+1])>z+size+8)continue
      for(let k=0;k<len*4;k++){
        const a=r(),b=(r()<.5?-1:1)*(roadWidth(t)*.5-r()**4*3)/len
        ctx.fillStyle=pick(r,['#c86f38','#d3933c','#996042','#f3be64'])
        ctx.fillRect(u+dx*a+dz*b,v+dz*a-dx*b,.13+r()*.18,.12+r()*.1)
      }
    }
  }
  return [el,ctx]
}
function makeChunk(cell,geo,ground){
  const group=new T.Group(),m=new Model()
  const x=cell.i*size,z=cell.j*size,seed=cell.i*937711+cell.j*32133
  const [canvas,ctx]=texture(cell,geo,x,z,random(seed))
  const map=new T.CanvasTexture(canvas);map.colorSpace=T.SRGBColorSpace;map.anisotropy=8
  const geom=new T.PlaneGeometry(size,size,36,36)
  geom.rotateX(-Math.PI/2);geom.translate(x+size/2,0,z+size/2)
  const pos=geom.attributes.position
  for(let k=0;k<pos.count;k++)pos.setY(k,ground(pos.getX(k),pos.getZ(k)))
  geom.computeVertexNormals()
  const mat=new T.MeshLambertMaterial({map})
  mat.onBeforeCompile=shader=>{
    shader.vertexShader='varying vec3 worldP;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nworldP=position;')
    shader.fragmentShader='varying vec3 worldP;uniform sampler2D grain;\n'+shader.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
    vec2 v = worldP.xz;
    float q=texture2D(grain,v/9.).r;float s=texture2D(grain,v/64.).r;
    diffuseColor.rgb *= .78 + q*.28+s*.16;
    if(diffuseColor.b>diffuseColor.r*1.6){
      vec2 ripple=vec2(v.x+v.y*.14,v.y-v.x*.12);
      float r=texture2D(grain,ripple*vec2(.003,.051)).r;
      diffuseColor.rgb *= .89+.22*r;
      diffuseColor.rgb += vec3(.68,.54,.39)*smoothstep(.72,.88,r);
      diffuseColor.rgb += vec3(.19,.06,.06)*smoothstep(25.,120.,distance(cameraPosition,worldP));
    }`)
    shader.uniforms.grain={value:noise}
  }
  const plane=new T.Mesh(geom,mat);plane.receiveShadow=true;group.add(plane)
  landmarks(m,group,cell,ground)
  const r=random(seed+124),inCell=(u,v)=>u>=x&&u<x+size&&v>=z&&v<z+size
  for(const b of cell.homes){
    const [u,v,w,d,rot]=b
    if(!inCell(u,v))continue
    if(!b[7].length)house(m,b,group,ground,r)
    else building(m,b,group,ground,r)
  }
  // A mask keeps trees off roads, playing fields, footprints, and water.
  const mask=document.createElement('canvas');mask.width=mask.height=144
  const c=mask.getContext('2d',{willReadFrequently:true});c.translate(-x,-z)
  c.fillStyle='black';c.strokeStyle='black';c.lineJoin=c.lineCap='round'
  for(const [k,p] of cell.areas){
    polygon(c,p);c.fillStyle=k==='park'?'#888':'#000';c.fill()
  }
  c.fillStyle='black'
  for(const [u,v,w,d,angle,,,p] of cell.homes){
    if(p.length){polygon(c,p);c.fill();c.lineWidth=7;c.stroke()}
    else{c.save();c.translate(u,v);c.rotate(angle);c.fillRect(-w/2-3,-d/2-3,w+6,d+6);c.restore()}
  }
  for(const b of cell.homes)if(b.drive){
    c.beginPath();c.moveTo(b[0],b[1]);c.lineTo(b.drive[2],b.drive[3]);c.lineWidth=7;c.stroke()
  }
  for(const [,t,p] of cell.roads){
    polygon(c,p);c.lineWidth=roadWidth(t)+3.3;c.stroke()
  }
  const data=c.getImageData(0,0,size,size).data
  const nearTown=Math.hypot(x+350,z-1580)<420||Math.hypot(x+1000,z)<820
  const spacing=nearTown?14:cell.homes.length>12?12:10
  for(let a=0;a<size;a+=spacing)for(let b=0;b<size;b+=spacing){
    const i=Math.floor(a+spacing*(.18+r()*.64)),j=Math.floor(b+spacing*(.18+r()*.64))
    if(i>=size||j>=size)continue
    const u=x+i,v=z+j,k=(j*size+i)*4
    if(data[k+3]>0&&(!data[k]||r()>.22))continue
    if(Math.hypot(u-681,v+1073)<29&&Math.hypot(u-681,v+1073)>17)continue
    if(Math.hypot(u+180,v+2830)<62)continue
    if(Math.hypot(u-14402,v-11530)<49||Math.hypot(u-5958,v-1590)<40)continue
    if(Math.hypot(u-155,v-239)<19||Math.hypot(u-168,v-1123)<26||Math.hypot(u-360,v-706)<22)continue
    const pine=r()<.18
    tree(m,r,u,ground(u,v),v,8+r()*10,pine,!pine&&r()>.45)
  }
  const brush=random(seed+2026)
  for(let k=0;k<220;k++){
    const i=Math.floor(brush()*size),j=Math.floor(brush()*size),u=x+i,v=z+j
    if(data[(j*size+i)*4+3]||Math.hypot(u+181,v+2864)<30)continue
    if(Math.hypot(u-14402,v-11530)<49)continue
    m.frame(u,ground(u,v),v,brush()*6.28)
    if(brush()<.24){
      const tint=pick(brush,['#6f792c','#896826','#9b5429','#606923','#787b2c','#889030'])
      for(let a=0;a<3;a++)m.ball(a*.8,.31,0,.94,.4+brush()*.89,.96,tint)
    }else for(let t=0;t<5;t++){
      const a=brush()*1.9
      m.tri([a-.14,-.075,0],[a+.14,-.075,0],[a+brush()*.48,.19+brush()*.42,0],pick(brush,['#a9a83a','#79802d','#b0a447']))
    }
  }
  for(const n of cell.crossings){
    const e=n.edges.find(e=>e.name&&e.t>=1)
    const cross=n.edges.find(a=>a.name&&a.name!==e.name&&a.t>=1)
    const angle=Math.atan2(e.to.z-n.z,e.to.x-n.x)
    const u=n.x+Math.cos(angle)*7-Math.sin(angle)*(roadWidth(e.t)/2+1.2)
    const v=n.z+Math.sin(angle)*7+Math.cos(angle)*(roadWidth(e.t)/2+1.2),h=ground(u,v)
    m.frame(u,h,v)
    m.box(0,1.72,0,.094,3.5,.094,'#9f9883')
    for(const [text,rot,y] of [[e.name,angle,3.44],[cross.name,angle+Math.PI/2,2.85]]){
      for(const s of [0,Math.PI])sign(group,short(text),u-Math.sin(rot+s)*.06,h+y,v+Math.cos(rot+s)*.06,rot+s,3.28,.55)
    }
  }
  group.add(m.finish())
  return group
}
const noise=new T.DataTexture(Uint8Array.from({length:256*256},()=>Math.random()*255),256,256,T.RedFormat)
noise.wrapS=noise.wrapT=T.RepeatWrapping;noise.generateMipmaps=true;noise.magFilter=T.LinearFilter;noise.minFilter=T.LinearMipMapLinearFilter;noise.needsUpdate=true
export function landscape(scene,geo,ground){
  const loaded=new Map()
  let lastX,lastZ,queue=[]
  return (x,z,instant=false)=>{
    const i=Math.floor(x/size),j=Math.floor(z/size)
    if(i!==lastX||j!==lastZ||instant){
      lastX=i;lastZ=j;queue=[]
      for(const [key,g] of loaded){
        if(Math.abs(key.i-i)>2||Math.abs(key.j-j)>2){
          scene.remove(g)
          g.traverse(o=>{if(o.isMesh){o.geometry.dispose();if(o.material!==matte){o.material.map?.dispose();o.material.dispose()}}})
          loaded.delete(key)
        }
      }
      for(let a=i-2;a<=i+2;a++)for(let b=j-2;b<=j+2;b++){
        const c=geo.cell(a,b)
        if(!loaded.has(c))queue.push(c)
      }
      const distance=c=>Math.hypot((c.i+.5)*size-x,(c.j+.5)*size-z)
      queue.sort((a,b)=>distance(a)-distance(b))
    }
    let count=instant?9:1
    while(count--&&queue.length){
      const c=queue.shift(),g=makeChunk(c,geo,ground)
      loaded.set(c,g);scene.add(g)
    }
  }
}
