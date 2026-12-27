"""Assessor red duplex with three upstairs gable sashes. Ell openings are inferred."""
from math import radians, pi
from mesh import Mesh


NAME = "south_toa-434"
IDS = ["toa-434"]


def build(b, lod, m, pieces):
    skin, wall = "clapboard", "#8e3f46"
    cover, tile = "roof_asphalt", "#87847e"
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

    block(-2.41,7.57,-2,6.19,5.49,.42)
    pitched(-2.41,7.57,-2,6.19,5.62,8.33)
    for z in (1,3.69):
        for x in (-1.37,.69,5.61):
            bay(x,6.19,2,z,.91,1.37,3,4)
        for y in (-.48,2.06,4.55):
            if y>0 or z>2:
                bay(7.57,y,1,z,.93,1.36,3,4)
            if z>2:
                bay(-2.41,y,-1,z,.82,1.25,3,4)
        for x in (1.38,3.86,6.39):
            bay(x,-2,0,z,.89,1.31,3,4)
    bay(7.57,-.48,1,.42,1.06,2.18,leaf='#4a5554')
    box(7.57,8.35,-1.32,.36,-.6,.41,'stone','#918982')
    box(8.35,8.7,-1.31,.35,-.61,.21,'stone','#827e77')
    box(7.58,7.91,-1.3,.34,2.74,2.9,'wood',trim)
    bay(7.57,2,1,6.65,.58,.74,1,6)
    box(2.19,2.79,2.64,3.23,6.91,8.69,'brick','#86493a')
    box(2.14,2.84,2.59,3.28,8.69,8.83,'brick','#744036')
    # Screen gallery and cross wing
    block(-4.91,-2.43,-1.45,5.8,2.86,.46)
    gallery=Mesh()
    gallery.extrude([(2.23,3.48),(5.08,2.98),(5.08,2.82),(2.23,3.32)],-1.55,6,cover,tile)
    # Rotate the gallery roof onto its long axis
    house.add(gallery,yaw=pi/2)
    for y in (-.62,.77,2.16,3.55,4.94):
        bay(-4.91,y,-1,.97,1.18,1.51,1,2)
    bay(-3.63,5.8,2,.44,1,2.13,leaf='#45564c')
    box(-4.43,-2.89,5.8,6.54,-.65,.42,'stone','#988a78')
    block(-6.69,-.21,-8.18,-1.46,3.86,.31)
    pitched(-6.69,-.21,-8.18,-1.46,3.99,6.13,3.47,True)
    for x in (-5.68,-3.65,-1.38):
        bay(x,-8.18,0,.97,.91,1.4,2,4)
    for y in (-6.58,-4.71,-2.85):
        bay(-6.69,y,-1,1.03,.92,1.29,3,4)
    bay(-.21,-5.52,1,1.07,.95,1.24)
    m.add(house, yaw=radians(39.3))
