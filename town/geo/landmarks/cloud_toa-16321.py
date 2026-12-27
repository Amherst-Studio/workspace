"""Garden deck ranch. Roof axes from town records, finishes from card and aerial.
Openings and trim are designed. See the accompanying research note.
"""
from math import atan2, hypot
from mesh import Mesh


NAME = 'Garden deck ranch'
IDS = ['toa-16321']
WALL = ('clapboard', '#e9eae6')
ROOF = 'roof_asphalt'
PALETTE = '#f4f1e5 #e5e6db #465849 #64645e'.split()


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
                if w == 2.56:
                    count = 5
                else:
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

    ridge(-2.9,10,-5.5,2.61,3.88,5.57)
    ridge(-8.45,-2.9,-4.2,2.61,3.47,4.59)
    ridge(2.61,8.3,2.9,8.45,3.23,4.39,cross=True)
    wall((-2.9,-5.5),(10,-5.5),3.88,[(2.39,1.83,2.56,1.38),(5.35,1.39,-.97,2.13),(7.83,1.82,1,1.39),(11.42,1.82,1,1.39)])
    wall((10,-5.5),(10,2.61),3.88,[(2.1,1.12,1.45,1.26),(6.01,1.12,1.45,1.26)])
    wall((10,2.61),(-2.9,2.61),3.88,[(1.5,1.2,1.53,1.21),(4.54,1.57,.89,.82),(7.6,.62,2.84,1.93),(10.38,.38,-.95,2.1)])
    wall((-2.9,2.61),(-2.9,-5.5),3.88,[])
    wall((-8.45,2.61),(-8.45,-2.73),3.47,[(1.39,1,1.64,1.36),(4.24,1,1.58,1.36)])
    wall((-8.45,-2.73),(-2.9,-2.73),3.47,[(1,1.61,.82,1.38),(2.85,1.04,-.95,2.13),(4.55,1.61,.87,1.38)])
    wall((-8.45,8.3),(-8.45,2.61),3.23,[(1.21,.26,-.94,2.1),(3.76,.84,2.64,1.63)])
    wall((-2.9,8.3),(-8.45,8.3),3.23,[(2.79,.82,4.52,1.63)])
    wall((-2.9,2.61),(-2.9,8.3),3.23,[(2.91,.84,4.8,1.63)])
    house.box(-2.88,5.08,2.6,6.32,.12,.34,'wood','#a28165')
    for x in (-2.6,-.2,2.4,4.94):
        house.box(x-.063,x+.063,6.09,6.22,-1.19,1.32,'wood',trim)
    house.box(-2.75,5.07,6.06,6.25,1.32,1.41,'wood',trim)
    if not lod:
        for j in range(43):
            x = -2.52+j*.171
            if min(abs(x+.2),abs(x-2.4)) < .12:
                continue
            house.box(x,x+.043,6.13,6.18,.34,1.32,'wood',trim)
    for k in range(3):
        house.box(-10.08+.25*k,-9.83+.25*k,6.4,7.8,-.93,-.17+.14*k,'concrete','#aaa195')
    # A cheek closes the roof above the recessed porch.
    house.box(-8.44,-8.35,-4.19,-2.73,3.44,3.48,'paint',trim)
    house.box(4.88,5.01,2.65,6.08,1.32,1.41,'wood',trim)
    if not lod:
        for j in range(20):
            y = 2.74+j*.17
            house.box(4.92,4.97,y,y+.046,.34,1.32,'wood',trim)
    # Broad picture light, narrow shutters and a second entry under the lower eave.
    for u,width in [(2.39,2.56),(7.83,1),(11.42,1)]:
        for side in (-1,1):
            x = u-2.9+side*(width/2+.27)
            house.box(x-.18,x+.18,-5.58,-5.51,1.78,3.26,'wood','#55614a')
    house.box(-8.42,-2.91,-4.2,-2.71,-.55,1.01,'concrete','#aaa395')
    house.box(-8.45,-2.9,-4.21,-2.7,3.26,3.45,'paint',trim)
    for x in (-8.25,-6.48,-4.75,-3.1):
        house.box(x-.066,x+.066,-4.14,-4,1.01,3.26,'paint',trim)
    house.box(-3.27,-2.49,-5.89,-5.29,-.52,5.45,'brick','#865540')
    house.box(-3.33,-2.43,-5.96,-5.23,5.45,5.57,'concrete','#837870')
    house.box(1.33,3.59,-7.06,-6.68,-.36,1.09,'stone','#908777')

    m.add(house, yaw=1.3682)
