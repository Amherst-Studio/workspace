"""Pi Kappa Phi, Theta Mu. See out/research/toa-10462.md for survey and grades.
UMass Student Life shows the entry recess, gallery, sliders and end flight.
https://www.umass.edu/student-life/sororities-fraternities/amherst-houses
The gallery returns, stack and ridges follow 2024 points. Hidden bays inferred.
"""
import math
import os
import sys
import shapely as sh
from mesh import Mesh
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import W, bx, face, q, turned, uv, wall

NAME = 'theta_mu'
IDS = ['toa-10462']
CLAY = '#775444'
SASH = '#eee9df'
ROOF = '#898680'
EDGE = '#583530'
GLASS = '#313e40'
STEEL = '#382629'
RIDGE = 7.73
EAVE = 6.09
CORE = 4.36


def roof(m, ring, lod):
    # Divide the two intersecting gables along the four measured valleys.
    footprint = sh.Polygon(ring)
    lines = [sh.LineString([(-22,0),(15,0)]),sh.LineString([(CORE,-20),(CORE,20)])]
    for s in (-1,1):
        lines.append(sh.LineString([(CORE-12,-12*s),(CORE+12,12*s)]))
    regions = [footprint]
    from shapely.ops import split
    for line in lines:
        regions = [part for r in regions for part in split(r,line).geoms]
    for r in regions:
        P = list(sh.orient_polygons(r).exterior.coords)[:-1]
        m.poly([(x,y,RIDGE-.25*min(abs(x-CORE),abs(y))) for x,y in P],
               'roof_asphalt',ROOF)
    for x in (-7.82,-5.42,-3.02):
        m.box(x-.43,x+.43,2.42,3.48,6.84,7.39,'metal_panel','#7a7974')
        m.box(x-.51,x+.51,2.36,3.54,7.39,7.53,'metal_panel','#deddd5','d')
        if not lod:
            for z in (7.18,7.26,7.34):
                m.box(x-.38,x+.38,3.48,3.51,z,z+.035,'metal',STEEL,'f')
    # Broad rectangular cap at 8.45. The stack crosses a valley.
    m.box(6.38,8.23,-5.53,-4.64,6.55,8.36,'brick',CLAY,'du')
    m.box(6.29,8.32,-5.61,-4.56,8.36,8.46,'concrete','#70625a','d')
    if not lod:
        m.box(6.32,8.28,-5.58,-4.59,6.75,7.16,'metal','#718078','d')
    for a,b in zip(ring,ring[1:]+ring[:1]):
        def height(p):
            return RIDGE-.25*min(abs(p[0]-CORE),abs(p[1]))
        line=[a,b]
        for axis,mid in [(0,CORE),(1,0)]:
            if (a[axis]-mid)*(b[axis]-mid)<0:
                t=(mid-a[axis])/(b[axis]-a[axis])
                line.insert(1,tuple(x+t*(y-x) for x,y in zip(a,b)))
        for p,r in zip(line,line[1:]):
            h,k=height(p),height(r)
            m.poly([(*p,h-.21),(*r,k-.21),(*r,k),(*p,h)],'wood',EDGE)


RED='#813b30'
WOOD='#402c24'
STONE='#b0a698'
DECK=3.79


def plaque(f,x,z,w,upper,lod):
    """Plain strokes in wall coordinates, with the stepped arrangement downstairs."""
    color='#e2c16a' if upper else '#403332'
    D=.064
    bx(f,x-w/2,x+w/2,0,D,z-.23*w,z+.23*w,'#203b75' if upper else SASH,'paint')
    strokes=[]
    def stroke(u,v,s,t):
        dx,dy=s-u,t-v
        scale=.017/math.hypot(dx,dy)
        P=[(a*w+x,-D-.012,z+b*w) for a,b in
           [(u+dy*scale,v-dx*scale),(s+dy*scale,t-dx*scale),
            (s-dy*scale,t+dx*scale),(u-dy*scale,v+dx*scale)]]
        strokes.append(sh.Polygon([(u,v) for u,_,v in P]))
    if lod:
        return
    h=0 if upper else .086
    stroke(-.4,h-.118,-.4,h+.115)
    stroke(-.415,h+.11,-.19,h+.11)
    stroke(-.21,h+.11,-.21,h-.118)
    stroke(-.09,-.12,-.09,.12)
    stroke(-.09,-.012,.09,.121)
    stroke(-.035,.021,.095,-.12)
    stroke(.31,-h-.135,.31,.135-h)
    for j in range(16):
        def arc(i):
            return .31+.109*math.cos(i*math.pi/8),.084*math.sin(i*math.pi/8)-h
        stroke(*arc(j),*arc(j+1))
    for tri in sh.constrained_delaunay_triangles(sh.union_all(strokes)).geoms:
        f.poly([(u,-D-.012,v) for u,v in list(sh.orient_polygons(tri).exterior.coords)[:-1]],
               'paint',color)


