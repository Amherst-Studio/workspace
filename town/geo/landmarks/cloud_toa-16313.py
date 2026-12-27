"""Connected duplex. Roof axes from town records, finishes from card and aerial.
Openings and trim are designed. See the accompanying research note.
"""
from math import atan2, hypot
from mesh import Mesh


NAME = 'Connected duplex'
IDS = ['toa-16313']
WALL = ('clapboard', '#e5e6e4')
ROOF = 'roof_seam'
PALETTE = '#f3f3ea #d7d7cd #eeeede #c8c8b9'.split()


def build(b, lod, m, pieces):
    house = Mesh()
    trim, sash, door, roof = PALETTE
    dark = '#37424a'

    def wall(a, end, height, bays, material=WALL, base_z=-1.2):
        # Each bay gives station, sill, width and height. Negative widths are doors.
        dx, dy = end[0]-a[0], end[1]-a[1]
        length = hypot(dx, dy)
        f = Mesh()
        def panel(l, r, z, top, slot, color, y=0):
            if r-l > .001 and top-z > .001:
                f.poly([(l,y,z),(r,y,z),(r,y,top),(l,y,top)],slot,color)

        panel(0,length,base_z,.12,'concrete','#938c80')
        holes = []
        for x,z,w,h in bays:
            l,r,t = x-abs(w)/2,x+abs(w)/2,z+h
            assert 0 < l < r < length and t < height, (length,x,z,w,h,height)
            holes.append((l,r,z,t))
            entry = w < 0
            panel(l,r,z,t,'paint' if entry else 'glass',door if entry else dark,-.025 if lod else .13)
            if lod:
                panel(l-.05,r+.05,t,t+.095,'paint',trim,-.045)
                continue
            for u in [l,r]:
                f.box(u-.042,u+.042,-.066,.14,z,t,'paint',trim)
            f.box(l-.05,r+.05,-.085,.14,t,t+.09,'paint',trim)
            f.box(l-.075,r+.075,-.14,.14,z-.073,z,'paint',trim)
            if entry:
                f.box(r-.18,r-.12,.018,.14,z+.9,z+1.05,'metal','#b39255')
                if w < -2:
                    for j in range(1,5):
                        panel(l+.05,r-.05,z+j*h/5,z+j*h/5+.025,'metal',sash,.105)
                else:
                    panel(l+.15,r-.15,t-.88,t-.16,'glass',dark,.09)
                    f.box(x-.02,x+.02,.05,.1,t-.88,t-.16,'paint',trim)
                    f.box(l-.32,l-.17,-.18,0,t-.36,t-.11,'lit_glass','#ffdb9c')
                    f.box(l-.35,l-.14,-.22,0,t-.11,t-.055,'metal',dark)
                    f.box(l-.28,r+.28,-.86,-.01,-.65,z-.025,'concrete','#aaa397','bd')
                    if z > .3:
                        f.box(l-.32,r+.32,-1.17,-.86,-.6,z-.17,'concrete','#97948a','bd')
            else:
                count = max(1,round(w/.85))
                f.box(l+.04,r-.04,.018,.14,z+h*.49,z+h*.49+.05,'paint',sash)
                for j in range(1,count):
                    u = l+j*w/count
                    f.box(u-.034,u+.034,-.03,.12,z,t,'paint',sash)
        if lod:
            panel(0,length,.12,height,*material)
        else:
            cuts = sorted({0,length,*[u for l,r,_,_ in holes for u in (l,r)]})
            for l,r in zip(cuts,cuts[1:]):
                base = .12
                for u,v,z,t in sorted(holes,key=lambda q:q[2]):
                    if u <= (l+r)/2 <= v:
                        assert z >= base
                        panel(l,r,base,z,*material)
                        base = t
                panel(l,r,base,height,*material)
            f.box(.01,.10,-.045,.015,.12,height,'paint',trim,'bud')
            f.box(length-.1,length-.01,-.045,.015,.12,height,'paint',trim,'bud')
            if length > 5:
                f.tube((.2,-.07,.08),(.2,-.07,height),.052,n=6,slot='metal',color=trim)
        house.add(f,(*a,0),atan2(dy,dx))

    def ridge(x,X,y,Y,e,h,left=0,right=0,cross=False):
        # End setbacks distinguish a hip from a gable.
        p = Mesh()
        mid = (y+Y)/2
        A,B,C,D = (x,y,e),(X,y,e),(X,Y,e),(x,Y,e)
        L,R = (x+left,mid,h),(X-right,mid,h)
        for face in [(A,B,R,L),(C,D,L,R)]:
            p.poly(face,ROOF,roof)
        for face,hip in [((D,A,L),left),((B,C,R),right)]:
            p.poly(face,ROOF if hip else WALL[0],roof if hip else WALL[1])
            if not hip and not lod:
                for k in face[:2]:
                    p.tube(k,face[2],.095,n=6,color=trim)
        if not lod:
            p.tube(L,R,.078,n=6,caps=False,color=roof)
            for v in (y,Y):
                p.box(x,X,v-.09,v+.09,e-.16,e+.02,'paint',trim,'lr')
        house.add(p,yaw=1.57079632679 if cross else 0)

    # Street block, recessed link and lower carriage wing.
    ridge(-12.62,-2.19,-3,5.42,6.2,8.69)
    ridge(-2.19,6,-2.3,4.52,4.13,6.35)
    # Wide shed dormer over the rear half of the connector.
    house.extrude([(1.11,6.18),(4.52,5.46),(4.52,5.64),(1.11,6.36)],-2.15,1.9,ROOF,roof)
    house.box(-2.15,1.9,1.14,4.51,4.09,5.49,*WALL)
    for x in (-1.41,.63):
        house.box(x,x+.91,4.5,4.57,4.33,5.21,'paint',trim)
        house.box(x+.08,x+.83,4.56,4.6,4.42,5.12,'glass',dark)
    house.box(3.26,4.51,-1.98,1.12,4.23,6.11,*WALL)
    house.box(3.19,4.58,-2.04,1.15,6.11,6.25,ROOF,roof)
    house.box(3.42,4.35,-2.01,-1.93,4.94,5.96,'paint',trim)
    house.box(3.5,4.27,-2.02,-1.97,5.02,5.88,'glass',dark)
    house.box(3.47,4.31,-2.06,-2.015,5.42,5.47,'paint',trim)
    ridge(6,15,-3.28,4.52,2.86,5)
    ridge(-9.02,-2.95,2.03,7.92,3.24,5.01,cross=True)
    def sash_pair(xs):
        return [(u,z,.96,1.48) for u in xs for z in (1,3.99)]
    wall((-12.62,5.42),(-12.62,-3),6.2,sash_pair([1.52,4.21,6.91]))
    wall((-12.62,-3),(-2.19,-3),6.2,sash_pair([1.15])+[(3.41,.31,-1,2.13),(3.41,3.99,.96,1.48),(8.5,4.06,.96,1.4)])
    wall((-2.19,5.42),(-12.62,5.42),6.2,sash_pair([1.52,4.2,8.2]))
    wall((-2.19,-3),(-2.19,5.42),6.2,[])
    wall((-2.19,-2.3),(6,-2.3),4.13,[(1.28,.8,.89,1.54),(3.71,.46,-.95,2.12),(6.48,.8,.96,1.54)]+[(u,3.32,.64,.42) for u in (.85,2.72,5.97)])
    wall((6,4.52),(-2.19,4.52),4.13,[(u,.92,1,1.51) for u in (1.46,3.15,6.61)])
    wall((6,-2.3),(6,4.52),4.13,[])
    wall((-7.92,-9.02),(-2.03,-9.02),3.24,[(1.15,.22,-.94,2.11),(3.09,.89,.83,1.52),(4.94,.89,.83,1.52)])
    for a,d in [((-7.92,-3),(-7.92,-9.02)),((-2.03,-9.02),(-2.03,-3))]:
        wall(a,d,3.24,[(1.63,.9,1,1.46),(4.32,.9,1,1.46)])
    wall((6,-3.28),(15,-3.28),2.86,[(3.27,.48,-2.87,2.21),(7.01,.48,-2.87,2.21)])
    wall((15,4.52),(6,4.52),2.86,[(2.15,.95,1.02,1.2),(6.62,.95,1.02,1.2)])
    wall((15,-3.28),(15,4.52),2.86,[(3.9,1,1.72,1.14)])
    wall((6,-2.3),(6,-3.28),2.86,[])
    house.box(-12.58,-8,-4.6,-3,.07,.27,'wood','#95806b')
    house.box(-12.62,-7.95,-4.68,-2.95,2.83,3,'roof_seam',roof)
    for x in (-12.39,-10.34,-8.16):
        house.box(x-.075,x+.075,-4.53,-4.38,.27,2.83,'paint',trim)
    for x in (9.27,13.01):
        for j in range(6):
            u = x-1.25+j*.43
            house.box(u,u+.35,-3.32,-3.25,1.66,2.1,'glass',dark)
    house.box(-5.01,-4.42,-6.23,-5.65,4.26,6.48,'brick','#975d4c')
    house.box(-10,-9.38,.23,.88,7.5,9.39,'brick','#834a39')

    m.add(house, yaw=0.57438)
