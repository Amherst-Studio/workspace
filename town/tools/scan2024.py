import sys,json,numpy as np
sys.path.insert(0,sys.argv[1]+'/town/geo/lib');import scan
G=sys.argv[1]+'/town/geo';R={r['id']:r for r in json.load(open(G+'/records/buildings.json'))}
B=[r for r in R.values() if r['protected']]
import shapely as s
P=[(b['id'],b.get('name'),s.Polygon([(x+b['origin'][0],b['origin'][1]-y) for x,y in b['ring']]).buffer(0)) for b in B]
for i in sys.argv[2:]:
    z=np.load(f'{G}/out/landmarks/{i}.npz');t=z['pos0'].reshape(-1,3,3)
    try:p=np.load(f'{G}/scan/{i}.npz')['p']/100.
    except Exception:p=None
    r=R.get(i)
    if r is None:print(i,'own outline, keys',z.files[:12],'size',np.ptp(t.reshape(-1,3),0).round(1));continue
    if p is not None:
        for d in (p,):print(i,scan.compare(r,p,t)[0],'points',len(p))
    else:print(i,'no scan')
    tri=t[:,:,:2]+[r['origin'][0],0];tri[:,:,1]=r['origin'][1]-tri[:,:,1]
    hull=s.MultiPoint(tri.reshape(-1,2)).convex_hull
    H=[(a,n) for a,n,q in P if q.intersects(hull) and any(s.Polygon(x).buffer(0).intersection(q).area>.5 for x in tri[::3])]
    print('   touches hand-made:',H or 'none')
