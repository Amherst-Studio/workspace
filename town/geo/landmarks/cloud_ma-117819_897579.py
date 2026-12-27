"""Light east field roof measured in 3DEP. Designed timber threshing doors and high lights."""
from math import radians, pi
from mesh import Mesh


NAME = "south_ma-117819_897579"
IDS = ["ma-117819_897579"]


def build(b, lod, m, pieces):
    skin, wall = "board_batten", "#805444"
    cover, tile = "roof_seam", "#c4c7bf"
    house = Mesh()
    box = house.box
    trim = '#eee8d9'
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
        box(a+.02,b-.02,c+.02,d-.02,-1.2,base,'concrete','#918b80')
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

    block(-6.1,6.1,-4.5,4.5,4.35,.18)
    pitched(-6.1,6.1,-4.5,4.5,4.47,5.84)
    trim='#d3c5a5'
    for x,side in [(-6.1,-1),(6.1,1)]:
        bay(x,0,side,.19,4.1,3.58,2,1,'#643e31')
        bay(x,0,side,4.18,1,.69,1,6)
        if not lod:
            box(x-.19,x+.19,-3.94,3.94,3.96,4.05,'metal',iron)
            for j in (-1,1):
                for z in (.61,3.56):
                    house.tube((x+side*.112,j*1.91,z),(x+side*.112,j*.1,2.07),.065,n=4,slot='wood',color=trim)
    for x in (-4.6,-2.3,0,2.3,4.6):
        bay(x,4.5,2,2.8,1.48,.77,3,1)
        if x!=2.3:
            bay(x,-4.5,0,2.35,1.16,1,3,2)
    bay(2.3,-4.5,0,.37,1.08,2.25,leaf='#584637')
    box(1.54,3.1,-5.14,-4.48,-.5,.35,'stone','#887e70')
    m.add(house, yaw=radians(18.8))
