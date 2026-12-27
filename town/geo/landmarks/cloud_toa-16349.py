"""Orchard cape. See out/research/toa-16349.md for survey and elevation evidence."""
from math import pi
from mesh import Mesh

IDS = ['toa-16349']
NAME = 'Orchard cape'


def build(b, lod, m, pieces):
    siding = 'clapboard'
    body, trim, accent, slate = '#b6bdaf', '#f1e9d7', '#834134', '#696664'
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

    # The back plane falls only 1.65 m, compared with 3.8 m on the road.
    roof(-4.6,4.6,[(-4.4,5.46),(.05,7.18),(4.1,3.43)],None,True)
    for y,sign in [(-4.6,1),(4.6,-1)]:
        gable=[(-4.4,y,3.22),(4.1,y,3.22),(4.1,y,3.36),(.05,y,7.1),(-4.4,y,5.4)]
        house.poly(gable[::sign],siding,body)
        for x in (-2.48,.41):
            pane=Mesh()
            pane.box(-.45,.45,-.04,0,4.06,5.19,'glass','#394954')
            for j in (-.47,0,.47):
                pane.box(j-.036,j+.036,-.103,-.039,4,5.25,'paint',trim)
            for j in (4,4.62,5.25):
                pane.box(-.52,.52,-.121,-.05,j-.04,j+.04,'paint',trim)
            house.add(pane,(x,y,0),0 if sign==1 else pi)
    wall(-4.4,4.6,'W',9.2,5.4,[window(1.4),window(3.57,1.21,1.34,1.07,(2,2)),
        (5.94,.23,.96,2.1,'door'),window(7.94),
        *[window(u,3.63,1.38,1.15,(2,2)) for u in (1.72,4.51,7.65)]])
    wall(-4.4,-4.6,'S',8.5,3.22,[window(1.84),window(3.42),window(6.62,1.16,1,1.23)])
    wall(4.1,4.6,'N',8.5,3.22,[window(1.85),window(4.11,1.4,.89,.9),window(6.6)])
    wall(4.1,-4.6,'E',9.2,3.28,[(4.05,.32,1.03,2.11,'door'),
        window(1.45,.98,1.21,1.46,(2,3)),window(6.44),window(7.96)])
    roof(4.02,5.22,[(-1.65,2.68),(-.55,3.36),(.55,2.68)],None,verge=.12)
    box(4.1,5.24,-1.6,.5,-.26,.3,'wood','#827361')
    box(5.24,5.62,-1.34,.24,-.26,.14,'stone','#979183')
    for y in (-1.49,.39):
        box(5.03,5.16,y-.064,y+.064,.3,2.62,'wood',trim)
        box(5,5.19,y-.095,y+.095,.31,.67,'paint',trim)
    for j in range(4):
        box(-5.6-.29*j,-5.31-.29*j,-2.13,-.57,-1.16,.01-.22*j,'wood','#93806c')
    box(-5.31,-4.4,-2.13,-.57,-1.12,.19,'wood','#897660')
    if not lod:
        for y in (-2.08,-.62):
            for j in range(5):
                x=-5.13-.29*j
                box(x-.036,x+.036,y-.034,y+.034,.14-j*.21,1.07-j*.21,'wood',trim)
            house.tube((-5.13,y,1.07),(-6.29,y,.23),.054,slot='wood',color=trim)
        for y in (-4.51,4.51):
            house.tube((4.23,y,.09),(4.23,y,3.15),.048,slot='metal',color=trim)
        house.tube((-1.67,2.97,6.34),(-1.67,2.97,7.56),.145,slot='metal',color='#595653')
        box(5.17,5.26,-1.66,.56,2.51,2.63,'wood',trim)

    m.add(house, yaw=0.059)
