"""Card 284. The front faces NNW. Local +X is towards the chimney.
Survey in metres from class 2 ground. See out/research/toa-10244.md.
"""
from math import cos, sin, radians
from shapely.geometry import Polygon, box
from shapely import constrained_delaunay_triangles, get_parts
from mesh import Mesh

NAME = 'cloud_toa_10244'
IDS = ['toa-10244']
YAW = radians(200.36)
GREEN = '#6a775f'
FASCIA = '#424c46'
IVORY = '#e7e4d9'
ROOF = '#938b6c'
STONE = '#75716a'


def build(b, lod, m, pieces):
    house = Mesh()
    c, s = cos(YAW), sin(YAW)
    outline = Polygon([(c*x+s*y, c*y-s*x) for x,y in b['ring']])
    # Enclosed entry, and the two angled corners of the rear garden room.
    plan = outline.union(box(.05,-9.27,2.77,-7.9))
    eaves = plan.buffer(.29, join_style=2)
    planes = []

    def pitch(bounds, dx, dy, z):
        planes.append((eaves.intersection(box(*bounds)), (dx,dy,z)))

    # Steep north face, short return into the shallower back slope.
    pitch((-4.15,-8.31,6.94,-4.34),0,.87,12.23)
    pitch((-4.15,-4.34,6.94,-2.88),0,-.89,4.5916)
    pitch((-4.15,-2.88,6.94,1.53),0,-.55,5.5708)
    # High transverse gable running to the rear.
    pitch((-2.68,-4.32,1.66,2.13),.877,0,7.09)
    pitch((1.66,-4.32,5.55,2.13),-.877,0,10.00164)
    # Low rear return.
    pitch((-2.95,1.35,7.43,4.57),0,-.21,3.945)
    # East return and its long perpendicular wing.
    pitch((-9.8,-7.6,-3.9,-3.87),0,.90,9.94)
    pitch((-9.8,-3.87,-3.9,.46),0,-.89,3.0127)
    pitch((-8.72,-3.9,-5.52,13.4),.89,0,10.816)
    pitch((-5.52,-3.9,-2.25,13.4),-.89,0,.9904)
    # West ridge and the crossing hip above the clipped bay.
    pitch((6.42,-5.65,12.1,-2.89),0,.72,9.32)
    pitch((6.42,-2.89,12.1,.55),0,-.88,4.696)
    pitch((6.42,-2.89,9.10,5.65),.82,0,-.2228)
    pitch((9.10,-2.89,12.1,5.65),-.82,0,14.7012)
    pitch((-.24,-9.65,1.41,-7.74),.51,0,3.02)
    pitch((1.41,-9.65,3.06,-7.74),-.51,0,4.4582)

    def height(k,p):
        return k[0]*p[0]+k[1]*p[1]+k[2]

    def above(k,h):
        # Half-plane on the high side of a valley.
        a,d,z = (i-j for i,j in zip(k,h))
        norm = (a*a+d*d)**.5
        if norm < 1e-8:
            return eaves if z>0 else Polygon()
        u,v = a/norm,d/norm
        t = -z/norm
        if abs(t)>35:
            return eaves if t<0 else Polygon()
        return Polygon([(u*r-v*w,v*r+u*w) for r,w in
                        [(t,-40),(45,-40),(45,40),(t,40)]])

    facets = []
    for i,(poly,k) in enumerate(planes):
        for j,(other,h) in enumerate(planes):
            if i!=j and poly.intersects(other):
                poly = poly.difference(other.intersection(above(h,k)))
        # Both rear wings end in hips rather than vertical gables.
        cap = (0,-.87,14.69) if i in (8,9) else (0,-.84,9.785)
        if i in (8,9,12,13):
            mask = above(k,cap)
            facets.append((poly.intersection(mask),cap))
            poly = poly.difference(mask)
        facets.append((poly,k))

    def faces(poly):
        for tri in get_parts(constrained_delaunay_triangles(poly)):
            if tri.area > 1e-6:
                pts=list(tri.exterior.coords)[:-1]
                yield pts if tri.exterior.is_ccw else pts[::-1]

    def side(a,b,z0,z1,slot,colour):
        house.poly([(*a,z0),(*b,z0),(*b,z1[1]),(*a,z1[0])],slot,colour)

    # Roof slabs. Clip the walls separately, so the underside at the wall
    # follows each pitch even at a stepped cheek or the end of a valley.
    upper = [(-1.97,3.48,.94,1.32),(1.41,3.77,.9,1.11),(4.56,3.48,.91,1.32)]
    cheek = [(-6.74,4.32,.84,1.16),(-4.35,6.21,.74,1.21)]

    def upper_wall(a,d,ha,hb):
        on_front = abs(a[1]+8)<.025 and abs(d[1]+8)<.025 and d[0]>a[0]
        on_cheek = abs(a[0]+4.15)<.025 and abs(d[0]+4.15)<.025 and d[1]<a[1]
        if not (on_front or on_cheek):
            side(a,d,2.47,(ha,hb),'clapboard',GREEN)
            return
        l,r = (a[0],d[0]) if on_front else (-a[1],-d[1])
        wall=Polygon([(l,2.47),(r,2.47),(r,hb),(l,ha)])
        for u,z,w,h in upper if on_front else cheek:
            if on_cheek:
                u=-u
            wall=wall.difference(box(u-w/2,z,u+w/2,z+h))
        for tri in faces(wall):
            house.poly([(x,-8,z) if on_front else (-4.15,-x,z) for x,z in tri],
                       'clapboard',GREEN)

    for poly,k in facets:
        # Extend the rake out over the lower east return. The wall stays
        # at the measured inset and the low roof continues up to that wall.
        slab=poly
        if k in [plane for _,plane in planes[:3]]:
            slab=poly.union(eaves.intersection(box(-4.46,poly.bounds[1],-4.15,poly.bounds[3])))
        for pts in faces(slab):
            top=[(*p,height(k,p)) for p in pts]
            house.poly(top,'roof_asphalt',ROOF)
            house.poly([(x,y,z-.16) for x,y,z in reversed(top)],'wood',FASCIA)
        wall_plan = outline if k[2]==12.23 else plan
        for area,cap in [(slab,True),(poly.intersection(wall_plan),False)]:
            for part in get_parts(area):
                if part.area < 1e-5:
                    continue
                for ring in [part.exterior,*part.interiors]:
                    pts=list(ring.coords)
                    if ring.is_ccw != (ring==part.exterior):
                        pts.reverse()
                    for a,d in zip(pts,pts[1:]):
                        if (a[0]-d[0])**2+(a[1]-d[1])**2<1e-7:
                            continue
                        ha,hb=height(k,a),height(k,d)
                        if cap:
                            house.poly([(*a,ha-.16),(*d,hb-.16),(*d,hb),(*a,ha)],'wood',FASCIA)
                        else:
                            if abs(a[1]+4.34)<.001 and abs(d[1]+4.34)<.001:
                                # Continuous ridge, no dividing wall inside the attic.
                                continue
                            upper_wall(a,d,ha-.16,hb-.16)

    # Ground storey. Cut out the observed openings before fitting joinery.
    def window(x,y,z,w,h,cols=3,rows=4,target=house):
        left,right=x-w/2,x+w/2
        if lod:
            target.box(left,right,y-.04,y+.1,z,z+h,'wood',IVORY,skip='b')
            target.poly([(u,y-.047,t) for u,t in
                         [(left+.065,z+.06),(right-.065,z+.06),
                          (right-.065,z+h-.07),(left+.065,z+h-.07)]],
                        'glass','#314046')
            return
        def rail(l,r,base,top,depth=.055):
            target.box(l,r,y-depth,y+.11+depth*.2,base,top,'wood',IVORY,skip='b')
        target.box(left+.044,right-.044,y+.089,y+.137,z+.01,z+h-.04,'glass','#26343a')
        for u in [left,right-.072]:
            rail(u,u+.072,z,z+h)
        rail(left+.072,right-.072,z+h-.083,z+h)
        rail(left-.05,right+.05,z-.045,z+.035,.11)
        if rows%2==0:
            rail(left+.072,right-.072,z+h*.5-.025,z+h*.5+.025,.023)
        if y > -9:
            rail(left-.027,right+.027,z+h,z+h+.039,.087)
        if z>.7:
            rail(left+.03,right-.03,z-.085,z-.045,.037)
        if not lod:
            for j in range(1,cols):
                u=left+.07+(w-.14)*j/cols
                rail(u-.011,u+.011,z+.035,z+h-.083,-.045)
            for j in range(1,rows):
                if j*2!=rows:
                    v=z+.035+(h-.118)*j/rows
                    rail(left+.072,right-.072,v-.011,v+.011,-.053)

    for x,z,w,h in upper:
        window(x,-8,z,w,h)
    gable=Mesh()
    for y,z,w,h in cheek:
        window(-y,-4.15,z,w,h,2,4,gable)
    house.add(gable,yaw=radians(-90))

    openings=[(-6.04,-7.23,.84,.98,1.39),(-2.75,-8,.84,.71,1.42),
              (-1.97,-8,.84,.76,1.42),(-1.19,-8,.84,.71,1.42),
              (3.62,-8,.87,.76,1.36)]
    pts=list(plan.exterior.coords)
    if not plan.exterior.is_ccw:
        pts.reverse()
    for a,d in zip(pts,pts[1:]):
        side(a,d,-1.03,(.19,.19),'stone',STONE)
        cut=[o for o in openings if abs(o[1]-a[1])<.03 and a[0]<o[0]<d[0]]
        if abs(a[1]+9.27)<.01 and d[0]>a[0]:
            cut=[(1.41,-9.27,.29,1.85,2.18)]
        if not cut:
            side(a,d,.19,(2.47,2.47),'clapboard',GREEN)
            continue
        panel=box(a[0],.19,d[0],2.47)
        for x,y,z,w,h in cut:
            panel=panel.difference(box(x-w/2,z,x+w/2,z+h))
            if h<2:
                window(x,y,z,w,h)
        for tri in faces(panel):
            house.poly([(x,a[1]+(d[1]-a[1])*(x-a[0])/(d[0]-a[0]),z)
                        for x,z in tri],'clapboard',GREEN)

    # The entry has a divided light leaf between narrow sidelights.
    for x in (.69,2.13):
        window(x,-9.27,.29,.41,2.18,1,5)
    window(1.41,-9.27,.69,1.03,1.78,3,5)
    house.box(.895,1.925,-9.31,-9.13,.29,.69,'wood',IVORY)
    if not lod:
        house.box(.952,1.868,-9.322,-9.295,.357,.592,'wood','#cecdc0')
        house.box(.908,.957,-9.341,-9.301,1.19,1.35,'metal','#695d47')
        house.tube((.932,-9.34,1.29),(.932,-9.405,1.29),.03,.042,10,'metal','#ab9261')
        house.box(.245,.375,-9.36,-9.255,1.87,2.06,'metal','#383932')
        house.box(.28,.34,-9.45,-9.34,1.93,1.98,'metal',FASCIA)
        house.tube((.31,-9.43,1.88),(.31,-9.43,2.04),.089,.089,12,'glass','#ece4cc')
        for z in (1.855,2.04):
            house.box(.202,.418,-9.53,-9.32,z,z+.025,'metal','#37382f')
        for x in (-4.10,6.59):
            house.box(x-.055,x+.055,-8.04,-7.98,.2,5.03,'wood',FASCIA)
    house.box(.52,2.3,-9.42,-9.12,.235,.30,'stone',STONE)
    house.box(.41,2.41,-9.355,-9.24,2.47,2.60,'wood',IVORY)
    for i in range(4):
        y=-10.40-.31*i
        rear=-9.27 if not i else y+.31
        level=.26-.172*i
        house.box(.28,2.54,y,rear,-.60,level-.052,'stone',STONE,skip='du' if i else 'bdu')
        house.box(.263,2.557,y-.022,rear,level-.052,level,'stone','#888478')
    house.box(6.58,7.29,-5.12,-3.67,5.7,9.49,'brick','#8a7062')
    house.box(6.49,7.38,-5.2,-3.59,9.49,9.62,'concrete','#716f68')
    if not lod:
        # Narrow trim at the porch corners and the shadow below the chimney cap.
        for x in (.065,2.755):
            house.box(x-.043,x+.043,-9.314,-9.24,.20,2.86,'wood',FASCIA)
        house.box(6.545,7.325,-5.155,-3.635,9.32,9.43,'brick','#705b50')
        for x0,x1,y,z in [(-4.39,6.89,-8.30,4.90),(-9.64,-4.47,-7.51,3.06)]:
            house.box(x0,x1,y-.039,y+.02,z,z+.058,'wood','#343f39')
    m.add(house,yaw=YAW)
