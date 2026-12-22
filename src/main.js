import * as T from 'three'
import {clamp,dist,geography,heading,inside,miles,mix,roadWidth,route,topography,wrap,unpack} from './geo.js'
import {vehicle,walker} from './models.js'
import {landscape} from './scenery.js'
import {atmosphere} from './sky.js'
import {maps,$} from './atlas.js'
import {places,district} from './places.js'
import {radio} from './audio.js'

async function launch(){
  const bytes=unpack($('data').textContent)
  const {map,elevation}=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).json()
  const geo=geography(map),ground=topography(elevation),stops=places(geo)
  const scene=new T.Scene(),camera=new T.PerspectiveCamera(58,1,.075,1200)
  const renderer=new T.WebGLRenderer({canvas:$('view'),antialias:true,powerPreference:'high-performance',preserveDrawingBuffer:true})
  renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap
  const sky=atmosphere(scene),world=landscape(scene,geo,ground)
  const car=vehicle(),person=walker()
  scene.add(car,person)
  const player={x:0,z:0,h:0,speed:0,walk:false}
  let seen=[]
  try{seen=JSON.parse(localStorage.getItem('amherst.visits')||'[]')}catch{}
  const state={mode:'play',path:[],target:stops[1],seen:new Set(seen),beginRide}
  const keys=new Set()
  const key=(...codes)=>codes.some(c=>keys.has(c))
  let parked,steer=0,camH=0,look=0,pitch=.278,drag=null,angle=0,day=false,auto=false,zoom=1
  let clock=0,last=0,checkAt=0,routeAt=0,lastRoad='',msgTimer,ride=[],steps=0,started=false
  const atlas=maps(geo,stops,player,state,travel,mode)
  const sound=radio(notify)
  function notify(text,big=''){
    clearTimeout(msgTimer)
    $('message').textContent=text
    if(big){const b=document.createElement('b');b.textContent=big;$('message').append(b)}
    $('message').classList.add('show')
    msgTimer=setTimeout(()=>$('message').classList.remove('show'),2800)
  }
  function resetControls(){
    keys.clear();drag=null
    document.querySelectorAll('.active[data-key]').forEach(el=>el.classList.remove('active'))
  }
  function mode(next){
    resetControls()
    if(next==='play'&&state.mode==='photo'){zoom=1;pitch=.278;look=0}
    if(next==='map')auto=false
    state.mode=next
    for(const [el,name] of [['menu','pause'],['atlas','map'],['hud','play'],['framing','photo'],['shade','play']])$(el).hidden=name!==next
    if(next==='map')atlas.open()
    if(next!=='play')$('message').classList.remove('show')
    routeAt=0;checkAt=0
    if(document.activeElement!==document.body)document.activeElement.blur()
  }
  function travel(p){
    Object.assign(player,{x:p.x,z:p.z,h:p.h,speed:0,walk:false})
    parked=null;steer=0;look=0;camH=p.h;pitch=.278;angle=0;auto=false
    world(p.x,p.z,true);checkAt=routeAt=0
    if(started)notify(p.area,p.name)
    if(p.id!=null)visit(p)
  }
  function visit(p){
    state.seen.add(p.id)
    try{localStorage.setItem('amherst.visits',JSON.stringify([...state.seen]))}catch{}
  }
  function blocked(x,z){
    if(x< -10245||x>20990||z< -8380||z>13085)return true
    const c=geo.local(x,z),q=geo.nearest(x,z)
    if(q&&q.d<roadWidth(q.t)/2-.3)return false
    for(const [u,v,w,d,a,,,p] of c.homes){
      const dx=x-u,dz=z-v
      const margin=player.walk?.2:.9
      if(Math.abs(dx*Math.cos(a)+dz*Math.sin(a))<w/2+margin&&Math.abs(dz*Math.cos(a)-dx*Math.sin(a))<d/2+margin){
        if(!p.length||inside(x,z,p))return true
      }
    }
    return c.areas.some(([k,p])=>k==='lake'&&inside(x,z,p))
  }
  function recover(){
    const n=geo.snap(player.x,player.z)
    travel({...n,h:n.h+(Math.abs(wrap(n.h-player.h))>Math.PI/2?Math.PI:0),area:'Back on the road',name:n.name||'Amherst'})
    mode('play')
  }
  function exitCar(){
    auto=false;player.speed=0
    if(player.walk){
      Object.assign(player,parked);parked=null;player.walk=false
      camH=player.h
    }else{
      parked={...player}
      for(const side of [-1,1]){
        const x=player.x+Math.cos(player.h)*2.14*side,z=player.z+Math.sin(player.h)*2.14*side
        if(!blocked(x,z)){player.x=x;player.z=z;break}
      }
      player.walk=true
    }
    look=0;pitch=.278;angle=0;checkAt=routeAt=0
  }
  function beginRide(){
    if(auto){auto=false;player.speed=0;notify('You’re driving');return}
    if(!state.target){mode('map');return}
    if(player.walk)exitCar()
    const snapped=geo.snap(player.x,player.z)
    ride=route(snapped,state.target)
    if(ride.length<2||dist(player,state.target)<6){notify('Already here');return}
    player.x=snapped.x;player.z=snapped.z;player.speed=0
    auto=true;look=0;routeAt=0
    notify('Ride along · Press G to stop or steer to take over')
  }
  function driveAlong(dt){
    let left=0
    for(let i=0;i<ride.length&&left<80;i++)left+=dist(i?ride[i-1]:player,ride[i])
    let target=Math.min(19,Math.sqrt(10*left))
    if(ride.length>1){
      const here=heading(ride[0].x-player.x,ride[0].z-player.z),next=heading(ride[1].x-ride[0].x,ride[1].z-ride[0].z)
      if(Math.abs(wrap(here-next))>.48)target=Math.min(target,6+dist(player,ride[0])*.47)
    }
    player.speed+=clamp(target-player.speed,-dt*9,dt*5.3)
    let move=player.speed*dt
    while(ride.length){
      const q=ride[0],d=dist(q,player)
      if(d<move+.003){
        player.x=q.x;player.z=q.z;move-=d;ride.shift()
      }else{
        player.x=mix(player.x,q.x,move/d);player.z=mix(player.z,q.z,move/d);break
      }
    }
    if(!ride.length){player.speed=0;auto=false;return}
    let aim=ride[0]
    if(ride.length>1&&dist(player,aim)<4){
      const q=ride[1],f=clamp((4-dist(player,aim))/(dist(aim,q)||1))
      aim={x:mix(aim.x,q.x,f),z:mix(aim.z,q.z,f)}
    }
    player.h+=wrap(heading(aim.x-player.x,aim.z-player.z)-player.h)*(1-Math.exp(-dt*10))
    state.path=[player,...ride]
  }
  function physics(dt){
    const forward=key('KeyW','ArrowUp'),back=key('KeyS','ArrowDown'),turn=+key('KeyD','ArrowRight')-key('KeyA','ArrowLeft')
    const brake=key('Space')
    if(auto&&(forward||back||turn||brake))auto=false
    if(auto){driveAlong(dt);return}
    const walk=player.walk
    const q=geo.nearest(player.x,player.z)
    const off=!q||q.d>roadWidth(q.t)*.5+1
    const accel=+forward- +back
    const max=walk?(key('ShiftLeft','ShiftRight')?6:3.65):off?9:42
    const target=brake?0:accel>0?max:accel<0?-(walk?2.8:9):0
    const drag=brake?23:walk?15:accel===0?3.25+Math.abs(player.speed)*.11:accel*player.speed<0?17:off&&Math.abs(player.speed)>max?9:7.8
    player.speed+=clamp(target-player.speed,-drag*dt,drag*dt)
    steer=mix(steer,turn,1-Math.exp(-dt*10))
    const speed=Math.abs(player.speed)
    player.h+=dt*(walk?turn*2.25:steer*Math.sign(player.speed)*Math.min(speed*.37,1.66)/(1+speed*.04)*(brake?1.55:1))
    if(speed>.001){
      const x=player.x+Math.sin(player.h)*player.speed*dt,z=player.z-Math.cos(player.h)*player.speed*dt
      if(blocked(x,z)){
        player.speed=0
        if(speed>3)notify('Path blocked · R to return to the road')
      }else{player.x=x;player.z=z}
    }
  }
  function placeObject(obj,p,lift=0){
    const {x,z,h}=p
    obj.position.set(x,ground(x,z)+lift,z)
    const dx=Math.sin(h),dz=-Math.cos(h)
    const grade=(a,b)=>Math.atan((ground(x+a,z+b)-ground(x-a,z-b))*.5)
    obj.rotation.set(grade(dx,dz),-h,grade(-dz,dx),'YXZ')
  }
  function draw(dt){
    const {walk,x,z,h,speed}=player
    const y=ground(x,z)
    world(x,z)
    placeObject(car,parked||player,.035)
    car.userData.brakes.visible=!walk&&(key('Space','ArrowDown','KeyS')||Math.abs(speed)<.2)
    person.visible=walk
    if(walk){
      steps+=dt*speed*2.7
      person.position.set(x,y+.025,z);person.rotation.y=-h
      person.userData.limbs.forEach((l,i)=>l.rotation.x=Math.sin(steps)*Math.min(.55,Math.abs(speed)*.18)*[1,-1,-1,1][i])
    }else for(const wheel of car.userData.wheels)wheel.rotation.x-=speed*dt*2.8
    if(!drag&&Math.abs(speed)>1&&state.mode==='play')look*=Math.exp(-dt*2.2)
    camH+=wrap(h-camH)*(1-Math.exp(-dt*(walk?11:6.1)))
    const dir=camH+look+(key('KeyB')?Math.PI:0)
    const near=angle===2&&state.mode!=='photo'
    const radius=(near?.04:walk?4.85:angle===1?11.6:8.05)*zoom
    const elevation=pitch+(angle===1?.13:0)
    const cx=x-Math.sin(dir)*radius*Math.cos(elevation),cz=z+Math.cos(dir)*radius*Math.cos(elevation)
    const cy=near?y+(walk?1.65:1.53):Math.max(ground(cx,cz)+.65,y+(walk?1.35:1.28)+radius*Math.sin(elevation))
    camera.position.set(cx,cy,cz)
    const tilt=near?.045+(pitch-.278):Math.atan2(cy-y-(walk?1.38:1.12),radius*Math.cos(elevation)+5.2)
    camera.rotation.set(-tilt,-dir,0,'YXZ')
    car.visible=walk||!near;person.visible=walk&&!near
    const fov=(innerWidth<innerHeight?71:56)+(walk?0:Math.abs(speed)*.18)
    camera.fov=fov;camera.updateProjectionMatrix()
    sky.update(camera,clock,ground)
    renderer.render(scene,camera)
  }
  function info(){
    const {x,z,h,speed,walk}=player
    const closest=geo.nearest(x,z)
    const named=closest?.name?closest:geo.nearest(x,z,1)
    lastRoad=named?.name||closest?.name||'Off road'
    $('street').textContent=lastRoad;$('district').textContent=district(x,z)
    $('speed').hidden=walk
    $('foot').textContent=walk?'Return to car':'Get out'
    $('toggleWalk').textContent=walk?'Drive':'Walk'
    $('rideLabel').textContent=auto?'Take over':'Ride along'
    const mph=Math.round(Math.abs(speed)*2.237)
    $('number').textContent=mph
    $('gear').textContent=speed<-.1?'R':mph?String(Math.min(5,Math.ceil(mph/17))):'N'
    $('needle').setAttribute('stroke-dasharray',Math.max(1,mph)+' 100')
    for(const p of stops){
      if(dist(player,p)<31&&!state.seen.has(p.id)){
        visit(p);sound.chime();notify(state.seen.size+' of '+stops.length+' places visited',p.name)
      }
    }
    let target=state.target
    if(target){
      if(dist(player,target)<(auto?.7:12)){
        if(auto){auto=false;player.speed=0}
        notify('You’ve arrived',target.name)
        if(target.id!=null)visit(target)
        state.target=target=null;state.path=[]
      }else if(!auto&&clock>=routeAt){
        state.path=route(geo.snap(x,z),target);routeAt=clock+.66
      }
    }
    $('destination').hidden=!target
    if(target){
      $('target').textContent=target.name
      const path=state.path
      let sum=0,aim
      for(let i=0;i<path.length;i++){
        sum+=dist(i?path[i-1]:player,path[i])
        if(!aim&&sum>14)aim=path[i]
      }
      aim??=target
      $('remaining').textContent=(auto?'Riding · ':'')+miles(sum||dist(player,target))
      $('direction').style.transform='rotate('+(heading(aim.x-x,aim.z-z)-h)+'rad)'
    }
    atlas.mini()
  }
  function resize(){
    renderer.setPixelRatio(Math.min(1.65,devicePixelRatio))
    renderer.setSize(innerWidth,innerHeight,false)
    camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix()
    atlas.resize()
  }
  function light(){
    day=!day;sky.mode(day);$('light').textContent=day?'Golden hour':'Midday light'
    mode('play')
  }
  function postcard(){
    draw(0)
    const canvas=document.createElement('canvas'),source=$('view')
    canvas.width=source.width;canvas.height=source.height
    const ctx=canvas.getContext('2d'),w=canvas.width,hh=canvas.height,unit=Math.min(w,hh)
    ctx.drawImage(source,0,0);ctx.fillStyle='#fff3d9'
    ctx.lineWidth=unit*.034;ctx.strokeStyle='#fff3d9';ctx.strokeRect(0,0,w,hh)
    ctx.shadowColor='#131123';ctx.shadowBlur=unit*.015;ctx.font=unit*.085+'px yellowtail'
    ctx.fillText('Amherst',unit*.055,hh-unit*.102)
    ctx.font='800 '+unit*.024+'px barlow';ctx.fillText(lastRoad.toUpperCase()+'   •   MASSACHUSETTS',unit*.066,hh-unit*.052,w-unit*.14)
    const a=document.createElement('a');a.href=canvas.toDataURL('image/jpeg',.95);a.download='Amherst - '+lastRoad+'.jpg';a.click()
  }
  const actions={KeyF:exitCar,KeyV:sound.cycle,KeyR:recover,KeyP:()=>mode('photo'),KeyM:()=>mode('map'),Escape:()=>mode('pause'),KeyG:beginRide,KeyC:()=>{angle=(angle+1)%3;look=0;pitch=.278},KeyT:light}
  window.addEventListener('keydown',e=>{
    if(e.metaKey||e.ctrlKey||e.altKey||e.repeat)return
    if(e.code==='Escape'&&state.mode!=='play'){mode('play');return}
    if(e.target.tagName==='INPUT')return
    if(state.mode!=='play'){
      if(state.mode==='photo'&&e.code==='KeyP'||state.mode==='map'&&e.code==='KeyM')mode('play')
      return
    }
    if(e.code==='Space'||e.code.startsWith('Arrow'))e.preventDefault()
    if(actions[e.code])actions[e.code]()
    else keys.add(e.code)
  })
  window.addEventListener('keyup',e=>keys.delete(e.code))
  window.addEventListener('blur',resetControls)
  document.addEventListener('visibilitychange',()=>{
    resetControls();last=0
    if(document.hidden){sound.update(0,false,false);if(state.mode==='play'&&(auto||Math.abs(player.speed)>1))mode('pause')}
  })
  for(const b of document.querySelectorAll('[data-key]')){
    b.onpointerdown=e=>{b.setPointerCapture(e.pointerId);b.classList.add('active');keys.add(b.dataset.key)}
    b.onpointerup=b.onpointercancel=b.onlostpointercapture=()=>{keys.delete(b.dataset.key);b.classList.remove('active')}
  }
  $('view').onpointerdown=e=>{$('view').setPointerCapture(e.pointerId);drag={x:e.clientX,y:e.clientY,h:look,v:pitch}}
  $('view').onpointermove=e=>{
    if(!drag)return
    look=drag.h-(e.clientX-drag.x)*.007
    pitch=clamp(drag.v+(e.clientY-drag.y)*.004,-.12,1.36)
  }
  $('view').onpointerup=$('view').onpointercancel=()=>drag=null
  $('view').onwheel=e=>{if(state.mode==='photo')zoom=clamp(zoom*Math.exp(e.deltaY*.0014),.32,3.1)}
  $('toggleWalk').onclick=exitCar
  $('photo').onclick=actions.KeyP;$('pause').onclick=actions.Escape
  $('openmap').onclick=$('radar').onclick=$('destination').onclick=actions.KeyM
  $('recover').onclick=recover;$('light').onclick=light;$('save').onclick=postcard
  $('resume').onclick=$('closePhoto').onclick=()=>mode('play')
  $('controls').innerHTML=[['Drive or walk','W A S D / Arrows'],['Handbrake · Run','Space · Shift'],['Get out or return to car','F'],['Map · Ride along','M · G'],['Look around · Rear view','Drag · B'],['Camera · Photo mode','C · P'],['Engine / Radio / Mute','V'],['Light · Return to road','T · R']].map(([a,b])=>'<div>'+a+'<b>'+b+'</b></div>').join('')
  for(let i=0;i<=36;i++){
    const theta=-2.145+i/36*4.29,point=r=>[89+Math.sin(theta)*r,90-Math.cos(theta)*r]
    const line=document.createElementNS('http://www.w3.org/2000/svg','path')
    line.setAttribute('d','M'+point(71)+' L'+point(i%4===0?60:66))
    line.setAttribute('stroke',i>28?'#ff8665':'#fffa');line.setAttribute('stroke-width',i%4===0?'2.4':'1.3')
    $('ticks').append(line)
  }
  window.addEventListener('resize',resize)
  resize();travel(stops[0]);started=true
  function animate(now){
    const dt=last?Math.min((now-last)/1000,.085):0
    last=now
    if(state.mode==='play'){
      clock+=dt
      const n=Math.max(1,Math.ceil(dt/.016))
      for(let i=0;i<n;i++)physics(dt/n)
      if(clock>=checkAt){info();checkAt=clock+.082}
    }
    sound.update(player.speed,player.walk,state.mode==='play')
    if(state.mode==='play'||state.mode==='photo')draw(state.mode==='play'?dt:0)
    requestAnimationFrame(animate)
  }
  animate(performance.now());$('loading').hidden=true
}
launch().catch(e=>{console.error(e);$('progress').textContent='Unable to load the drive. Open this file in Chrome with hardware acceleration enabled.'})
