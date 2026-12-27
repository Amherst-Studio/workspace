"""Solar gallery. See out/research/toa-16399.md for survey and elevation evidence."""
from math import pi
from mesh import Mesh

IDS = ['toa-16399']
NAME = 'Solar gallery'


def build(b, lod, m, pieces):
    siding = 'wall_shingle'
    body, trim, accent, slate = '#b19a7c', '#916344', '#854528', '#a5896b'
    house = Mesh()
    box = house.box

    def roof(x0, x1, section, base, across=False, verge=.24):
        """Measured break points in a vertical section, including eaves."""
        part = Mesh()
        if across:
            x0, x1 = -x1, -x0
        if base is not None:
            profile = [(section[0][0], base)] + [(y, z-.08) for y, z in section] + [(section[-1][0], base)]
            part.extrude(profile, x0, x1, siding, body)
        pitch0 = (section[1][1]-section[0][1])/(section[1][0]-section[0][0])
        pitch1 = (section[-1][1]-section[-2][1])/(section[-1][0]-section[-2][0])
        section = [(section[0][0]-.21,section[0][1]-.21*pitch0), *section[1:-1],
                   (section[-1][0]+.21,section[-1][1]+.21*pitch1)]
        for (u, z), (v, h) in zip(section, section[1:]):
            part.extrude([(u,z), (v,h), (v,h-.14), (u,z-.14)],
                         x0-verge, x1+verge, 'roof_asphalt', slate)
            if not lod:
                for edge in (x0-verge, x1+verge):
                    part.extrude([(u+.006,z+.008), (v-.006,h+.008), (v-.006,h-.17), (u+.006,z-.17)],
                                 edge-.035, edge+.035, 'paint', trim)
        for u,z in (section[0],section[-1]):
            part.box(x0-verge-.015,x1+verge+.015,u-.055,u+.055,z-.18,z+.01,'paint',trim)
        house.add(part, yaw=-pi/2 if across else 0)

    def wall(x, y, side, length, height, openings, floor=.22):
        # Along the wall from the viewer's left. Cut out each opening before
        # fitting its jambs so the pane can sit behind the siding.
        panel = Mesh()
        def slab(u,v,z,h,d,e,slot,color):
            if lod:
                d = 0 if d > 0 else d
                panel.poly([(u,d,z),(v,d,z),(v,d,h),(u,d,h)],slot,color)
            else:
                panel.box(u,v,d,e,z,h,slot,color,skip='blrud' if d in (0,.025) else 'ud' if d == -.045 else '')
        slab(0,length,-1.2,floor,.025,.16,'concrete','#89847b')
        cuts = sorted({0,length} | {u+s*w/2 for u,z,w,h,kind in openings for s in (-1,1)})
        for l,r in zip(cuts,cuts[1:]):
            bottom = floor
            for u,z,w,h,kind in sorted(openings,key=lambda o:o[1]):
                if not abs((l+r)/2-u)<w/2:
                    continue
                if z>bottom+.001:
                    slab(l,r,bottom,z,0,.14,siding,body)
                bottom=z+h
            if height>bottom:
                slab(l,r,bottom,height,0,.14,siding,body)
        for u,z,w,h,kind in openings:
            a,b,t=u-w/2,u+w/2,z+h
            door=kind=='door'
            garage=kind=='bay'
            color=accent if door else trim if garage else '#304856'
            slab(a,b,z,t,.078,.135,'wood' if door or garage else 'glass',color)
            if lod:
                continue
            for j in (a,b):
                slab(j-.06,j+.06,z,t,-.075,.079,'paint',trim)
            slab(a-.085,b+.085,t,t+.105,-.093,.073,'wood',trim)
            slab(a-.09,b+.09,z-.07,z,-.15,.072,'wood',trim)
            if door:
                slab(a+.15,b-.15,z+1.14,t-.2,.045,.08,'glass','#253943')
                for j in (a+.16,b-.16):
                    slab(j-.022,j+.022,z+.2,z+.93,.035,.08,'wood',accent)
                slab(b-.2,b-.12,z+.89,z+1.08,-.035,.075,'metal','#c19b59')
                slab(b+.19,b+.36,t-.46,t-.16,-.18,-.02,'metal','#383633')
                slab(b+.215,b+.335,t-.41,t-.22,-.19,-.18,'lit_glass','#ffe1ac')
            elif garage:
                for row in range(1,5):
                    j=z+row*h/5
                    slab(a+.06,b-.06,j,j+.023,.046,.078,'metal','#746e65')
                for col in range(4):
                    j=a+(col+.5)*w/4
                    slab(j-w*.093,j+w*.093,t-.78,t-.52,.04,.078,'glass','#384449')
            else:
                cols,rows=kind
                for k in range(1,cols):
                    j=a+w*k/cols
                    slab(j-.036,j+.036,z,t,-.024,.078,'wood',trim)
                for k in range(1,rows):
                    j=z+h*k/rows
                    slab(a,b,j-.032,j+.032,-.033,.075,'wood',trim)
        if not lod:
            for j in (.053,length-.053):
                slab(j-.065,j+.065,floor+.01,height-.01,-.045,.006,'paint',trim)
        house.add(panel,(x,y,0),dict(S=0,E=pi/2,N=pi,W=-pi/2)[side])

    def window(u,z=.98,w=1.12,h=1.32,grid=(1,2)):
        return u,z,w,h,grid

    def stack(x,y,h):
        box(x-.41,x+.41,y-.28,y+.28,h-2,h,'brick','#915c46')
        box(x-.48,x+.48,y-.34,y+.34,h,h+.13,'concrete','#b0a898')
        if not lod:
            box(x-.24,x+.12,y-.14,y+.14,h+.13,h+.35,'metal','#49403b')

    # A narrow upper west wall rises behind the nearly flat gallery roof.
    # The north end broadens out, the south end turns into a cross gable.
    roof(-5.4,4.3,[(-3.8,5.42),(-1.82,6.23),(5.8,2.88)],None,True)
    roof(-11.2,-5.4,[(-3.8,5.41),(-1.83,6.24),(4.5,3.42)],None,True)
    roof(4.3,8.7,[(-8,3.92),(-1.82,6.26),(5.9,3.03)],2.74,True)
    roof(-3.77,4.23,[(-8.44,2.97),(-5.45,3.53)],None,True)
    roof(-3.81,4.06,[(-5.45,4.88),(-3.8,5.45)],None,True)
    roof(-1.78,4.5,[(-11.19,3.97),(-6.42,6.13),(-1,3.47)],2.88)
    roof(-5.4,-.8,[(4.5,3.35),(8.4,3.03)],2.76,True)
    roof(4.5,8,[(5.8,3.51),(9.45,3.07)],2.77,True)
    wall(-8,8.7,'W',4.45,2.74,[window(2.19,.89,2.75,1.52,(3,2))])
    wall(-5.45,4.25,'W',8.05,4.87,[window(1.61,.83,2.45,1.51,(3,1)),
        (4.15,.42,1,2.1,'door'),window(6.3,.89,2.22,1.41,(3,1)),
        *[window(u,3.65,.78,.97) for u in (1.08,2.83,4.91,6.96)]],.42)
    wall(-3.8,-3.8,'W',7.4,5.39,[(4.96,.12,3,2.29,'bay'),window(1.38,1.32,1.45,.76,(2,1)),
        *[window(u,3.85,.93,1.12) for u in (1.4,3.93,6.25)]],.12)
    wall(-5.45,-3.8,'S',1.65,4.86,[window(.82,3.62,.83,.99)])
    house.poly([(-5.45,4.26,3.5),(-3.8,4.26,3.5),(-3.8,4.26,5.38),(-5.45,4.26,4.84)],siding,body)
    wall(-8,4.25,'S',2.55,2.74,[window(1.24)])
    wall(-3.8,-11.2,'S',8.3,2.88,[window(1.24,1.28),window(3.8,1.16,1.56,1.31,(2,2)),window(6.94)])
    house.poly([(x,-11.2,z) for x,z in [(-3.8,2.88),(-1.78,2.88),(-1.78,6.14),(-3.8,5.36)]],siding,body)
    wall(4.5,-11.2,'E',5.8,2.88,[window(1.82),window(3.9)])
    wall(4.5,-5.4,'S',3.9,2.76,[window(1.95,1.06,2.49,1.28,(3,1))])
    wall(8.4,-5.4,'E',4.6,2.76,[window(2.3,.78,3.2,1.63,(4,1))])
    wall(8.4,-.8,'N',2.6,2.76,[window(1.3)])
    wall(5.8,-.8,'E',5.3,2.82,[window(1.42),window(3.85)])
    wall(5.8,4.5,'S',3.65,2.77,[window(1.9,1,2.5,1.34,(3,1))])
    wall(9.45,4.5,'E',3.5,2.77,[window(1.74,.89,2.34,1.51,(3,1))])
    wall(9.45,8,'N',3.55,2.77,[window(1.87)])
    wall(5.9,8,'E',.7,2.74,[])
    wall(5.9,8.7,'N',13.9,2.74,[window(1.7),window(4.1), (7,.39,1,2.1,'door'),
                                   window(9.7,1.24,1.46,1.08,(2,1)),window(12.02)])
    box(-2.1,.1,8.7,10.2,-.25,.36,'wood',trim)
    box(-8.42,-5.45,-3.7,4.22,-.38,.4,'wood','#aa865d')
    for k in range(2):
        box(-9.18+.38*k,-8.8+.38*k,-1.16,1.25,-.28,.13+k*.13,'wood',trim)
    for y in (-3.57,-1.22,1.31,4.08):
        box(-8.36,-8.21,y-.075,y+.075,.4,2.91,'wood','#b89b66')
    box(-8.5,-8.28,-3.72,4.24,2.65,2.94,'wood',trim)
    stack(-1.26,2.74,6.56)
    if not lod:
        for j in range(70):
            y=4.08-j*.216
            x=-5.46 if y>-3.8 else -3.81
            if min(abs(y-v) for v in (3.17,1.42,-.66,-2.71,-5.2,-7.73,-10.05))>.55:
                box(x-.023,x,y-.018,y+.018,3.51,4.85,'wood','#947958')
        for x,y,n in [(-7.44,4.31,4),(-3.31,4.33,4),(-3.27,-3.38,6)]:
            for j in range(n):
                start=y+j*1.12
                low=6.26+.38*(x+1.82) if x< -4 else 6.23+.405*(x+1.82)
                module=Mesh()
                module.extrude([(x,low+.06),(x+1.52,low+.66),(x+1.52,low+.75),(x,low+.15)],-start-1.07,-start,'glass','#26394a')
                house.add(module,yaw=-pi/2)

    m.add(house, yaw=-0.136)
