# One open street-height camera for each corrected UMass building, 22-75 m off, from any side with a clear line.
import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../geo/lib'));import places
import json,math,shapely as s,numpy as np,shapely.ops
G=places.GEO;R=json.load(open(G+'/records/buildings.json'))
import os;SIDE=int(os.environ.get('SIDE','1')) # SIDE=2: a second view, from another side than the first
import sys;ids=(sys.argv[1:] or '10815 10785 10702 10598 10641 10662 10770 3540'.split());Q=lambda r:s.Polygon([(r['origin'][0]+a,r['origin'][1]-b) for a,b in r['ring']]).buffer(0)
D={r['id']:r for r in R};C=[D[i if '-' in i else 'toa-'+i] for i in ids];P=[Q(r) for r in R if any(math.dist(r['origin'],c['origin'])<260 for c in C)];T=s.STRtree(P)
print('name,eyeX,eyeZ,aimX,aimZ,eyeHeightAboveGround,fovDegrees,hour,weather,mode,settleSeconds\nwarm,-1065,-49,-1040,-60,1.8,75,13,0,free,14')
for i,r in zip(ids,C):
    g=Q(r);c=g.centroid;best=None;pool=[]
    for a in np.arange(0,2*math.pi,.13):
        for d in range(22,76,6):
            far=s.LineString([c,(c.x+400*math.cos(a),c.y+400*math.sin(a))]).intersection(g.exterior);e=max((c.distance(p) for p in getattr(far,'geoms',[far]) if not p.is_empty),default=0);q=s.Point(c.x+(e+d)*math.cos(a),c.y+(e+d)*math.sin(a))
            if any(P[k].distance(q)<5 for k in T.query(q.buffer(6))):continue
            ray=s.LineString([q,s.ops.nearest_points(g,q)[0]]).difference(g.buffer(.4))
            if any(P[k].intersection(ray).length>.3 for k in T.query(ray)):continue
            sc=abs(d-42)+18*(math.sin(a)<0)
            pool.append((sc,a,q))
            if best is None or sc<best[0]:best=(sc,q,a)
    if best and SIDE==2:
        b=best[2];best=min(((c0,q0,a0) for c0,a0,q0 in pool if abs((a0-b+math.pi)%(2*math.pi)-math.pi)>1.4),key=lambda t:t[0],default=None)
    if best:print(f'u{i.split("-")[-1]}{"b" if SIDE==2 else ""},{best[1].x:.1f},{best[1].y:.1f},{c.x:.1f},{c.y:.1f},3.2,74,13,0,free,6')
