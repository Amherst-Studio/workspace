"""Pelham Road residential exterior, LOOKS UNPROVEN at ground level.

MEASURED: town footprint and grade, 6.1 m main roof and lower west and south
additions from the lidar cross sections.
FOUND: MassGIS 2025 shows the standing L-shaped building, pale edge trim,
dark roof and south approach. Historic inventory point AMH.661 matches
the footprint. Its ground exterior photo could not be obtained.
INFERRED: wall materials from the residential record and historic period.
MADE UP: sash arrangement, doors, hardware and wall fixtures.
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_downtown_2_common import stand, lamp, spout
from cloud_common import slope, square, tile
from old_campus_common import W, bays, bx, turned, uv

TRIM = '#dad8cd'
WALL = '#b9aa93'
ROOF = '#535957'
GLASS = '#4b5658'
GRADE = {
    0: (-.32,-.09), 1: (-.09,-.16), 2: (-.16,.03,.05,.10),
    3: (.10,.01), 4: (.01,.02), 5: (.02,-.19), 6: (-.19,-.15),
    7: (-.15,-.14), 8: (-.14,-.09,.04), 9: (.04,-.05,-.13),
    10: (-.13,-.11), 11: (-.11,-.58), 12: (-.58,-.63),
    13: (-.63,-.10), 14: (-.10,-.23), 15: (-.23,-.12),
    16: (-.12,-.19), 17: (-.19,-.19), 18: (-.19,-.14),
    19: (-.14,-.17,-.32),
}
NAME = 'cloud_survey_44_toa_9623'
IDS = ['toa-9623']


def draw(mesh, record, lod, pieces):
    ring = square(uv(record['ring'], draw.angle))
    ground = slope(ring, GRADE)
    opts = dict(par=0, decks=('roof_membrane', ROOF))
    zones = tile(ring, [
        ('south addition',(-1.9,12,-12,-5.29),3.16,opts),
        ('front bay',(-7.19,-4.34,-12,-8.40),4.64,opts),
        ('west wing',(-20,-10.71,-8,4),4.79,opts),
    ], ('main',6.15,opts))

    def facade(zone, neighbor, length, side, p0, p1):
        openings = []
        entry = None
        z = zone['deck']
        grade = ground((p0[0]+p1[0])/2, (p0[1]+p1[1])/2)
        if neighbor is None and length > 2.65:
            count = max(1, round((length-.50)/2.65))
            xs = bays(length,count,.23)
            if side == 'S' and zone['name'] in ('main','south addition'):
                entry = xs[len(xs)//2]
                openings.append(W(entry,.98,grade+.17,grade+2.27,door=True,
                                  frame=TRIM,leaf='#4c544b',case=TRIM,glass=GLASS,depth=.14))
            for x in xs:
                if x != entry:
                    openings.append(W(x,.93,.77,2.18,bars=(1,1),frame=TRIM,
                                      glass=GLASS,depth=.14,head=None,case=TRIM,sill=False))
                if z >= 4.64:
                    sill = 3.05 if z < 5 else 3.52
                    openings.append(W(x,.89,sill,sill+1.12,bars=(1,1),frame=TRIM,
                                      glass=GLASS,depth=.14,head=None,case=TRIM,sill=False))

        def detail(f, length, actual):
            # Continue the fascia above a lower adjoining roof.
            bx(f,.004,length-.004,0,.095,z-.14,z,TRIM,'wood','b')
            if lod or neighbor is not None:
                return
            if entry is not None:
                bx(f,entry-.78,entry+.78,0,.57,grade+2.45,grade+2.57,
                   TRIM,'wood','b')
                lamp(f,entry+.71,grade+2.01)
            if length > 6.0:
                spout(f,length-.28,color=TRIM)

        return dict(color=WALL,slot='clapboard',ops=openings,
                    base=(grade+.27,'stone','#9d988a'),extra=detail)

    stand(mesh,zones,lod,-.95,facade,cope=TRIM,g=ground)
    for x,y in ((4.6,8.1),(4.2,2.9),(-4.9,-3.8)):
        mesh.box(x-.20,x+.20,y-.18,y+.18,6.02,6.48,'metal_panel','#969795','d')


draw.angle = -1.8
build = turned(draw)
