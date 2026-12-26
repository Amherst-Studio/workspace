"""Meadow Street residence, Hadley. Exterior only.

MEASURED: three intersecting gables, local roof heights and the surveyed
stepped footprint. The 1998 date is from the building record.
FOUND: MassGIS 2025 aerial shows a charcoal roof, west walkway, southwest
drive and northeast patio.
https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
INFERRED: the entrance uses the west walk and the south wing is vehicle-facing.
MADE UP: above-grade siding, openings, trim and fixtures. LOOKS UNPROVEN.
"""
import math
from pathlib import Path
import sys

from shapely.geometry import Point, Polygon, box

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_north_amherst_homes_common import O, local, plank, roof, wall
from mesh import Mesh

NAME = "cloud_survey_06_ma_110940_905100"
IDS = ["ma-110940_905100"]
ANGLE = math.degrees(math.atan2(-10.61, 1.66))
ROOF = "#70716e"
SIDING = "#82949c"
TRIM = "#e0ded4"


def positive_side(a, b, c):
    """Within the building region, a half-plane where a*x+b*y+c is positive."""
    d = math.hypot(a, b)
    nx, ny = a / d, b / d
    x, y = -nx * c / d, -ny * c / d
    return Polygon([(x - ny * s + nx * t, y + nx * s + ny * t)
                    for s, t in ((-80, 0), (80, 0), (80, 160), (-80, 160))])


def build(record, lod, m, pieces):
    footprint = local(record["ring"], ANGLE)
    boundary = Polygon(footprint)
    # Each plane is (rise per east metre, rise per north metre, intercept)
    # in the rotated building frame, followed by its field in plan.
    planes = (
        (0, .73, 11.06, box(-20, -14, 5.61, -5.12)),
        (0, -.75, 3.48, box(-20, -5.12, 5.61, 1.20)),
        (.49, 0, 6.62, box(-7.20, -5.7, .26, 6.06)),
        (-.49, 0, 6.875, box(.26, -5.7, 5.61, 6.06)),
        (.49, 0, .57, box(3.8, -.26, 11.4, 16)),
        (-.50, 0, 11.86, box(11.4, -.26, 16, 16)),
        # Two small west-facing gables visible off the long roof.
        (.82, 0, 17.31, box(-17.30, -12.57, -14.55, -7.7)),
        (-1.22, 0, -12.37, box(-14.55, -12.57, -11.84, -7.7)),
        (.96, 0, 9.05, box(-6.1, -11.0, -4.25, -8.2)),
        (-.96, 0, .89, box(-4.25, -11.0, -2.35, -8.2)),
    )
    building = Mesh()

    def height(x, y):
        return max((a*x+b*y+c for a, b, c, p in planes
                    if p.bounds[0]-.025 <= x <= p.bounds[2]+.025
                    and p.bounds[1]-.025 <= y <= p.bounds[3]+.025), default=3.08)

    eaves = boundary.buffer(.34, join_style="mitre").difference(boundary)
    for a, b, c, domain in planes:
        exposed = boundary.intersection(domain)
        for aa, bb, cc, other in planes:
            if (a, b, c) == (aa, bb, cc):
                continue
            if (a, b) == (aa, bb):
                if cc > c:
                    exposed = exposed.difference(other)
            else:
                exposed = exposed.difference(other.intersection(positive_side(aa-a, bb-b, cc-c)))
        for surface in getattr(exposed, "geoms", [exposed]):
            if surface.geom_type == "Polygon" and surface.area > .005:
                points = [(x, y, a*x+b*y+c) for x, y in list(surface.simplify(.018,preserve_topology=True).exterior.coords)[:-1]]
                for p, q in zip(points, points[1:]+points[:1]):
                    x0,y0,_=p
                    x1,y1,_=q
                    if boundary.exterior.distance(Point((x0+x1)/2,(y0+y1)/2))>.008:
                        continue
                    length=math.dist((x0,y0),(x1,y1))
                    if length<.016:
                        continue
                    # Choose the outward normal since the Boolean result may
                    # walk its perimeter in either direction.
                    dx,dy=.34*(y1-y0)/length,-.34*(x1-x0)/length
                    if boundary.contains(Point((x0+x1)/2+dx*.2,(y0+y1)/2+dy*.2)):
                        dx,dy=-dx,-dy
                    lip=eaves.intersection(Polygon([(x0,y0),(x0+dx,y0+dy),
                                                      (x1+dx,y1+dy),(x1,y1)]))
                    eaves=eaves.difference(lip)
                    for edge in getattr(lip,"geoms",[lip]):
                        if edge.geom_type!="Polygon" or edge.area<.003:
                            continue
                        xy=list(edge.simplify(.022,preserve_topology=True).exterior.coords)[:-1]
                        fascia=[j for j,(x,y) in enumerate(xy) if boundary.exterior.distance(
                            Point((x+xy[(j+1)%len(xy)][0])/2,(y+xy[(j+1)%len(xy)][1])/2))>.24]
                        roof(building,[(x,y,a*x+b*y+c) for x,y in xy],ROOF,fascia,lod,
                             t=.13,trim=TRIM)
                roof(building, points, ROOF, (), lod, t=.13, trim=TRIM)

    def win(center, width=1.08):
        return O(center, width, 1.03, 2.41, cols=2, rows=1, trim=TRIM)

    def door(center):
        return O(center, 1.0, .15, 2.25, "door", trim=TRIM, leaf="#51575b")

    openings = {
        0: [win(2.4)], 2: [win(3.0), win(7.0), door(11.2), win(14.5, 1.7)],
        3: [win(2.8), win(7.1)], 4: [door(3.8), win(7.0)],
        5: [O(x, 2.62, .02, 2.27, "garage", trim=TRIM) for x in (4.1, 8.1, 12.0)],
        6: [win(3.6), win(6.9)], 7: [win(4.4)], 8: [win(2.2), win(8.0, 1.55)],
        9: [win(2.5)], 10: [door(3.0), win(7.0, 1.65)], 11: [win(3.4), win(9.8)],
    }
    for i, start in enumerate(footprint):
        end = footprint[(i+1) % len(footprint)]
        length = math.dist(start, end)
        count = math.ceil(length / .33)
        profile = [(length*t, height(start[0]+t*(end[0]-start[0]),
                                     start[1]+t*(end[1]-start[1]))-.125)
                   for t in (j/count for j in range(count+1))]
        wall(building, start, end, -.29, profile, SIDING, openings.get(i, []),
             lod, "clapboard", corners=(True, True), trim=TRIM)
    # The middle roof terminates above the adjoining south wing.
    # The step is a wall, with its dark fascia continuing across it.
    building.box(5.58, 5.612, -.233, 6.035, 3.20, 4.005, "clapboard", SIDING)
    building.poly([(5.614, 6.025, 3.18), (5.063, 6.025, 2.92),
                   (5.063, 6.025, 4.26), (5.614, 6.025, 4.00)],
                  "clapboard", SIDING)
    roof(building,[(-1.50,-11.74,2.63),(.17,-11.74,2.63),
                   (.17,-10.96,2.86),(-1.50,-10.96,2.86)],ROOF,(0,1,3),lod,
         t=.12,trim=TRIM)
    if not lod:
        for x in (-1.33,.01):
            plank(building,(x,-10.97,2.35),(x,-11.64,2.57),.085,.095,TRIM)
        building.box(-1.31, -.02, -11.58, -10.96, -.22, .13, "concrete", "#aaa59b")
        building.box(-1.31, -.02, -11.85, -11.58, -.22, .06, "concrete", "#aaa59b")
    m.add(building, yaw=math.radians(ANGLE))
