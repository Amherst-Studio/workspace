"""Municipal parking garage.
MEASURED 2024 deck grades, landings, three tower crowns and irregular plan.
FOUND city condition assessment https://www.northamptonma.gov/DocumentCenter/View/38607
and https://www.thornesmarketplace.com/plan-your-visit show arched east and north
bays, ribbed piers, aggregate, glass stair corner, gate equipment.
INFERRED frame spacing along hidden runs, lower ramp repeats.
MADE UP west/south detailing, striping, booth proportions and lamps.
"""
import math
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient
from mesh import Mesh
from letters import sign

NAME='cloud_street_boxes_04_osm_24444898'
IDS=['osm-24444898']
STONE='#f2e4cd'
TRIM='#f6efd9'
GRIT='#dcd5c8'
GLASS='#344249'
IRON='#374447'


def build(b,lod,m,pieces):
    a=math.radians(24)
    c,s=math.cos(a),math.sin(a)
    ring=[(x*c+y*s,y*c-x*s) for x,y in b['ring']]
    site=Polygon(ring)
    q=Mesh()

    def solid(shape,z,d,col):
        p=list(orient(shape).exterior.coords)
        top=[(x,y,z(x,y)) for x,y in p]
        base=[(x,y,h-d) for x,y,h in top]
        q.poly(top[:-1],'concrete',col)
        q.poly(base[-2::-1],'concrete',col)
        for i in range(len(p)-1):
            q.poly([base[i],base[i+1],top[i+1],top[i]],'concrete',col)

    # North aisle loses a storey eastward between level turning aprons.
    for level in ([4] if lod else range(1,5)):
        for x0,x1,y0,y1,slope in [(-50,50,-25,0,0),(-50,-28,0,25,0),
                                  (-28,22,0,25,.059),(22,50,0,25,0)]:
            def grade(x,y):
                return 13.49+.014*abs(y)-slope*(x+28)-(4-level)*2.96
            solid(site.intersection(box(x0,y0,x1,y1)),grade,.34,'#aaa69d')
    if not lod:
        for x in range(-37,36,8):
            q.box(x,x+.72,-.41,.41,-1.2,13.43,'concrete',GRIT)
        for x in range(-38,37,3):
            for y in (-17,-5):
                q.poly([(x+u,v,13.513-.014*v) for u,v in
                        [(0,y),(.09,y),(.09,y+4.7),(0,y+4.7)]],'paint','#eee9d9')
        for x in (-25,2,25):
            q.box(x,x+6,-.19,.19,-1.18,14.35,'concrete',STONE)

    # Columns and spandrels follow the survey, including the chamfer.
    for j,(p,r) in enumerate(zip(ring,ring[1:]+ring[:1])):
        L=math.dist(p,r)
        wall=Mesh()
        B=wall.box
        count=max(1,round(L/8.4))
        if j==7:count=3
        if j==8:count=2
        for k in range(count):
            l=k*L/count
            t=(k+1)*L/count
            # Bevel the oblique street corners at the back of each pier.
            mid=(l+t)/2
            w=t-l
            gate=j==7 and k in (0,2)
            B(l,l+min(.84,w*.32),.03,.68,-1.2,14.55,'concrete',STONE,skip="d")
            for h in (4.7,7.66,10.62,13.58):
                B(l+.115,t-.02,.10,.42,h-.45,h+.91,'concrete',GRIT if h in (4.7,10.62) else STONE)
            if lod:continue
            if not gate:
                B(l+.125,t-.03,.14,.44,-1.2,1.09,'concrete',GRIT,skip="d")
            if w<4 or (j==8 and k==1):continue
            B(mid,mid+.47,.04,.53,7.48,14.52,'concrete',TRIM)
            B(l+.16,l+.67,.025,.09,8.58,14.01,'stone',TRIM)
            B(l+.23,l+.59,.015,.023,7.32,7.68,'stone','#874f47')
            for h in (5.55,11.47):
                B(l+.07,t-.07,.065,.19,h-.08,h+.03,'concrete',TRIM)
                B(l+.103,t-.02,.31,.36,h+.21,h+.27,'metal',IRON)
            # Shallow segmental arches under the belt course.
            def soffit(u):
                return 6.14+.91*(1-(2*u-1)**2)
            for z in range(10):
                x=l+.68+(w-.68)*z/10
                X=x+(w-.68)/10
                h,H=soffit(z/10),soffit((z+1)/10)
                wall.poly([(x,.08,h),(X,.08,H),(X,.08,7.23),(x,.08,7.23)],'concrete',TRIM)
                wall.poly([(x,.08,h),(x,.39,h),(X,.39,H),(X,.08,H)],'concrete',STONE)
            if j in (1,7,8):
                B(l+.35,l+.49,.001,.12,2.7,3.85,'metal',IRON)
                B(l+.3,l+.54,.017,.18,3.54,3.82,'lit_glass','#f0dab0')
            if gate:
                B(mid-2,mid+2,.04,.13,4.39,5.18,'paint','#eee9df')
                sign(wall,'PARKING',mid,.035,4.79,.46,depth=.025,color='#246470')
                for u in (mid-2,mid+2):
                    B(u-.11,u+.11,1.1,1.35,0,1.29,'metal','#e4af26')
                B(mid-1.85,mid-1.21,1.6,2.3,0,1.71,'metal',IRON)
                B(mid-1.79,mid-1.27,1.58,1.62,1.1,1.52,'glass','#7698a5')
                B(mid-1.23,mid+1.8,1.82,1.91,.94,1.05,'paint','#ede9dc')
        prev=ring[j-1]
        nxt=ring[(j+2)%len(ring)]
        def bevel(o,a,b):
            u,v=(a[0]-o[0],a[1]-o[1]),(b[0]-o[0],b[1]-o[1])
            return max(0,(u[0]*v[0]+u[1]*v[1])/abs(u[0]*v[1]-u[1]*v[0]))
        left,right=bevel(p,prev,r),bevel(r,p,nxt)
        wall.v=[(max(left*y,min(x,L-right*y)),y,z) for x,y,z in wall.v]
        q.add(wall,(*p,0),math.atan2(r[1]-p[1],r[0]-p[0]))

    for x,X,y,Y in [(-46,-39.7,-19,-12.9),(2,8.3,12.4,21),(33,39,13.4,22)]:
        shape=site.buffer(-.24).intersection(box(x,y,X,Y))
        solid(shape,lambda u,v:16.26,17.45,TRIM)
        solid(shape.buffer(.08,join_style=2),lambda u,v:16.37,.26,GRIT)
    # Glazed stair on east return, behind the face of the columns.
    p,r=ring[8],ring[0]
    w=Mesh()
    for x in (6.2,8.2,10.2):
        for z in (1.9,5,8.8,11.5):
            w.box(x,x+1.46,.008,.055,z,z+2.31,'glass',GLASS)
            if not lod:w.box(x+.015,x+1.445,.002,.077,z+1.1,z+1.18,'metal',IRON)
    if not lod:
        w.box(8,10.3,.014,.104,.1,2.24,'glass',GLASS)
        w.box(9.11,9.19,0,.13,.12,2.25,'metal',IRON)
        w.box(7.7,10.6,-1.1,.15,2.65,2.85,'metal','#947862')
    q.add(w,(*p,0),math.atan2(r[1]-p[1],r[0]-p[0]))
    m.add(q,yaw=a)
