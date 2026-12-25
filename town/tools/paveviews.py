# Cameras that stand on pavement (no trees there) with the longest treeless line to the building: W/geo/run.sh py tools/paveviews.py ids... > views.csv
import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../geo/lib'));import places
import json,math,sys,os,numpy as np,shapely as s,shapely.ops
G=places.GEO;sys.path[:0]=[G+'/engine',G+'/lib'];os.chdir(G)
import ground as GR,pavement as PV
R=json.load(open('records/buildings.json'));D={r['id']:r for r in R};Q=lambda r:s.Polygon([(r['origin'][0]+a,r['origin'][1]-b) for a,b in r['ring']]).buffer(0);P=[Q(r) for r in R];T=s.STRtree(P);PV._load()
def paved(x,y):
    i,j=math.floor(x/GR.CELL),math.floor(y/GR.CELL);k=int(np.clip(round((x-i*GR.CELL)/GR.STEP+.5),0,GR.N-1));r=int(np.clip(round((y-j*GR.CELL)/GR.STEP+.5),0,GR.N-1));p=PV._page('new',(i,j));o=PV._page('old',(i,j))
    if p is not None and p[r,k][3]>0 and (p[r,k][0]>=128 or p[r,k][1]>=128):return True
    return o is not None and (o[r,k][2]>128 or o[r,k][3]>128)
print('name,eyeX,eyeZ,aimX,aimZ,eyeHeightAboveGround,fovDegrees,hour,weather,mode,settleSeconds\nwarm,-1065,-49,-1040,-60,1.8,75,13,0,free,14')
for i in sys.argv[1:]:
    g=Q(D[i]);c=g.centroid;best=None;b=g.buffer(62).bounds
    for x in np.arange(b[0],b[2],3):
        for y in np.arange(b[1],b[3],3):
            q=s.Point(x,y);d=g.distance(q)
            if not 16<d<62 or not paved(x,y) or not all(paved(x+a,y+e) for a,e in((2,0),(-2,0),(0,2),(0,-2))):continue
            if any(P[k].distance(q)<4 for k in T.query(q.buffer(4))):continue
            ray=s.LineString([q,s.ops.nearest_points(g,q)[0]]).difference(g.buffer(.4))
            if any(P[k].intersection(ray).length>.3 for k in T.query(ray)):continue
            n=max(int(ray.length/3),1);free=sum(paved(*ray.interpolate((m+.5)/n,normalized=True).coords[0]) for m in range(n))/n
            sc=free*40-abs(d-34)*.6+6*(y>c.y)
            if best is None or sc>best[0]:best=(sc,x,y,free,d)
    if best:print(f'v{i.split("-")[-1]},{best[1]:.1f},{best[2]:.1f},{c.x:.1f},{c.y:.1f},3.2,74,13,0,free,6');print(i,'free %.2f'%best[3],'d %.0f'%best[4],file=sys.stderr)
    else:print(i,'none',file=sys.stderr)
