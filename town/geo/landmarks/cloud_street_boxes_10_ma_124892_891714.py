"""Stadler commercial block.
MEASURED 2024 ring, ridge axes and slopes below.
FOUND https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer
Dark grey T roof and parking on the long northwest side.
INFERRED use and access. MADE UP all elevations, hardware and finishes.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import Mesh, uv, face, wall, W, bx, q, shade, plant

def facade(f, length, edge, height, lod):
    doors = entries.get(edge, ())
    count = spacing.get(edge, int(length / bay))
    openings = []
    for fraction in doors:
        x = fraction * length
        openings.append(W(x, door_width, .1, 2.2, door=True, depth=.24, leaf=accent))
        if not lod:
            half = door_width / 2
            bx(f, x-half-.18, x+half+.18, 0, .66, -.18, .1, '#99968b', 'concrete')
            bx(f, x-.19, x+.19, -.21, -.13, 2.02, 2.09, '#888783', 'metal')
            for side in (-1, 1):
                u = x + side * (half + .06)
                bx(f, u-.045, u+.045, -.08, -.01, .1, 2.32, trim, 'paint')
            bx(f, x-half-.11, x+half+.11, -.09, -.01, 2.21, 2.33, trim, 'paint')
            if edge == front and height > 2.84:
                bx(f, x-half-.36, x+half+.36, 0, 1.12, 2.56, 2.73, accent, 'metal', '')
                bx(f, x-.26, x+.26, .32, .52, 2.52, 2.56, '#efe1be', 'lit_glass')
    for j in range(count):
        x = length * (j+.5) / count
        width = min(window_width, length/count-.46)
        if any(abs(x-d*length) < (width+door_width)/2+.23 for d in doors):
            continue
        openings.append(W(x, width, sill, lintel, depth=.16, frame=trim,
                          glass=('#36474e','#40545c')[j%2], bars=bars, head=None))
    wall(f, length, -1.2, height, shade(body, 1-.022*(edge%3)), openings, lod, material)
    if not lod and length > 2.7:
        # Service grille at the end of the bay.
        for j in range(5):
            q(f, .06, .32, .32+j*.045, .35+j*.045, .006, '#504f48', 'metal')


NAME = 'cloud_street_boxes_10_ma_124892_891714'
IDS = ['ma-124892_891714']
angle = 38.776
material, body, trim, accent, cover, shingles = ["clapboard","#bc9c72","#f0e6cc","#784032","roof_asphalt","#636154"]
window_width, bay, bars, sill, lintel, door_width = 1.58, 2.58, (2,1), .52, 2.35, 1.24
front = 3
entries = {3:(1/6,.5,5/6), 1:(.5,), 8:(.52,), 15:(.44,)}
spacing = {3:9, 7:4, 1:4, 10:2, 16:2, 0:3, 12:0, 14:0}

# Long gable, perpendicular rear hall and shallow service extensions.
def roof(x,y):
    main = 6.08-.49*abs(y-1.5)
    hall = 6.02-.33*abs(x+6.99)
    return max(2.9, main, min(hall,6.08-.49*(y-1.5), 6.02+.95*(y+15)))

seams = [(0,1,-1.5),(1,0,6.99),(0,1,-7.989795918),(0,1,4.989795918),
         (0,1,18.284210526)]
for s in (-.33,.33):
    seams.extend([(s,0,3.12+s*6.99),(s,-.95,s*6.99-14.25)])
    for t in (-.49,.49):
        seams.append((s,-t,-.06+s*6.99+t*1.5))

from shapely import set_precision
from shapely.geometry import Polygon, LineString
from shapely.geometry.polygon import orient
from shapely.ops import split

def build(b, lod, m, pieces):
    ring = uv(b['ring'], angle)
    shell = Mesh()
    # Cut both the eave and the measured wall at ridges and valleys.
    cuts = []
    for a,b1,c in seams:
        x,y = (-c/a,0) if abs(a)>abs(b1) else (0,-c/b1)
        cuts.append(LineString([(x-b1*500,y+a*500),(x+b1*500,y-a*500)]))

    def segments(p,r):
        edge = LineString([p,r])
        points = [p,r]
        for cut in cuts:
            hit = edge.intersection(cut)
            if hit.geom_type == 'Point' and not hit.is_empty:
                points.append((hit.x, hit.y))
        points.sort(key=lambda u: math.dist(p,u))
        return [(a,c) for a,c in zip(points,points[1:]) if math.dist(a,c)>.00001]

    for i,(p,r) in enumerate(zip(ring,ring[1:]+ring[:1])):
        parts = segments(p,r)
        base = min(2.9, min(roof(*u) for pair in parts for u in pair)-.22)
        face(shell,p,r,lambda f,L: facade(f,L,i,base,lod))
        for a,c in parts:
            shell.poly([(*a,base),(*c,base),(*c,roof(*c)-.09),(*a,roof(*a)-.09)],material,body)

    outline = Polygon(ring).buffer(.38,join_style=2)
    panels = [outline]
    for cut in cuts:
        panels = [part for panel in panels for part in split(panel,cut).geoms if part.area>1e-7]
    for panel in panels:
        path = list(orient(set_precision(panel,.00001).simplify(.0001)).exterior.coords)[:-1]
        shell.poly([(*u,roof(*u)) for u in path],cover,shingles)
        shell.poly([(*u,roof(*u)-.16) for u in reversed(path)],'wood',trim)
    path = list(orient(outline).exterior.coords)
    for p,r in zip(path,path[1:]):
        for a,c in segments(p,r):
            h,k = roof(*a),roof(*c)
            shell.poly([(*a,h-.16),(*c,k-.16),(*c,k),(*a,h)],'paint',trim)
    m.add(shell,yaw=math.radians(angle))

