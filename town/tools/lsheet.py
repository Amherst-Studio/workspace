# scan beside the original, for eight downtown blocks; also: is a low match one wrong roof level or a wrong shape?
import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../geo/lib'));import places;os.makedirs(places.SCRATCH,exist_ok=True)
import os
SC=places.SCRATCH+'/'
src=open(places.TOWN+'/tools/locked.py').read();exec(src[:src.index("k,n=map(")].replace("exec(src[:src.index('rows=[;')])",""))
ids='toa-9729 toa-9413 toa-9313 toa-9992 toa-9647 toa-9487 toa-9695 toa-9635 toa-9058'.split();cs=[]
for id in ids:
    if id not in R:continue
    r=R[id];ox,oz=r['origin'];ring=s.Polygon([(ox+a,oz-b) for a,b in r['ring']]).buffer(0);x0,z0,x1,z1=ring.bounds;x0-=2;z0-=2;x1+=2;z1+=2;res=.5;w=int((x1-x0)/res);h=int((z1-z0)/res)
    near=(lb[:,0]<x1)&(lb[:,2]>x0)&(lb[:,1]<z1)&(lb[:,3]>z0);old=np.concatenate([loose[near]]+baked(x0,z0,x1,z1)+[np.empty((0,3,3),'f4')]);c=old.mean(1);old=old[s.contains_xy(ring.buffer(1.2),c[:,0],c[:,2])]
    a=[]
    for kk in nodes_for([bbox3857(r)]):
        f=f'{SC}ext/{kk}.npy'
        if os.path.exists(f):q=np.load(f,mmap_mode='r');a.append(q[(q['x']>x0)&(q['x']<x1)&(q['s']>z0)&(q['s']<z1)])
    a=np.concatenate(a);X,Z=np.meshgrid(x0+(np.arange(w)+.5)*res,z0+(np.arange(h)+.5)*res);inn=s.contains_xy(ring.buffer(-.7),X,Z);gz=np.median(a['z'][a['c']==2]);L=np.full((h,w),-1e9,np.float32)
    np.maximum.at(L,(np.clip(((a['s']-z0)/res).astype(int),0,h-1),np.clip(((a['x']-x0)/res).astype(int),0,w-1)),a['z']-gz)
    if not len(a) or not len(old):print(id,'nothing');continue
    O=raster(old,x0,z0,w,h,res);m=inn&(L>1.5)&(O>-1e8);off=np.median(O[m]-L[m]);l,o=L[m],O[m]-off
    print(id,round(r['area']),'scan heights',np.percentile(l,[10,50,90]).round(1),'original',np.percentile(o,[10,50,90]).round(1),'spread of error',np.percentile(o-l,[10,90]).round(1))
    lo,hi=0,float(np.percentile(L[m],98));sc=300/max(w,h);C=Image.new('RGB',(640,330),(20,20,22));d=ImageDraw.Draw(C);d.text((8,6),f'{id}: scan | today',fill=(255,255,255),font_size=16)
    for k,g in enumerate((L,np.where(O>-1e8,O-off,O))):C.paste(shade(g,inn,lo,hi).resize((max(1,int(w*sc)),max(1,int(h*sc)))),(8+316*k,28))
    cs.append(C)
S=Image.new('RGB',(1290,335*((len(cs)+1)//2)))
for k,c in enumerate(cs):S.paste(c,(645*(k%2),335*(k//2)))
S.save(SC+'lsheet.jpg',quality=88)
