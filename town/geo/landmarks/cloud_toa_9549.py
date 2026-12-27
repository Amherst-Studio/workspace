"""Brick house. MEASURED stepped plan, rear dormer and wing slopes.
FOUND south and east, https://gis.amherstma.gov/images/cards/954.pdf and
https://ssl.cdn-redfin.com/photo/52/bigphoto/563/73110563_0.jpg .
INFERRED panel divisions and porch dimensions. MADE UP north and west openings.
"""
from mesh import Mesh
from math import radians, pi, sin, cos
NAME='cloud_toa_9549'
IDS=['toa-9549']

def build(b,lod,m,pieces):
    h=Mesh()
    brick='#bb7c4f'
    trim='#ece6d7'
    slate='#494644'
    dark='#323033'
    def wall(x,y,a,w,H,bays,base=.38):
        s=Mesh()
        def block(l,r,d,z,t,col=trim,slot='wood'):
            s.box(l,r,-d,.04,z,t,slot,col,skip='br' if t==H else 'b')
        s.box(0,w,0,.19,-.55,base,'stone','#827969',skip='dulrb')
        if lod:
            s.box(0,w,0,.1,base,H,'brick',brick,skip='dulrb')
            for u,z,W,T,n in bays:
                block(u-W/2-.078,u+W/2+.078,.03,z-.05,z+T+.055)
                for j in range(n):
                    l=u-W/2+W*j/n
                    s.box(l+.025,l+W/n-.025,-.052,-.029,z+.025,z+T,'glass','#384854',skip='b')
            block(-.16,w,.16,H-.19,H)
            h.add(s,(x,y,0),a)
            return
        # Cut each opening out of the wythe, then inset sash behind casing.
        edges={0,w}
        for u,z,W,T,n in bays: edges.update([u-W/2,u+W/2])
        for l,r in zip(sorted(edges),sorted(edges)[1:]):
            if r-l<.002:continue
            bottom=base
            for u,z,W,T,n in sorted(bays,key=lambda q:q[1]):
                if abs(u-(l+r)/2)<W/2:
                    if z>bottom:s.box(l,r,0,.18,bottom,z,'brick',brick,skip='bd' if bottom==base else 'b')
                    bottom=z+T
            if bottom<H:s.box(l,r,0,.18,bottom,H,'brick',brick,skip='bud'+('l' if l==0 else '')+('r' if r==w else ''))
        for u,z,W,T,n in bays:
            l=u-W/2;r=u+W/2;t=z+T
            s.box(l,r,.085,.13,z,t,'glass','#37454c',skip='bdulr')
            if lod:
                block(l,r,.06,z,z+.07)
                continue
            for j in range(n+1):
                p=l+W*j/n
                s.box(p-.051,p+.051,-.056,.11,z,t,'wood',trim,skip='bud')
            for v in (z,t):block(l-.09,r+.09,.096,v-.055,v+.055)
            if z<.6:continue
            block(l,r,.012,z+T*.48,z+T*.48+.052)
            for j in range(n):
                for k in (1,2):
                    p=l+W*(j+k/3)/n
                    s.box(p-.011,p+.011,.046,.087,z+T*.49,t,'wood',trim)
            for k in (2,3):s.box(l,r,.05,.09,z+T*(.5+k/8),z+T*(.5+k/8)+.02,'wood',trim)
            block(l-.06,r+.06,.023,t+.058,t+.218,'#a67159','brick')
        block(-.16,w,.16,H-.19,H)
        if not lod:
            for j in range(int(w/.43)):block(.1+j*.43,.19+j*.43,.12,H-.28,H-.19)
        h.add(s,(x,y,0),a)
    high=[(u,4.28,1.24 if j==2 else .93,1.15 if j==2 else 1.64,2 if j==2 else 1) for j,u in enumerate([1.17,3.53,6.28,9,11.31])]
    wall(-5.64,-4.82,0,12.52,6.25,high+[(2.64,1,2.68,1.88,3),(9.92,1,2.68,1.88,3),(6.28,.43,2,2.38,1)])
    wall(6.88,4.82,pi,12.52,6.18,high+[(x,1.15,1,1.58,1)for x in (1.2,3.54,8.92,11.25)]+[(6.28,.50,1,2.15,1)])
    for x,k in [(6.88,1),(-5.64,-1)]:
        wall(x,-4.82*k,k*pi/2,9.64,6.18,[(u,4.22,.87,1.55,1)for u in (1.36,3.65,6.02,8.25)]+([(1.36,1,.9,1.75,1),(8.25,1,.9,1.75,1)] if k==1 else []))
        # Match both asymmetric slopes with a small bearing inside the slate.
        gable=[(-4.82,6.18),(4.82,6.18),(-.15,10.10),(-4.82,6.25)]
        h.poly([(x,y,z) for y,z in gable][::k],'brick',brick)
        for y in (-1.36,1.15):
            h.box(x-.03,x+.03,y-.37,y+.37,7.05,8.33,'glass','#364147')
            for j in (-.41,.41):h.box(x-.08,x+.08,y+j-.04,y+j+.04,7.055,8.33,'paint',trim)
            for z in (7,7.65,8.33):h.box(x-.085,x+.085,y-.48,y+.48,z,z+.055,'paint',trim)
        for y in (-4.51,4.51):h.tube((x,y,-.36),(x,y,6.15),.055,n=6,slot='metal',color=dark)
    # Asymmetric rear shed dormer
    h.extrude([(-5.14,5.95),(-.15,10.06),(5.12,5.92),(5.12,6.09),(-.15,10.22),(-5.14,6.12)],-5.89,7.14,'roof_slate',slate)
    h.extrude([(.3,9.81),(4.74,6.24),(4.74,8.12)],-.95,2.18,'clapboard','#dad5c8')
    h.extrude([(.2,9.84),(4.99,8.02),(4.99,8.16),(.2,9.98)],-1.1,2.33,'roof_asphalt',slate)
    for x in (-.12,1.26):h.box(x-.45,x+.45,4.73,4.8,6.77,7.87,'glass','#45515a')
    # South solar field with notch
    for j in range(11):
        x=-5.46+1.08*j
        y=-3.16 if j==5 else -4.48
        z=10.32+.822*(y+.15)
        h.extrude([(y,z),(-.42,10.1),(-.42,10.16),(y,z+.06)],x,x+1.055,'metal_panel','#383d45')
    for x,y,z in [(-5.36,-.22,10.98),(9.44,1.4,4.28)]:
        h.box(x-.34,x+.34,y-.5,y+.5,z-2,z,'brick',brick)
        h.box(x-.41,x+.41,y-.55,y+.55,z,z+.14,'stone','#736863')
    wall(-8.88,-3.98,0,3.24,3.24,[(1.65,.93,2.59,1.77,4)])
    wall(-8.88,4.04,-pi/2,8.02,3.24,[(x,1,1.77,1.7,2)for x in (1.47,4,6.57)])
    wall(-5.64,4.04,pi,3.24,3.24,[(1.6,1,1.8,1.62,2)])
    wall(6.88,-2.15,0,3.23,3.22,[(1.54,1,1.85,1.56,2)])
    wall(10.11,-2.15,pi/2,4.15,3.22,[(2,1,1.93,1.6,2)])
    wall(10.11,2,pi,3.23,3.22,[(1.55,1,.95,1.53,1)])
    for x,X,y,Y in [(-9.06,-5.63,-4.16,4.22),(6.87,10.29,-2.33,2.18)]:
        h.extrude([(y,3.19),(Y,3.19),(Y,3.34),((y+Y)/2,3.73),(y,3.34)],x,X,'roof_membrane',slate)
    # South portico, fanlight and returning archivolt
    for j in range(3):
        h.box(-.65,1.93,-6.49+j*.31,(-6.18+j*.31 if j<2 else -4.79),-.34,.09+.17*j,'stone','#967e69')
    for x in (.065,1.215):
        h.box(x-.052,x+.052,-4.96,-4.69,.43,2.64,'wood',trim,skip='b')
    h.box(-.34,1.62,-4.94,-4.7,2.56,2.66,'wood',trim)
    h.box(.18,1.18,4.71,4.89,.50,2.55,'wood','#654938')
    h.box(.25,1.11,4.88,4.91,1.44,2.43,'glass','#42515b')
    h.box(.12,1.16,-4.88,-4.68,.43,2.55,'wood','#493330')
    for x in (-.26,1.54):
        h.tube((x,-5.79,.42),(x,-5.79,3.04),.119,.093,n=10,slot='wood',color=trim)
        for z in (.43,2.89):h.box(x-.17,x+.17,-5.96,-5.62,z,z+.17,'wood',trim)
    if not lod:
        for x in (.39,.89):
            for z in (.63,1.19,1.79):h.box(x-.198,x+.198,-4.91,-4.86,z,z+.45,'wood','#5c4036')
        h.tube((1,-4.9,1.39),(1,-5,1.39),.049,slot='metal',color='#aa8755')
        for x in (-.12,1.4):
            for j in range(7):h.box(x-.22,x+.22,-4.85,-4.71,.52+j*.3,.552+j*.3,'wood',trim)
    # Newels at stair opening and returns give the slim rails bearing
    # independently of the close-range balusters.
    for x in (-3.09,-.24,1.48,4.43):
        h.box(x-.049,x+.049,6.69,6.79,.47,1.39,'wood',trim)
    for x in (-3.09,4.43):
        h.box(x-.065,x+.065,4.79,6.82,1.26,1.36,'wood',trim)
    for l,r in [(-3.13,-.21),(1.45,4.4)]:
        h.box(l,r,6.68,6.83,1.27,1.37,'wood',trim)
        if not lod:
            for k in range(16):
                x=l+.1+k*.17
                h.box(x,x+.04,6.72,6.77,.45,1.27,'wood',trim)
    # The arch lining returns to the facade. Fill its spandrels up to
    # the pediment soffit and carry each capital into a side beam.
    for s in (-1,1):
        x=.64+s*.995
        h.box(x-.148,x+.148,-5.99,-4.79,2.94,3.035,'wood',trim)
        h.poly([(.64+s*u,-6.01,z) for u,z in
                [( .96,2.54),(1.19,2.81),(1.19,2.97),(.96,3.10)]][::s],'wood',trim)
    for j in range(16):
        a=pi*j/16;c=a+pi/16
        def arc(t,r,y):return (.64+r*cos(t),y,2.54+.56*r*sin(t))
        def head(t):
            x=.96*cos(t)
            return (.64+x,-6.01,3.62-.77*abs(x)/1.42)
        h.poly([arc(a,.96,-6.01),head(a),head(c),arc(c,.96,-6.01)],'wood',trim)
        h.poly([arc(a,.96,-6.01),arc(c,.96,-6.01),arc(c,.96,-4.79),arc(a,.96,-4.79)],'wood',trim)
    g=Mesh()
    g.extrude([(-1.42,2.81),(0,3.58),(1.42,2.81),(1.42,2.98),(0,3.75),(-1.42,2.98)],-6.09,-4.8,'wood',trim)
    h.add(g,(.64,0,0),pi/2) # longitudinal axis north
    h.box(-3.21,4.55,4.8,6.88,.27,.50,'wood','#94816c')
    h.box(-3.23,4.57,4.8,7.02,3.19,3.38,'roof_membrane',slate)
    for x in (-3,-.64,4.32):h.box(x-.09,x+.09,6.58,6.76,-.47,3.2,'wood',trim)
    for j in range(3):h.box(-.18,1.41,7.5-j*.31,7.81-j*.31,-.47,.05+j*.15,'wood','#94816c')
    m.add(h,yaw=radians(12.9))
