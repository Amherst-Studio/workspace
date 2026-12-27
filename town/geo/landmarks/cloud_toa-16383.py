"""West gables. See out/research/toa-16383.md for survey and elevation evidence."""
from math import pi
from mesh import Mesh

IDS = ['toa-16383']
NAME = 'West gables'


def build(b, lod, m, pieces):
    siding = 'clapboard'
    body, trim, accent, slate = '#51413e', '#f3f1e9', '#713f2b', '#65666a'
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
        if section[0][1]>7:
            section[0]=(-.54,7.64)
        if section[-1][1]>7:
            section[-1]=(-.54,7.64)
        for (u, z), (v, h) in zip(section, section[1:]):
            part.extrude([(u,z), (v,h), (v,h-.14), (u,z-.14)],
                         x0-verge, x1+verge, 'roof_asphalt', slate)
            if not lod:
                for edge in (x0-verge, x1+verge):
                    part.extrude([(u+.006,z+.008), (v-.006,h+.008), (v-.006,h-.17), (u+.006,z-.17)],
                                 edge-.035, edge+.035, 'paint', trim)
        for u,z in (section[0],section[-1]):
            if z>7:
                continue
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
                panel.box(u,v,d,e,z,h,slot,color,skip='blrud' if d in (0,.025) else '')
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

    # Long asymmetric saltbox. The western end retains a short, shallower
    # north pitch above the link, unlike the deep slope in the back yard.
    roof(-3.4,8.65,[(-5,5.97),(-.54,7.64)],None)
    roof(.06,8.65,[(-.54,7.64),(4.6,3.62)],None,verge=.12)
    roof(-3.41,.06,[(-.54,7.64),(4.65,5.91)],None)
    roof(-9.6,-3.39,[(-1.5,2.47),(1.48,4.38),(4.6,2.39)],2.24)
    roof(-4.5,.12,[(-7,2.64),(-3.35,4.02)],2.4,True)
    house.poly([(-3.4,y,z) for y,z in reversed([(-5,5.7),(4.6,5.7),(4.6,5.86),(-.54,7.59),(-5,5.92)])],siding,body)
    house.poly([(8.65,y,z) for y,z in [(-5,3.16),(4.6,3.16),(4.6,3.57),(-.54,7.59),(-5,5.92)]],siding,body)
    box(-3.4,8.65,-5,-4.9,5.6,5.91,siding,body,skip='lr')
    box(-3.4,8.65,4.5,4.6,3.16,3.54,siding,body,skip='lr')
    box(-3.4,.06,4.49,4.6,3.54,5.84,siding,body,skip='lr')
    house.poly([(.06,y,z) for y,z in [(-.5,7.56),(4.6,3.55),(4.6,5.87)]],siding,body)
    wall(-9.6,4.6,'W',6.1,2.24,[(3.05,.03,5.12,2.07,'bay')],.03)
    wall(-9.6,-1.5,'S',2.6,2.24,[window(1.32,1.22,1.32,.65,(2,1))])
    wall(-7,-1.5,'W',3,2.4,[window(1.5,.74,1.98,1.45,(2,3))],.18)
    wall(-7,-4.5,'S',3.6,2.4,[(2.27,.16,1,2.1,'door')],.16)
    box(-5.67,-3.88,-5.48,-4.5,-.3,.145,'concrete','#a19f94')
    wall(-3.4,4.6,'W',9.6,5.7,[window(u,4.32,.9,1.09) for u in (2.46,7.03)])
    wall(-3.4,-5,'S',12.05,5.6,[
        window(1.35),window(4.1,1.12,1.85,1.16,(2,2)),(6.37,.53,1.62,2.12,(2,1)),
        window(9.95,.88,2.3,1.48,(3,2)),
        *[window(u,3.88,1.1,1.25) for u in (1.42,4.14,7.1,10.06)]])
    wall(8.65,-5,'E',9.6,3.16,[window(1.5),window(4.02,1.39,1.56,.89,(2,1)),
                               (7.12,.61,2.25,2.08,(3,1))])
    wall(8.65,4.6,'N',12.05,3.16,[window(1.64),window(5.27,1.3,2.4,1.04,(3,1)),
                                    window(8.9),window(10.71)])
    wall(-3.4,4.6,'N',6.2,2.24,[window(2,1.08,1.42,.87,(2,1)),(4.71,.05,.94,2.03,'door')],.05)
    stack(5.42,-1.77,7.88)
    for x,y,w,d,z in [(8.65,-.74,3.88,3.74,.6),(2.45,-7.56,1.8,2.56,.51)]:
        box(x,x+w,y,y+d,z-.21,z,'wood','#926f52')
        for j in (x+.12,x+w-.12):
            for k in (y+.12,y+d-.12):
                box(j-.055,j+.055,k-.055,k+.055,-.55,z-.21,'wood',accent)
        if not lod:
            for edge in (y+.06,y+d-.06):
                box(x,x+w,edge-.05,edge+.05,z+.84,z+.94,'wood',accent)
                for i in range(11):
                    u=x+.06+(w-.12)*i/10
                    box(u-.026,u+.026,edge-.027,edge+.027,z,z+.84,'wood',accent)
    if not lod:
        for j in range(6):
            box(8.66,8.76,-1.06,.14,5.25+j*.11,5.32+j*.11,'wood',trim)
        for y in (-3.98,-3.13,-2.28):
            light=Mesh()
            light.extrude([(-5.35,3.32),(-4.43,3.67),(-4.43,3.77),(-5.35,3.42)],-y-.33,-y+.33,'glass','#334650')
            for j in (-y-.35,-y+.35):
                light.extrude([(-5.4,3.32),(-4.4,3.7),(-4.4,3.83),(-5.4,3.45)],j-.038,j+.038,'metal',trim)
            house.add(light,yaw=-pi/2)
        box(-3.67,-3.48,1.75,2.5,4.31,4.73,'metal','#a6a29d')
        for y in (-1.43,4.53):
            house.tube((-9.72,y,.08),(-9.72,y,2.39),.053,slot='metal',color=trim)

    m.add(house, yaw=0.066)
