"""Cape with high garage, open link and stepped dormer cheeks. Fenestration is designed."""
from math import radians, pi
from mesh import Mesh


NAME = "south_toa-461"
IDS = ["toa-461"]


def build(b, lod, m, pieces):
    skin, wall = "clapboard", "#b5bdb1"
    cover, tile = "roof_asphalt", "#525557"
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

    # Asymmetric garage gable, taller north plate
    block(-14.12,-5.49,-6.47,6.36,3.38,.3)
    house.extrude([(-6.47,3.38),(1.5,5.91),(6.36,4.45),(6.36,3.38)],-14.12,-5.49,skin,wall)
    house.extrude([(-6.76,3.39),(1.51,6.08),(6.65,4.57),(6.65,4.41),(1.51,5.92),(-6.76,3.23)],-14.37,-5.25,cover,tile)
    for y in (-3.96,.05,4.04):
        bay(-14.12,y,-1,.3,3.21,2.81,4,5,'#888c82')
    for x in (-12.47,-9.87,-7.27):
        bay(x,-6.47,0,1.68,1.25,1.14)
        bay(x,6.36,2,2.04,1.34,1.32)
    bay(-5.49,3.38,1,.65,1,2.13,leaf='#534033')
    # Covered walk
    pitched(-5.74,.23,-6.63,.06,3.65,4.68,-3.26)
    box(-5.79,.4,-6.34,-.25,-.34,.67,'wood','#94785b')
    for x in (-5.36,-3.21,-.48):
        for y in (-6.21,-.53):
            box(x-.096,x+.096,y-.096,y+.096,-1.21,3.69,'wood',trim)
    # Cape core, broad shed dormers, glazed north room and east porch
    block(.04,7.39,-8.83,.98,6.49,.65)
    pitched(.04,7.39,-8.83,.98,6.64,7.82,-4.79,True)
    block(-2.26,.08,-4.91,-1.97,6.62,.68)
    pitched(-2.26,2.26,-4.91,-1.97,6.75,7.52,-3.44)
    block(.22,9.24,.92,6.57,3.37,.54)
    house.extrude([(2.54,4.74),(6.98,3.55),(6.98,3.38),(2.54,4.57)],.06,9.48,cover,tile)
    house.extrude([(2.67,4.6),(6.57,3.52),(6.57,3.33),(2.67,3.33)],.22,9.24,skin,wall)
    box(7.4,10,-8.38,2.65,-.24,.61,'wood','#957758')
    for y in (-8.11,-4.65,-1.24,2.24):
        box(9.64,9.81,y-.08,y+.08,-1.28,3.37,'wood',trim)
    veranda=Mesh()
    veranda.extrude([(-10.15,3.28),(-7.21,4.18),(-7.21,4.01),(-10.15,3.11)],-8.5,2.78,cover,tile)
    house.add(veranda,yaw=pi/2)
    bay(-2.26,-3.41,-1,.69,1.13,2.28,leaf='#395353')
    bay(-2.26,-3.41,-1,4.31,1.14,1.59,3,4)
    for z in (1.49,4.32):
        for x in (1.37,3.72,6.07):
            bay(x,-8.83,0,z,1.19,1.56,3,4)
            if z>4 and x<3:
                bay(x,3.82,2,3.48,1.04,.59,2,1)
        for y in (-7.48,-4.66,-1.93,.21):
            bay(7.39,y,1,z,1.31,1.41,2,4)
        for y in (-7.46,-6.03,-.56):
            bay(.04,y,-1,z,1,1.43,2,4)
    for x in (1.24,2.98,4.72,6.46,8.2):
        bay(x,6.57,2,1.18,1.46,1.74,2,3)
    bay(9.24,4.64,1,1.25,2,1.56,3,3)
    # North cross gable and lower west return
    box(2.62,8.92,.94,3.34,3.36,4.37,skin,wall)
    pitched(2.62,8.92,.94,3.34,4.5,7.78,-5.66,True)
    bay(5.71,3.34,2,5.12,1.39,1.56,3,4)
    house.extrude([(-1.6,6.75),(4.18,4.22),(4.18,4.06),(-1.6,6.59)],-.27,3.74,cover,tile)
    house.extrude([(0,3.36),(0,5.96),(3.82,4.24),(3.82,3.36)],.01,3.28,skin,wall)
    box(7.22,7.96,-3.9,.13,3.49,6.51,skin,wall)
    pitched(7.19,7.96,-3.9,.13,6.65,6.81)
    for y in (-3,-.82):
        bay(7.96,y,1,4.41,1.16,1.37)
    box(4.98,5.64,-6.11,-5.49,7.11,8.66,'brick','#866658')
    box(4.93,5.69,-6.16,-5.44,8.66,8.78,'metal',iron)
    m.add(house, yaw=radians(8.75))
