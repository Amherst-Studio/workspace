import fs from 'node:fs'
import {Matrix4,Vector3,Quaternion,Matrix3,Box3} from 'three'
import {createRequire} from 'node:module'
const decoder=createRequire(import.meta.url)('../work/decoder.cjs')
const D=await decoder({}),dec=new D.Decoder()
const f=fs.readFileSync('work/458.glb'), end=20+f.readUInt32LE(12),g=JSON.parse(f.subarray(20,end)),bin=f.subarray(end+8)
const parts=new Map(),total=new Box3(),car=[],stats=[]
function traverse(id,base,assembly=0){
 const t=g.nodes[id],mat=base.clone().multiply(new Matrix4().compose(new Vector3(...t.translation),new Quaternion(...t.rotation),new Vector3(...t.scale))),nm=new Matrix3().getNormalMatrix(mat)
 if(t.name.startsWith('wheel_'))assembly=['','wheel_fr','wheel_fl','wheel_rr','wheel_rl'].indexOf(t.name)
 if(t.mesh!==undefined) for(const p of g.meshes[t.mesh].primitives){
   const ext=p.extensions.KHR_draco_mesh_compression,b=g.bufferViews[ext.bufferView],data=bin.subarray(b.byteOffset,b.byteOffset+b.byteLength)
   const buf=new D.DecoderBuffer(),mesh=new D.Mesh()
   buf.Init(new Int8Array(data.buffer,data.byteOffset,data.length),data.length)
   if(!dec.DecodeBufferToMesh(buf,mesh).ok())throw Error(t.name)
   function attr(name){
     const a=new D.DracoFloat32Array()
     if(!dec.GetAttributeFloatForAllPoints(mesh,dec.GetAttributeByUniqueId(mesh,ext.attributes[name]),a)) throw Error(name)
     const r=Float32Array.from({length:a.size()},(_,i)=>a.GetValue(i));D.destroy(a);return r
   }
   let key=p.material
   if(t.name.startsWith('rim_'))key=17
   if(t.name==='brake')key=18
   if(t.name==='grills')key=19
   if(t.name==='nuts')key=10
   if(t.name==='brakes')key=20
   const k=assembly*100+key
   if(!parts.has(k))parts.set(k,[[],[]])
   const [v,i]=parts.get(k),offset=v.length/8
   let pos=attr('POSITION'),norm=attr('NORMAL'),uv=attr('TEXCOORD_0'),box=new Box3()
   for(let j=0;j<mesh.num_points();j++){
      const a=new Vector3().fromArray(pos,3*j).applyMatrix4(mat),n=new Vector3().fromArray(norm,3*j).applyNormalMatrix(nm)
      a.z=.17-a.z
      v.push(a.x,a.y,a.z,n.x,n.y,-n.z,uv[j*2],1-uv[j*2+1])
      box.expandByPoint(a);total.expandByPoint(a)
      if(!assembly)car.push([a.x,a.y,a.z,key])
   }
   const idx=new D.DracoInt32Array()
   for(let j=0;j<mesh.num_faces();j++){
     dec.GetFaceFromMesh(mesh,j,idx);i.push(offset+idx.GetValue(0),offset+idx.GetValue(2),offset+idx.GetValue(1))
   }
   D.destroy(idx);D.destroy(buf);D.destroy(mesh)
   stats.push([t.name,k,box.min.toArray().map(x=>+x.toFixed(3)),box.max.toArray().map(x=>+x.toFixed(3))])
 }
 for(const q of t.children||[])traverse(q,mat,assembly)
}
traverse(0,new Matrix4());D.destroy(dec)
const u=x=>Buffer.from(new Uint32Array(x).buffer)
const buffers=[u([parts.size])]
for(const [key,[verts,indices]] of parts){
 if(!verts.every(Number.isFinite)) throw Error('non-finite')
 buffers.push(u([key,verts.length/8,indices.length]),Buffer.from(new Float32Array(verts).buffer),u(indices))
}
fs.mkdirSync('Unity/Assets/Resources/Afterhours',{recursive:true})
fs.writeFileSync('Unity/Assets/Resources/Afterhours/Coupe.bytes',Buffer.concat(buffers))
fs.writeFileSync('work/part-bounds.json',JSON.stringify(stats))
for(let y=.1;y<1.18;y+=.06){
 const row=car.filter(([x,h,z])=>Math.abs(x)<.195&&Math.abs(h-y)<.035).sort((a,b)=>a[2]-b[2])
 console.log(y.toFixed(2),row[0]?.[2].toFixed(3),row[0]?.[3])
}
console.log(parts.size,total)
