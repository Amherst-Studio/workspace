"""toa-16484. Survey gambrel, two sheds, paired dormers and cupola.
West and north openings from supplied views. East and south doors held.
"""
import math

NAME = 'cloud_toa_16484'
IDS = ['toa-16484']


def build(b, lod, m, pieces):
    box = m.box
    wall, trim, sash = '#883f39', '#724a32', '#553522'
    siding, roof, slate = 'board_batten', 'roof_seam', '#333b47'

    def run(start, end, section, slot, color, cross=False):
        first = len(m.v)
        m.extrude(section, start, end, slot, color)
        if cross:
            # Rotate the extrusion to run north. Reverse station to keep winding.
            m.v[first:] = [(v, -u, z) for u, v, z in m.v[first:]]

    def span(a, b, profile, base, cross=False, roofing=roof):
        def section(lo, hi, points, slot, color):
            run(*((-hi, -lo) if cross else (lo, hi)), points, slot, color, cross)
        for (u, h), (v, k) in zip(profile, profile[1:]):
            section(a, b, [(u, base), (v, base), (v, k-.13), (u, h-.13)], siding, wall)
            section(a-.22, b+.22, [(u, h-.14), (v, k-.14), (v, k), (u, h)], roofing, slate)
            for f in (a-.255, b+.22):
                section(f, f+.035, [(u, h-.19), (v, k-.19), (v, k-.02), (u, h-.02)], 'wood', trim)

    def window(x, y, sill, width, height, side):
        # Local outward normal -Y. Casing stands proud of the recessed sash.
        start = len(m.v)
        w = width/2
        box(-w, w, -.036, .025, sill, sill+height, 'glass', '#253037')
        for u in [-w, w]:
            box(u-.048, u+.048, -.115, .018, sill-.05, sill+height+.08, 'wood', trim)
        for h in (sill, sill+height):
            box(-w-.08, w+.08, -.145, .01, h-.045, h+.045, 'paint', trim)
        if not lod:
            for u in [-w/3, w/3]:
                box(u-.013, u+.013, -.065, -.035, sill, sill+height, 'wood', sash)
            for i in range(1, 6):
                h = sill+height*i/6
                d = .032 if i == 3 else .012
                box(-w, w, -.082, -.04, h-d, h+d, 'wood', sash)
        c, s = [(1, 0), (0, 1), (-1, 0), (0, -1)][side]
        m.v[start:] = [(x+c*u-s*v, y+s*u+c*v, h) for u, v, h in m.v[start:]]

    gambrel = [(-5.05,5.04),(-3,7.89),(-1.4,8.95),(.32,7.82),(2.39,4.67)]
    north = [(2.34,4.22),(7.25,2.62)]
    south = [(-7,2.57),(-5,3.26)]
    span(-5.21,6.83,gambrel,.24)
    span(-5.2,2.73,north,.23)
    span(-5.19,.63,south,.22)
    for x,y,v in [(6.83,-5.05,2.39),(2.73,2.39,7.25),(.63,-7,-5.05)]:
        box(-5.18,x-.015,y+.016,v-.016,-1.22,.28,'concrete','#80786a')
    for l,r,a,h,b1,k in [(-1.49,3.05,.33,7.81,2.26,6.55),(-1.6,3.26,-5.16,6.48,-2.96,7.93)]:
        span(l,r,[(a,h),(b1,k)],4.86)
        y = b1 if a>0 else a
        for center in (l+1.16,r-1.16):
            window(center,y,5.01,1.83,1.23,2 if a>0 else 0)
        box(l-.06,r+.06,y-.14,y+.14,4.85,4.99,'wood',trim)

    # Ridge lantern, visible above both breaks.
    box(.06,1.38,-2.08,-.72,8.43,9.85,siding,wall)
    box(-.04,1.48,-2.18,-.62,9.81,9.92,'metal',slate)
    for j in range(4):
        def point(u, v, z):
            for _ in range(j):
                u,v = -v,u
            return (.72+u,-1.4+v,z)
        m.poly([point(-.76,-.76,9.92),point(.76,-.76,9.92),
                point(.23,-.23,10.28),point(-.23,-.23,10.28)],roof,slate)
        for depth,radius,material,color in [(.688,.355,'wood',trim),(.701,.28,'glass','#455465')]:
            m.poly([point(radius*math.cos(t*math.pi/4),-depth,9.29+radius*math.sin(t*math.pi/4))
                    for t in range(8)],material,color)
    box(.48,.96,-1.64,-1.16,10.27,10.32,'metal',slate)
    for y in (-3.12,-1.39,.32):
        window(-5.21,y,5.03,.94,1.42,3)
    window(5.18,2.39,1.72,1.34,1.23,2)
    for x in (.27,1.69):
        window(x,7.25,1.67,.52,.48,2)
    box(-5.31,-5.2,-5.11,2.42,4.65,4.82,'wood',trim)
    # Three distinct thresholds on west edge 6. Grade follows the supplied
    # samples, first along the edge and then out to the apron toe.
    def grade(y,d):
        u = (7.24-y)*8/14.19
        i = int(u)
        def sample(row):
            return (row[i]+(u-i)*(row[i+1]-row[i]))*.01
        a = sample([11,17,19,19,19,18,6,-8,-22])
        b = sample([16,17,19,18,17,16,7,-1,-13])
        return a+(b-a)*d/1.5

    for left,right,top,sill in [(-2.98,.26,3.29,.22),(.73,1.79,2.48,.24),(2.82,5.96,2.47,.23)]:
        box(-5.34,-5.16,left,right,sill,top,siding,wall)
        for y in (left,right):
            box(-5.39,-5.18,y-.068,y+.068,sill-.07,top+.08,'wood',trim)
        box(-5.4,-5.19,left-.08,right+.08,top,top+.11,'wood',trim)
        stations = [left,(left+right)/2,right]
        for a,b2 in zip(stations,stations[1:]):
            p = [(-6.71,a,grade(a,1.5)),(-5.2,a,sill),(-5.2,b2,sill),(-6.71,b2,grade(b2,1.5))]
            for face in [p[:3],[p[0],p[2],p[3]]]:
                m.poly(face,'concrete','#928c82')
            for j in (0,2):
                u,v = p[j],p[j+1]
                m.poly([v,u,(*u[:2],-.33),(*v[:2],-.33)],'concrete','#827d75')
    box(-5.48,-5.35,-4.02,1.02,3.36,3.46,'metal','#352e29')
    box(-5.28,-5.2,-2.82,.13,3.52,3.98,'glass','#312e29')
    box(-5.42,-5.33,-1.42,-1.31,.22,3.3,'wood',trim)
    box(-5.36,-5.33,.89,1.63,1.86,2.31,'glass','#2b2a26')
    if not lod:
        for y in (-2.91,-1.34):
            for p,q in [(y,y+1.5),(y+1.5,y)]:
                m.tube((-5.39,p,.34),(-5.39,q,1.77),.056,n=4,slot='wood',color=trim)
        for z in (.34,1.79,3.18):
            box(-5.44,-5.38,-2.96,.25,z,z+.08,'wood',trim)
        for y in (-1.22,-1.51,1.62):
            box(-5.46,-5.34,y-.03,y+.03,1.08,1.37,'metal','#27231e')
        for i in range(1,6):
            z = .23+i*.37
            box(-5.36,-5.34,2.91,5.88,z,z+.023,'wood','#66312a')
        for left,right,profile in [(-5.21,6.83,gambrel),(-5.2,2.73,north),(-5.19,.63,south)]:
            for i in range(round((right-left)/.41)+1):
                x = left+i*.41
                for (y,z),(v,h) in zip(profile,profile[1:]):
                    if profile is gambrel and -1.6<x<3.27 and (y==-5.05 or v==2.39):
                        continue
                    run(x,x+.026,[(y,z-.01),(v,h-.01),(v,h+.052),(y,z+.052)],'metal','#485260')
        for i in range(11):
            x = -1.32+i*.42
            run(x,x+.025,[(.34,7.8),(2.26,6.54),(2.26,6.6),(.34,7.86)],'metal','#4c5864')
        for j in range(66):
            x = -5.12+j*.18
            box(x,x+.023,2.39,2.416,.27,4.48,'wood','#743932')
        for j in range(43):
            x = -5.11+j*.18
            box(x,x+.024,7.25,7.269,.26,2.46,'wood','#763834')
        m.tube((-1.37,5.47,3.1),(-1.37,5.47,3.78),.055,slot='metal',color=slate)
    c,s = math.cos(.1047),math.sin(.1047)
    m.v[:] = [(c*x-s*y,s*x+c*y,z) for x,y,z in m.v]