def rail(m,p,r,lod):
    def run(f,L):
        n=math.ceil(L/2.35)
        bx(f,0,L,-.064,.064,4.78,4.86,WOOD,'wood','')
        bx(f,0,L,-.049,.049,3.87,3.96,WOOD,'wood','')
        for j in range(n+1):
            x=.065+j*(L-.13)/n
            bx(f,x-.06,x+.06,-.06,.06,3.79,4.78,WOOD,'wood','')
        if not lod:
            count=math.ceil(L/.15)
            for j in range(1,count):
                x=j*L/count
                bx(f,x-.037,x+.037,.065,.099,3.54,4.837,'#392827','wood','')
    face(m,p,r,run)


def gallery(m,lod):
    m.box(10.84,13.22,-7.01,7.03,3.54,DECK,'wood',WOOD)
    for a,b in [((13.16,-7),(13.16,7)),((10.88,-6.94),(13.08,-6.94)),
                ((13.08,6.96),(10.88,6.96))]:
        rail(m,a,b,lod)
    for y in (-5.91,-2.31,2.31,6.83):
        m.box(12.86,13.06,y-.1,y+.1,-.48,3.54,'wood',WOOD,'u')
        if y>-5:
            m.box(12.82,13.16,y-.17,y+.17,-.51,.28,'brick',CLAY)
    m.box(12.53,13.08,-6.28,-5.21,-.38,1.03,'brick',CLAY)
    m.box(12.49,13.12,-6.31,-5.18,1.03,1.11,'concrete',STONE,'d')
    if not lod:
        for j in range(34):
            y=-6.86+j*.415
            m.box(10.93,13.23,y-.046,y+.046,3.45,3.54,'wood',WOOD,'u')
        # Screen and low plinth beside the lamp leave the landing open on its left.
        for y in (-6.23,-6.05,-5.87,-5.69,-5.51,-5.33):
            m.box(12.71,12.83,y-.061,y+.061,1.04,3.54,'wood',WOOD)


