# For every record building the new town draws: how much original geometry stood there, and what kind.
import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../geo/lib'));import places
import json,zlib,struct,math,os,collections,numpy as np
G=places.GEO
D=places.GAME+'/Assets/StreamingAssets/Amherst/'
import shapely as s
R=json.load(open(G+'/records/buildings.json'));M={f[:-4] for f in os.listdir(G+'/out/landmarks') if f.endswith('.npz')}
REP=M|{'toa-10192','toa-10509','toa-10646'}
new=[r for r in R if not r['protected'] or r['id'] in REP]
geoms=[]
for r in new:
    ox,oz=r['origin'];p=s.Polygon([(ox+a,oz-b) for a,b in r['ring']]);geoms.append(p if p.is_valid else p.buffer(0))
geoms=np.array(geoms);tree=s.STRtree(geoms)
N=len(new);tri=np.zeros(N,int);cols=[set() for _ in range(N)];top=np.full(N,-1e9);low=np.full(N,1e9);kit=[collections.Counter() for _ in range(N)]
idx=json.load(open(D+'index.bin'));w=open(D+'world.bin','rb')
need=set()
for g in geoms:
    a,b,c,d=g.bounds
    for i in range(math.floor(a/144),math.floor(c/144)+1):
        for j in range(math.floor(b/144),math.floor(d/144)+1):need.add(f'{i},{j}')
for k in need:
    if k not in idx: continue
    q=idx[k];w.seek(q[0]);raw=zlib.decompress(w.read(q[1]));n=struct.unpack_from('<I',raw)[0];m=json.loads(raw[4:4+n])
    ins=[r for r in m[0]]
    if ins:
        P=s.points([r[1] for r in ins],[r[3] for r in ins])
        a,b=tree.query(P,'within')
        for u,v in zip(a,b):kit[v][ins[u][0]]+=1
    px=q[3] if len(q)>3 else None
    # pixels size: whatever makes the rest a multiple of 72 with sane floats; read from WorldData.Pixels
    rest=raw[4+n+PIX*PIX*4:] if (PIX:=int(os.environ.get('PIX','256'))) else b''
    if len(rest)<72 or len(rest)%72: 
        if len(rest)%72: print('bad size',k,len(rest));break
        continue
    f=np.frombuffer(rest,'<f4').reshape(-1,3);h=len(f)//2
    v=f[:h].reshape(-1,3,3);c=f[h:].reshape(-1,3,3).mean(1).round(2)
    ctr=v.mean(1);a,b=tree.query(s.points(ctr[:,0],ctr[:,2]),'dwithin',distance=.8)
    if not len(a):continue
    np.add.at(tri,b,1);np.maximum.at(top,b,v[a][:,:,1].max(1));np.minimum.at(low,b,v[a][:,:,1].min(1))
    for bb in np.unique(b):
        cols[bb]|={tuple(x) for x in np.unique(c[a[b==bb]],axis=0).tolist()}
out=[dict(id=r['id'],name=r.get('name'),area=r['area'],origin=r['origin'],prot=r['protected'],one=r['id'] in M,tri=int(tri[i]),cols=len(cols[i]),kit=dict(kit[i]),game=len(r.get('game') or [])) for i,r in enumerate(new)]
json.dump(out,open(G+'/out/tmp/bespoke.json','w'))
out.sort(key=lambda r:-r['tri'])
print('new buildings',N,'with any baked original',(tri>0).sum(),'over 60 tris',(tri>60).sum(),'over 200',(tri>200).sum(),'over 1000',(tri>1000).sum())
for r in out[:110]:print(r['tri'],r['cols'],r['id'],r['name'],round(r['area']),[round(x) for x in r['origin']],'ONE-OFF' if r['one'] else '',r['prot'] or '',r['kit'] if len(r['kit'])<6 else '...')
