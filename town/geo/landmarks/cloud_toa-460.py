"""Vinyl raised ranch. Paired shutters, high deck and undercroft follow assessor photo."""
from math import radians, pi
from mesh import Mesh


NAME = "south_toa-460"
IDS = ["toa-460"]


def build(b, lod, m, pieces):
    skin, wall = "clapboard", "#e5e7e0"
    cover, tile = "roof_asphalt", "#52595a"
    house = Mesh()
    box = house.box
    trim = '#e9eae7'
    glass = '#354956'
    iron = '#373c3a'

    def bay(x, y, turn, z, w, h, cols=2, rows=2, leaf=None):
        frame = Mesh()
        def panel(u, width, base, height, start, depth, color, slot='wood'):
            frame.box(u-width/2, u+width/2, -depth, -start, base, base+height, slot, color)
        panel(0,w,z,h,.008,.039,leaf or glass,'wood' if leaf else 'glass')
        if not lod:
            for side in (-1,1):
                panel(side*(w+.075)/2,.09,z,h,.001,.115,trim)
            panel(0,w+.21,z+h,.11,.003,.14,trim)
            panel(0,w+.22,z-.07,.07,.002,.17,trim if not leaf else iron)
            if leaf and w<1.6:
                panel(0,w*.68,z+h*.54,h*.36,.04,.06,glass,'glass')
                panel(0,.04,z+h*.53,h*.38,.056,.075,trim)
                panel(w*.38,.055,z+.89,.16,.042,.125,'#b39a62','metal')
                for side in (-1,1):
                    panel(side*w*.2,w*.31,z+.16,.65,.041,.068,leaf)
                panel(w/2+.27,.15,z+1.62,.23,.01,.21,'#ffdea0','lit_glass')
                panel(w/2+.27,.21,z+1.85,.055,.005,.24,iron,'metal')
            else:
                for j in range(1,cols):
                    panel(w*(j/cols-.5),.034 if w<1.4 else .06,z,h,.036,.066,trim)
                for j in range(1,rows):
                    panel(0,w,z+j*h/rows,.052 if j*2==rows else .025,.065,.089,trim)
        house.add(frame,(x,y,0),turn*pi/2)

    def block(a,b,c,d,h,base=.22):
        box(a+.02,b-.02,c+.02,d-.02,-3,base,'concrete','#918b80')
        box(a,b,c,d,base,h,skin,wall)
        if not lod:
            for x in (a,b):
                for y in (c,d):
                    box(x-.064,x+.064,y-.064,y+.064,base+.01,h-.015,'wood',trim)

    def pitched(a,b,c,d,e,r,crown=None,turn=False):
        # Local extrusion follows the ridge.
        if turn:
            a,b,c,d=c,d,-b,-a
        mid=(c+d)/2 if crown is None else crown
        roof=Mesh()
        roof.extrude([(c,e-.14),(mid,r-.14),(d,e-.14)],a,b,skin,wall)
        for end in (c,d):
            lip=end+(.23 if end>mid else -.23)
            low=e-.23*(r-e)/abs(mid-end)
            roof.extrude([(lip,low),(mid,r),(mid,r-.16),(lip,low-.16)],a-.22,b+.22,cover,tile)
            if not lod:
                roof.box(a-.24,b+.24,lip-.055,lip+.055,low-.19,low-.05,'metal',trim)
                for x in (a-.255,b+.225):
                    roof.extrude([(lip,low-.04),(mid,r-.04),(mid,r-.2),(lip,low-.2)],x,x+.03,'wood',trim)
        house.add(roof,yaw=pi/2 if turn else 0)

    block(-6.3,6.3,-4.25,4.25,3.12,.45)
    pitched(-6.3,6.3,-4.25,4.25,3.26,5.72,-.22)
    for x in (-3.82,4.09):
        for j in (-1,1):
            bay(x+j*.53,-4.25,0,1.26,.91,1.43,1,2)
            box(x+j*1.18-.146,x+j*1.18+.146,-4.34,-4.26,1.21,2.76,'wood','#263b36')
    bay(.91,-4.25,0,.48,.97,2.14,leaf='#ece4cf')
    bay(4.13,-4.23,0,-1.94,2.87,2.21,4,4,'#555958')
    for y in (-2.92,-.34,1.2,2.96):
        bay(6.3,y,1,1.32,.78,1.32,1,2)
    for y in (-2.4,1.58):
        bay(-6.3,y,-1,1.41,1.33,1.16)
    for x in (-4.61,-1.92,1.75,4.62):
        bay(x,4.25,2,1.38,1.28,1.1)
    # Deck on timber piers with stair dropping to the west
    oak='#926f50'
    box(-.58,2.42,-6.08,-4.25,.28,.46,'wood',oak)
    for x in (-.49,2.31):
        for y in (-5.99,-4.41):
            box(x-.07,x+.07,y-.07,y+.07,-2.42,1.47,'wood',oak)
    box(-.58,2.42,-6.07,-5.9,1.42,1.51,'wood',oak)
    box(2.24,2.39,-5.89,-4.3,1.4,1.49,'wood',oak)
    for j in range(6):
        x=-.58-.304*j
        box(x-.304,x,-5.91,-4.65,-2,.28-j*.175,'wood',oak)
    if not lod:
        for j in range(18):
            x=-.37+j*.15
            box(x,x+.04,-6,-5.96,.46,1.42,'wood',trim)
        for j in range(9):
            y=-5.74+.149*j
            box(2.29,2.33,y,y+.04,.46,1.4,'wood',trim)
        for y in (-5.85,-4.71):
            house.tube((-.55,y,1.44),(-2.31,y,.44),.048,n=6,slot='wood',color=oak)
            box(-2.36,-2.26,y-.05,y+.05,-.68,.46,"wood",oak)
        house.tube((-.7,.54,5.13),(-.7,.54,6.01),.117,slot='metal',color='#878783')
    m.add(house, yaw=radians(24.5))