def entry(m,lod):
    # The recess meets the wing behind the lettered brick pier.
    def reveal(f,L):
        wall(f,L,-.29,3.56,CLAY,[W(1.17,1.91,.190,2.55,head=None,sill=False,
             frame=SASH,glass='#243134',bars=(0,0),depth=.18)],0)
        bx(f,.85,1.99,-.145,-.10,.19,2.29,'#482a28','wood','')
        for u in (.8,2.02):
            bx(f,u-.037,u+.037,-.154,-.06,.19,2.54,SASH,'metal','')
        bx(f,.24,2.11,-.153,-.04,2.26,2.34,SASH,'metal','')
        if lod:
            return
        bx(f,.88,1.96,-.1,-.083,.2,.37,STEEL,'metal','')
        bx(f,1.79,1.835,-.1,.021,1.04,1.32,'#bea578','metal','')
        bx(f,1.27,1.62,-.10,-.016,2.12,2.21,STEEL,'metal','')
        bx(f,.13,.33,.02,.19,2.33,2.58,'#ffda9d','lit_glass','')
    face(m,(9.15,-8.04),(9.15,-5.63),reveal)
    m.box(9.17,10.78,-9.61,-8.04,-.29,3.48,'brick',CLAY)
    face(m,(10.78,-9.61),(10.78,-8.04),lambda f,L:plaque(f,.8,2.04,1.03,False,lod))
    m.box(9.12,10.87,-8.04,-5.62,3.46,3.56,'wood',WOOD)
    m.box(9.12,10.90,-5.64,-5.48,-.38,3.48,'brick',CLAY)
    m.box(9.11,11.47,-9.78,-7.02,3.36,3.47,'wood',EDGE)
    # Finished elevations in mm above zero seat, on the sampled game grid.
    # Keep the landing level across the recess and ease into the lawn crossfall.
    rows = [
        (8.95, [184]*5),
        (9.15, [184]*5),
        (11.02, [162]*5),
        (11.60, [150, 148, 146, 143, 140]),
        (12.32, [136, 132, 127, 121, 115]),
        (13.04, [105, 104, 99, 93, 87]),
        (13.76, [52, 52, 50, 44, 37]),
        (14.48, [-2, -2, -2, -7, -19]),
    ]
    def slab(points):
        m.poly(points,'concrete','#b8b0a5')

    def skirt(a,b):
        slab([a,(*a[:2],-.24),(*b[:2],-.24),b])

    def section(x,levels):
        return [(x,-7.94+.4*j,h/1000) for j,h in enumerate(levels)]

    grid = [section(x,h) for x,h in rows]
    for left,right in zip(grid,grid[1:]):
        for j in range(4):
            slab([left[j],right[j],right[j+1]])
            slab([left[j],right[j+1],left[j+1]])
        if left[0][0] >= 11.02:
            skirt(left[0],right[0])
            skirt(right[-1],left[-1])
        else:
            # Extend the same plane to the walls beside the clear path.
            for j,y in [(0,-8.04),(-1,-5.64)]:
                a,b = left[j],right[j]
                p,r = (a[0],y,a[2]),(b[0],y,b[2])
                slab([p,r,b,a] if j==0 else [a,b,r,p])
                if b[0]==11.02:
                    skirt(r,b) if j==0 else skirt(b,r)
    for a,b in zip(grid[-1],grid[-1][1:]):
        skirt(a,b)
    # The inner stone reveal continues under the leaf at the same height.
    m.box(9.15,9.23,-7.825,-5.915,.15,.190,'stone',STONE,'ld')
    m.tube((13.64,-5.37,-.33),(13.64,-5.37,1.89),.046,n=8,slot='metal',color=STEEL)
    m.lathe([(0,1.85),(.13,1.92),(.195,2.2),(.2,2.24),(0,2.24)],n=6,
            center=(13.64,-5.37),slot='lit_glass',color='#ede6d7',smooth=False)
    m.lathe([(.239,2.24),(.24,2.28),(.047,2.44),(.036,2.5),(0,2.51)],n=6,
            center=(13.64,-5.37),slot='metal',color=STEEL,smooth=False)
    if not lod:
        for j in range(6):
            u,v=math.cos(j*math.pi/3),math.sin(j*math.pi/3)
            m.tube((13.64+.13*u,-5.37+.13*v,1.91),(13.64+.2*u,-5.37+.2*v,2.24),
                   .012,n=5,slot='metal',color=STEEL)
        m.box(11.1,11.65,-8.95,-8.47,-.2,1.18,'brick',CLAY)
        m.box(11.07,11.68,-8.98,-8.44,1.18,1.24,'concrete',STONE)


