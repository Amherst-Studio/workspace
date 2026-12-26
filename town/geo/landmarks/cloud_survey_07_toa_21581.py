"""Oak Knoll Drive exterior. MassGIS 2025 shows the split roof finishes and angled decks."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_downtown_2_common import Body, N_, S_, W, bx, flat, parts, slope, square, stand, tile, turned, uv
from cloud_route9_2_common import awning, cased
from shapely.geometry import Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

NAME = "cloud_survey_07_toa_21581"
IDS = ["toa-21581"]
ANGLE = 7.8
TRIM = "#dad8cb"


def draw(mesh, record, lod, pieces):
    ring = square(uv(record["ring"], ANGLE))
    ranges = [
        ("south lean-to", (-14, 16, -12, -1.51), [(0,.248,6.77)], "roof_seam", "#9eafad"),
        ("west hall", (-14, .60, -1.51, 14), [S_(5.55,11.46,.52), N_(5.55,11.46,.54)], "roof_asphalt", "#626b68"),
        ("east eave", (.60, 16, 4.72, 14), [N_(4.72,7.78,1.27)], "roof_seam", "#466b64"),
        ("east hall", (.60, 16, -1.51, 4.72), [(0,-.058,8.12)], "roof_seam", "#466b64"),
    ]
    zones = tile(ring, [(name, area, 0, dict(planes=planes, slot=slot, color=color))
                        for name, area, planes, slot, color in ranges], ("unused",0,{}))
    for zone in zones:
        o = zone["o"]
        o["bodies"] = [Body(zone["poly"], o["planes"], o["slot"], o["color"], trim=TRIM, thick=0)]

    def facade(zone, neighbour, length, side, start, end):
        name = zone["name"]
        openings = []
        def sash(x,z,width=.98,height=1.28):
            return W(x,width,z,z+height,bars=(0,1),depth=.16,frame=TRIM)
        def door(x,z,width=1.12,nostep=False):
            return W(x,width,z,z+2.10,door=True,frame=TRIM,depth=.17,head=None,sill=False,
                     leaf="#646b62",nostep=nostep)
        if neighbour is None and length > 2.4:
            if name == "west hall" and side == "W" and length > 7:
                openings.extend((door(length*.43,.22), sash(length*.19,1.04),
                                 sash(length*.72,1.04), sash(length*.67,3.61), sash(length*.3,3.61)))
            elif name == "east hall" and side == "E":
                openings.extend((door(length*.50,2.42,1.48,True), sash(length*.5,5.30,.91)))
            elif name == "south lean-to" and side == "S" and length > 5:
                openings.extend((door(length*.59,2.42,1.44,True), sash(length*.25,3.12)))
            elif name != "east eave":
                openings.append(sash(length*.48,1.15))
                if name == "west hall" and length > 5:
                    openings.append(sash(length*.48,4.17))
        def detail(face, width, ops):
            if neighbour is None and width > 1.0:
                heights = [z for path in face.top for _, z in path]
                if heights and max(heights)-min(heights) < .055:
                    z = min(heights)
                    bx(face,.024,width-.024,.002,.34,z-.15,z+.02,TRIM,"wood","b")
            if lod:
                return
            cased(face, ops, TRIM, w=.092, d=.041, slot="wood")
            for op in ops:
                if op.get("door") and op["z0"] < 1:
                    awning(face, op["x0"]-.23, op["x1"]+.23, op["z1"]+.50,
                           out=.57, drop=.22, color="#52615a")
                    x,z = op["x1"]+.22,op["z1"]-.12
                    bx(face,x-.055,x+.055,0,.13,z-.17,z+.08,"#414e47","metal","b")
        return dict(color="#a2aa99" if name=="west hall" else "#959b91",
                    slot="clapboard" if name=="west hall" else "board_batten",
                    ops=openings,base=(.43,"concrete","#898980"),extra=detail)

    g = {0:[.01,.01],1:[.01,.01],2:[.01,.01],3:[.01,.01],4:[.01,.01],
         5:[.01,-.04],6:[-.04,-.04],7:[-.04,-.05],8:[-.05,-.04],9:[-.04,-.05],
         10:[-.05,-.06],11:[-.06,-.05],12:[-.05,-.05],13:[-.05,-.04],14:[-.04,-.04],
         15:[-.04,-.04],16:[-.04,-.04,.01],17:[.01,.01],18:[.01,.01],19:[.01,.01],
         20:[.01,.01],21:[.01,.01,.01,.01]}
    stand(mesh, zones, lod, -.92, facade, cope=TRIM, g=slope(ring,g))
    walls = Polygon(ring)
    decks = unary_union([Polygon(uv(points,ANGLE)).buffer(0) for points in record["decks"]])
    decks = decks.difference(walls).simplify(.045)
    for deck in parts(decks):
        deck = orient(deck)
        flat(mesh,deck,lambda u,v:2.41,"wood","#aaa499")
        for a,b in zip(deck.exterior.coords,list(deck.exterior.coords)[1:]):
            if math.dist(a,b) < .14:
                continue
            mid = Point((a[0]+b[0])/2,(a[1]+b[1])/2)
            if walls.distance(mid)<.22:
                continue
            mesh.poly([(*a,2.23),(*b,2.23),(*b,2.41),(*a,2.41)],"wood",TRIM)
            mesh.tube((*a,3.38),(*b,3.38),.036,n=5,slot="wood",color=TRIM,caps=False)
            count = max(1,math.ceil(math.dist(a,b)/1.75))
            for k in range(count):
                x,y = (a[i]+(b[i]-a[i])*(k+.25)/count for i in range(2))
                mesh.tube((x,y,2.36),(x,y,3.38),.037,n=5,slot="wood",color=TRIM,caps=False)
                if not lod and k==0:
                    mesh.tube((x,y,-.75),(x,y,2.4),.07,n=6,slot="wood",color="#8c897e",caps=False)


draw.angle = ANGLE
build = turned(draw)
