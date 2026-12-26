"""Lincoln Avenue residence, Amherst.

MEASURED: 8.9-degree plan, north truncated hip, south membrane and west
shed roof from the scan. Ground and projections use the survey record.
FOUND: MassGIS 2023 and 2025 aerials show the three roofs, pale trim,
three stacks on the membrane and an east approach. No confirmed name.
INFERRED: East entrance from the drive and porch record. Pale exterior
finish from visible oblique edges in the aerials.
MADE UP: Facade sash layout, exact wall material, doors, rails and gutters.
"""
from math import radians
from pathlib import Path
import sys

from mesh import Mesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, wall

NAME = 'cloud_survey_45_toa_9156'
IDS = ['toa-9156']
SIDING = '#bcbdb6'
TRIM = '#e2e0d6'
HIP = '#687b77'
MEMBRANE = '#e4e2d8'
SHED = '#595e59'
FOOT = -0.55


def surface(mesh, outline, height, slot, color):
    mesh.poly([(x, y, height(x, y)) for x, y in outline], slot, color)


def facade(mesh, a, b, top, lod, windows=(), doors=(), base=FOOT):
    def draw(panel, length):
        openings = [
            W(length * f, 1.02, z, z + 1.42, bars=(0, 1), frame=TRIM,
              head=None, depth=.14)
            for f, z in windows
        ]
        openings.extend(W(length * f, 1.02, z, z + 2.10, door=True,
                          leaf='#4c5148', sill=False, head=None, depth=.17)
                        for f, z in doors)
        wall(panel, length, base, top, SIDING, openings, lod, 'clapboard')
        if lod:
            return
        for fraction, z in doors:
            if z > .4:  # The surveyed east porch supplies the landing.
                continue
            x = length * fraction
            bx(panel, x-.79, x+.79, 0, .40, -.32, z-.13, '#827d72', 'concrete')
            bx(panel, x-.70, x+.70, 0, .27, z-.13, z, '#aaa79a', 'concrete')
            bx(panel, x+.66, x+.78, .01, .18, z+1.84, z+2.10, '#444641', 'metal')
        bx(panel, .01, length-.01, 0, .065, top-.20, top, TRIM, 'wood')
    face(mesh, a, b, draw)


