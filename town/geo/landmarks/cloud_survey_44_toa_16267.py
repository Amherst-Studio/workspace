"""South Pleasant Street farmhouse. LOOKS UNPROVEN at ground level.

MEASURED: footprint and grade profile. Scan distinguishes the southwest
house ridge, lower connecting roof and long east wing.
FOUND: MassGIS 2025 aerial shows the standing farmhouse footprint and
solar array. Parcel data give farmhouse style and a 1914 build year.
INFERRED: pale cladding, sash and service wing openings.
MADE UP: ground-level placement and trim of individual openings.
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shapely.geometry import Polygon, box
from cloud_common import square, slope, tile
from cloud_downtown_2_common import Body, E_, W_, N_, S_, stand, lamp, spout
from old_campus_common import W, bays, bx, turned, uv

NAME = 'cloud_survey_44_toa_16267'
IDS = ['toa-16267']
TRIM = '#e2ded3'
WALL = '#b0b6a3'
GLASS = '#425358'
GRADE = {
    0: (.86,.78), 1: (.78,1.01), 2: (1.01,.42), 3: (.42,.27),
    4: (.27,.35), 5: (.35,-.05), 6: (-.05,.48), 7: (.48,.27),
    8: (.27,1.04), 9: (1.04,.67,-.07,-1.35), 10: (-1.35,-1.10),
    11: (-1.10,-.84), 12: (-.84,-.83), 13: (-.83,.60,1.15,1.27,1.31),
    14: (1.31,1.36,1.40), 15: (1.40,.86),
}


def draw(mesh, record, lod, pieces):
    ring = square(uv(record['ring'], draw.angle))
    outline = Polygon(ring)
    ground = slope(ring,GRADE)

    def part(x0,x1,y0,y1,planes,color,slot='roof_seam'):
        return Body(outline.buffer(.32,join_style=2).intersection(
                    box(x0-.32,y0-.32,x1+.14 if x1==15.02 else x1+.32,y1+.32)),planes,
                    slot=slot,color=color,trim=TRIM,thick=.15)

    house = part(-15,-4.06,-14,-2.06,
                 [W_(-14.15,4.86,1.25), E_(-4.06,5.08,2.20),
                  S_(-13.9,5.63,.79), N_(-2.1,4.86,.77), (0,0,9.15)],
                 '#676b66','roof_asphalt')
    link = part(-8.0,1.74,-4.45,4.9,
                [W_(-7.9,4.98,.43), E_(1.72,4.35,.62),
                 S_(-12.7,4.3,.49), (0,0,7.09)], '#a4a6a0')
    east = part(-8,15.02,-.10,10,
                [W_(-7.9,4.89,.67),S_(-.08,4.92,.57),N_(9.75,4.92,.56),
                 (0,0,7.58)], '#a8aba5')

    options = dict(bodies=[house,link,east])
    zones = tile(ring,[
        ('south link',(-4.05,1.74,-13.1,-4.45),4.28,dict(par=0,decks=('roof_seam','#a4a6a0'))),
        ('east roof apron',(15.02,18,-2,10),2.2,dict(par=0,decks=('roof_seam','#9fa09a'))),
    ],('farmhouse',0,options))

    def facade(zone, neighbor, length, side, p0, p1):
        x,y = ((a+b)/2 for a,b in zip(p0,p1))
        g = ground(x,y)
        entry = neighbor is None and (side == 'E' and zone['name']=='east roof apron'
                or side == 'S' and y < -12.4 and length > 4.5)
        openings = []
        for u in bays(length,max(1,round(length/3.05)),.24):
            if neighbor is not None or length < 2.05:
                break
            if not entry or abs(u-length/2)>1.30:
                openings.append(W(u,.87,g+.74,g+2.01,bars=(1,1),head=None,
                                  frame=TRIM,glass=GLASS,depth=.14,case=TRIM,sill=False))
            if zone['name']=='farmhouse' and x < -4.1:
                openings.append(W(u,.86,3.42,4.57,bars=(1,1),head=None,
                                  frame=TRIM,glass=GLASS,depth=.14,case=TRIM,sill=False))
        if entry:
            openings.append(W(length/2,1.07,g+.16,g+2.26,door=True,frame=TRIM,case=TRIM,
                              leaf='#5d625a',glass=GLASS,depth=.16))

        def detail(f,length,fitted):
            if neighbor is not None or lod:
                return
            if entry:
                cx = length/2
                bx(f,cx-.91,cx+.91,0,.80,g+2.43,g+2.57,TRIM,'wood','b')
                lamp(f,length/2+.88,g+2.04)
            if not lod and length > 5.5:
                spout(f,length-.25,color=TRIM)

        return dict(color=WALL,slot='clapboard',ops=openings,
                    base=(g+.32,'stone','#a4a194'),extra=detail)

    stand(mesh,zones,lod,-1.48,facade,g=ground)
    # The array lies on the south-facing slope of the old house.
    for row in range(3 if not lod else 1):
        y0 = -12.27+row*.81
        y1 = y0+(.74 if not lod else 2.35)
        for col in range(5 if not lod else 1):
            x0 = -11.65+col*.90
            x1 = x0+(.84 if not lod else 4.44)
            panel = [(x,y,house.z(x,y)+.07) for x,y in
                     ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
            mesh.poly(panel,'metal_panel','#45566a')
    if not lod:
        x,y = -9.7,-7.7
        z = house.z(x,y)
        mesh.box(x-.29,x+.29,y-.28,y+.28,z-.12,z+.72,'brick','#8c6456','d')


draw.angle = -3.3
build = turned(draw)
