"""Sunderland dairy barn.
MEASURED  Four roof pitches, twin ventilators and wall alignment, USGS spring 2024.
FOUND  https://www.thomasfarmstand.com/ and /about-us show the red boards,
white sash and loft cross, meter bank and east solar panels.
INFERRED  Open west eave over the windows in the older photo.
MADE UP  North openings, door leaves, post spacing, panel divisions.
"""
from mesh import Mesh
from math import pi

IDS = ['na312-144']
NAME = 'cloud_na312_144'
RED, DARK, WHITE = '#823636', '#702c30', '#e9e5d8'
TIN, IRON = '#a6aaad', '#464848'


def wall(m, at, yaw, width, height, openings, lod):
    w = Mesh()
    def boards(a,b,z,h):
        if b>a and h>z:
            knee = 7.7 + (4.32 if yaw>0 else -4.32)
            if width < 16 and a < knee < b:
                boards(a,knee,z,h)
                boards(knee,b,z,h)
                return
            def top(t):
                if width > 16:
                    return h
                y = (t-7.7) * (1 if yaw>0 else -1)
                return min(h,3.61-.284*(y-4.32))
            w.poly([(a,0,z),(b,0,z),(b,0,top(b)),(a,0,top(a))],'board_batten',RED)
    start = 0
    for x,size,z,h in openings:
        a,b = x-size/2,x+size/2
        boards(start,a,-.65,height)
        boards(a,b,-.65,z)
        boards(a,b,h,height)
        start=b
        door = size>2
        w.box(a,b,.11,.16,z,h,'wood' if door else 'glass',DARK if door else '#33424a',skip='lrubd')
        for dx in (a,b):
            w.box(dx-.055,dx+.055,-.05,.12,z,h,'paint',WHITE)
        for dz in (z,h):
            w.box(a-.06,b+.06,-.075,.13,dz-.055,dz+.055,'paint',WHITE)
        if lod:
            continue
        if door:
            w.box(x-.035,x+.035,.042,.11,z,h,'wood',IRON)
            for dx in (x-.15,x+.15):
                w.box(dx-.022,dx+.022,-.02,.05,1,1.33,'metal',IRON)
            w.box(a,b,-.37,.1,z-.12,z-.03,'concrete','#898580')
        else:
            for dx in (x-.16,x+.16):
                w.box(dx-.012,dx+.012,.066,.11,z,h,'paint',WHITE)
            for frac in (.25,.5,.75):
                t=z+frac*(h-z)
                w.box(a,b,.05,.10,t-.018,t+.018,'paint',WHITE)
    boards(start,width,-.65,height)
    m.add(w,at,yaw)


def build(b,lod,m,pieces):
    a=Mesh()
    wall(a,(-16,-7.7,0),0,34,3.68,
         [(x,.95,1.12 if x<16 else .84,2.25) for x in
          (1.6,3.8,6,8.2,10.4,12.6,14.8,17,19.5,23.6,27.7,31.8)],lod)
    wall(a,(18,7.7,0),pi,34,2.62,
         [(x,.82,.78,2.02) for x in (2,5,8,13,16,19,22,25,28,31)],lod)
    profile=[(-11.6,2.53),(-7.72,3.61),(-1.7,8.16),(4.32,3.61),(8.05,2.55)]
    for (y,z),(v,h) in zip(profile,profile[1:]):
        a.extrude([(y,z),(v,h),(v,h-.12),(y,z-.12)],-16.22,18.22,'roof_seam',TIN)
    for x,sgn in ((18,1),(-16,-1)):
        center=7.7-1.7*sgn
        wall(a,(x,-7.7*sgn,0),sgn*pi/2,15.4,3.6,
             [(center-4,.95,.8,2.3),(center,3.45,-.07,3.5),(center+4,.95,.8,2.3)],lod)
        g=Mesh()
        g.poly([(-6.07,0,3.6),(6.07,0,3.6),(0,0,8.15)],'board_batten',RED)
        g.box(-.84,.84,-.055,.01,4.12,6.15,'wood',DARK)
        for side in (-1,1):
            t=side*.82
            g.box(t-.05,t+.05,-.12,-.04,4.1,6.17,'paint',WHITE)
            g.tube((t,-.095,4.15),(-t,-.095,5.73),.067,n=4,color=WHITE)
        for z in (4.13,5.77,6.15):
            g.box(-.88,.88,-.135,-.035,z-.045,z+.045,'paint',WHITE)
        if not lod:
            for j in range(4):
                g.box(-.75,.75,-.09,-.06,5.85+j*.069,5.88+j*.069,'metal',IRON)
            g.tube((0,0,6.75),(0,-.6,6.75),.036,slot='metal',color=IRON)
            g.tube((0,-.6,6.52),(0,-.6,6.75),.22,.05,slot='metal',color=IRON)
        a.add(g,(x,-1.7,0),sgn*pi/2)
    for x in [-15.85,-11,-6,-1,4,9,14,17.84]:
        a.box(x-.085,x+.085,-11.31,-11.14,-.52,2.56,'wood',DARK)
    a.box(-16,18,-11.39,-11.13,2.24,2.48,'wood',RED)
    for x in (-5.15,5.78):
        a.box(x-.76,x+.76,-2.46,-.94,7.48,8.55,'board_batten',RED)
        a.box(x-.8,x+.8,-2.5,-.9,8.55,8.96,'paint',WHITE)
        for sign in (-1,1):
            a.extrude([(-1.7,9.45),(-1.7+sign,8.96),(-1.7+sign,8.88),(-1.7,9.37)],x-.96,x+.96,'roof_seam',TIN)
        a.extrude([(-2.6,8.93),(-.8,8.93),(-1.7,9.38)],x-.81,x+.81,'wood',RED)
        if not lod:
            for j in range(4):
                a.box(x-.82,x+.82,-2.53,-.87,8.59+j*.09,8.62+j*.09,'metal',IRON)
    for j in range(10):
        for k in range(3):
            y=-.95+1.51*k
            z=8.37-.756*(y+1.7)
            a.extrude([(y,z),(y+1.48,z-1.119),(y+1.48,z-1.18),(y,z-.061)],-11+j*1.31,-9.73+j*1.31,'metal_panel','#263444')
    if not lod:
        for x in (12.8,13.3):
            a.box(x-.16,x+.16,-7.89,-7.69,1.1,1.62,'metal','#838784')
            a.tube((x,-7.77,1.6),(x,-7.77,3.42),.035,slot='metal',color=IRON)
    m.add(a,(.292,.956,0),-1.867)
