"""Hadley East Pride shop. Sources in out/research/ma-114434_901940.md.
Measured main pitches, rear well and plant. White lap and storefront from
forecourt photos. Hidden end walls, service leaf and fittings inferred.
"""
import math
from mesh import Mesh

NAME = 'cloud_ma_114434_901940'
IDS = ['ma-114434_901940']
LAP, WHITE, SASH = '#efefec', '#e1e0dd', '#b6b4ad'
GLASS, ROOF, BASE = '#25313c', '#41485a', '#938d84'


def build(b, lod, m, pieces):
    # Face the forecourt, local x positive southwest.
    shop = Mesh()
    box = shop.box
    def lap(a, b, lo, hi):
        box(a,b,-6.36,-6.04,lo,hi,'clapboard',LAP)

    # Main glass runs. Keep the door independent of the two wide lights.
    bays = [(-5.97,-3.67),(-3.49,-1.19),(-1.01,.2),(.41,2.71),
            (2.9,5.2),(5.39,7.69)]
    head = 3.16
    last = -9.4
    for j,(a,d) in enumerate(bays):
        door = j == 2
        sill = .018 if door else .45
        lap(last,a,-.37,3.76)
        lap(a,d,-.36,sill)
        lap(a,d,head,3.76)
        last = d
        box(a-.01,d+.01,-6.19,-6.11,sill-.01,head+.01,'glass',GLASS)
        for x in [a,d]:
            box(x-.054,x+.054,-6.405,-6.155,sill-.045,head+.045,'metal',WHITE)
        for z in [sill,head]:
            box(a+.024,d-.024,-6.412,-6.15,z-.04,z+.04,'metal',WHITE)
        if door:
            box(a+.024,d-.024,-6.38,-6.17,2.1,2.18,'metal',SASH)
            for x in [a+.1,d-.1]:
                box(x-.045,x+.045,-6.29,-6.18,sill+.025,2.12,'metal',SASH)
            box(a+.068,d-.068,-6.31,-6.174,sill+.054,sill+.21,'metal',SASH)
            box(a-.1,d+.1,-6.53,-6.18,-.24,.026,'concrete',BASE)
            if not lod:
                # Pivot hardware, pull and recessed closer.
                for z in [.27,1.05,1.93]:
                    shop.tube((a+.1,-6.3,z),(a+.1,-6.3,z+.11),.023,slot='metal',color=BASE)
                for z in [.86,1.32]:
                    shop.tube((d-.1,-6.27,z),(d-.1,-6.406,z),.021,slot='metal',color=WHITE)
                shop.tube((d-.1,-6.39,.823),(d-.1,-6.39,1.359),.024,slot='metal',color=WHITE)
                box(a+.08,a+.46,-6.34,-6.17,2,2.112,'metal','#606164')
                box(a+.05,d-.05,-6.3,-6.175,1.01,1.08,'metal',SASH)
        else:
            for x in [(a+d)/2] if lod else [a+(d-a)*i/4 for i in (1,2,3)]:
                box(x-.018,x+.018,-6.247,-6.18,sill,head,'metal',SASH)
            box(a+.024,d-.024,-6.24,-6.18,1.61,1.65,'metal',SASH)
    lap(last,9.4,-.37,3.76)
    # Two closed gables and the rear service elevation.
    for side in [-1,1]:
        box(side*9.41,side*9.15,-6.35,6.35,-.35,3.5,'clapboard',LAP)
        face=[(side*9.41,-6.35,3.5),(side*9.41,6.35,3.5),
              (side*9.41,-.3,7.85),(side*9.41,-6.35,3.81)]
        shop.poly(face[::side],'clapboard',LAP)
        for y in [-6.33,6.33]:
            box(side*9.45,side*9.3,y-.09,y+.09,-.32,3.57,'paint',WHITE)
    box(-9.4,9.4,6.06,6.36,-.37,3.52,'clapboard',LAP)
    box(4,5.1,6.34,6.43,.01,2.12,'metal','#8c9293')
    for x in [4,5.1]:
        box(x-.055,x+.055,6.35,6.49,-.08,2.16,'metal',WHITE)
    box(3.92,5.18,6.34,6.48,2.1,2.2,'metal',WHITE)
    # Intersect the two class-6 line fits at v=-0.30.
    for edge, height in [(-6.56,3.72),(6.55,3.49)]:
        shop.extrude([(edge,height-.18),(edge,height),(-.3,7.89),(-.3,7.71)],
                     -9.62,9.62,'roof_asphalt',ROOF)
        box(-9.64,9.64,edge-.06,edge+.06,height-.21,height,'paint',WHITE)
        for side in [-1,1]:
            shop.extrude([(edge,height-.21),(edge,height),(-.3,7.89),(-.3,7.68)],
                         *sorted((side*9.62,side*9.72)),'paint',WHITE)
    box(-9.65,9.65,-.42,-.18,7.82,7.92,'roof_asphalt','#767273')
    shop.extrude([(5.99,3.65),(5.99,5.74),(2.94,5.74)],5.6,9.23,'metal_panel','#a9a6a1')
    box(6.85,9.01,2.91,4.53,5.71,7.18,'metal_panel','#bfbdb6')
    box(6.8,9.06,2.86,4.58,7.16,7.25,'metal','#dad7ce')
    for y,h in [(-6.63,3.7),(6.62,3.46)]:
        box(-9.58,9.58,y-.075,y+.075,h-.15,h-.02,'metal',WHITE)
        for x in [-9.19,9.19]:
            yy=math.copysign(6.43,y)
            box(x-.06,x+.06,yy-.08,yy+.08,.1,h-.28,'metal',WHITE)
            shop.tube((x,yy,h-.31),(x,y,h-.09),.068,n=6,slot='metal',color=WHITE)
            if not lod:
                for z in [.55,2.55]:
                    box(x-.078,x+.078,yy-.096,yy+.096,z,z+.038,'metal',SASH)
                shop.tube((x,yy,.14),(x,yy*1.024,.078),.065,n=6,slot='metal',color=WHITE)
    if not lod:
        for x in [-8.99,8.99]:
            box(x-.09,x+.09,-6.47,-6.345,2.98,3.21,'metal',SASH)
            for t in [-1,1]:
                shop.tube((x,-6.43,3.1),(x+t*.135,-6.59,3.01),.055,.097,slot='metal',color=WHITE)
                shop.tube((x+t*.135,-6.59,3.01),(x+t*.14,-6.607,3),.076,slot='lit_glass',color='#fff5df')
        for a,d in bays:
            if d-a>2:
                box(a-.063,d+.063,-6.46,-6.33,.38,.43,'metal',SASH)
                box(a-.075,d+.075,-6.44,-6.35,3.19,3.238,'paint',WHITE)
        # Intake grille and top fan on the rear package.
        box(7.06,8.77,4.52,4.58,6.02,6.95,'metal','#464a4b')
        for j in range(11):
            z=6.06+j*.08
            box(7.1,8.73,4.57,4.62,z,z+.035,'metal',SASH)
        shop.tube((7.55,3.72,7.23),(7.55,3.72,7.3),.54,n=24,slot='metal',color='#55585a')
        for j in range(-5,6):
            dx=(.54**2-(j*.09)**2)**.5
            shop.tube((7.55-dx,3.72+j*.09,7.3),(7.55+dx,3.72+j*.09,7.3),.014,slot='metal',color=WHITE)
        box(4.4,4.7,6.32,6.59,2.39,2.58,'metal',BASE)
        box(4.43,4.67,6.38,6.57,2.34,2.41,'lit_glass',WHITE)
        box(4.8,5.01,6.415,6.53,.98,1.024,'metal',SASH)

        for x in [-5.5,-4.96]:
            box(x-.21,x+.21,6.32,6.58,.9,1.59,'metal','#999993')
            shop.tube((x,6.54,1.33),(x,6.68,1.33),.13,slot='glass',color='#778080')
            shop.tube((x,6.48,-.26),(x,6.48,.95),.043,slot='metal',color=BASE)
    # Threshold aprons meet the local forecourt and lower rear grade.
    shop.extrude([(-6.52,-.2),(-6.52,.024),(-6.95,-.01),(-6.95,-.2)],
                 -1.09,.28,'concrete',BASE)
    shop.extrude([(6.33,-.29),(6.33,.025),(6.51,.025),(7.45,-.067),(7.45,-.29)],
                 3.88,5.2,'concrete',BASE)
    m.add(shop,yaw=math.atan2(-10.29,-15.78))
