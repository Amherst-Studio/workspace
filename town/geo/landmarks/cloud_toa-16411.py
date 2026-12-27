"""Pavilion. See out/research/toa-16411.md for survey and elevation evidence."""
from math import pi
from mesh import Mesh

IDS = ['toa-16411']
NAME = 'Pavilion'


def build(b, lod, m, pieces):
    siding = 'clapboard'
    body, trim, accent, slate = '#817261', '#dfcfb6', '#bb6436', '#605f58'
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

    # Low interlocking pavilions. The west ridge is offset north of the
    # principal one. The short road-side return has its own shallow peak.
    roof(-10.7,-3.8,[(1.9,3.01),(4.89,4.18),(7.8,3.02)],2.74)
    roof(-3.8,8.8,[(-.3,2.98),(3.51,4.61),(7.8,2.97)],2.71)
    roof(-13.9,2.48,[(-3.8,2.62),(-.37,4.24),(3.1,2.66)],2.43,True)
    roof(5.75,11.3,[(4.6,2.71),(6.84,3.68),(8.8,2.78)],None,True)
    house.poly([(x,11.3,z) for x,z in [(8.8,2.44),(4.6,2.44),(4.6,2.65),(6.84,3.61),(8.8,2.72)]],siding,body)
    box(8.71,8.8,7.8,11.3,2.44,2.69,siding,body,skip="b")
    box(4.6,4.69,7.8,11.3,2.44,2.62,siding,body,skip="b")
    wall(8.8,-.3,'E',8.1,2.71,[window(1.17,.64,1.53,1.72,(2,1)),
        (3.74,.25,1.08,2.13,'door'),window(4.72,.36,.56,2.02,(1,1)),window(6.69,1.44,1.62,.79,(2,1))])
    wall(8.8,7.8,'E',3.5,2.44,[window(1.78,.69,2.62,1.45,(3,1))])
    wall(8.8,11.3,'N',4.2,2.44,[window(2.14,1.02,2.47,1.18,(2,1))])
    wall(4.6,11.3,'W',3.5,2.44,[window(1.77,1.35,1.93,.84,(2,1))])
    wall(4.6,7.8,'N',8.4,2.71,[window(1.46,1.19),window(3.27,1.19),
        (6.17,.26,2.62,2.14,(3,1))])
    wall(-3.8,7.8,'N',6.9,2.74,[window(1.42,1.42,1.9,.87,(2,1)),window(4.9,.67,2.89,1.69,(3,1))])
    wall(-10.7,7.8,'W',5.9,2.74,[window(2.96,.75,4.34,1.61,(4,1))])
    wall(-10.7,1.9,'S',6.9,2.74,[window(1.27),window(3,1.09),window(5.48,1.3,1.54,.94,(2,1))])
    wall(-3.8,1.9,'W',15.8,2.43,[window(1.75,1.25,1.65,.9,(2,1)),
        window(5,.86,2.46,1.34,(3,1)),(8.2,.23,.93,2.07,'door'),window(12.85,1.38,2.4,.72,(3,1))])
    wall(-3.8,-13.9,'S',6.9,2.43,[(3.51,.08,5.24,2.18,'bay')],.08)
    wall(3.1,-13.9,'E',13.6,2.43,[window(2.56,1.39,1.85,.8,(2,1)),
        (5.75,.24,.97,2.06,'door'),window(8.14,.65,1.73,1.54,(2,1)),window(11.38,.65,2.69,1.54,(3,1))])
    wall(3.1,-.3,'S',5.7,2.71,[window(2.93,.52,4.68,1.88,(5,1))])
    # Narrow overlight below the ridge.
    clerestory=Mesh()
    clerestory.box(-1.62,1.62,-.038,0,3.08,3.6,'glass','#314850')
    for k in range(5):
        x=-1.62+.81*k
        clerestory.box(x-.043,x+.043,-.09,-.038,3.08,3.6,'wood',trim)
    house.add(clerestory,(8.8,3.48,0),pi/2)
    box(8.8,10.37,2.02,5.25,-.24,.23,'concrete','#948b7d')
    box(8.8,10.63,1.88,5.37,2.56,2.72,'wood','#513f35')
    for y in (2.17,5.05):
        box(10.07,10.21,y-.07,y+.07,.23,2.56,'wood',trim)
    box(-3.56,.27,7.8,10.37,-.25,.23,'wood','#947357')
    for j in range(2):
        box(-3.56,.27,10.37+.31*j,10.68+.31*j,-.39,.1-.13*j,'wood','#836853')
    stack(-5.74,5.51,4.85)
    if not lod:
        for j in range(7):
            x=8.97+.154*j
            box(x,x+.062,5,5.12,.24,2.55,'wood','#9f744f')
        for y in (1.99,7.69):
            house.tube((-10.84,y,.21),(-10.84,y,2.83),.056,slot='metal',color='#554437')
        box(-4.04,-3.8,-8.92,-8.42,1.27,1.81,'metal','#86827a')

    m.add(house, yaw=0.166)
