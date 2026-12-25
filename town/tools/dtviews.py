# Camera in front of each restored downtown building, on the nearest open street side.
import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../geo/lib'));import places
import json,math,shapely as s,numpy as np,shapely.ops
G=places.GEO
R=json.load(open(G+'/records/buildings.json'));ids='9349 9438 9503 9568 9583 9591 9611 9643 9647 9659 9683 9689'.split()
P=[s.Polygon([(r['origin'][0]+a,r['origin'][1]-b) for a,b in r['ring']]).buffer(0) for r in R if abs(r['origin'][0]+360)<260 and abs(r['origin'][1]-1580)<260]
T=s.STRtree(P);rt=json.load(open(places.GAME+'/Assets/StreamingAssets/Amherst/routes.bin'))
L=[]
for r in rt['roads']:
    p=np.array(r[2],float).reshape(-1,2)
    if r[0] and len(p)>1 and (abs(p[:,0]+360)<300).any() and (abs(p[:,1]-1580)<300).any():L.append(s.LineString(p))
U=s.unary_union(L);print('name,eyeX,eyeZ,aimX,aimZ,eyeHeightAboveGround,fovDegrees,hour,weather,mode,settleSeconds\nwarm,-400,1560,-432,1540,1.8,75,12,0,free,14')
for i in ids:
    r=next(x for x in R if x['id']=='toa-'+i);g=s.Polygon([(r['origin'][0]+a,r['origin'][1]-b) for a,b in r['ring']]).buffer(0);best=None
    for d in np.arange(0,U.length if U.geom_type=='LineString' else sum(l.length for l in U.geoms),2):
        pass
    for l in (U.geoms if hasattr(U,'geoms') else [U]):
        for d in np.arange(0,l.length,2):
            q=l.interpolate(d);D=q.distance(g)
            if not 11<D<34:continue
            c=s.ops.nearest_points(g,q)[0];ray=s.LineString([q,c]).difference(g.buffer(.3))
            if any(P[k].intersection(ray).length>.3 for k in T.query(ray)):continue
            sc=abs(D-20)+.4*q.distance(g.centroid)
            if best is None or sc<best[0]:best=(sc,q,g.centroid)
    if best:_,q,c=best;print(f'd{i},{q.x:.1f},{q.y:.1f},{c.x:.1f},{c.y:.1f},2.6,72,13,0,free,6')
