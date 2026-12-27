"""Courtyard ranch. See out/research/toa-16380.md for survey and elevation evidence."""
from math import pi
from mesh import Mesh

IDS = ['toa-16380']
NAME = 'Courtyard ranch'


def build(b, lod, m, pieces):
    siding = 'clapboard'
    body, trim, accent, slate = '#b0b5ad', '#ede8d9', '#985532', '#606368'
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
                    if abs(edge+2.79)<.01 or abs(edge+7.23)<.01:
                        continue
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

    # Three perpendicular ridge runs meet at two quite different valleys.
    roof(-11.1,2.1,[(3.1,3.14),(9.72,5.86),(16.45,3.05)],2.79)
    roof(2.1,5.8,[(7.8,3.22),(12.11,4.98),(16.43,3.04)],2.76)
    roof(-10.28,6.99,[(-7.16,3.12),(-2.56,5.05),(2.1,3.14)],2.78,True)
    roof(-2.55,16.2,[(-14.4,3.1),(-10.29,4.87),(-6.1,3.02)],2.77)
    # Mitre the outside corner rather than carrying either gable through.
    sw=(-7.16,-14.4,3.11)
    peak=(-2.55,-10.28,5.05)
    for p in [[sw,(-2.55,-14.4,3.1),peak],[sw,peak,(-7.16,-10.28,3.12)]]:
        house.poly(p,'roof_asphalt',slate)
    wall(-7.16,-14.4,'S',23.36,2.77,[window(1.63),window(3.47),window(6.59,.76,2.75,1.62,(3,1)),
        window(10.18,1.21,1.66,1.03,(2,1)),(13.43,.17,.98,2.1,'door'),
        (16.97,.11,3.02,2.4,'bay'),(20.74,.11,3.02,2.4,'bay')],.11)
    box(-7.16,-2.55,-14.4,-14.29,2.77,3.1,siding,body,skip="l")
    box(-7.16,-7.03,-14.39,-10.28,2.78,3.1,siding,body)
    wall(16.2,-14.4,'E',8.3,2.77,[window(u,1.36,1.68,.87,(2,1)) for u in (2.27,6.06)])
    wall(16.2,-6.1,'N',14.1,2.77,[(1.62,.2,1,2.1,'door'),window(4.35),
        window(7.37,1.18,2.41,1.04,(3,1)),window(11.34)])
    wall(2.1,-6.1,'E',13.9,2.78,[window(1.85),window(4.19,.71,2.34,1.65,(3,1)),
        (7.59,.34,1.04,2.1,'door'),window(9.36,.45,.65,1.98,(1,1)),window(11.98,.88,2.33,1.46,(3,1))])
    wall(2.1,7.8,'S',3.7,2.76,[window(1.84,.79,2.42,1.64,(3,1))])
    wall(5.8,7.8,'E',8.63,2.76,[window(1.44),window(3.1),window(6.46,.72,2.67,1.69,(3,1))])
    wall(5.8,16.43,'N',3.7,2.76,[window(1.86,1.14,1.83,1.15,(2,1))])
    wall(2.1,16.45,'N',13.2,2.79,[window(1.72),(4.17,.39,1.81,2.06,(2,1)),
        window(7.12),window(9.52),window(11.34)])
    wall(-11.1,16.45,'W',13.35,2.79,[window(1.94),window(4.7,1.25,1.8,.98,(2,1)),
        window(7.63),window(10.82,.87,2.17,1.54,(3,1))])
    wall(-11.1,3.1,'S',3.94,2.79,[window(1.95,.93,2.46,1.39,(3,1))])
    wall(-7.16,3.1,'W',17.5,2.78,[window(1.36),window(3.09),window(5.82,1.23,1.67,1.06,(2,1)),
        window(9.09),window(11.03),window(14.42,.8,2.72,1.53,(3,1))])
    for j in range(2):
        box(-3.19,-1.08,19.57+j*.32,19.89+j*.32,-.29,.23-.13*j,'wood','#92735a')
    for x in (-3.16,-1.09):
        box(x-.048,x+.048,16.45,19.57,1.16,1.24,'wood',trim)
        for y in (16.6,18,19.48):
            box(x-.048,x+.048,y-.05,y+.05,.36,1.16,'wood',trim)
    stack(-3.35,-7.61,5.79)
    box(-3.23,-1.02,16.45,19.57,-.25,.36,'wood','#947558')
    box(2.1,3.74,.26,2.91,-.3,.31,'stone','#958e81')
    box(3.74,4.12,.35,2.83,-.26,.16,'stone','#958e81')
    box(2.1,3.93,.14,3.08,2.52,2.71,'wood',accent)
    for y in (.34,2.87):
        box(3.61,3.75,y-.07,y+.07,.31,2.52,'wood',trim)
    if not lod:
        for j in range(8):
            box(3.65,3.7,.44+j*.06,.47+j*.06,.31,2.51,'wood',accent)
        for j in range(7):
            box(16.21,16.29,-11.17,-9.42,3.42+j*.095,3.48+j*.095,'metal',trim)
        for y in (-14.28,-6.22):
            house.tube((16.33,y,.09),(16.33,y,2.92),.06,slot='metal',color=trim)

    m.add(house, yaw=0.129)
