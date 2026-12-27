"""Solar Cape with white siding, recessed west garage and two rear sheds.
USGS profiles and MassGIS establish the envelope and panel field.
MLS views establish front openings and parts of the rear. East trim
and deck joinery inferred. See ma-111858_900629.md for links and dates.
"""
from math import pi
from mesh import Mesh

NAME = 'Arrowhead solar Cape'
IDS = ['ma-111858_900629']


def build(b,lod,m,pieces):
    q = Mesh()
    box = q.box
    skin,trim = '#f3f1f0','#eeede6'
    stone,roof = '#948880','#a8a69e'
    glass = '#435362'

    # Street roof and shed dormer. Separate shingle and panel surfaces.
    def pitched(l,r,f,k,t,a,h,b):
        q.extrude([(f,a),(k,h),(t,b),(t,b-.16),(k,h-.16),(f,a-.16)],
                  l,r,'roof_asphalt',roof,caps=False)
        for x in (l-.025,r-.02):
            q.extrude([(f-.014,a-.016),(k,h-.016),(t+.014,b-.016),
                       (t+.014,b-.181),(k,h-.181),(f-.014,a-.181)],
                      x,x+.045,'paint',trim)
        for y,z in ((f,a),(t,b)):
            box(l,r,y-.049,y+.049,z-.21,z-.03,'metal_panel',trim)

    pitched(-3.45,9.76,-7.81,-3.19,1.46,3.06,7.29,5.81)
    q.extrude([(-7.57,2.81),(-7.57,3.13),(-3.19,7.18),(1.24,5.71),(1.24,2.81)],
              -3.24,9.53,'clapboard',skin)
    box(-3.24,9.53,-7.32,1.24,.29,2.87,'clapboard',skin)
    box(-3.26,9.54,-7.57,1.26,-.61,.29,'concrete',stone)
    def slope(y):
        return 3.06+(y+7.81)*4.23/4.62

    for y in (-7.29,-6.38,-5.84,-4.96,-4.3,-3.69):
        box(-3.01,9.19,y-.025,y+.025,slope(y)-.034,slope(y)+.127,'metal','#555358')
    for j in range(1 if lod else 3):
        y=-7.61+j*1.401
        t=y+(4.182 if lod else 1.379)
        for n in range(1 if lod else 11):
            x=-3.07+1.12*n
            r=x+(12.31 if lod else 1.098)
            a,h=slope(y),slope(t)
            q.extrude([(y,a+.086),(y,a+.165),(t,h+.165),(t,h+.086)],
                      x,r,'metal_panel','#71728a')
            if not lod:
                q.extrude([(y+.01,a+.163),(y+.01,a+.19),(t-.01,h+.168),(t-.01,h+.144)],
                          x-.009,x+.019,'metal','#999ba2')
    box(9.23,9.98,-6.49,-5.34,-.69,7.79,'brick','#be8c7b')
    box(9.17,10.04,-6.55,-5.28,7.79,7.92,'stone','#706e6d')
    # Narrow divided lights. No contrasting side panels resolved.
    def light(x,y,z,w=.84,h=1.56,angle=0):
        g=Mesh()
        l,r=-w/2,w/2
        g.box(l,r,0,.06,0,h,'glass',glass)
        for u in (l,r):
            g.box(u-.047,u+.047,-.121,.085,-.04,h+.04,'wood',trim)
        for v in (() if lod else (0,h*.5,h)):
            g.box(l-.013,r+.013,-.094,.012,v-.031,v+.031,'paint',trim)
        if not lod:
            for j in (1,2):
                u=l+j*w/3
                g.box(u-.012,u+.012,-.04,.006,.01,h-.01,'paint',trim)
            for j in (1,3):
                v=h*j/4
                g.box(l+.018,r-.018,-.05,.021,v-.011,v+.011,'paint',trim)
            g.box(l-.081,r+.081,-.175,.065,-.1,-.038,'wood','#e6e1d9')
            g.box(l-.072,r+.072,-.13,.044,h+.034,h+.103,'paint',trim)
        q.add(g,(x,y,z),yaw=angle)

    a=-3.24
    for x in (-1.86,.61,3.15,5.64,8.14):
        entry=x==3.15
        w=.52 if entry else .42
        box(a,x-w,-7.56,-7.32,.29,2.91,'clapboard',skin)
        if not entry:
            box(x-w,x+w,-7.56,-7.32,.29,.96,'clapboard',skin,skip='u')
            light(x,-7.49,.96)
        box(x-w,x+w,-7.56,-7.32,2.5 if entry else 2.52,2.91,'clapboard',skin,skip='d')
        a=x+w
    box(a,9.53,-7.56,-7.32,.29,2.91,'clapboard',skin)
    box(2.63,3.67,-7.5,-7.39,.39,2.5,'wood','#80333e')
    box(2.63,3.67,-7.46,-7.32,.29,.39,'concrete',stone)
    for x in (2.63,3.67):
        box(x-.084,x+.084,-7.67,-7.45,.37,2.59,'wood',trim)
    box(2.48,3.82,-7.71,-7.44,2.51,2.67,'paint',trim)
    for x in (2.04,4.26):
        box(x-.074,x+.074,-7.71,-7.54,2.02,2.27,'metal','#312e30')
        if not lod:
            q.lathe([(.026,1.88),(.094,1.96),(.091,2.14),(.03,2.21)],8,(x,-7.78),'glass','#eddaa7')
            q.tube((x,-7.78,2.14),(x,-7.78,2.25),.132,.019,8,'metal','#302b29')
    if not lod:
        for x in (2.72,3.2):
            for z in (.53,1.37,2.15):
                box(x,x+.38,-7.531,-7.49,z,z+(.28 if z>2 else .66),'wood','#833d46')
        box(3.49,3.57,-7.62,-7.51,1.33,1.5,'metal','#af9259')
    for j in range(4):
        t=.39-.165*j
        y=-8.54-.3*j
        box(2.3,4,y,-7.43 if not j else y+.3,-.56,t,'brick','#986651')
        box(2.28,4.02,y-.01,y+.21,t-.036,t+.013,'stone','#b9947b')
    box(2.57,3.73,-7.79,-7.41,.383,.419,'wood',trim)

    # West-facing upper pair and single downstairs light between volumes.
    for x,s in [(-3.275,-1),(9.565,1)]:
        light(x,-4.96 if s<0 else -1.03,1.14,.87,1.37,s*pi/2)
        for y in (-3.93,-3.03):
            light(x,y,4.04,.75,1.18,s*pi/2)
    for x in (-1.47,-.31,4.93,7.52):
        # Keep the lower sill above the flashing on the central lean-to.
        light(x,1.28,4.39 if x<0 else 4.15,.92,1.15,pi)
    light(7.53,1.28,1.3,.91,1.23,pi)

    # Garage and two shallow roofs stepping down toward the north.
    pitched(-9.09,-3.18,-2.67,.98,4.57,3.37,5.82,3.51)
    q.extrude([(-2.44,.09),(-2.44,3.37),(.98,5.69),(4.38,3.5),(4.38,.09)],
              -8.88,-3.23,'clapboard','#e8e8e6')
    box(-8.9,-3.235,-2.46,4.39,-.7,.09,'concrete',stone)
    box(-8.6,-3.94,-2.519,-2.43,-.075,2.32,'paint','#e8e8e8')
    for x,s in ((-8.6,1),(-3.94,-1)):
        box(x-.081,x+.081,-2.63,-2.41,-.081,2.37,'wood',trim)
        p=[(x,2),(x+s*.31,2.32),(x,2.32)][::s]
        q.poly([(u,-2.544,z) for u,z in p],'paint',trim)
        q.tube((x,-2.58,2),(x+s*.31,-2.58,2.32),.062,n=6,slot='paint',color=trim)
    box(-8.7,-3.84,-2.61,-2.39,2.327,2.43,'wood',trim)
    box(-6.35,-6.19,-2.62,-2.4,2.68,2.94,'metal','#3c3d42')
    if not lod:
        for j in range(4):
            z=.41+j*.465
            box(-8.52,-4.02,-2.541,-2.513,z,z+.022,'paint','#c4c4bf')
    # One side sash in the driveway view, just ahead of the garage ridge.
    light(-8.918,.58,1.22,.77,1.25,-pi/2)
    cx,half,wall,sill,level,toe=-6.27,2.39,-2.67,-2.49,-.075,[-.253,-.215,-.177]
    # Two strips keep the three surveyed toe elevations across the drive.
    for j in range(2):
        a = cx + (j-1)*half
        b = a + half
        outer = wall - 1.5
        lip = [(a,outer,toe[j]),(b,outer,toe[j+1])]
        slab = lip + [(b,sill,level),(a,sill,level)]
        q.poly(slab,'concrete',stone)
        for u,v in zip(slab,slab[1:]+slab[:1]):
            if u[0] == v[0] == cx:
                continue
            q.poly([(*u[:2],-.58),(*v[:2],-.58),v,u],'concrete',stone)

    # Carry the central shed roof, side walls and plinth inside the main wall at y=1.24.
    for l,r,f,t,z,h in [(-9.09,-3.47,4,8.18,3.32,2.57),(-3.47,3.36,1.06,8.19,4.122,3.53)]:
        q.extrude([(f,z),(t,h),(t,h-.157),(f,z-.157)],l,r,'roof_membrane','#616367',caps=False)
        q.extrude([(f+.11,.3),(f+.11,z-.092),(t-.19,h-.083),(t-.19,.3)],
                  l+.16,r-.16,'clapboard',skin)
        box(l+.14,r-.14,f+.1,t-.182,-.79,.3,'concrete',stone)
        box(l,r,t-.04,t+.04,h-.206,h-.02,'metal_panel',trim)
        for x in (l-.022,r-.019):
            q.extrude([(f-.01,z-.02),(t+.01,h-.02),(t+.01,h-.186),(f-.01,z-.186)],x,x+.041,'paint',trim)
    # Join the two lean-tos below the change of roof height.
    box(-3.66,-3.29,4.2,7.98,-.74,2.5,'clapboard',skin)
    for x in (-2.68,-1.69,-.7,.29,1.28,2.27):
        light(x,8.055,1.12,.83,1.39,pi)
    for x in (-7.64,-6.58,-5.52):
        light(x,8.041,.96,.88,1.23,pi)
    box(2.62,3.24,7.52,8.26,-.68,5.36,'brick','#ae7566')
    box(2.55,3.31,7.45,8.33,5.36,5.46,'stone',stone)
    # Landing in the reentrant corner. Approach from east, clear of drive.
    wood='#94604a'
    box(3.15,4.67,1.21,6.41,.33,.54,'wood',wood)
    for j in range(2):
        x=4.67+j*.315
        box(x,x+.315,2.375,3.825,-.26,.377-.163*j,'wood',wood)
    for x in (3.34,4.51):
        for y in (1.63,3.81,6.24):
            box(x-.07,x+.07,y-.07,y+.07,-.57,.37,'wood','#714834')
    box(3.57,4.59,1.22,1.325,.54,2.64,'paint',trim)
    box(3.65,4.51,1.305,1.355,.71,2.55,'glass',glass)
    box(3.53,4.63,1.26,1.5,.534,.569,'metal',stone)
    for x in (3.57,4.59):
        box(x-.049,x+.049,1.214,1.391,.55,2.68,'wood',trim)
    box(3.49,4.68,1.21,1.407,2.64,2.72,'wood',trim)
    if not lod:
        box(3.73,3.88,1.351,1.427,1.51,1.55,'metal','#aaa48c')
        box(3.48,3.563,-7.667,-7.569,1.32,1.55,'metal','#8a7350')
    # Pale awning over the eastern deck in the rear aerial.
    canopy=Mesh()
    canopy.extrude([(-4.87,2.81),(-3.12,3.26),(-3.12,3.35),(-4.87,2.9)],
                   3.19,6.45,'metal_panel','#dedcd5')
    q.add(canopy,yaw=pi/2)
    for y in (3.29,6.32):
        q.tube((3.11,y,2.21),(4.76,y,2.85),.041,n=6,slot='metal',color=trim)
    if not lod:
        for j in range(16):
            y=1.55+j*.306
            box(3.23,4.61,y,y+.017,.536,.548,'wood','#724535')
        for x,y,h in [(-8.78,-2.56,3.21),(-3.11,-7.67,2.93),(9.41,-7.67,2.93),
                      (-8.8,8.07,2.48),(3.09,8.07,3.44)]:
            box(x-.053,x+.053,y-.055,y+.057,-.7,h,'paint',trim)
            for z in (.48,h-.41):
                box(x-.067,x+.067,y-.15,y+.156,z,z+.043,'metal_panel',trim)
            box(x-.056,x+.056,y-.126,y+.143,h-.07,h+.063,'metal_panel',trim)
        box(-9.04,-8.84,-1.41,-1.01,1.13,1.54,'metal','#999992')
    m.add(q,yaw=.120692)
