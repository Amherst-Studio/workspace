"""Staggered garden row. Roof axes from town records, finishes from card and aerial.
Openings and trim are designed. See the accompanying research note.
"""
from math import atan2, hypot
from mesh import Mesh


NAME = 'Staggered garden row'
IDS = ['toa-16446']
WALL = ('brick', '#984f3c')
ROOF = 'roof_asphalt'
PALETTE = '#e7e0cb #d7d7cb #586450 #aba99f'.split()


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

    # Four different runs, rising to a hipped northwestern cap.
    ridge(-27.37,-16.24,-5.78,5.31,5.16,6.99)
    ridge(-16.24,.19,-7.01,4.22,5.12,6.99)
    ridge(.19,16.56,-5.31,5.84,5.76,7.55)
    ridge(16.56,28.01,-3.26,7.12,5.91,8.01,right=5.08)
    boards = ('board_batten','#b0a88c')
    def pairs(xs,step=2.5):
        return [(x,z,w,1.24) for x,w in xs for z in (.85,.85+step)]
    def stoop(x,y):
        base = .37 if x>0 else .17
        for k in range(2 if x<0 else 1):
            house.box(x-1,x+1,y-1.66-.32*k,y-1.32-.32*k,-.74,base-.17*(k+1),'concrete','#978e83')
        house.box(x-1.21,x+1.21,y-1.38,y+.02,2.72,2.86,'metal',dark)
        house.box(x-1.16,x+1.16,y-1.31,y,-.74,base,'concrete','#9d9384')
        for u in [x-.99,x+.99]:
            house.box(u-.06,u+.06,y-1.19,y-1.07,base,2.72,'paint',trim)
    def entry(x,z=.21):
        return [(x,z,-1.07,2.11),(x,3.34,1.33,1.31)]
    wall((-27.37,-5.78),(-16.24,-5.78),5.16,pairs([(1.63,1.25),(4.09,2.23),(9.48,1.37)])+entry(7.09),boards)
    stoop(-20.28,-5.78)
    wall((-16.24,-7.01),(.19,-7.01),5.12,pairs([(1.63,1.37),(4.93,2.48),(11.56,2.48),(14.81,1.37)])+entry(8.22))
    stoop(-8.02,-7.01)
    wall((.19,-5.31),(16.56,-5.31),5.76,pairs([(2,2.16),(5,1.11),(11.39,1.11),(14.38,2.16)],2.77)+entry(8.19,.41),boards)
    stoop(8.38,-5.31)
    wall((16.56,-3.26),(28.01,-3.26),5.91,pairs([(1.74,1.42),(7.31,2.34),(9.95,1.37)],2.81)+entry(4.24,.42))
    stoop(20.8,-3.26)
    wall((-27.37,5.31),(-27.37,-5.78),5.16,pairs([(2.41,1.13),(8.69,1.13)]))
    wall((28.01,-3.26),(28.01,7.12),5.91,pairs([(3.61,1.31),(6.77,1.31)],2.73))
    wall((28.01,7.12),(16.56,7.12),5.91,pairs([(2.21,2.53),(5.55,1.21),(8.9,2.47)],2.73),boards)
    wall((16.56,5.84),(.19,5.84),5.76,pairs([(1.71,1.47),(4.51,1.91),(10.47,2.34),(14.48,1.63)],2.73)+entry(7.34,.48))
    wall((.19,4.22),(-16.24,4.22),5.12,pairs([(1.83,1.32),(5.07,2.44),(8.27,1.2),(11.42,2.44),(14.66,1.32)]),boards)
    wall((-16.24,5.31),(-27.37,5.31),5.16,pairs([(1.53,1.32),(4.26,1.99),(9.54,1.33)])+entry(7.13))
    for x,y,Y,h in [(-16.24,-7.01,5.31,5.16),(.19,-7.01,5.84,5.76),(16.56,-5.31,7.12,5.91)]:
        wall((x+.012,y),(x+.012,Y),h,[])
        wall((x-.018,Y),(x-.018,y),h-.03,[],boards)
    if not lod:
        for x,y,z in [(-23,-.2,6.99),(-13,-1.4,6.99),(-3,-1.4,6.99),(5,.21,7.55),(13,.21,7.55),(20,1.9,8.01)]:
            house.tube((x,y,z-.28),(x,y,z+.39),.134,n=8,slot='metal',color=dark)
            house.box(x-.2,x+.2,y-.2,y+.2,z+.39,z+.46,'metal',dark)

    m.add(house, yaw=2.24452)
