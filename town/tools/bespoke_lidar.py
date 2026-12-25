# Which matches the 2015 laser scan better: the original model or the replacement? Roof heights on a 0.5 m grid.
import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../geo/lib'));import places
import json,struct,os,sys,zlib,math,time,numpy as np,shapely as s
from PIL import Image,ImageDraw
W=places.TOWN+'/';G=W+'geo';Q=places.GAME+'/Assets/Resources/';D=places.GAME+'/Assets/StreamingAssets/Amherst/'
sys.path.insert(0,places.TOWN+'/tools/lidar');sys.argv=sys.argv[:1]
from fit import nodes_for;from common import EXT,bbox3857
R={r['id']:r for r in json.load(open(G+'/records/buildings.json'))}
M=sorted(f[:-4] for f in os.listdir(G+'/out/landmarks') if f.endswith('.npz'))
ids=['toa-10192','toa-10509','toa-10646']+[i for i in M]
def seq(p):
    b=open(p,'rb').read();q=0;o=[]
    while q<len(b):n=struct.unpack_from('<i',b,q)[0];f=np.frombuffer(b,'<f4',n//4,q+4).reshape(-1,3);o.append(f[:len(f)//2].reshape(-1,3,3));q+=4+n
    return o
P=seq(Q+'Places.bytes')[:3];C=seq(Q+'College.bytes');loose=np.concatenate(P+C)
lb=np.column_stack([loose.min(1)[:,[0,2]],loose.max(1)[:,[0,2]]])
idx=json.load(open(D+'index.bin'));wf=open(D+'world.bin','rb')
def baked(x0,z0,x1,z1):
    o=[]
    for i in range(math.floor(x0/144),math.floor(x1/144)+1):
        for j in range(math.floor(z0/144),math.floor(z1/144)+1):
            q=idx.get(f'{i},{j}')
            if not q:continue
            wf.seek(q[0]);raw=zlib.decompress(wf.read(q[1]));n=struct.unpack_from('<I',raw)[0];a=raw[4+n+288*288*4:]
            if a:f=np.frombuffer(a,'<f4').reshape(-1,3);o.append(f[:len(f)//2].reshape(-1,3,3))
    return o
def raster(t,x0,z0,w,h,res):
    g=np.full((h,w),-1e9,np.float32)
    n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);t=t[np.abs(n[:,1])>1e-4]
    for a,b,c in t:
        u0=max(0,int((min(a[0],b[0],c[0])-x0)/res));u1=min(w,int((max(a[0],b[0],c[0])-x0)/res)+2)
        v0=max(0,int((min(a[2],b[2],c[2])-z0)/res));v1=min(h,int((max(a[2],b[2],c[2])-z0)/res)+2)
        if u0>=u1 or v0>=v1:continue
        X,Z=np.meshgrid(x0+(np.arange(u0,u1)+.5)*res,z0+(np.arange(v0,v1)+.5)*res)
        d=(b[2]-c[2])*(a[0]-c[0])+(c[0]-b[0])*(a[2]-c[2])
        if abs(d)<1e-9:continue
        l=((b[2]-c[2])*(X-c[0])+(c[0]-b[0])*(Z-c[2]))/d;m=((c[2]-a[2])*(X-c[0])+(a[0]-c[0])*(Z-c[2]))/d;k=1-l-m
        q=(l>=-1e-3)&(m>=-1e-3)&(k>=-1e-3);y=l*a[1]+m*b[1]+k*c[1];S=g[v0:v1,u0:u1];S[q]=np.maximum(S[q],y[q])
    return g
def shade(h,mask,lo,hi):
    f=np.where(h<-1e8,lo,h);gy,gx=np.gradient(f);sh=np.clip(.62+.33*(gx+gy)/.5*.5,.15,1);t=np.clip((f-lo)/(hi-lo+.01),0,1)
    im=np.stack([90+150*t,110+110*t,150-20*t],-1)*sh[...,None];im[~mask]=im[~mask]*.45
    return Image.fromarray(np.clip(im,0,255).astype('u1'))
rows=[];cards={};todo=[]
part=[int(v) for v in os.environ.get('PART','0,1').split(',')];ids=[i for i in ids if R[i]['protected']] if os.environ.get('PROT') else ids
if os.environ.get('IDS'):ids=open(os.environ['IDS']).read().split()
for id in ids[part[0]::part[1]]:
    r=R[id];ox,oz=r['origin'];ring=s.Polygon([(ox+a,oz-b) for a,b in r['ring']]).buffer(0);x0,z0,x1,z1=ring.bounds
    x0-=3;z0-=3;x1+=3;z1+=3;res=.5 if (x1-x0)*(z1-z0)<60000 else 1;w=int((x1-x0)/res);h=int((z1-z0)/res)
    pts=[]
    for k in nodes_for([bbox3857(r)]):
        for sub in(('extract-bespoke',) if r['protected'] else ('extract',)):
            f=f'{EXT}/{sub}/{k}.npy'
            if os.path.exists(f):a=np.load(f);pts.append(a[(a['x']>x0)&(a['x']<x1)&(a['s']>z0)&(a['s']<z1)])
    a=np.concatenate(pts) if pts else np.empty(0)
    X,Z=np.meshgrid(x0+(np.arange(w)+.5)*res,z0+(np.arange(h)+.5)*res);inn=s.contains_xy(ring.buffer(-.7),X,Z)
    if len(a)<200:todo.append(id);continue
    grd=a['z'][a['c']==2]
    if len(grd)<10:grd=np.sort(a['z'])[:max(10,len(a)//50)]
    gz=float(np.median(grd));L=np.full((h,w),-1e9,np.float32);u=np.clip(((a['x']-x0)/res).astype(int),0,w-1);v=np.clip(((a['s']-z0)/res).astype(int),0,h-1)
    np.maximum.at(L,(v,u),a['z']-gz)
    near=(lb[:,0]<x1)&(lb[:,2]>x0)&(lb[:,1]<z1)&(lb[:,3]>z0)
    old=np.concatenate([loose[near]]+baked(x0,z0,x1,z1));old=old[(old[:,:,0].max(1)>x0)&(old[:,:,0].min(1)<x1)&(old[:,:,2].max(1)>z0)&(old[:,:,2].min(1)<z1)]
    O=raster(old,x0,z0,w,h,res)
    f=G+(f'/out/landmarks/{id}.npz' if id in M else f'/out/shells7/{id}.npz');n=np.load(f)['pos0'].reshape(-1,3,3)
    n=np.stack([ox+n[:,:,0],n[:,:,2],oz-n[:,:,1]],-1);N=raster(n,x0,z0,w,h,res)
    ok=inn&(L>-1e8)&(L>1.5);e={}
    for nm,g in(('old',O),('new',N)):
        q=ok&(g>-1e8);c=q.sum()/max(1,ok.sum())
        if q.sum()<50:e[nm]=(None,round(c,2));continue
        d=g[q]-L[q];off=float(np.median(d)) # height datum of the old set is not known here: compare shape
        d=d-off;e[nm]=(round(float(np.mean(np.abs(np.clip(d,-6,6)))),2),round(c,2),round(float((np.abs(d)<.75).mean()),2),round(off,1))
    rows.append((id,r.get('name'),round(r['area']),r['protected'],int(ok.sum()),e))
    lo,hi=0,float(np.percentile(L[ok],98)) if ok.any() else 5
    def rel(g,k):
        o=e[k][3] if len(e[k])>3 else 0;return np.where(g>-1e8,g-o,g)
    F=L.copy()
    for _ in range(3):
        m=F<-1e8;S=np.max([np.roll(F,1,0),np.roll(F,-1,0),np.roll(F,1,1),np.roll(F,-1,1)],0);F[m]=S[m]
    pad=inn
    im=[shade(g,pad,lo,hi) for g in(F,rel(O,'old'),rel(N,'new'))];sc=330/max(w,h);W2=[i.resize((max(1,int(w*sc)),max(1,int(h*sc)))) for i in im]
    c=Image.new('RGB',(1020,370),(20,20,22));d=ImageDraw.Draw(c)
    for k,i in enumerate(W2):c.paste(i,(5+340*k,34))
    d.text((8,8),f"{r.get('name') or id}   LASER SCAN",fill=(255,255,255),font_size=16);d.text((348,8),f"ORIGINAL  match {e['old'][2] if len(e['old'])>2 else '-'}",fill=(140,255,140),font_size=16);d.text((688,8),f"REPLACEMENT  match {e['new'][2] if len(e['new'])>2 else '-'}",fill=(255,170,140),font_size=16)
    os.makedirs(W+'review/bespoke',exist_ok=True);c.save(W+f'review/bespoke/{id}.png')
json.dump(rows,open(G+f'/out/tmp/bespoke_lidar{part[0]}.json','w'))
for r in rows:print(*r)
print('no scan points',todo)
