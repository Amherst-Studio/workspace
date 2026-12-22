import {clamp,dist,miles,short,route,roadWidth} from './geo.js'
import {district} from './places.js'
export const $=id=>document.getElementById(id)
function path(c,p){
  c.beginPath();c.moveTo(p[0],p[1])
  for(let k=2;k<p.length;k+=2)c.lineTo(p[k],p[k+1])
}
export function maps(geo,stops,player,state,travel,mode){
  const mini=$('mini').getContext('2d'),chart=$('chart').getContext('2d')
  const view={x:0,z:0,s:.1}
  let selected,preview=[],marks=[],drag=null,scale=1
  const streets=new Map()
  for(const [name,t,p] of geo.roads){
    if(!name||t<0||streets.has(name))continue
    const k=Math.floor(p.length/4)*2
    streets.set(name,{name,x:p[k],z:p[k+1]})
  }
  function pin(c,x,y,r,color,n){
    c.beginPath();c.arc(x,y,r,0,2*Math.PI)
    c.fillStyle=color;c.fill();c.strokeStyle='#101829';c.lineWidth=2;c.stroke()
    if(n){c.fillStyle='#172132';c.font='800 12px barlow';c.textAlign='center';c.textBaseline='middle';c.fillText(n,x,y)}
  }
  function render(small){
    const c=small?mini:chart
    const w=small?204:innerWidth,h=small?204:innerHeight
    const {x,z}=small?player:view
    const s=small?.278:view.s,rot=small?-player.h:0
    const ox=w/2,oy=h/2
    c.setTransform(small?2:scale,0,0,small?2:scale,0,0)
    c.fillStyle=small?'#203139':'#1b323c';c.fillRect(0,0,w,h)
    c.save();c.translate(ox,oy);c.rotate(rot);c.scale(s,s);c.translate(-x,-z)
    const radius=Math.ceil(Math.hypot(w,h)*.5/s)
    const roads=new Set(),areas=new Set(),homes=new Set()
    if(radius>3800){for(const a of geo.areas)areas.add(a);for(const a of geo.roads)roads.add(a)}
    else{
      for(let i=Math.floor((x-radius)/144);i<=Math.floor((x+radius)/144);i++){
        for(let j=Math.floor((z-radius)/144);j<=Math.floor((z+radius)/144);j++){
          const cell=geo.cell(i,j)
          for(const a of cell.areas)areas.add(a)
          for(const r of cell.roads)roads.add(r)
          if(s>.18)for(const b of cell.homes)homes.add(b)
        }
      }
    }
    for(const [kind,p] of areas){
      c.fillStyle=kind==='lake'?'#386e8b':kind==='lot'?'#3d4852':kind==='sand'?'#997c5c':'#304c46';path(c,p);c.fill()
    }
    c.fillStyle='#445157'
    for(const [u,v,b,d,angle,,,p] of homes){
      if(p.length){path(c,p);c.fill()}
      else {c.save();c.translate(u,v);c.rotate(angle);c.fillRect(-b/2,-d/2,b,d);c.restore()}
    }
    c.lineCap='round';c.lineJoin='round'
    for(const [name,t,p] of roads){
      if(t<0||(!small&&s<.046&&t<1))continue
      path(c,p);c.lineWidth=Math.max(roadWidth(t)*s,t>1?small?4.3:2.3:t===1?small?3.6:1.5:1)/s
      c.strokeStyle=t<1?'#617076':t>1?'#bcc4bf':'#9ca9ab';c.stroke()
    }
    const points=small?state.path:preview
    if(points.length){
      c.beginPath();c.moveTo(points[0].x,points[0].z)
      for(const p of points)c.lineTo(p.x,p.z)
      c.strokeStyle='#443336';c.lineWidth=7/s;c.stroke();c.strokeStyle='#ffba60';c.lineWidth=4.25/s;c.stroke()
    }
    c.restore()
    function screen(p){
      const u=(p.x-x)*s,v=(p.z-z)*s
      return [ox+u*Math.cos(rot)-v*Math.sin(rot),oy+u*Math.sin(rot)+v*Math.cos(rot)]
    }
    if(!small){
      c.textAlign='center';c.textBaseline='middle';c.lineWidth=3;c.strokeStyle='#172637';c.fillStyle='#e0e5dc'
      const taken=[]
      function caption(text,x,y){
        if(x<0||y<0||x>w||y>h||taken.some(([u,v])=>Math.abs(x-u)<108&&Math.abs(y-v)<27))return
        taken.push([x,y]);c.strokeText(text,x,y);c.fillText(text,x,y)
      }
      if(s>.115){
        c.font='600 13px barlow'
        const used=new Set()
        for(const [name,t,p] of roads){
          if(t<1||!name||used.has(name))continue
          used.add(name)
          const k=Math.floor(p.length/4)*2
          caption(short(name),...screen({x:p[k],z:p[k+1]}))
        }
      }else{
        c.font='800 15px barlow'
        for(const [name,x,z] of [['AMHERST',-300,2700],['NORTH AMHERST',-740,-3770],['HADLEY',-5630,4930],['PELHAM',8170,-220],['QUABBIN',16000,2600],['SOUTH AMHERST',-750,6680],['BELCHERTOWN',9600,10600]])caption(name,...screen({x,z}))
      }
    }
    const focus=small?state.target:selected
    if(!small)marks=[]
    for(const p of stops){
      if(focus===p)continue
      const [a,b]=screen(p)
      pin(c,a,b,small?4:12,state.seen.has(p.id)?'#77e9ce':'#fef1d8',small?null:p.id+1)
      if(!small)marks.push({p,a,b})
    }
    if(focus){
      const [a,b]=screen(focus)
      pin(c,a,b,small?7:15,'#ffb45b',small?null:focus.id==null?'•':focus.id+1)
    }
    c.save();c.translate(...screen(player));c.rotate(player.h+rot)
    c.lineWidth=2.7;c.strokeStyle='#151f2a';c.fillStyle='#61fbd9';c.lineJoin='round'
    path(c,[0,-13,-9,10,0,5,9,10]);c.closePath();c.fill();c.stroke();c.restore()
    if(small){
      const u=102+Math.sin(rot)*87,v=102-Math.cos(rot)*87
      pin(c,u,v,10,'#fff3d7','N')
    }
  }
  function list(){
    const filter=$('search').value.toLowerCase().trim()
    const options=stops.filter(p=>(p.name+' '+p.area).toLowerCase().includes(filter))
    if(filter)for(const [name,p] of streets){
      if(name.toLowerCase().includes(filter)&&!options.some(q=>q.name===name)&&options.length<45)options.push(p)
    }
    $('places').replaceChildren()
    for(const p of options){
      const button=document.createElement('button'),badge=document.createElement('span')
      const seen=state.seen.has(p.id)
      button.className=(seen?'seen ':'')+(selected?.name===p.name?'selected':'')
      badge.textContent=p.id==null?'↗':seen?'✓':p.id+1
      button.append(badge,p.name)
      button.onclick=()=>select(p.id==null?custom(p.x,p.z,p.name):p)
      $('places').append(button)
    }
    if(!options.length)$('places').textContent='No matching streets or places.'
    $('collected').textContent=state.seen.size+' / '+stops.length+' visited'
  }
  function custom(x,z,name=''){
    const n=geo.snap(x,z,name)
    return {...n,name:n.name||name||'Map pin',area:district(n.x,n.z),note:'A stop on your own route.'}
  }
  function select(p){
    selected=p
    preview=route(geo.snap(player.x,player.z),p)
    const length=preview.reduce((sum,n,i)=>sum+(i?dist(n,preview[i-1]):0),0)
    $('tripArea').textContent=p.area+'  ·  '+miles(length)
    $('tripName').textContent=p.name;$('tripNote').textContent=p.note
    $('clearRoute').hidden=!state.target
    if(p.id===undefined||length<60){
      view.s=.5;view.x=p.x;view.z=p.z
    }else{
      const xx=preview.map(n=>n.x),zz=preview.map(n=>n.z),left=Math.min(...xx),top=Math.min(...zz)
      const w=Math.max(...xx)-left,h=Math.max(...zz)-top
      const side=innerWidth<=570?0:innerWidth<=800?240:350
      const bottom=innerWidth<=570?innerHeight*.67:innerHeight<530?90:190
      view.s=clamp(Math.min((innerWidth-side-120)/(w+180),(innerHeight-bottom-68)/(h+180)),.009,.51)
      view.x=left+w/2-(side-48)/(2*view.s);view.z=top+h/2+bottom/(2*view.s)
    }
    if(p.id==null||length<60){view.x-=(innerWidth>800?150:0)/view.s;view.z+=(innerWidth<570?innerHeight*.32:0)/view.s}
    list();render(false)
  }
  function zoom(mult,x=innerWidth/2,y=innerHeight/2){
    const newS=clamp(view.s*mult,.009,2.5)
    view.x+=(x-innerWidth/2)*(1/view.s-1/newS);view.z+=(y-innerHeight/2)*(1/view.s-1/newS)
    view.s=newS;render(false)
  }
  function resize(){
    scale=Math.min(devicePixelRatio,2)
    chart.canvas.width=innerWidth*scale;chart.canvas.height=innerHeight*scale
    if(state.mode==='map')render(false)
  }
  $('chart').onpointerdown=e=>{drag={x:e.clientX,y:e.clientY,u:view.x,v:view.z};e.target.setPointerCapture(e.pointerId)}
  $('chart').onpointermove=e=>{
    if(!drag)return
    view.x=clamp(drag.u+(drag.x-e.clientX)/view.s,-10600,21100)
    view.z=clamp(drag.v+(drag.y-e.clientY)/view.s,-8600,13400);render(false)
  }
  $('chart').onpointercancel=()=>drag=null
  $('chart').onpointerup=e=>{
    const x=e.clientX,y=e.clientY
    if(drag&&Math.hypot(x-drag.x,y-drag.y)<5){
      const mark=marks.find(({a,b})=>Math.hypot(a-x,b-y)<16)
      select(mark?.p??custom(view.x+(x-innerWidth/2)/view.s,view.z+(y-innerHeight/2)/view.s))
    }
    drag=null
  }
  $('chart').onwheel=e=>{e.preventDefault();zoom(Math.exp(-e.deltaY*.002),e.clientX,e.clientY)}
  $('plus').onclick=()=>zoom(1.6);$('minus').onclick=()=>zoom(1/1.6)
  $('locate').onclick=()=>{view.s=.34;view.x=player.x;view.z=player.z+(innerWidth<=570?innerHeight*.32/view.s:0);render(false)}
  $('search').oninput=list
  $('closemap').onclick=()=>mode('play')
  $('go').onclick=()=>{state.target=selected;state.path=preview;mode('play')}
  $('ride').onclick=()=>{state.target=selected;state.path=preview;mode('play');state.beginRide()}
  $('clearRoute').onclick=()=>{state.target=null;state.path=[];mode('play')}
  $('jump').onclick=()=>{state.target=null;state.path=[];travel(selected);mode('play')}
  return {resize,mini:()=>render(true),open(){
    $('search').value='';resize();select(state.target||stops[1])
    $('places').querySelector('.selected')?.scrollIntoView({block:'nearest'})
  }}
}
