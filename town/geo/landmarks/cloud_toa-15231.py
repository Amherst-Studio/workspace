"""West Street forecourt. Town card 4264 shows three islands, red waist
stripe and U guards. Roof datum from B24. Invented hose runs and controls.
"""
import math
from mesh import Mesh

NAME = 'west_street_forecourt'
IDS = ['toa-15231']


def build(b, lod, m, pieces):
    frame = Mesh()
    box = frame.box
    white, red, iron = '#e9e7de', '#ab2330', '#474b4f'
    top = 4.60
    box(-3.69, 3.69, -11, 11, top-.20, top, 'metal_panel', white)
    for sign in (-1, 1):
        for z, h, col, w in [(-.23,.36,white,.11),(.13,.14,"#882e38",.13),(.27,.35,white,.11)]:
            x, y = sign*3.65, sign*10.96
            box(x-w, x+w, -10.85, 10.85, top+z, top+z+h, "paint", col)
            box(-3.76, 3.76, y-w, y+w, top+z, top+z+h, "paint", col)
    box(-3.55, 3.55, -10.86, 10.86, top, top+.025, 'roof_membrane', '#bcb9af')
    if not lod:
        for y in range(-10, 11, 2):
            box(-3.53, 3.53, y-.035, y+.035, top+.025, top+.10, 'metal', '#867f76')
        for x in (-2.4, 0, 2.4):
            box(x-.045, x+.045, -10.85, 10.85, top+.10, top+.15, 'metal', '#928a7e')
    for y in (-7, 0, 7):
        bay = Mesh()
        part = bay.box
        part(-.61, .61, -2.18, 2.18, -.65, .14, 'concrete', '#aba69b')
        part(-.20, .20, .66, 1.06, .14, top-.20, 'metal_panel', '#afad9e')
        part(-.40, .40, -.99, .39, .14, 1.78, 'metal_panel', iron)
        part(-.46, .46, -1.11, .51, 2.04, 2.31, 'paint', red)
        for end in (-1, 1):
            j = -.30 + end*.64
            part(-.36, .36, j-.05, j+.05, 1.78, 2.04, 'metal', iron)
            if end == 1:
                part(-.412, .412, -.88, .28, .18, .93, "paint", red)
            if lod:
                continue
            for x in (-2.1, 2.1):
                part(x-.32, x+.32, end*1.6-.3, end*1.6+.3, top-.28, top-.20, 'lit_glass', white)
            for x in (-.44, .44):
                bay.tube((x, end*1.85, .14), (x, end*1.85, .87), .055, slot='metal', color=white)
            bay.tube((-.44, end*1.85, .87), (.44, end*1.85, .87), .055, slot='metal', color=white)
            face = Mesh()
            f = face.box
            f(-.26, .26, -.04, 0, 1.26, 1.64, 'metal', '#a79d90')
            f(-.22, .22, -.05, -.04, 1.30, 1.59, 'glass', '#263537')
            f(-.25, -.06, -.075, 0, 1.01, 1.21, 'metal', '#9c9a93')
            for u in (-.16, 0, .16):
                f(u-.055, u+.055, -.08, 0, .89, .98, 'paint', '#e5ba5f')
            for side in (-1, 1):
                path = [(side*x, -v, z) for x,v,z in [
                    (.6,.0,2.05),(.78,.12,1.48),(.84,.22,.53),(.75,.24,.31),
                    (.62,.24,.32),(.52,.2,.53),(.48,.14,1.14)]]
                for a,c in zip(path, path[1:]):
                    face.tube(a, c, .024, n=7, slot='metal', color='#252529')
                face.tube(path[-1], (side*.41,-.08,1.36), .063, color=red)
            bay.add(face, (end*.4, -.30, 0), end*math.pi/2)
        frame.add(bay, (0, y, 0))
    m.add(frame, yaw=math.radians(-10.67))
