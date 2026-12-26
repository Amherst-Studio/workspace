"""Weathered River Road ranges. MassGIS 2023 and 2025 both show the northwest roof loss."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_downtown_2_common import Body, E_, N_, S_, W_, W, bx, slope, square, stand, tile, turned, uv

NAME = "cloud_survey_07_toa_21592"
IDS = ["toa-21592"]
ANGLE = -14.7
TRIM = "#95928a"


def draw(mesh, record, lod, pieces):
    ring = square(uv(record["ring"], ANGLE))
    # Both aerial years show missing roofing and exposed material here.
    loss = [(-10.85,13.0),(-8.72,12.30),(-6.45,12.60),(-5.25,14.30),
            (-4.88,16.95),(-7.82,17.12),(-10.60,16.77)]
    ranges = [
        ("roof loss", loss, [(0,0,1.0)], "wood", "#615e56"),
        ("north skirt", (-14,12,8.0,21), [(.024,-.334,8.22)], "roof_asphalt", "#666966"),
        ("main roof", (-14,12,0,8.0), [(.024,.64,5.09),(.024,-.588,10.38)], "roof_asphalt", "#626764"),
        ("road annex", (7.54,14,-12,-.01), [(0,.12,3.30)], "roof_seam", "#767870"),
        ("south wing", (-14,14,-25,0), [W_(1.67,5.36,.59), E_(1.67,5.36,.64)], "roof_seam", "#787b77"),
    ]
    zones = tile(ring, [(name, area, 0, dict(planes=planes,slot=slot,color=color))
                        for name,area,planes,slot,color in ranges], ("unused",0,{}))
    for zone in zones:
        o=zone["o"]
        o["bodies"]=[Body(zone["poly"],o["planes"],o["slot"],o["color"],trim=TRIM,thick=0)]

    def facade(zone, neighbour, length, side, start, end):
        name=zone["name"]
        openings=[]
        if neighbour is None and length>4:
            if name=="south wing" and side=="E":
                openings=[W(length*.68,1.04,.14,2.24,door=True,solid=True,head=None,sill=False,
                            frame=TRIM,leaf="#827b6e",depth=.18)]
            elif name=="south wing" and side=="S":
                openings=[W(length*.52,2.66,.03,2.52,door=True,solid=True,head=None,sill=False,
                            frame=TRIM,leaf="#797465",depth=.16,nostep=True)]
            elif name=="main roof" and side in ("S","E"):
                openings=[W(length*.50,1.08,1.16,2.23,frame=TRIM,depth=.16,bars=(0,1))]
        dark = bool(neighbour and neighbour["name"]=="roof loss")
        def detail(face,width,ops):
            if not lod and neighbour is None and width>1:
                heights=[z for path in face.top for _,z in path]
                if heights and max(heights)-min(heights)<.07:
                    z=min(heights)
                    bx(face,.02,width-.02,.002,.32,z-.13,z+.02,TRIM,"wood","b")
        return dict(color="#6e6659" if dark else "#aaa496",slot="board_batten",
                    ops=openings,base=(.24,"concrete","#87847a"),extra=detail)

    g={0:[-.55,-.45],1:[-.45,-.48,-.50,-.52,-.54],2:[-.54,-.45,-.19],
       3:[-.19,-.11,-.05],4:[-.05,-.01],5:[-.01,0],6:[0,.05],7:[.05,.08],
       8:[.08,-.01],9:[-.01,.02,.06,.10],10:[.10,0],11:[0,.02],
       12:[.02,-.27,-.50],13:[-.50,-.53,-.54,-.55]}
    stand(mesh,zones,lod,-.82,facade,cope=TRIM,g=slope(ring,g))
    if not lod:
        # Broken framing visible in the exposed roof area; its exact spacing is inferred.
        for v,u0,u1 in [(13.05,-9.95,-7.23),(14.05,-10.55,-5.70),
                         (15.18,-10.64,-5.13),(16.18,-10.55,-5.35)]:
            z=.024*(u0+u1)/2-.334*v+8.22-.19
            mesh.box(u0,u1,v-.074,v+.074,z-.15,z,"wood","#6b6356","")
        for u,v,z in [(-8.75,13.80,1.0),(-7.15,14.93,1.0),(-6.4,15.68,1.)]:
            mesh.box(u-.56,u+.56,v-.075,v+.075,z+.014,z+.15,"wood","#81796c","d")


draw.angle = ANGLE
build = turned(draw)
