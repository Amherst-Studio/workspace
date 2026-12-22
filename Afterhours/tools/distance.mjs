import {MeshoptSimplifier} from 'meshoptimizer'
import fs from 'node:fs'
await MeshoptSimplifier.ready
const root='Unity/Assets/Resources/Afterhours/'
const u=a=>Buffer.from(new Uint32Array(a).buffer)
const buf=fs.readFileSync(root+'Coupe.bytes')
let p=4,src=0,out=0
const chunks=[]
for(let k=0;k<buf.readUInt32LE(0);k++){
 let key=buf.readUInt32LE(p),n=buf.readUInt32LE(p+4),cnt=buf.readUInt32LE(p+8)
 const v=new Float32Array(buf.buffer,buf.byteOffset+p+12,n*8)
 let i=new Uint32Array(buf.buffer,buf.byteOffset+p+12+n*32,cnt)
 p+=12+n*32+cnt*4;src+=cnt
 const keep=[1,4,9,14,20].includes(key%100)?.18:.075
 if(cnt>108){
    const welded=new Map(),lookup=new Uint32Array(n)
    for(let j=0;j<n;j++){
      const x=j*8,t=[0,1,2].map(k=>Math.round(v[x+k]*4200)).join()
      if(!welded.has(t))welded.set(t,j)
      lookup[j]=welded.get(t)
    }
    const seen=new Set(),ix=[]
    for(let j=0;j<cnt;j+=3){
      const a=lookup[i[j]],b=lookup[i[j+1]],c=lookup[i[j+2]]
      if(a===b||a===c||b===c)continue
      const tag=[a,b,c].sort((x,y)=>x-y).join()
      if(!seen.has(tag)){ix.push(a,b,c);seen.add(tag)}
    }
    i=new Uint32Array(ix)
    if(i.length>108)i=MeshoptSimplifier.simplify(i,v,8,Math.max(108,3*Math.floor(i.length*keep/3)),.032,['Prune'])[0]
 }
 const [ids,len]=MeshoptSimplifier.compactMesh(i),verts=new Float32Array(len*8)
 for(let j=0;j<n;j++)if(ids[j]<len)verts.set(v.subarray(j*8,j*8+8),ids[j]*8)
 if(i.length)chunks.push(Buffer.concat([u([key,len,i.length]),Buffer.from(verts.buffer),u(i)]))
 out+=i.length
}
console.log('full',src/3,'parked',out/3)
fs.writeFileSync(root+'Parked.bytes',Buffer.concat([u([chunks.length]),...chunks]))
