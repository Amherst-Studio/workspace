"""Twin hipped courts. Roof axes from town records, finishes from card and aerial.
Openings and trim are designed. See the accompanying research note.
"""
from math import atan2, hypot
from mesh import Mesh


NAME = 'Twin hipped courts'
IDS = ['toa-16480']
WALL = ('brick', '#924e3e')
ROOF = 'roof_asphalt'
PALETTE = '#ece7db #dad3bb #344f52 #b8b8af'.split()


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

    # East circulation projections and opposing west stair bays.
    ridge(-23.59,0,-7.3,5.98,6.23,8.96,left=6.45)
    ridge(0,23.64,-5.94,7.27,5.33,8.04,right=6.44)
    shake = ('wall_shingle','#a4957b')
    def outside(x,y,e,sign):
        base = (.73 if sign==1 else .54) if x<0 else .18
        # Two recessed stacks of windows flanking each projection.
        def pt(u,v):
            return x+sign*u,y+sign*v
        wall(pt(-11.79,0),pt(-2.8,0),e,[(u,z if w<2 else z-.35,w,1.35 if w<2 else 1.95) for u,w in [(1.93,1.34),(5.97,2.78)] for z in (.84,3.54)])
        wall(pt(2.8,0),pt(11.79,0),e,[(u,z if w<2 else z-.35,w,1.35 if w<2 else 1.95) for u,w in [(3.02,2.78),(7.06,1.34)] for z in (.84,3.54)])
        wall(pt(-2.8,0),pt(-2.8,-1.38),e-.5,[],shake)
        wall(pt(2.8,-1.38),pt(2.8,0),e-.5,[],shake)
        wall(pt(-2.8,-1.38),pt(2.8,-1.38),e-.5,[(2.8,base,-1.15,2.11),(2.8,base+2.45,1.64,1.78),(1.04,1.3,.7,.93),(4.56,1.3,.7,.93)],shake)
        canopy = Mesh()
        canopy.extrude([(-1.51,e-.65),(.14,e-.1),(.14,e+.06),(-1.51,e-.49)],-2.91,2.91,ROOF,roof)
        canopy.box(-1.42,1.42,-2.66,-1.35,base+2.22,base+2.38,'metal',dark)
        canopy.box(-1.34,1.34,-2.56,-1.36,-.81,base-.037,'concrete','#a59887')
        if x>0:
            for j in range(3):
                canopy.box(-1,1,-2.88-j*.32,-2.56-j*.32,-.87,-.02-.17*j,'concrete','#aaa193')
        for side in (-1,1):
            u=side*1.24
            canopy.box(u-.05,u+.05,-2.56,-2.46,base-.037,base+2.22,'metal',dark)
            l,r=sorted((side*2.85,side*7.13))
            for z in (.45,3.13):
                canopy.box(l,r,-1.33,0,z-.18,z,'wood','#74604e')
                canopy.box(l,r,-1.34,-1.25,z+.91,z+1,'metal',dark)
                for X in (l+.06,r-.06):
                    canopy.box(X-.045,X+.045,-1.32,-1.23,z,z+.91,'metal',dark)
                    canopy.box(X-.046,X+.046,-1.25,-.02,z+.91,z+1,'metal',dark)
                if not lod:
                    for j in range(1,25):
                        X=l+j*.171
                        canopy.box(X-.017,X+.017,-1.3,-1.26,z,z+.91,'metal',dark)
            canopy.box(l+.03,l+.13,-1.21,-1.11,-.56,2.95,'wood',trim)
            canopy.box(r-.13,r-.03,-1.21,-1.11,-.56,2.95,'wood',trim)
        house.add(canopy,(x,y,0),0 if sign==1 else 3.14159265359)
    for x,y,Y,e in [(-11.79,-7.3,5.98,6.23),(11.79,-5.94,7.27,5.33)]:
        outside(x,y,e,1)
        outside(x,Y,e,-1)
    for a,end,h in [((-23.58,5.98),(-23.58,-7.3),6.23),((23.58,-5.94),(23.58,7.27),5.33)]:
        wall(a,end,h,[(u,z,1.26,1.36) for u in (2.32,5.18,8.05,10.92) for z in (.88,3.54)])
    wall((0,-7.3),(0,5.98),6.23,[])
    wall((0,7.27),(0,5.98),5.33,[])

    m.add(house, yaw=1.55249)
