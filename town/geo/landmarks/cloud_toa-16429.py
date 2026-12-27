"""Three-family cross court. Roof axes from town records, finishes from card and aerial.
Openings and trim are designed. See the accompanying research note.
"""
from math import atan2, hypot
from mesh import Mesh


NAME = 'Three-family cross court'
IDS = ['toa-16429']
WALL = ('clapboard', '#f7e5d1')
ROOF = 'roof_seam'
PALETTE = '#f5f3ee #ede8d8 #494640 #b45e50'.split()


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

    # High eastern gable and the older, lower span meeting it.
    ridge(-14.64,1.65,-6.95,2.39,5.1,7.75)
    ridge(1.65,5.79,-5.06,1.02,4.82,6.97)
    house.extrude([(-7.08,4.06),(-5.04,4.67),(-5.04,4.86),(-7.08,4.23)],1.65,5.79,ROOF,roof)
    ridge(5.79,16.49,-7.12,.96,7.12,9.62)
    ridge(.33,15.31,-4.39,3.07,4.05,5.98,cross=True)
    def paired(xs,step):
        return [(x,z,.98,1.49) for x in xs for z in (.86,.86+step)]
    wall((5.79,-6.95),(16.49,-6.95),7.12,[(x,z,.99,1.46) for x in (1.32,2.93,7.49,9.15) for z in (2.11,4.98)]+[(5.21,1.41,-1.06,2.12),(5.21,4.98,1,1.46)])
    wall((16.49,-6.95),(16.49,.96),7.12,[(x,z,1.04,1.48) for x in (1.75,6.08) for z in (2.11,4.98)])
    wall((16.49,.96),(5.79,.96),7.12,[(x,z,1.05,1.48) for x in (1.75,5.1,8.43) for z in (2.11,4.98)])
    wall((5.79,.96),(5.79,-6.95),7.12,[])
    wall((1.65,-6.95),(5.79,-6.95),4.15,[(1.27,1.37,1.15,1.44),(3.11,1.37,1.15,1.44)])
    wall((5.79,1),(1.65,1),4.82,[(.93,1.83,.92,1.35)])
    wall((1.65,-6.95),(1.65,2.39),5.1,[])
    wall((-14.64,-6.95),(1.65,-6.95),5.1,paired([12.51,14.73],2.62)+[(2.38,.14,-3.28,2.33),(2.38,3.48,1.24,1.32),(7.46,.35,-1,2.1)])
    wall((-14.64,2.39),(-14.64,-6.95),5.1,paired([1.69,7.33],2.62)+[(4.57,.22,-.96,2.11)])
    wall((1.65,2.39),(-14.64,2.39),5.1,paired([7.48,10.4,13.61],2.62))
    wall((-2.88,15.31),(-2.88,2.39),4.05,[(2.23,1,1.11,1.51),(6.37,1,1.11,1.51),(10.33,.26,-1,2.1)])
    wall((2.88,.96),(2.88,15.31),4.05,[(3.37,.87,1.36,1.45),(6.38,1.24,-.97,2.11),(9.55,1.74,1.19,1.38),(12.27,1.74,1.19,1.38)])
    house.box(2.88,4.39,5.6,15.31,-.39,1.2,'wood','#94775e')
    house.box(2.88,4.39,5.6,15.31,3.84,4.05,'paint',trim)
    for y in (5.76,8.9,12.03,15.14):
        house.box(4.11,4.26,y-.075,y+.075,1.2,3.96,'wood',trim)
    wall((4.39,1),(4.39,5.6),4.05,[(2.24,1.74,1.19,1.41)])
    wall((4.39,5.6),(2.88,5.6),4.05,[])
    house.box(-3.07,-2.88,2.38,15.31,3.93,4.04,'paint',trim)
    wall((2.88,15.31),(-2.88,15.31),4.05,[(1.52,.94,1.2,1.46),(4.21,.94,1.2,1.46)])
    house.box(-4.58,-2.89,2.37,5.39,-1.14,4.31,*WALL)
    house.extrude([(2.34,4.24),(5.46,4.02),(5.46,4.24),(2.34,4.46)],-4.64,-2.78,ROOF,roof)
    # Two tiers at the south porch, the upper one enclosed.
    gallery_front = house
    house = Mesh()
    wall((-10,-9.74),(-4,-9.74),2.45,[(1.1,.55,1.44,1.61),(3,.55,1.44,1.61),(4.9,.55,1.44,1.61)],base_z=.12)
    gallery_front.add(house,(0,0,2.92))
    house = gallery_front
    gallery = Mesh()
    gallery.box(-10,-4,-9.74,-6.92,2.8,3.04,'wood',trim)
    for x in (-9.88,-8.55,-5.38,-4.12):
        gallery.box(x-.08,x+.08,-9.7,-9.54,.25,2.8,'wood',trim)
    gallery.box(-10,-4,-9.74,-6.93,-.45,.26,'wood','#908579')
    gallery.extrude([(-9.84,5.33),(-6.91,5.82),(-6.91,5.99),(-9.84,5.5)],-10.1,-3.9,ROOF,roof)
    for j in range(3):
        gallery.box(-7.94,-6.22,-10.68+j*.31,-10.37+j*.31,-.77,-.22+j*.16,'concrete','#9d958b')
        gallery.box(-15.96+j*.27,-15.69+j*.27,-2.92,-1.45,-.92,-.4+j*.2,'concrete','#9d958b')
    house.add(gallery)
    for x in (-10,-4):
        house.box(x-.04,x+.04,-9.75,-6.93,3.02,5.36,*WALL)
    # Screened gable vent and service cabinet at the return.
    house.box(16.48,16.56,-3.44,-2.72,7.54,8.27,'metal',dark)
    if not lod:
        for j in range(6):
            z = 7.57+j*.12
            house.box(16.54,16.63,-3.48,-2.68,z,z+.064,'paint',trim)
        house.box(-4.76,-4.56,3.34,3.94,1.08,1.85,'metal','#75797b')
        house.tube((-4.69,3.57,-.5),(-4.69,3.57,1.1),.043,n=6,slot='metal',color=dark)
    house.box(16.47,16.65,-7,1.02,6.91,7.15,'paint',trim)
    for x,y,z,w,d in [(-10.79,-3.79,8.88,1.59,1.52),(.13,-2.68,8.59,.84,.94),(11.11,-3.44,10.8,.99,.96)]:
        house.box(x,x+w,y,y+d,z-2,z,'brick','#854737')
        house.box(x-.06,x+w+.06,y-.06,y+d+.06,z,z+.13,'concrete','#91887c')

    m.add(house, yaw=0.17835)
