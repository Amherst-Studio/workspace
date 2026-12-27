"""Hadley Picture Framing. West shopfront from operator photograph.
East and north unseen, south only above shrubs. Plain returns inferred.
Local X runs south along the shop, Y east. See field notes for planes.
"""
from math import pi
from mesh import Mesh

NAME = 'middle_street_frame_shop'
IDS = ['ma-110326_899796']
WHITE, LAP = '#faf9f2', '#f0f3f6'
IRON, STONE = '#292932', '#aaa397'


def build(b, lod, m, pieces):
    shop = Mesh()
    box = shop.box
    def trim(a, c, d, e, z, h, colour=WHITE):
        box(a, c, d, e, z, h, 'paint', colour)

    def rod(a, c, radius=.019, colour=IRON):
        shop.tube(a, c, radius, n=8, slot='metal', color=colour)

    # The measured ridge lies 24 cm east of centre.
    box(-8.015, 8.015, -5.12, 5.12, -.23, .46, 'concrete', STONE)
    shop.extrude([(-4.91,.46), (5.12,.46), (5.12,3.14),
                  (.24,5.14), (-4.91,3.03)], -8.015, 8.015, 'clapboard', LAP)
    for y, z in [(-5.48,2.88), (5.48,3.075)]:
        section = [(y,z), (.24,5.23), (.24,5.12), (y,z-.11)]
        if y < 0:
            section.reverse()
        shop.extrude(section, -8.26, 8.26, 'roof_asphalt', '#898f92')
        trim(-8.27,8.27,y-.04,y+.04,z-.19,z-.015)
        for x in [-8.26,8.26]:
            shop.extrude([(a,h-.06) for a,h in section], x if x>0 else x-.055,x+.055 if x>0 else x,'paint',WHITE)
        if not lod:
            sign = 1 if y > 0 else -1
            rod((-8.25,y+.08*sign,z-.06),(8.25,y+.08*sign,z-.06),.068,WHITE)
            for x in [-7.88,7.88]:
                rod((x,y,z-.1),(x,5.19*sign,z-.36),.05,WHITE)
                rod((x,5.19*sign,z-.36),(x,5.19*sign,.14),.05,WHITE)
                rod((x,5.19*sign,.14),(x,5.39*sign,.07),.05,WHITE)
    rod((-6.8,.94,4.78),(-6.8,.94,5.86),.12,'#808386')
    rod((-6.8,.94,5.86),(-6.8,.94,5.93),.16,'#505257')

    # West openings, north display with OPEN and south curtained pair.
    bays = [(-4.39,1.44,1.02), (-.43,.92,.56), (3.78,1.70,1.02)]
    left = -8.015
    for mid, width, sill in bays:
        a, c = mid-width/2, mid+width/2
        for x0,x1,z0,z1 in [(left,a,.46,3.01),(a,c,.46,sill),(a,c,2.62,3.01)]:
            box(x0,x1,-5.12,-4.91,z0,z1,'clapboard',LAP)
            if not lod:
                for row in range(1,17):
                    z = .46+.15*row
                    if z0 < z < z1:
                        trim(x0,x1,-5.132,-5.116,z,z+.012,'#dce0e2')
        left = c
        for x in [a,c]:
            trim(x-.05,x+.05,-5.18,-4.97,sill+.02,2.60)
        trim(a-.06,c+.06,-5.17,-4.94,2.60,2.70)
        trim(a-.08,c+.08,-5.21,-4.93,sill-.05,sill+.02)
        door = sill < 1
        bottom = 1.42 if door else sill
        if door:
            trim(a+.05,c-.05,-5.075,-4.96,sill,bottom)
        box(a,c,-5.045,-4.92,bottom,2.61,'glass','#98a6a6' if mid>1 else '#384553')
        if lod:
            continue
        for x in [a+.075,c-.075]:
            trim(x-.037,x+.037,-5.10,-5.03,bottom+.02,2.60)
        if mid > 1:
            trim(mid-.045,mid+.045,-5.13,-5.035,sill+.02,2.60)
            for j in range(16):
                x = a+.14+j*.098
                trim(x,x+.021,-5.055,-5.025,sill+.03,2.59,'#bfc5bf')
        else:
            cols, rows = (3,3) if door else (6,4)
            for j in range(1,cols):
                x = a+.1+(width-.2)*j/cols
                trim(x-.014,x+.014,-5.09,-5.04,bottom+.02,2.60)
            for j in range(rows):
                z = bottom+(2.60-bottom)*j/rows
                trim(a+.08,c-.08,-5.098,-5.035,z,z+.029)
        if door:
            for x in [mid-.19,mid+.19]:
                trim(x-.14,x+.14,-5.09,-5.07,.71,1.29,'#d9d9d6')
            for z in [1.46,1.61]:
                rod((a+.12,-5.08,z),(a+.12,-5.16,z),.04,'#ab8957')
    box(left,8.015,-5.12,-4.91,.46,3.01,'clapboard',LAP)
    if not lod:
        for row in range(1,17):
            z = .46+.15*row
            trim(left,8.015,-5.132,-5.116,z,z+.012,'#dce0e2')
    for x in [-7.96,7.96]:
        for y in [-5.12,5.12]:
            trim(x-.075,x+.075,y-.045,y+.045,.43,2.94)
    # Four rises with a landing. Foot extends below the low side of grade.
    grade, landing = -.039, .54
    rise = (landing - grade) / 4
    first = grade + rise
    for j in range(4):
        y = -6.76+j*.29
        h = grade + (j+1)*rise
        box(-1.43,.57,y,y+.29 if j<3 else -5.12,-.18,h,'concrete',STONE)
        if not lod:
            # Flush nosing ends at the riser.
            box(-1.43,.57,y-.026,y,h-.039,h,"concrete","#ccc4b4")
    for x in [-1.37,.51]:
        for y,z in [(-6.69,first),(-5.82,landing),(-5.19,landing)]:
            rod((x,y,z),(x,y,z+.9),.027)
        for h in [.14,.89]:
            rod((x,-6.69,first+h),(x,-5.82,landing+h),.023)
            rod((x,-5.82,landing+h),(x,-5.19,landing+h),.023)
        if not lod:
            for j in range(1,10):
                y = -6.69+.15*j
                z = min(landing, first + (y+6.69)*rise/.29)
                rod((x,y,z+.14),(x,y,z+.89),.011)
    if not lod:
        box(-.88,.02,-5.22,-5.08,.54,.565,'metal','#aaa99f')
        # Small dark fitting high on the photographed south gable.
        rod((8.01,-2.2,3.54),(8.16,-2.2,3.54),.075)
        rod((8.16,-2.2,3.54),(8.24,-2.25,3.45),.09,'#737577')
        # Plaque and small lamp on the north jamb.
        trim(-1.97,-1.09,-5.19,-5.12,1.39,2.10,'#edece5')
        for j in range(5):
            trim(-1.82,-1.24,-5.20,-5.19,1.54+j*.103,1.56+j*.103,'#6e7476')
        rod((-1.27,-5.12,2.39),(-1.27,-5.33,2.39),.045)
        box(-1.33,-1.21,-5.39,-5.27,2.24,2.38,'lit_glass','#fff2ce')
        trim(-4.86,-3.78,-5.14,-5.105,2.19,2.55,'#211f26')
        # Bent neon strokes over the display, in the order O P E N.
        strokes = [
            [(0,0),(0,2),(1,2),(1,0),(0,0)],
            [(0,0),(0,2),(1,2),(1,1),(0,1)],
            [(1,0),(0,0),(0,2),(1,2)],
            [(0,0),(0,2),(1,0),(1,2)],
        ]
        for j, glyph in enumerate(strokes):
            x = -4.78+j*.24
            def point(u,v):
                return (x+.16*u,-5.155,2.25+.11*v)
            for a,c in zip(glyph,glyph[1:]):
                rod(point(*a),point(*c),.014,'#ff4733')
            if j == 2:
                rod(point(0,1),point(.85,1),.014,'#ff4733')
    m.add(shop, yaw=-pi/2+.00655)
