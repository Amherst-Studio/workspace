# Every locked building: how well its original matches the 2015 scan, and how much detail it has.
import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../geo/lib'));import places;os.makedirs(places.SCRATCH,exist_ok=True)
import re,os,sys
W=places.TOWN+'/'
src=open(W+'tools/bespoke_lidar.py').read();exec(src[:src.index('rows=[];')])
k,n=map(int,os.environ['PART'].split(','));ids=[i for i,r in R.items() if r['protected'] and not r['protected'].startswith('surveyed')][k::n];out={};t0=time.time()
for id in ids:
    r=R[id];ox,oz=r['origin'];ring=s.Polygon([(ox+a,oz-b) for a,b in r['ring']]).buffer(0);x0,z0,x1,z1=ring.bounds
    x0-=2;z0-=2;x1+=2;z1+=2;res=.5 if (x1-x0)*(z1-z0)<20000 else 1;w=int((x1-x0)/res);h=int((z1-z0)/res)
    near=(lb[:,0]<x1)&(lb[:,2]>x0)&(lb[:,1]<z1)&(lb[:,3]>z0)
    old=np.concatenate([loose[near]]+baked(x0,z0,x1,z1)+[np.empty((0,3,3),'f4')]);c=old.mean(1);old=old[s.contains_xy(ring.buffer(1.2),c[:,0],c[:,2])]
    q={'area':r['area'],'kind':r['kind'],'why':r['protected'],'name':r['name'],'tris':len(old),'per_m2':round(len(old)/max(r['area'],1),2)};out[id]=q
    if len(old):
        nn=np.cross(old[:,1]-old[:,0],old[:,2]-old[:,0]);ln=np.linalg.norm(nn,axis=1)+1e-9;q['planes']=len({(round(a/.2),round(b/.2),round(d/.3)) for a,b,d in zip(nn[:,0]/ln,nn[:,2]/ln,(nn*old[:,0]).sum(1)/ln)})
    pts=[]
    for kk in nodes_for([bbox3857(r)]):
        for sub in(places.SCRATCH+'/ext',):
            f=f'{sub}/{kk}.npy'
            if os.path.exists(f):a=np.load(f,mmap_mode='r');pts.append(a[(a['x']>x0)&(a['x']<x1)&(a['s']>z0)&(a['s']<z1)])
    a=np.concatenate(pts) if pts else np.empty(0)
    if len(a)<60 or not len(old):q['scan']=len(a);continue
    X,Z=np.meshgrid(x0+(np.arange(w)+.5)*res,z0+(np.arange(h)+.5)*res);inn=s.contains_xy(ring.buffer(-.7),X,Z)
    grd=a['z'][a['c']==2];grd=grd if len(grd)>=10 else np.sort(a['z'])[:max(10,len(a)//50)];gz=float(np.median(grd));L=np.full((h,w),-1e9,np.float32)
    np.maximum.at(L,(np.clip(((a['s']-z0)/res).astype(int),0,h-1),np.clip(((a['x']-x0)/res).astype(int),0,w-1)),a['z']-gz)
    O=raster(old,x0,z0,w,h,res);ok=inn&(L>1.5);m=ok&(O>-1e8);q['scan']=int(ok.sum())
    if m.sum()<20:q['cover']=round(m.sum()/max(1,ok.sum()),2);continue
    d=O[m]-L[m];d=d-np.median(d);lp=np.percentile(L[m],[15,85]);op=np.percentile(O[m],[5,95]);q.update(flat=bool(op[1]-op[0]<.6),scanrange=round(float(lp[1]-lp[0]),1));q.update(cover=round(float(m.sum()/ok.sum()),2),match=round(float((abs(d)<.75).mean()),2),err=round(float(np.minimum(abs(d),6).mean()),2))
json.dump(out,open(places.SCRATCH+f'/lockspec{k}.json','w'));print(len(out),round(time.time()-t0),'s')
