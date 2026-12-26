"""Hampshire College Facilities and Grounds wing.

LOOKS UNPROVEN. The campus map and MassGIS aerial identify the building and
the paved west service yard. Roof planes come from lidar cross-sections.
Wall materials, bay openings and doors are inferred for a service wing.
"""
from pathlib import Path
import sys

from shapely.geometry import LineString, Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, turned, uv, wall

NAME = 'cloud_survey_36_ma_113915_897067'
IDS = ['ma-113915_897067']
ANGLE = -12.8
WALL = '#a19a87'
BASE = '#86867e'
TRIM = '#827e74'
WINDOW = '#394647'
WALL_TOP = 2.49


def loft(mesh, footprint):
    """Clip the measured roof planes to the surveyed footprint."""
    # Bounds in the aligned frame, followed by z = ax + by + c.
    planes = (
        ((-20, -20, -1.85, 4.36), (.120, 0, 3.74), '#4e5153'),
        ((-1.85, -20, 20, 4.36), (-.107, 0, 3.32), '#4e5153'),
        ((-20, 4.36, 20, 8.32), (0, .556, 1.50), '#aaa9a0'),
        ((-20, 8.32, 20, 12.32), (0, -.453, 9.90), '#747570'),
        ((-20, 12.32, 20, 20), (.27, 0, .99), '#777971'),
    )
    for bounds, (a, b, c), color in planes:
        tile = orient(footprint.intersection(box(*bounds)))
        corners = list(tile.exterior.coords)[:-1]
        mesh.poly([(x, y, a*x+b*y+c) for x,y in corners], 'roof_asphalt', color)
        for p, q in zip(corners, corners[1:] + corners[:1]):
            edge = LineString((p, q))
            if edge.difference(footprint.boundary.buffer(.001)).length > .001:
                continue
            z0, z1 = (a*x+b*y+c for x,y in (p,q))
            mesh.poly([(*p, WALL_TOP), (*q, WALL_TOP), (*q, z1), (*p, z0)],
                      'metal_panel', WALL)

    # The north cross gable stands above the two lower connecting roofs.
    for y, u0, u1, z0, z1, top, reverse in (
        (4.36, -8.10, -1.85, 2.77, 3.52, 3.96, False),
        (4.36, -1.85, 5.30, 3.52, 2.75, 3.96, False),
        (12.32, 5.81, 10.4, 2.56, 3.80, 4.32, True),
    ):
        pts = [(u0,y,z0),(u1,y,z1),(u1,y,top),(u0,y,top)]
        mesh.poly(pts[::-1] if reverse else pts, 'metal_panel', WALL)


def draw(mesh, record, lod, pieces):
    ring = uv(record['ring'], ANGLE)
    loft(mesh, Polygon(ring))
    for index, (a,b) in enumerate(zip(ring, ring[1:] + ring[:1])):
        def side(f, length):
            # Bays face the paved yard. The long lawn side has fewer openings.
            bays = []
            if index == 6:
                bays = [W(23.3, .99, -.38, 1.73, door=True, frame=TRIM),
                         W(26.4, 1.55, .54, 1.75, bars=(1,0),
                           frame=TRIM, glass=WINDOW)]
            elif index in (0,7):
                bays = [W(length*t, 1.6, .85, 1.96, bars=(1,0),
                          frame=TRIM, glass=WINDOW)
                        for t in ((.22,.64) if index == 0 else (.27,.72))]
            elif index in (2,3,5):
                bays = [W(length*.54, .98, -.08, 2.04, door=True, head=None,
                          frame=TRIM, depth=.15)]
            wall(f, length, -.52, WALL_TOP, WALL, bays, lod, 'metal_panel')
            if index == 6:
                for x in (5.4, 9.8, 14.3, 18.8):
                    bx(f,x-1.63,x+1.63,0,.08,-.41,2.36,TRIM,'metal_panel','b')
                    q(f,x-1.53,x+1.53,-.40,2.26,.085,'#797b74','metal_panel')
                    if lod == 0:
                        for h in (.03,.48,.93,1.38,1.83):
                            q(f,x-1.52,x+1.52,h,h+.016,.089,'#5f625a','metal_panel')
            if lod == 0:
                for x in (.12, length-.19):
                    bx(f,x,x+.065,0,.06,-.35,WALL_TOP,TRIM,'metal_panel','b')
                if index == 6:
                    for x in (5.4, 9.8, 14.3, 18.8):
                        for pos in (x-1.77,x+1.77):
                            bx(f,pos-.06,pos+.06,.38,.51,-.36,.57,BASE,'metal','d')
        face(mesh,a,b,side)


draw.angle = ANGLE
build = turned(draw)
