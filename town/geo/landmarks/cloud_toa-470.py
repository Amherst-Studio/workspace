"""Hipped ranch with glazed vehicle door and solar on the long south pitch. Rear bays designed."""
from math import radians, pi
from mesh import Mesh


NAME = "south_toa-470"
IDS = ["toa-470"]


def build(b, lod, m, pieces):
    skin, wall = "clapboard", "#95945f"
    cover, tile = "roof_asphalt", "#795b4a"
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
        box(a+.02,b-.02,c+.02,d-.02,-3,base,'concrete','#918b80')
        box(a,b,c,d,base,h,skin,wall)
        if not lod:
            for x in (a,b):
                for y in (c,d):
                    box(x-.064,x+.064,y-.064,y+.064,base+.01,h-.015,'wood',trim)

    trim='#dfd5ba'
    def hip(a,b,c,d,z,top):
        corners=[(a,c,z),(b,c,z),(b,d,z),(a,d,z)]
        run=min(b-a,d-c)/2
        peaks=[(a+run,c+run,top),(b-run,c+run,top),(b-run,d-run,top),(a+run,d-run,top)]
        for j in range(4):
            p,q=corners[j-1],corners[j]
            face=[p,q,peaks[j]]
            if peaks[j]!=peaks[j-1]:
                face.append(peaks[j-1])
            house.poly(face,cover,tile)
            house.poly([(*p[:2],z-.19),(*q[:2],z-.19),q,p],'wood',iron)
        house.poly([(*p[:2],z-.19) for p in corners[::-1]],'wood',trim)

    block(-9.17,8.39,-6.57,1.72,3.41,.94)
    block(-3.63,5.92,1.71,9.02,3.39,.97)
    hip(-9.59,8.79,-6.99,2.11,3.51,5.48)
    hip(-3.96,6.31,-3.87,9.39,3.48,5.62)
    hip(.85,5.63,-10.43,-4.09,3.44,4.5)
    for x in (1.14,5.34):
        box(x-.1,x+.1,-10.08,-9.88,-1.6,3.3,'wood',trim)
    bay(-3.63,5.62,-1,.91,4.65,2.22,8,4)
    bay(-3.63,2.57,-1,.94,.88,2.09,leaf='#614739')
    box(-4.58,-3.63,1.88,3.06,-.49,.92,'concrete','#999488')
    bay(-9.17,-2.48,-1,1.63,1.15,1.21,2,2)
    for x in (-8.23,-6.61,-1.13,3.42,6.89):
        bay(x,-6.57,0,1.55,1.46,1.36,2,2)
    bay(-5,-6.57,0,.98,.98,2.1,leaf='#704b32')
    for x in (-1.88,1,4.3):
        bay(x,9.02,2,1.68,1.49,1.13)
    for y in (3.15,6.77):
        bay(5.92,y,1,1.6,1.61,1.26)
    bay(8.39,-2.81,1,.96,2.15,2.09,2,1)
    bay(8.39,.12,1,1.68,1.34,1.19)
    box(8.4,10.92,-6.51,1.14,.74,.94,'wood','#88674e')
    for j in range(6):
        y=-6.41+j*1.47
        box(10.7,10.83,y,y+.12,-2.25,1.94,'wood','#805d44')
    box(10.67,10.86,-6.51,1.13,1.94,2.02,'wood','#714a31')
    if not lod:
        for j in range(7):
            x=-5.26+j*1.12
            house.extrude([(-6.56,3.8),(-3.27,5.23),(-3.27,5.29),(-6.56,3.86)],x,x+1.085,'glass','#2d3e54')
    box(-5.88,-4.12,-7.68,-6.57,-1.2,.96,'wood','#805d44')
    for j in range(8):
        x=-4.12+j*.31
        box(x,x+.31,-7.65,-6.63,-1.22,.78-j*.179,'wood','#896747')
    m.add(house, yaw=radians(-3.73))