def build(record, lod, mesh, pieces):
    local = Mesh()

    # Flat south block with the small inset at each end of its south bay.
    south = [(-5.12, -12.14), (.13, -12.14), (.13, -13.20),
             (6.42, -13.19), (6.42, -12.07), (7.71, -12.07),
             (7.70, 1.53), (6.87, 1.54), (-3.04, 1.55), (-5.12, 1.54)]
    surface(local, south, lambda x, y: 8.97,
            'roof_membrane', MEMBRANE)
    for index, (a, b) in enumerate(zip(south, south[1:] + south[:1])):
        if index == 7:
            # The two volumes meet at this edge. Close only the step above
            # the north roof, between its two slopes and the south membrane.
            sections = [(-3.04, 7.1), (1.03, 9.62), (2.89, 9.62), (6.87, 7.15)]
            for (x0, z0), (x1, z1) in zip(sections, sections[1:]):
                if min(z0, z1) >= 8.99:
                    continue
                if z0 > 8.99:
                    x0, z0 = x0+(x1-x0)*(z0-8.99)/(z0-z1), 8.99
                if z1 > 8.99:
                    x1, z1 = x0+(x1-x0)*(8.99-z0)/(z1-z0), 8.99
                local.poly([(x1,1.54,z1),(x0,1.54,z0),(x0,1.54,9.10),(x1,1.54,9.10)], 'clapboard', SIDING)
            continue
        if index == 5:
            facade(local, a, b, 9.10, lod,
                   [(f,z) for f in (.15,.52,.68,.86) for z in (1.00,4.53,7.01)
                    if (f,z) != (.52,1.00)], doors=((.52,.59),))
        elif index == 2:
            facade(local, a, b, 9.10, lod,
                   [(f,z) for f in (.28,.72) for z in (.85,4.40,6.95)])
        elif index == 9:
            facade(local, a, b, 9.10, lod,
                   [(f,z) for f in (.16,.43,.72,.89) for z in (5.82,7.45)], base=5.24)
        elif index in (0, 8):
            facade(local, a, b, 9.10, lod, ((.5,6.95),))
        else:
            facade(local, a, b, 9.10, lod)

    # Hipped wing. The scan has a narrow nearly level strip along the crest.
    sw, se = (-3.04, 1.55, 7.1), (6.87, 1.54, 7.15)
    ne, nw = (6.86, 16.79, 7.15), (-3.04, 16.79, 7.1)
    rw, re = (1.03, 1.55, 9.62), (2.89, 1.54, 9.62)
    tw, te = (1.03, 12.80, 9.68), (2.89, 12.80, 9.68)
    for panel, color in (([sw,rw,tw,nw], HIP), ([re,se,ne,te], '#6c7e7b'),
                         ([tw,te,ne,nw], '#6a7c78'), ([rw,re,te,tw], '#676b6a')):
        local.poly(panel, 'roof_asphalt', color)
    for a, b, fractions in ((se,ne,(.13,.33,.62,.84)), (ne,nw,(.22,.50,.78)),
                            (nw,sw,(.17,.36,.61,.80))):
        is_drive = a == se
        facade(local, a[:2], b[:2], min(a[2],b[2]), lod,
               [(f,z) for f in fractions for z in (1.18,4.46)
                if not (is_drive and f == .62 and z == 1.18)],
               doors=((.62,.12),) if is_drive else ())

    # The dark west extension slopes gently away from the taller block.
    west = [(-10.24,-12.14),(-5.12,-12.14),(-5.12,1.54),(-10.24,1.54)]
    shed = lambda x, y: 5.08 + .043 * (x + 10.24)
    surface(local, west, shed, 'roof_asphalt', SHED)
    for a,b,fractions in ((west[0],west[1],(.25,.72)), (west[2],west[3],(.52,)),
                          (west[3],west[0],(.19,.39,.62,.82))):
        h = min(shed(*a),shed(*b))
        facade(local,a,b,h,lod,[(f,z) for f in fractions for z in (1.05,3.23)])
        if abs(shed(*a)-shed(*b)) > .01:
            local.poly([(*a,h),(*b,h),(*b,shed(*b)),(*a,shed(*a))],
                       'clapboard', SIDING)

    # The survey records the east landing and stair outside the wall ring.
    local.box(7.71, 9.12, -6.95, -3.17, -.22, .59, 'concrete', '#969289')
    for x0, x1, height in ((9.12,9.55,.41),(9.55,9.98,.23),(9.98,10.42,.05)):
        local.box(x0,x1,-6.95,-3.17,-.24,height,'concrete','#aba69a')
    if not lod:
        for y in (-6.88, -3.24):
            for x, z in ((7.86,.59),(9.05,.59),(10.36,.05)):
                local.box(x-.032,x+.032,y-.032,y+.032,z,z+.91,'metal','#505451')
            local.tube((7.86,y,1.49),(9.05,y,1.49),.035,n=6,slot='metal',color='#505451')
            local.tube((9.05,y,1.49),(10.36,y,.95),.035,n=6,slot='metal',color='#505451')
        local.box(7.72,7.89,-5.79,-5.65,2.37,2.62,'metal','#505451')

    for x, y, height in ((.1,-1.08,10.57),(3.08,-.97,10.44),(1.04,-8.73,10.66)):
        local.box(x-.31,x+.31,y-.38,y+.38,8.86,height,'brick','#71665d')
        if not lod:
            local.box(x-.37,x+.37,y-.43,y+.43,height,height+.12,'stone','#938d83','d')
    mesh.add(local, yaw=radians(8.9))
