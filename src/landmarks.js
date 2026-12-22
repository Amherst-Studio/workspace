import {label} from './models.js'
import {size,random} from './geo.js'

// Roadside scenery is an illustration of each stop, placed with respect to the mapped approaches.
const signs=[
  [651,-1045,-.85,'Cherry Lane',1.35,.25,'#236044',2.55],
  [-183.8,-2851,-.1,'PUFFER’S POND',4.4,.92,'#365640',1.55],
  [165.4,239.5,-2.25,'WILDWOOD ELEMENTARY',3.7,.67,'#295d51',1.39],
  [362.4,699.8,.41,'AMHERST REGIONAL MIDDLE SCHOOL',6.2,1.04,'#713445',1.67],
  [167.3,1113.2,-.23,'AMHERST REGIONAL HIGH SCHOOL',7.4,1.14,'#773141',1.75],
  [-388,1630,-1.42,'AMHERST TOWN COMMON',4.4,.76,'#1c4e47',1.55],
  [57,1552,.06,'EMILY DICKINSON MUSEUM',4.3,.79,'#544644',1.34],
  [-1140,77,1.45,'UMASS AMHERST',4.6,.98,'#8c2f47',1.54],
  [-2680,3513,3.1,'HAMPSHIRE MALL',7.1,1.65,'#334560',3.2],
  [2382,1499,0,'AMETHYST BROOK',4.65,.89,'#395238',1.48],
  [2488,-3450,-1.75,'ATKINS RESERVOIR',4.9,.9,'#3b5541',1.56],
  [5957,1589,3.14,'HAWLEY RESERVOIR',4.9,.9,'#3b5541',1.56],
  [6323,1056,-.98,'HILL RESERVOIR',4.9,.9,'#3b5541',1.56],
  [14394,11541,1.5,'QUABBIN RESERVOIR',4.95,1,'#395238',1.63]
]
function bench(m,x,z,y,a){
  m.frame(x,y,z,a)
  for(const s of [-1,1]){
    m.box(s*.95,.29,0,.1,.72,.54,'#373638')
    m.box(s*.95,.73,-.26,.08,.69,.07,'#373638')
  }
  for(let i=0;i<3;i++){
    m.box(0,.58,-.18+i*.19,2.54,.078,.16,'#a06540')
    m.box(0,.745+i*.14,-.29,2.54,.115,.086,'#a06540')
  }
}
function bus(m,x,z,y,angle){
  m.frame(x,y,z,angle)
  const dark='#262932',yellow='#efa51c'
  m.box(0,1.92,0,9.45,2.52,2.45,yellow)
  m.box(0,3.17,0,9.47,.2,2.33,'#fff4d4')
  m.box(5.31,1.15,0,1.41,1,2.35,yellow)
  m.box(6.02,1.16,0,.06,.52,1.21,dark)
  m.box(4.741,2.35,0,.07,1,2.21,'#3b4959')
  for(const s of [-1,1]){
    for(let i=0;i<10;i++)m.box(i*.925-4.16,2.35,s*1.23,.834,.88,.04,'#324557')
    for(let i=0;i<3;i++)m.box(0,1.24+i*.28,s*1.24,9.5,.088,.047,dark)
    for(const a of [-3.13,4.87]){
      m.ball(a,.61,s*1.17,.63,.64,.26,dark,true)
      m.ball(a,.61,s*1.35,.34,.34,.12,'#aaa99e',true)
    }
  }
}
export function landmarks(m,g,cell,height,customLoop=false,nativeCommon=false){
  const here=(x,z)=>Math.floor(x/size)===cell.i&&Math.floor(z/size)===cell.j
  for(const [x,z,a,text,w,h,color,y] of signs){
    // The browser's introductory name board overlaps the recorded footway.
    // In the Mac game street names are provided by the junction signs and HUD.
    if(!here(x,z)||customLoop&&text==='Cherry Lane')continue
    m.frame(x,height(x,z),z,a)
    for(const s of [-1,1]){
      const post=text==='Cherry Lane'?0:s*w*.39
      m.box(post,y*.5,0,.14,y+.28,.14,'#604631')
      const face=label(text,w,h,color)
      face.position.set(...m.point(0,y,.07*s))
      face.rotation.y=-a+(s===1?0:Math.PI)
      g.add(face)
    }
    m.box(0,y,0,w+.045,h+.04,.125,'#493a31')
  }
  if(here(-178,-2863)){
    const r=random(128)
    for(const x of [-188,-167])bench(m,x,-2862,height(x,-2862),Math.PI)
    for(let i=0;i<19;i++){
      const x=-216+i*4.22,z=-2848-(x+186)*.16
      if(Math.abs(x+177)<5||Math.abs(x+184)<2)continue
      m.frame(x,height(x,z),z,-.15)
      m.box(0,.43,0,.22,1.13,.22,'#665339')
      if(Math.abs(x+177)>9)m.box(2.03,.72,0,4.34,.17,.18,'#8d6942')
    }
    for(let i=0;i<30;i++){
      const x=-208+r()*18,z=-2863-r()*20
      m.frame(x,height(x,z),z,r()*5);m.ball(0,.22,0,1+r(),.5+r(),.8,'#817168')
    }
    for(const x of [-196,-161]){
      m.frame(x,height(x,-2894),-2894)
      m.rod([0,0,0],[0,4,0],.067,.05,'#bbb9a3')
      m.tri([0,4,0],[0,3.26,0],[1.2,3.59,0],'#d54a25')
    }
  }
  for(const [x,z,a] of [[129,220,-.38],[393,701,-.44],[198,1116,-.26]]){
    if(here(x,z))bus(m,x,z,height(x,z),a)
  }
  if(!customLoop&&here(679,-1025)){
    // A backyard hoop and a ball beside the driveway.
    m.frame(679,height(679,-1025),-1025,Math.PI*.42)
    m.rod([0,0,0],[0,3.67,0],.065,.064,'#394249')
    m.box(0,3.66,.14,1.89,1.15,.12,'#e3dfc8')
    m.box(0,3.53,.225,.72,.52,.065,'#aa452c')
    m.box(0,3.53,.269,.613,.42,.025,'#eee0c4')
    for(let i=0;i<12;i++){
      const at=j=>[.3*Math.cos(j*Math.PI/6),3.18,.55+.3*Math.sin(j*Math.PI/6)]
      m.rod(at(i),at(i+1),.03,.03,'#d44724',4)
      m.rod(at(i),[at(i)[0]*.65,2.82,.55+(at(i)[2]-.55)*.65],.012,.012,'#e7e2ce',3)
    }
    m.ball(1.1,.15,1.5,.156,.156,.156,'#ce5626',true)
  }
  for(let j=0;j<7;j++){
    // Spring Street crosses the old evenly spaced bench and lamp run.
    // The Mac edition supplies a separate location on the park side.
    if(nativeCommon&&j===3)continue
    const x=-385,z=1609+24*j
    if(here(x,z)){
      bench(m,x,z,height(x,z),Math.PI/2)
      m.frame(x,height(x,z),z+4)
      m.rod([0,-.4,0],[0,4,0],.109,.06,'#243036')
      m.ball(0,4,0,.32,.51,.32,'#ffe3a1',true)
      m.rod([0,4.35,0],[0,4.71,0],.4,.06,'#28333b')
    }
  }
}
