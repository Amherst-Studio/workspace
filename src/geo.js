// Local east/south metric projection. Keep real intersections when constructing routes.
export const size=144, clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x))
export const dist=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z)
export const heading=(dx,dz)=>Math.atan2(dx,-dz)
export const wrap=a=>Math.atan2(Math.sin(a),Math.cos(a))
export const mix=(a,b,f)=>a+(b-a)*f
export function random(seed){
  let s=seed|0
  return ()=>{s=(Math.imul(s,1664525)+1013904223)|0;return (s>>>0)/4294967296}
}
export const roadWidth=t=>[2,3.4,5.7,8.6,10,11.8,14][t+2]
export const miles=d=>d<145?Math.round(d*3.28084/10)*10+' ft':(d/1609.344).toFixed(1)+' mi'
export const short=s=>s.replace('Street','St').replace('Avenue','Ave').replace('Road','Rd').replace('Drive','Dr').replace('Boulevard','Blvd')
export function inside(x,z,p){
  let c=false
  for(let i=0,j=p.length-2;i<p.length;j=i,i+=2){
    if((p[i+1]>z)!=(p[j+1]>z)&& x<(p[j]-p[i])*(z-p[i+1])/(p[j+1]-p[i+1])+p[i])c=!c
  }
  return c
}
export function project(x,z,a,b){
  const dx=b.x-a.x,dz=b.z-a.z,t=clamp(((x-a.x)*dx+(z-a.z)*dz)/(dx*dx+dz*dz||1))
  const u=a.x+t*dx,v=a.z+t*dz
  return {x:u,z:v,d:Math.hypot(x-u,z-v),h:heading(dx,dz),a,b}
}
export function unpack(data){
  if(Uint8Array.fromBase64)return Uint8Array.fromBase64(data)
  const source=atob(data),bytes=new Uint8Array(source.length)
  for(let i=0;i<source.length;i++)bytes[i]=source.charCodeAt(i)
  return bytes
}
export function topography({width,height,step,x0,z0,data,meters=.5}){
  const bytes=unpack(data)
  const samples=new Int16Array(bytes.buffer)
  for(let j=0;j<height;j++) for(let i=1;i<width;i++) samples[j*width+i]+=samples[j*width+i-1]
  return (x,z)=>{
    const u=clamp((x-x0)/step,0,width-1.01),v=clamp((z-z0)/step,0,height-1.01),k=(v|0)*width+(u|0)
    return mix(mix(samples[k],samples[k+1],u%1),mix(samples[k+width],samples[k+width+1],u%1),v%1)*meters-95
  }
}
export function geography({roads,buildings,areas}){
  const chunks=new Map(),nodes=new Map()
  function cell(i,j){
    const key=i*100000+j
    if(!chunks.has(key))chunks.set(key,{i,j,roads:new Set(),lines:[],homes:[],areas:[],crossings:[]})
    return chunks.get(key)
  }
  function cover(x,z,u,v,pad,fn){
    for(let i=Math.floor((Math.min(x,u)-pad)/size);i<=Math.floor((Math.max(x,u)+pad)/size);i++){
      for(let j=Math.floor((Math.min(z,v)-pad)/size);j<=Math.floor((Math.max(z,v)+pad)/size);j++)fn(cell(i,j))
    }
  }
  function local(x,z){return cell(Math.floor(x/size),Math.floor(z/size))}
  function node(x,z){
    const key=Math.round(x*10)*1000000+Math.round(z*10)
    if(!nodes.has(key))nodes.set(key,{x,z,edges:[]})
    return nodes.get(key)
  }
  for(const r of roads){
    const [name,t,p]=r
    for(let k=2;k<p.length;k+=2){
      const x=p[k-2],z=p[k-1],u=p[k],v=p[k+1]
      let line
      if(t>=0){
        const a=node(x,z),b=node(u,v)
        if(a===b) continue
        const len=dist(a,b)
        a.edges.push({to:b,len,name,t});b.edges.push({to:a,len,name,t})
        line={a,b,t,name,path:p,k}
      }
      cover(x,z,u,v,40,c=>{c.roads.add(r);if(line)c.lines.push(line)})
    }
  }
  for(const p of nodes.values()){
    const names=new Set(p.edges.filter(e=>e.name&&e.t>=1).map(e=>e.name))
    if(names.size>1) local(p.x,p.z).crossings.push(p)
  }
  for(const b of buildings){
    const [x,z,w,d]=b
    cover(x,z,x,z,Math.hypot(w,d)/2+45,c=>c.homes.push(b))
  }
  for(const a of areas){
    let x=Infinity,z=x,u=-x,v=-x
    for(let k=0;k<a[1].length;k+=2){
      x=Math.min(x,a[1][k]);z=Math.min(z,a[1][k+1]);u=Math.max(u,a[1][k]);v=Math.max(v,a[1][k+1])
    }
    cover(x,z,u,v,5,c=>c.areas.push(a))
  }
  function nearest(x,z,minimum=0,match=''){
    let best
    function check(c){
      for(const s of c.lines){
        if(s.t<minimum||match&&s.name!==match)continue
        const p=project(x,z,s.a,s.b)
        if(!best||p.d<best.d)best={...p,t:s.t,name:s.name,path:s.path,k:s.k}
      }
    }
    check(local(x,z))
    if(!best||best.d>40)cover(x,z,x,z,200,check)
    return best
  }
  // Largest connected street graph excludes private, disconnected parking lots.
  let largest=[]
  for(const n of nodes.values()){
    if(n.seen)continue
    const q=[n];n.seen=true
    for(const v of q)for(const {to} of v.edges)if(!to.seen){q.push(to);to.seen=true}
    if(q.length>largest.length)largest=q
  }
  for(const n of largest)n.connected=true
  function snap(x,z,match='',min=0){
    let q=nearest(x,z,min,match)
    if(!q?.a.connected){
      let best=Infinity
      for(const n of largest){
        const d=(x-n.x)**2+(z-n.z)**2
        if(d<best&&n.edges.some(e=>e.t>=min)){best=d;q={x:n.x,z:n.z,a:n,b:n,h:heading(n.edges[0].to.x-n.x,n.edges[0].to.z-n.z),name:n.edges[0].name}}
      }
    }
    return q
  }
  return {roads,buildings,areas,cell,local,nearest,snap,largest}
}
export function route(start,end){
  const costs=new Map(),prev=new Map(),heap=[]
  function offer(n,g,parent){
    if(g>=(costs.get(n)??Infinity))return
    costs.set(n,g);prev.set(n,parent)
    const item={n,g,f:g+dist(n,end)}
    let i=heap.length
    while(i>0&&heap[(i-1)>>1].f>item.f){heap[i]=heap[(i-1)>>1];i=(i-1)>>1}
    heap[i]=item
  }
  if(start.a===end.a&&start.b===end.b)return [start,end]
  offer(start.a,dist(start,start.a));offer(start.b,dist(start,start.b))
  while(heap.length){
    const {n,g}=heap[0],last=heap.pop()
    if(heap.length){
      let i=0
      while(i*2+1<heap.length){
        let c=i*2+1
        if(c+1<heap.length&&heap[c+1].f<heap[c].f)c++
        if(heap[c].f>=last.f)break
        heap[i]=heap[c];i=c
      }
      heap[i]=last
    }
    if(g>costs.get(n))continue
    if(n===end.a||n===end.b){
      const path=[end]
      for(let v=n;v;v=prev.get(v))path.push(v)
      return [start,...path.reverse()]
    }
    for(const e of n.edges)offer(e.to,g+e.len*(e.t===0?1.35:1),n)
  }
  return []
}
