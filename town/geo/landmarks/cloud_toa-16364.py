"""Garden colonial. See out/research/toa-16364.md for survey and elevation evidence."""
from math import pi
from mesh import Mesh

IDS = ['toa-16364']
NAME = 'Garden colonial'


def build(b, lod, m, pieces):
    siding = 'clapboard'
    body, trim, accent, slate = '#d6d1bd', '#faf7eb', '#294b49', '#696b6d'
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

    # Tall side gable, one-storey hyphen, then a transverse loft.
    roof(-10.9,1,[(-3.2,6.29),(1.44,9.04),(5.8,6.33)],5.94,True)
    roof(-6.3,1.8,[(4.6,5.49),(7.57,7.74),(11.7,4.6)],4.31)
    roof(1,4.63,[(-3.2,3.26),(.18,5.19),(3,3.52)],3.05,True)
    roof(-6.02,-3.18,[(3.6,4.73),(4.61,5.5)],4.26)
    entry=(6.02,.44,1.12,2.14,'door')
    wall(5.8,-10.9,'E',11.9,5.94,[entry,*[window(u,1.02,1.07,1.52,(2,2)) for u in (1.44,3.59,8.42,10.57)],
        *[window(u,3.9,1.05,1.42,(2,2)) for u in (1.44,3.59,6.02,8.42,10.57)]])
    wall(-3.2,1,'W',11.9,5.94,[(3.38,.52,2.11,2.1,(3,1)),window(1.1),
        window(6.23,1.28,2.1,1.27,(2,2)),window(9.48),
        *[window(u,3.8) for u in (1.61,4.64,8.71,10.36)]])
    wall(-3.2,-10.9,'S',9,5.94,[window(u,z) for u in (1.63,7.37) for z in (1.05,3.91)])
    wall(5.8,1,'N',9,5.94,[window(1.42),window(1.42,3.91),window(7.34,3.91)])
    wall(3,1,'E',3.4,3.05,[(1.6,.34,1.01,2.1,'door')])
    wall(-3.2,3.6,'W',2.6,3.05,[window(1.32,1.21,1.38,1.14,(2,1))])
    wall(-6.02,3.6,'S',2.82,4.26,[window(1.33)])
    wall(-6.02,4.6,'W',1,4.26,[])
    wall(1.8,4.4,'E',7.3,4.31,[(2,.16,2.76,2.35,'bay'),(5.29,.16,2.76,2.35,'bay'),
                               window(3.66,3.14,1.54,.85,(2,1))],.16)
    wall(1.8,11.7,'N',8.1,4.31,[window(u,1.42,1.24,1.09,(2,1)) for u in (1.6,4,6.42)])
    wall(-6.3,11.7,'W',7.1,4.31,[window(2.04),window(3.71),(5.8,.19,1,2.1,'door')],.19)
    box(-6.3,1.8,4.6,4.74,-1.15,4.31,siding,body,skip="lr")
    box(-6.02,-3.2,3.6,4.6,3.04,4.26,siding,body,skip="fl")
    wall(3,4.4,'N',1.2,3.05,[])
    for j in range(3):
        box(5.8+j*.54,6.34+j*.54,-5.86,-3.9,-.44,.41-.137*j,'stone','#989188')
    box(3,4.46,1.6,3.6,-.31,.32,'wood','#85705b')
    box(3,4.54,1.5,3.7,2.68,2.88,'paint',trim)
    for y in (1.66,3.54):
        box(4.25,4.39,y-.07,y+.07,.32,2.68,'paint',trim)
    box(-6.06,-3.2,-4.18,-.49,.25,.5,'wood','#93785b')
    for y in (-4.12,-.57):
        for j in range(9):
            x=-5.98+.33*j
            box(x-.035,x+.035,y-.035,y+.035,-.32,1.35,'wood','#90765d')
        box(-6.05,-3.2,y-.06,y+.06,1.35,1.44,'wood','#795e46')
    for j in range(2):
        box(-6.44-j*.38,-6.06-j*.38,-3.34,-1.4,-.38,.31-.16*j,'wood','#826850')
    if not lod:
        for j in range(8):
            box(1.8,1.91,7,8.22,5.48+j*.09,5.54+j*.09,'wood',trim)
        for y in (-4.12,-.57):
            box(-6.02,-3.2,y-.04,y+.04,.71,.81,'wood','#795e46')
    stack(.1,-7.37,9.19)
    if not lod:
        for y in (-5.6,-4.16):
            box(5.81,5.96,y-.068,y+.068,.45,2.76,'wood',trim)
        box(5.79,6.1,-5.85,-3.91,2.73,2.93,'wood',trim)
        for u in (1.44,3.59,8.42,10.57):
            for s in (-1,1):
                y=u-10.9+s*.82
                for z in (1.04,3.91):
                    box(5.8,5.87,y-.179,y+.179,z,z+1.4,'wood',accent)
        for y in (-10.75,.85):
            house.tube((5.93,y,.2),(5.93,y,6.16),.055,slot='metal',color=trim)
        for j in range(6):
            box(.77,1.94,-11.02,-10.9,6.95+j*.1,7.01+j*.1,'wood',trim)

    m.add(house, yaw=0.013)
