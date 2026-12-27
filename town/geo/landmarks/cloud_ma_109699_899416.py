"""Farmhouse with square-post gallery, west gable on edge 2.

Measured ridge breaks, chimney, north cross roof and sloping gallery.
Commission West Street tour p.59 lower view gives west sashes, star,
posts and pale siding. Other openings unresolved. See research note.
"""
import math
from mesh import Mesh

NAME = 'cloud_ma_109699_899416'
IDS = ['ma-109699_899416']
SIDING = '#f2eee6'
CASING = '#e5e1db'
SHINGLE = '#4d4c50'
STONE = '#878072'


def build(b, lod, m, pieces):
    g = Mesh()
    box = g.box

    def skin(points):
        g.poly(points,'clapboard',SIDING)

    def roof(points, color=SHINGLE, thick=.14):
        under = [(x,y,z-thick) for x,y,z in points]
        g.poly(points,'roof_asphalt',color)
        g.poly(under[::-1],'wood',CASING)
        for i in range(len(points)):
            g.poly([under[i-1],under[i],points[i],points[i-1]],'paint',CASING)

    # Main and lower east ridges have different pitches and slightly different centres.
    def lengthwise(x0,x1,l,r,axis,z,slope,edge0,edge1,d,u):
        def h(y):
            return z-abs(y-axis)*slope
        for j,k in [(edge0,axis),(axis,edge1)]:
            roof([(x,y,h(y)) for x,y in [(x0,j),(x1,j),(x1,k),(x0,k)]])
        box(l,r,d,u,-.89,.34,'stone',STONE,'d')
        for y,reverse in [(d,False),(u,True)]:
            loop=[(l,y,.34),(r,y,.34),(r,y,h(y)-.13),(l,y,h(y)-.13)]
            skin(loop[::-1] if reverse else loop)
        skin([(r,d,.34),(r,u,.34),(r,u,h(u)-.13),(r,axis,z-.13),(r,d,h(d)-.13)])
        for x in [l,r-.15]:
            for y in [d,u]:
                box(x-.018,x+.168,y-.035,y+.035,.35,h(y)-.16,'wood',CASING)
        return h

    west=-6.76
    h=lengthwise(-7.13,4.56,west,3.0,-.24,8.23,.663,-3.76,3.3,-3.17,2.69)
    lengthwise(2.91,10.95,2.95,9.87,-.26,7.14,.54,-3.3,3.19,-2.71,2.48)

    # North cross-gable intersects the main slope below the ridge.
    def north(x):
        return 7.45-.64*abs(x+1.30)
    for l,r in [(-3.76,-1.3),(-1.3,1.16)]:
        roof([(x,y,north(x)) for x,y in [(l,.0),(r,.0),(r,4.44),(l,4.44)]])
    for x,rev in [(-3.56,True),(.33,False)]:
        loop=[(x,2.41,.32),(x,4.1,.32),(x,4.1,north(x)-.13),(x,2.41,north(x)-.13)]
        skin(loop[::-1] if rev else loop)
    skin([(.33,4.1,.32),(-3.56,4.1,.32),(-3.56,4.1,north(-3.56)-.13),
          (-1.3,4.1,7.32),(.33,4.1,north(.33)-.13)])
    box(-3.56,.33,2.68,4.10,-.74,.32,'stone',STONE,'d')

    # Frieze boards follow the two eave levels and return around the cross roof.
    for x0,x1,y,z in [(-6.78,3,-3.17,6.05),(-6.78,-3.56,2.69,6.08),
                       (.33,3,2.69,6.08),(3,9.88,2.48,5.49),(3,9.88,-2.71,5.61)]:
        box(x0-.012,x1+.012,y-.058,y+.058,z-.17,z,'wood',CASING)
    for x in (-3.56,.33):
        box(x-.051,x+.051,3.97,4.13,.33,north(x)-.19,'wood',CASING)
    # Five individual west sashes. Build the clapboards around each reveal.
    def panel(l,r,d,u):
        skin([(west,r,d),(west,l,d),(west,l,u),(west,r,u)])

    def sash(center,w,d,u):
        l,r=center-w/2,center+w/2
        for y in (l,r):
            box(west-.053,west+.155,y-.048,y+.048,d-.02,u+.015,'wood',CASING)
        box(west-.069,west+.14,l-.084,r+.084,u+.015,u+.105,'wood',CASING)
        box(west-.12,west+.14,l-.09,r+.09,d-.084,d-.02,'wood',CASING)
        mid=(d+u)/2
        for i,(bottom,top) in enumerate([(d-.02,mid),(mid,u+.015)]):
            x=west+.083+.035*i
            g.poly([(x,r-.04,bottom),(x,l+.04,bottom),(x,l+.04,top),(x,r-.04,top)],
                   'glass','#393e42' if i else '#4b5053')
            box(x-.049,x+.009,l+.048,r-.048,bottom,bottom+.049,'wood',CASING)
            if not lod:
                for j in (l+.068,r-.068):
                    box(x-.035,x+.021,j-.02,j+.02,bottom+.049,top,'wood',CASING)
                for k in (center-w*.14,center+w*.14):
                    box(x-.023,x+.003,k-.012,k+.012,bottom+.049,top,'wood',CASING)
                for k in (bottom+(top-bottom)/3,bottom+2*(top-bottom)/3):
                    box(x-.03,x+.006,l+.088,r-.088,k-.011,k+.011,'wood',CASING)
        if not lod:
            box(west-.086,west-.02,l-.109,r+.109,u+.105,u+.141,'wood',CASING)

    for bottom,top,sill,head,centers in [(.34,3.62,.88,2.7,(-1.80,1.29)),(3.62,5.94,3.99,5.54,(-1.74,1.24))]:
        last=-3.17
        for y in centers:
            panel(last,y-.40,bottom,top)
            panel(y-.40,y+.40,bottom,sill)
            panel(y-.40,y+.40,head,top)
            sash(y,.80,sill,head)
            last=y+.40
        panel(last,2.69,bottom,top)
    panel(-.62,.14,5.94,6.28)
    sash(-.24,.76,6.28,7.28)
    for l,r in [(-3.17,-.62),(.14,2.69)]:
        skin([(west,r,5.94),(west,l,5.94),(west,l,h(l)-.13),(west,r,h(r)-.13)])
    skin([(west,.14,7.28),(west,-.62,7.28),(west,-.62,h(-.62)-.13),
          (west,-.24,8.10),(west,.14,h(.14)-.13)])
    for y in (-3.17,2.54):
        box(west-.064,west+.014,y,y+.15,.36,6.02,'wood',CASING)
    # Folded dark red star between the upper pair.
    outline=[]
    for i in range(10):
        t=i*math.pi/5
        rad=.445 if i%2==0 else .189
        outline.append((west+.006,-.24+rad*math.sin(t),5.46+rad*math.cos(t)))
    for i in range(10):
        g.poly([outline[i-1],outline[i],(west-.126,-.24,5.46)],'metal','#472525')

    # Gallery hip lines meet at the two front corners, with a lower eastern skirt.
    def canopy(plan,formula):
        roof([(x,y,formula(x,y)) for x,y in plan],'#484748',.12)
    canopy([(-8.97,-5.31),(-6.73,-3.12),(-6.73,2.65),(-8.97,4.19)],
           lambda x,y:3.32+.19*(x+8.97))
    canopy([(-8.97,-5.31),(4.32,-5.31),(4.32,-3.12),(-6.73,-3.12)],
           lambda x,y:3.32+.19434*(y+5.31))
    for outer,inner,end in [(-8.97,-6.73,-3.54),(.31,.31,4.32)]:
        canopy([(outer,4.19),(inner,2.65),(end,2.65),(end,4.19)],
               lambda x,y:3.32-.27636*(y-4.19))
    canopy([(3.01,-5.57),(13.14,-5.57),(9.82,-2.65),(3.01,-2.65)],
           lambda x,y:3.01+.14*(y+5.57))
    canopy([(9.82,-2.65),(13.14,-5.57),(13.14,3.75),(9.82,2.42)],
           lambda x,y:3.01+.12313*(13.14-x))
    canopy([(3.02,2.42),(9.82,2.42),(13.14,3.75),(3.02,3.75)],
           lambda x,y:3.01+.30737*(3.75-y))

    # West gallery. The view shows no door on this end. Keep the south open.
    box(-8.73,-6.72,-4.69,3.8,-.67,.33,'wood','#aca396','d')
    box(-8.79,-6.71,-4.73,3.84,.33,.419,'wood','#827869')
    box(-6.71,2.99,-4.73,-3.15,-.73,.31,'wood','#afa699','d')
    box(-6.71,2.99,-4.76,-3.14,.31,.419,'wood','#827869')
    box(-8.76,-8.57,-4.86,3.9,3.04,3.3,'wood',CASING)
    beams=[(-8.57,3.07,-4.58),(-8.57,-3.53,3.65),(.30,3.07,3.65)]
    for left,right,y in beams:
        box(left,right,y-.095,y+.095,3.03,3.36,'wood',CASING)

    def post(x,y,bottom,top):
        box(x-.078,x+.078,y-.078,y+.078,bottom,top,'wood',CASING,'du')
        if not lod:
            for z,w,height in [(bottom,.123,.2),(top-.24,.11,.09),(top-.15,.139,.13)]:
                box(x-w,x+w,y-w,y+w,z,z+height,'wood',CASING)
    for y in (-4.58,-3.08,.67,3.65):
        post(-8.66,y,.419,3.04)
    for x in (-5.57,-2.55,.39,2.83):
        post(x,-4.58,.419,3.03)
    for x in (-5.45,.87,2.81):
        post(x,3.65,-.43,3.03)
    # Drive-side access between the first two south posts. Each riser goes
    # below the grade at its own toe, also in the distance mesh.
    for i in range(3):
        box(-4.80,-3.34,-5.72+.32*i,(-4.69 if i==2 else -5.40+.32*i),-.55,-.039+.153*i,
            'stone','#968b7a','d')
    # Slender gallery beams with knee brackets anchored to the lower ell.
    box(4.06,12.79,-5.29,-5.15,2.76,2.94,'wood',CASING)
    box(12.65,12.79,-5.15,3.49,2.75,2.95,'wood',CASING)
    box(4.03,12.65,3.35,3.49,2.83,3.02,'wood',CASING)
    for x in (4.42,6.82,9.55):
        g.extrude([(-5.27,2.83),(-2.66,3.17),(-2.66,3.32),(-5.27,2.96)],
                  x-.07,x+.07,'wood',CASING)
        g.extrude([(-4.88,2.89),(-2.63,1.36),(-2.63,1.55),(-4.62,2.96)],
                  x-.055,x+.055,'wood',CASING)
        g.extrude([(2.45,3.14),(3.46,2.88),(3.46,3.01),(2.45,3.31)],
                  x-.07,x+.07,'wood',CASING)
    for y in (-2.47,-.03,2.26):
        g.tube((9.79,y,3.24),(12.74,y,2.88),.105,n=4,slot='wood',color=CASING)
        g.tube((9.79,y,1.34),(12.45,y,2.91),.095,n=4,slot='wood',color=CASING)
    # Measured ridge chimney, with an inset dark flue.
    box(-2.97,-2.24,-.68,-.075,7.65,9.29,'brick','#725349')
    box(-3.04,-2.17,-.75,-.005,9.29,9.41,'stone','#989080')
    box(-2.83,-2.40,-.6,-.16,9.41,9.49,'metal','#373533')
    if not lod:
        # Layered rake and corner returns on the visible gable.
        for j,k in [(-3.59,-.24),(-.24,3.11)]:
            g.extrude([(j,h(j)-.28),(k,h(k)-.28),(k,h(k)-.14),(j,h(j)-.14)],
                      -6.92,-6.74,'wood',CASING)
        for y in (-3.14,2.65):
            box(-7.06,-6.74,y-.19,y+.19,5.86,5.95,'wood',CASING)
        for y in (-2.72,2.49):
            box(9.71,9.89,y-.05,y+.05,.4,5.34,'wood',CASING)
        for x,y in [(-8.55,3.7),(-8.55,-4.56),(2.93,-4.57)]:
            g.tube((x,y,.41),(x,y,3.14),.046,n=8,slot='metal',color='#bfb6a8')
        # Narrow crown below the gallery fascia, including both returns.
        box(-8.80,-8.72,-4.82,3.86,3.14,3.21,'wood',CASING)
        for left,right,y in beams:
            outside=y+(.11 if y>0 else -.11)
            box(left,right,outside-.035,outside+.035,3.13,3.20,'wood',CASING)
    m.add(g,yaw=.05830946)