def end_walk(m,lod):
    # The upper walk turns around the south end and returns along the west stem.
    for x0,x1,y0,y1 in [(-2.84,5.28,-18.5,-16.52),(-2.84,-1.25,-16.52,-7.06),
                         (-18.8,-1.25,-7.06,-5.53)]:
        m.box(x0,x1,y0,y1,3.55,DECK,'wood',WOOD,'rb')
    corners=[(5.22,-18.44),(-2.78,-18.44),(-2.78,-7),(-18.71,-7),(-18.71,-5.55)]
    for a,b in zip(corners,corners[1:]):
        length=math.dist(a,b)
        inset=tuple(x+(y-x)*.139/length for x,y in zip(a,b))
        rail(m,b,inset,lod)
    for x,y in [(5,-18.22),(1,-18.22),(-2.56,-18.22),(-2.56,-14.6),(-2.56,-10.8),
                (-2.56,-6.83),(-6.45,-6.83),(-10.4,-6.83),(-14.6,-6.83),(-18.5,-6.83)]:
        m.box(x-.09,x+.09,y-.09,y+.09,-.49,3.55,'wood',WOOD,'u')
    # Under the south rake. The landing is measured, the risers inferred.
    for j in range(21):
        x=5.28+.25*j
        z=DECK-(j+1)*.175
        m.box(x,x+.25,-18.04,-16.58,z-.175,z,'wood',WOOD)
    for y in (-18.02,-16.64):
        m.tube((5.21,y,3.61),(10.62,y,-.15),.115,n=6,slot='wood',color=WOOD)
        m.tube((5.2,y,4.8),(10.57,y,1.04),.054,n=8,slot='wood',color=WOOD)
        for j in range(0,21,4 if lod else 1):
            x=5.4+.25*j
            z=3.615-.175*j
            m.box(x-.03,x+.03,y-.03,y+.03,z-.13,z+1.03,'wood',WOOD)
    m.box(10.56,10.96,-16.52,-9.63,-.34,.61,'brick',CLAY)
    m.box(10.53,11,-16.52,-9.61,.61,.69,'concrete',STONE,'d')


