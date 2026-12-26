"""Connected River Drive residence and outbuilding mass. LOOKS UNPROVEN.

MEASURED: Three contiguous gables and survey ground, with foliage returns
over the west end. The east gable has the broadest uninterrupted scan planes.
FOUND: MassGIS 2025 retains the west roof, narrow link and broad east gable.
INFERRED: The drive court to the south is the primary approach.
MADE UP: Door and window layout, cladding below the eaves and utility trim.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, wall

NAME = "cloud_survey_12_ma_112383_906991"
IDS = ["ma-112383_906991"]
PLANES = (
    ((.086, -.614, 10.625), (-.092, .660, 6.187)),
    ((.077, -.698, 8.774), (-.105, .669, 2.39)),
    ((.101, -.658, 7.250), (-.111, .666, 10.185)),
)
CLAPBOARD = ("#a69d89", "#9f9887", "#a7a292")
ROOF = ("#92928b", "#686c66", "#8a8a82")
TRIM = "#d1c8b3"


def height(plane, p):
    x, y = p
    a, b, c = plane
    return a*x + b*y + c


def gable(i, p):
    return min(height(plane, p) for plane in PLANES[i])


def index(x, y):
    u = x + .142*y
    return 0 if u < -12.70 else 1 if u < 2.23 else 2


def draw_wall(mesh, a, b, za, zb, i, lod):
    def draw(f, span):
        z0 = -.50
        top = min(za, zb)
        q(f, 0, span, z0-.13, z0, 0, "#8c877c", "concrete")
        n = max(1, round(span/3.5))
        windows = []
        court = b[0]-a[0] > .52*span
        for j in range(n) if span > 2.2 and top > 2.18 else ():
            x = span*(j+.5)/n
            if court and i == 2 and j == 1:
                windows.append(W(x, 1.06, -.30, 1.80, door=True, depth=.18,
                                 head=None, frame=TRIM))
                if not lod:
                    bx(f, x-.71, x+.71, 0, .49, -.51, -.31, "#8c877c", "concrete")
                    bx(f, x-.69, x+.69, 0, .59, 1.98, 2.10, TRIM, "wood")
            else:
                windows.append(W(x, min(1.06, span/n*.65), .73, 1.98,
                                 bars=(0,1), depth=.13, head=None, frame=TRIM))
            if i != 1 and top > 4.51:
                windows.append(W(x, .87, 3.10, 4.33, bars=(0,1), depth=.13,
                                 head=None, frame=TRIM))
        wall(f, span, z0, top, CLAPBOARD[i], windows, lod, slot="clapboard")
        if za > top+.004:
            f.poly([(0,0,top),(span,0,top),(0,0,za)], "clapboard", CLAPBOARD[i])
        if zb > top+.004:
            f.poly([(0,0,top),(span,0,top),(span,0,zb)], "clapboard", CLAPBOARD[i])
        f.poly([(0,-.03,za-.16),(span,-.03,zb-.16),
                (span,-.03,zb),(0,-.03,za)], "wood", TRIM)
    face(mesh, a, b, draw)


def build(record, lod, mesh, pieces):
    outline = Polygon(record["ring"])
    sections = [outline]
    for u in (-12.70, 2.23):
        cut = LineString([(u-.142*y,y) for y in (-40,40)])
        sections = [piece for shape in sections for piece in split(shape, cut).geoms]
    for shape in sections:
        mid = shape.representative_point()
        i = index(mid.x, mid.y)
        a, b = PLANES[i]
        dx, dy, c = (j-k for j, k in zip(a,b))
        ridge = LineString([(x,(-c-dx*x)/dy) for x in (-40,40)])
        for section in split(shape,ridge).geoms:
            rim = list(orient(section).exterior.coords[:-1])
            mesh.poly([(*p,gable(i,p)) for p in rim], "roof_asphalt", ROOF[i])
            for a,b in zip(rim,rim[1:]+rim[:1]):
                dx,dy=b[0]-a[0],b[1]-a[1]
                span=math.hypot(dx,dy)
                if span < .02:
                    continue
                x,y=(a[0]+b[0])/2,(a[1]+b[1])/2
                za,zb=gable(i,a),gable(i,b)
                if outline.boundary.distance(Point(x,y)) < .005:
                    draw_wall(mesh,a,b,za,zb,i,lod)
                    continue
                other=index(x+.035*dy/span,y-.035*dx/span)
                if other == i:
                    continue
                # The opposite ridge can cut this segment into two slopes.
                oa,ob=PLANES[other]
                da,db=height(oa,a)-height(ob,a),height(oa,b)-height(ob,b)
                ends=[a,b]
                if da*db < 0:
                    t=da/(da-db)
                    ends.insert(1,(a[0]+t*dx,a[1]+t*dy))
                for p,q_ in zip(ends,ends[1:]):
                    h,k=gable(i,p),gable(i,q_)
                    l,m=gable(other,p),gable(other,q_)
                    if max(h-l,k-m)<.004:
                        continue
                    if (h-l)*(k-m)<0:
                        t=(h-l)/(h-l-k+m)
                        cross=(p[0]+t*(q_[0]-p[0]),p[1]+t*(q_[1]-p[1]),h+t*(k-h))
                        loop=[(*p,l),cross,(*p,h)] if h>l else [cross,(*q_,m),(*q_,k)]
                    else:
                        loop=[(*p,l),(*q_,m),(*q_,k),(*p,h)]
                    mesh.poly(loop,"clapboard",CLAPBOARD[i])
