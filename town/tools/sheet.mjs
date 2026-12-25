import {createRequire} from 'node:module'
const {createCanvas,loadImage}=createRequire(import.meta.url)('@napi-rs/canvas')   // npm ci in the repository
import fs from 'node:fs'
const [,,out,cols,...files]=process.argv,n=+cols,ims=[];for(const f of files)ims.push(await loadImage(fs.readFileSync(f)))
const w=ims[0].width,h=ims[0].height,c=createCanvas(w*n,h*Math.ceil(ims.length/n)),x=c.getContext('2d');x.font='18px sans-serif'
ims.forEach((m,i)=>{const u=(i%n)*w,v=Math.floor(i/n)*h;x.drawImage(m,u,v);x.fillStyle='#000a';x.fillRect(u,v,260,26);x.fillStyle='#ff0';x.fillText(files[i].split('/').pop(),u+6,v+19)})
fs.writeFileSync(out,c.toBuffer('image/jpeg',85))
