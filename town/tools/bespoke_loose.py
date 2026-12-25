# Original geometry kept in separate model files, inside the footprints of buildings the new town draws.
import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../geo/lib'));import places
import json,struct,os,numpy as np,shapely as s
W=places.TOWN+'/';G=W+'geo';Q=places.GAME+'/Assets/Resources/'
R=json.load(open(G+'/records/buildings.json'));M={f[:-4] for f in os.listdir(G+'/out/landmarks') if f.endswith('.npz')}
REP=M|{'toa-10192','toa-10509','toa-10646'}
new=[r for r in R if not r['protected'] or r['id'] in REP]
geoms=np.array([s.Polygon([(r['origin'][0]+a,r['origin'][1]-b) for a,b in r['ring']]).buffer(0) for r in new]);tree=s.STRtree(geoms)
def seq(path):
    b=open(path,'rb').read();p=0;k=0
    while p<len(b):
        n=struct.unpack_from('<i',b,p)[0]
        if n<=0 or p+4+n>len(b) or n%72:print('  stop',os.path.basename(path),k,n);return
        yield k,np.frombuffer(b,'<f4',n//4,p+4).reshape(-1,3);p+=4+n;k+=1
def rows():
    for f in ('Places','College','SchoolDistance'):
        for k,a in seq(Q+f+'.bytes'):yield f'{f}[{k}]',a
    a=np.fromfile(places.GAME+'/Assets/StreamingAssets/Amherst/garage.bin','<f4').reshape(-1,3);yield 'garage',a
for name,f in rows():
    h=len(f)//2;v=f[:h].reshape(-1,3,3);c=f[h:].reshape(-1,3,3).mean(1).round(2);q=v.mean(1)
    a,b=tree.query(s.points(q[:,0],q[:,2]),'dwithin',distance=.8)
    print(name,'triangles',len(v),'x',q[:,0].min().round(),q[:,0].max().round(),'south',q[:,2].min().round(),q[:,2].max().round(),'inside new buildings',len(a))
    n=np.bincount(b,minlength=len(new))
    for i in np.argsort(-n)[:14]:
        if n[i]<30:break
        r=new[i];print('   ',n[i],'colours',len(np.unique(c[a[b==i]],axis=0)),r['id'],r.get('name'),round(r['area']),[round(x) for x in r['origin']],r['protected'] or 'NOT PROTECTED','one-off' if r['id'] in M else 'generated')
