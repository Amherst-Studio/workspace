"""Tall south gable, west cross gable and low northeast ell.
USGS 2024 class 6 profiles. Amherst card 3902 confirms covered porch,
right-hand entry and iron stair rails. Upper bays hidden by canopy.
"""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from old_campus_common import face, turned, wall, W, bx, q

NAME = 'cloud_toa_9358'
IDS = ['toa-9358']
WHITE='#e6e4dc'
BOARD='#cfc6b6'
ZINC='#aba99f'
IRON='#302c29'
SKIRT='#a6a397'


def draw(m,b,lod,pieces):
    def roof(pts):
        lower=[(x,y,z-.17) for x,y,z in pts]
        m.poly(pts,'roof_asphalt',ZINC)
        m.poly(lower[::-1],'wood',WHITE)
        for j in range(len(pts)):
            if pts[j-1][2]==pts[j][2] and pts[j][2] in [10.82,9.25,5.42]:continue
            m.poly([lower[j-1],lower[j],pts[j],pts[j-1]],'wood',WHITE)
    # West plane interrupted by two valleys. Their ends are on the eave.
    x0=-5.35
    west=lambda x:10.82+.83*(x+.84)
    east=lambda x:10.82-.845*(x+.84)
    v=-.84+(9.25-10.82)/.83
    a,b0=-3.55-(9.25-west(x0))/.93,-3.55+(9.25-west(x0))/.93
    roof([(x, y, west(x)) for x,y in [(x0,-5.95),(-.84,-5.95),(-.84,3.8),
          (x0,3.8),(x0,b0),(v,-3.55),(x0,a)]])
    roof([(-.84,-5.95,10.82),(3.44,-5.95,east(3.44)),(3.44,3.8,east(3.44)),(-.84,3.8,10.82)])
    roof([(-5.62,a,west(x0)),(x0,a,west(x0)),(v,-3.55,9.25),(-5.62,-3.55,9.25)])
    roof([(-5.62,-3.55,9.25),(v,-3.55,9.25),(x0,b0,west(x0)),(-5.62,b0,west(x0))])
    # Rear slopes differ in pitch, with a small lower east return.
    roof([(.22,3.4,3.78),(2.76,3.4,5.42),(2.76,9.62,5.42),(.22,9.62,3.78)])
    roof([(2.76,3.4,5.42),(5.44,3.4,4.21),(5.44,9.62,4.21),(2.76,9.62,5.42)])
    roof([(3.05,.31,5.23),(4.96,.31,4.37),(4.96,3.45,4.37),(3.05,3.45,5.23)])
    roof([(-4.52,-8.12,4.62),(2.96,-8.12,4.62),(2.96,-5.55,5.25),(-4.52,-5.55,5.25)])

    def end(f,L):
        q(f,0,L,-1.4,.96,0,SKIRT,'concrete')
        ops=[W(6.42,1.11,.985,3.13,door=True,frame=WHITE,leaf=BOARD,depth=.18),
             W(2.91,1.5,1.75,3.31,bars=(1,1),head=None,sill=False,depth=.14,frame=WHITE)]
        wall(f,L,.96,7.11,BOARD,ops,lod,'clapboard')
        f.poly([(0,0,7.11),(L,0,7.11),(L,0,east(3.15)-.17),(4.22,0,10.65),
                (0,0,west(-5.06)-.17)],'clapboard',BOARD)
        for o in ops:
            l,r,z,h=[o[j] for j in ('x0','x1','z0','z1')]
            for x in (l-.05,r+.05):
                bx(f,x-.05,x+.05,0,.07,z,h,WHITE,'wood')
            bx(f,l-.13,r+.13,0,.09,h,h+.11,WHITE,'wood')
            bx(f,l,r,-.19,.105,z-.03,z+.015,WHITE,'wood')
        if lod:return
        # Dark screen behind the thin storm-door rails.
        bx(f,6.01,6.83,-.145,-.124,1.50,2.99,'#412a28','wood')
        bx(f,6.05,6.79,-.124,-.115,2.22,2.93,'#333932','glass')
        bx(f,6.77,6.82,-.125,-.093,2.2,2.96,WHITE,'wood')
        bx(f,7.32,7.54,0,.135,2.10,2.38,'#413930','metal')
        f.lathe([(.06,2.05),(.105,2.12),(.105,2.33),(.035,2.43)],8,(7.43,-.16),'lit_glass','#d8cca2')
    face(m,(-5.06,-5.64),(3.15,-5.64),end)
    def siding(a,b,heights):
        def panels(f,L):
            q(f,0,L,-1.4,.96,0,SKIRT,'concrete')
            for (x,z),(t,h) in zip(heights,heights[1:]):
                f.poly([(x,0,.96),(t,0,.96),(t,0,h-.17),(x,0,z-.17)],'clapboard',BOARD)
        face(m,a,b,panels)
    siding((3.15,-5.64),(3.15,3.50),[(0,east(3.15)),(9.14,east(3.15))])
    siding((3.15,3.50),(-5.06,3.50),[(0,east(3.15)),(3.99,10.82),(8.21,west(-5.06))])
    d=(9.25-west(-5.06))/.93
    siding((-5.06,3.50),(-5.06,-5.64),[(0,west(-5.06)),(7.05-d,west(-5.06)),
            (7.05,9.25),(7.05+d,west(-5.06)),(9.14,west(-5.06))])
    siding((.52,9.32),(.52,3.5),[(0,3.974),(5.82,3.974)])
    siding((5.14,9.32),(.52,9.32),[(0,4.345),(2.38,5.42),(4.62,3.974)])
    siding((5.14,3.70),(5.14,9.32),[(0,4.345),(5.62,4.345)])
    siding((4.66,3.70),(5.14,3.70),[(0,4.56),(.48,4.345)])
    siding((4.66,.61),(4.66,3.70),[(0,4.505),(3.09,4.505)])
    siding((3.15,.61),(4.66,.61),[(0,5.185),(1.51,4.505)])
    # Porch footprint and tongue-and-groove skirt. Unbroken opening 1.68 m.
    m.box(-4.23,2.66,-7.83,-5.63,-.48,.84,'clapboard',SKIRT)
    m.box(-4.30,2.73,-7.90,-5.62,.84,.97,'wood','#a99d8b')
    m.box(-4.29,2.72,-7.91,-7.70,4.23,4.51,'wood',WHITE)
    for x in (-4.13,-.13,2.55):
        m.box(x-.076,x+.076,-7.87,-7.72,.96,4.25,'wood',WHITE)
        if not lod:
            for z in (.97,4.05):
                m.box(x-.118,x+.118,-7.92,-7.67,z,z+.17,'wood',WHITE)
    for l,r in [(-4.10,-.16),(-.10,.52),(2.20,2.52)]:
        m.box(l,r,-7.85,-7.74,1.76,1.85,'wood',WHITE)
        m.box(l,r,-7.86,-7.73,1.85,1.91,'wood',IRON)
        m.box(l,r,-7.83,-7.76,1.01,1.09,'wood',WHITE)
        for j in range(1,int((r-l)/.13)+1,3 if lod else 1):
            x=l+j*(r-l)/(int((r-l)/.13)+1)
            m.box(x-.019,x+.019,-7.81,-7.78,1.085,1.77,'wood',WHITE)
    for x in (-4.13,2.55):
        m.box(x-.043,x+.043,-7.73,-5.64,1.79,1.88,'wood',IRON)
        m.box(x-.035,x+.035,-7.73,-5.64,1.01,1.09,'wood',WHITE)
        for j in range(15 if not lod else 5):
            y=-7.62+j*(.135 if not lod else .40)
            m.box(x-.02,x+.02,y-.02,y+.02,1.08,1.81,'wood',WHITE)
    for j in range(4):
        m.box(.51,2.21,-8.20-.30*j,-7.9-.30*j,-.21,.80-.17*j,'concrete','#a99e91')
    for x in (.545,2.175):
        for y,z in [(-7.79,.97),(-8.98,.29)]:
            m.box(x-.036,x+.036,y-.036,y+.036,z-.035,z+1.01,'metal',IRON)
            if not lod:m.lathe([(.047,z+1),(.06,z+1.04),(.025,z+1.11)],8,(x,y),'paint',WHITE)
        for z in (1.13,1.89):
            m.tube((x,-7.79,z),(x,-8.98,z-.68),.031,n=6,slot='metal',color=IRON)
        if not lod:
            for j in range(1,9):
                y=-7.79-1.19*j/9
                z=1.13-.68*j/9
                m.box(x-.012,x+.012,y-.012,y+.012,z,z+.76,'metal',IRON)


    # Corner boards follow the long drop to the rear ell.
    for x in (-5.,3.09):
        m.box(x-.055,x+.055,-5.71,-5.62,.97,7.15,"wood",WHITE)
        m.box(x-.055,x+.055,3.49,3.56,.97,7.15,"wood",WHITE)
    for x,h in [(.59,3.79),(5.07,4.16)]:
        m.box(x-.058,x+.058,9.30,9.38,.95,h,"wood",WHITE)
        if not lod:
            m.box(x-.045,x+.045,9.38,9.48,-.64,h-.18,"metal",WHITE)
            m.tube((x,9.43,h-.21),(x,9.59,h),.057,n=6,slot="metal",color=WHITE)
    if not lod:
        for j in range(4):
            m.box(.50,2.22,-8.235-.30*j,-8.12-.30*j,.756-.17*j,.805-.17*j,"concrete","#c5bcaf")

draw.angle=9.45
build=turned(draw)