def draw(m,b,lod,pieces):
    R=uv(b['ring'],draw.angle)
    roof(m,R,lod)
    entry(m,lod)
    gallery(m,lod)
    end_walk(m,lod)
    # The two storeys have different setbacks within the roof outline.
    # Each pair gives slider centre and clear opening width.
    runs=[
        ((9.68,-16.52),(9.68,-9.61),-.32,[(1.95,2.32),(5.14,2.18)]),
        ((10.91,-5.48),(10.91,6.53),-.46,[(.99,1.71),(4.77,2.35),(8.73,2.27)]),
        ((10.91,6.53),(10.91,18.04),-1.28,[(1.67,2.21),(5.35,2.3),(9.28,2.24)]),
        ((10.91,18.04),(-2.19,18.04),-1.34,[(2.55,2.1),(6.5,1.8),(10.51,2.1)]),
        ((-2.19,18.04),(-2.19,6.54),-1.23,[(1.95,2.26),(5.75,2.16),(9.46,2.14)]),
        ((-2.19,6.54),(-18.89,6.54),-.97,[(2.1,2),(5.77,2.15),(10.51,1.93),(14.61,2.17)]),
        ((-18.89,6.54),(-18.89,-5.53),-.91,[(2.41,2.11),(9.44,2.07)]),
        ((-18.89,-5.53),(-1.25,-5.53),-.45,[(1.72,2.17),(5.53,2.29),(9.4,2.27),(13.26,2.27)]),
        ((-1.25,-5.53),(-1.25,-16.52),-.42,[(2.37,2.04),(6.07,2.2),(9.3,1.87)]),
        ((-1.25,-16.52),(9.68,-16.52),-.32,[(2.14,2.03),(5.03,1.74)])]
    for i,(a,bottom,foot,lights) in enumerate(runs):
        def lower(f,L):
            sill=.93 if i in (0,1) else .71
            if i in (3,4,5):
                sill=.33
            ops=[W(x,w,sill,2.76,depth=.17,bars=(1,0),glass=GLASS,
                   frame=SASH,sill=False,head=None) for x,w in lights]
            wall(f,L,foot,3.55,CLAY,ops,lod)
            for x,w in lights:
                bx(f,x-w/2,x+w/2,0,.03,2.77,3.5,'#dedacf','paint')
                if not lod:
                    bx(f,x-w/2-.04,x+w/2+.04,0,.092,sill-.12,sill,SASH,'stone')
                    bx(f,x-.026,x+.026,-.136,-.086,sill+.07,2.69,SASH,'metal','')
            if i==6 and not lod:
                bx(f,5.36,6.34,0,.13,.37,1.48,'#847e74','metal_panel')
                for x in (5.47,6.17):
                    bx(f,x-.032,x+.032,.035,.087,-.8,.38,STEEL,'metal')
        face(m,a,bottom,lower)
    # Siding is set back from the measured fascia.

    upper=[
        ((10.18,-16.52),(10.18,-6.52),[1.38,3.82,6.22,8.67]),
        ((11.54,-6.52),(11.54,6.53),[1.59,4.25,8.8,11.52]),
        ((10.25,6.53),(10.25,17.91),[1.3,4.19,7.15,10.01]),
        ((10.25,17.91),(-2.19,17.91),[1.88,4.84,7.62,10.54]),
        ((-2.19,17.91),(-2.19,6.54),[1.59,4.33,7.39,10.04]),
        ((-2.19,6.54),(-18.89,6.54),[1.82,4.83,8.24,11.74,14.82]),
        ((-18.89,6.54),(-18.89,-5.53),[1.8,4.7,7.49,10.32]),
        ((-18.89,-5.53),(-1.25,-5.53),[1.51,4.32,7.05,9.83,12.56,15.44]),
        ((-1.25,-5.53),(-1.25,-16.52),[1.41,4.13,6.94,9.61]),
        ((-1.25,-16.52),(10.18,-16.52),[1.47,4.96,8.79])]
    for i,(a,end,centres) in enumerate(upper):
        def siding(f,L):
            ops=[W(x,1.92 if i==1 else 1.70,4.20,5.69,depth=.115,
                   frame=SASH,glass='#394049',head=None,sill=False,bars=(1,0)) for x in centres]
            if i==1:
                ops.append(W(6.53,1.04,3.804,5.75,frame=EDGE,glass='#412724',
                             head=None,sill=False,bars=(0,0)))
            wall(f,L,3.55,EAVE,RED,ops,lod,'board_batten')
            if i==1:
                plaque(f,6.53,6.14,1.36,True,lod)
                if not lod:
                    for x in (2.65,2.91):
                        f.tube((x,0,5.44),(x,-.18,5.36),.048,.085,n=8,slot='metal',color=STONE)
                    bx(f,6.83,6.88,-.084,.014,4.73,4.9,'#b29a5c','metal','')
            if not lod:
                for x in centres:
                    bx(f,x-.02,x+.02,-.077,-.036,4.27,5.62,SASH,'metal','')
                bx(f,0,L,-.016,.056,3.51,3.59,EDGE,'wood','blr')
        face(m,a,end,siding)
    for a,end in [((10.18,-6.52),(11.54,-6.52)),((11.54,6.53),(10.25,6.53))]:
        face(m,a,end,lambda f,L:q(f,0,L,3.55,EAVE,0,RED,'board_batten'))
    for a,end in [((11.54,-6.52),(11.54,6.53)),((10.91,17.91),(-2.19,17.91)),
                  ((-18.89,6.54),(-18.89,-6.57)),((-2.21,-17.96),(10.9,-17.96))]:
        def gable(f,L):
            f.poly([(0,0,EAVE),(L,0,EAVE),(L/2,0,RIDGE)],'board_batten',RED)
            if a[0]==11.54:
                # Slim slotted vent above the blue signboard.
                f.poly([(L/2-1.61,-.035,6.65),(L/2+1.61,-.035,6.65),(L/2,-.035,7.1)],'wood',WOOD)
                if not lod:
                    for n in range(4):
                        w=1.4-.32*n
                        bx(f,L/2-w,L/2+w,.04,.09,6.68+n*.09,6.71+n*.09,STONE,'wood','')
        face(m,a,end,gable)
    face(m,(-2.21,-17.96),(10.9,-17.96),lambda f,L:q(f,0,L,6.05,EAVE,0,RED,'board_batten'))

    # Soffits follow the actual surveyed eave perimeter.
    for r in sh.constrained_delaunay_triangles(sh.Polygon(R)).geoms:
        m.poly([(x,y,6.061) for x,y in list(sh.orient_polygons(r,exterior_cw=True).exterior.coords)[:-1]],
               'wood',WOOD)
    # Close the small return at the top of the sign pier.
    m.box(9.14,10.82,-9.60,-7.02,3.47,3.55,'wood',WOOD,'ud')
    m.box(9.68,10.18,-16.52,-9.61,3.48,3.55,'wood',WOOD,'u')
    m.box(9.15,10.84,-7.02,-5.48,3.49,3.55,'wood',WOOD,'uf')
    m.box(10.25,10.91,6.53,18.04,3.45,3.55,'wood',WOOD,'ulrfb')


draw.angle=23.38
build=turned(draw)
