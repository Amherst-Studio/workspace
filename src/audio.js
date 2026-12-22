import {$} from './atlas.js'
export function radio(notify){
  let ac,engine,gain,master,mode=0,beat=0,timer
  function note(fq,length,vol,type,offset=0){
    const o=ac.createOscillator(),g=ac.createGain(),t=ac.currentTime+offset
    o.type=type;o.frequency.value=fq;g.gain.setValueAtTime(0,t)
    g.gain.linearRampToValueAtTime(vol,t+.025);g.gain.exponentialRampToValueAtTime(.0001,t+length)
    o.connect(g);g.connect(master);o.start(t);o.stop(t+length+.03)
  }
  function music(){
    if(mode!==2||document.hidden)return
    const chord=[[50,57,60,64],[45,52,55,59],[48,55,59,62],[43,50,54,57]][(beat>>3)%4]
    const hz=n=>440*2**((n-69)/12)
    if(beat%8===0)chord.forEach((v,i)=>note(hz(v),3.2,.036,'sine',i*.046))
    if(beat%4===0)note(hz(chord[0]-12),1.3,.09,'triangle')
    if(beat%2)note(hz(chord[[2,1,3,2,1,2,0,3][(beat>>1)%8]]+12),.77,.019,'sine')
    beat++
  }
  function cycle(){
    if(!ac){
      ac=new AudioContext()
      master=ac.createGain();master.connect(ac.destination)
      engine=ac.createOscillator();gain=ac.createGain()
      const filter=ac.createBiquadFilter();filter.frequency.value=180
      engine.type='sawtooth';engine.connect(filter);filter.connect(gain);gain.connect(master);engine.start()
      gain.gain.value=.025;engine.frequency.value=38
      timer=setInterval(music,345)
    }
    mode=(mode+1)%3
    $('sound').innerHTML='<svg><use href="#'+['muteIcon','audioIcon','musicIcon'][mode]+'"/></svg>'
    master.gain.setTargetAtTime(mode?.85:0,ac.currentTime,.04)
    if(mode)ac.resume()
    notify(['Sound off','Engine on · Press V for music','Valley Radio · Long Way Home'][mode])
  }
  $('sound').onclick=cycle
  return {cycle,update(speed,walk,playing){
    if(!ac)return
    master.gain.setTargetAtTime(playing&&mode&&!document.hidden?.85:0,ac.currentTime,.04)
    engine.frequency.setTargetAtTime(37+Math.abs(speed)*2.7,ac.currentTime,.09)
    gain.gain.setTargetAtTime(walk?0:.026+Math.abs(speed)*.0013,ac.currentTime,.07)
  },chime(){if(mode){note(523,.42,.07,'sine');note(784,.7,.07,'sine',.13)}}}
}
