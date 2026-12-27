"""Early Cape complex off River Drive, Hadley.

MEASURED: Ring and grades, west and central gables, low connector and
east shed, from the survey and the roof-height profiles.
FOUND: 2025 MassGIS shows the wings among mature trees, with an approach
from River Drive on the west. No ground-level building image was verified.
INFERRED: Clapboards, window spacing, main entry and trim.
MADE UP: Joinery, door hoods and the modest service details.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, wall

NAME = 'cloud_survey_10_ma_110697_902550'
IDS = ['ma-110697_902550']
CLAP = '#a5a99a'
TRIM = '#e6dfcc'
ROOF = '#6b6b64'
BASE = '#918777'
CUTS = (-7.72, -1.91, 7.66)
RIDGES = (-10.69, 3.79)


def coord(x, y):
    return x+.007*y


def west(u):
    return 8.69-.525*abs(u-RIDGES[0])


def link(u):
    return 4.17+.025*(u+5)


def main(u):
    return 8.04-.54*abs(u-RIDGES[1])


def east(u):
    return max(2.18, 5.65-.61*(u-7.66))


def roofs(ring):
    parts = [Polygon(ring)]
    for u in sorted((*CUTS, *RIDGES, 13.35)):
        line = LineString([(u-.007*y, y) for y in (-30, 30)])
        parts = [s for part in parts for s in split(part, line).geoms]
    return parts


def build(record, lod, mesh, pieces):
    ring = record['ring']
    footprint = Polygon(ring)
    levels = (west, link, main, east)
    for patch in roofs(ring):
        p = patch.representative_point()
        i = sum(coord(p.x, p.y)>u for u in CUTS)
        z = levels[i]
        points = list(orient(patch).exterior.coords[:-1])
        mesh.poly([(x,y,z(coord(x,y))) for x,y in points], 'roof_asphalt', ROOF)
        for a, b in zip(points, points[1:]+points[:1]):
            mid = Point((a[0]+b[0])/2, (a[1]+b[1])/2)
            za, zb = (z(coord(*p)) for p in (a,b))
            if math.dist(a,b) < .008:
                continue

            if footprint.boundary.distance(mid) >= .00001:
                cross = coord(mid.x, mid.y)
                boundary = next((j for j, u in enumerate(CUTS) if abs(u-cross)<.00001), None)
                if boundary is not None:
                    other = levels[boundary+1 if i == boundary else boundary]
                    low = other(cross)
                    if za > low+.01:
                        mesh.poly([(a[0],a[1],low-.015),(b[0],b[1],low-.015),
                                   (*b,zb),(*a,za)], 'wood', CLAP)
                continue

            dx,dy = b[0]-a[0],b[1]-a[1]
            span = math.hypot(dx,dy)
            ox,oy = .34*dy/span,-.34*dx/span
            mesh.poly([(*a,za), (a[0]+ox,a[1]+oy,za),
                       (b[0]+ox,b[1]+oy,zb), (*b,zb)], 'roof_asphalt', ROOF)
            # Close the soffit and the fascia on the projecting edge.
            mesh.poly([(*a,za-.09),(*b,zb-.09),
                       (b[0]+ox,b[1]+oy,zb-.09),(a[0]+ox,a[1]+oy,za-.09)],
                      'wood', TRIM)
            mesh.poly([(a[0]+ox,a[1]+oy,za-.09), (b[0]+ox,b[1]+oy,zb-.09),
                       (b[0]+ox,b[1]+oy,zb), (a[0]+ox,a[1]+oy,za)], 'wood', TRIM)

            def draw(f, length):
                ground = -.18 if mid.x < -4 else -.13
                top = min(za,zb)
                q(f,0,length,ground-.4,ground+.26,0,BASE,'stone')
                ops = []
                entrance = (mid.x < -13 and dy < -4) or (i == 2 and mid.y < -6 and length > 3.6)
                if length > 2.4:
                    for t in ((.22,.77) if length > 5 else (.63 if entrance else .5,)):
                        ops.append(W(length*t,.86,ground+.95,min(ground+2.31,top-.31),
                                     bars=(1,1),depth=.15,frame=TRIM,head=None))
                        if top > 5:
                            ops.append(W(length*t,.80,ground+3.70,ground+4.67,
                                         bars=(1,1),depth=.12,frame=TRIM,head=None))
                if entrance:
                    centre = length*(.49 if length > 5 else .22)
                    ops.append(W(centre,.91,ground+.26,ground+2.36,
                                 door=True,depth=.20,frame=TRIM,head=None))
                    if not lod:
                        bx(f,centre-.60,centre+.60,0,.36,ground-.08,ground+.26,BASE,'stone')
                        bx(f,centre-.62,centre+.62,0,.43,ground+2.43,ground+2.52,TRIM,'wood')
                wall(f,length,ground+.26,top,CLAP,ops,lod,slot='wood')
                polygon = [(0,0,top),(length,0,top)]
                if zb > top+.005:
                    polygon.append((length,0,zb))
                if za > top+.005:
                    polygon.append((0,0,za))
                if len(polygon)>2:
                    f.poly(polygon,'wood',CLAP)
            face(mesh,a,b,draw)
