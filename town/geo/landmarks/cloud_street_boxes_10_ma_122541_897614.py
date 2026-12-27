"""Diane Drive raised ranch.
MEASURED 2024 ring, ridge axes and slopes below.
FOUND https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer
Long light brown roof parallel to the drive with a short rear projection.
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
            if edge == front:
                # Full-width landing beneath the small porch roof.
                bx(f, x-1.18, x+1.18, .66, 1.18, -.18, .1, '#968c7d','concrete','')
                for side in (-1,1):
                    u = x+.81*side
                    bx(f,u-.063,u+.063,.84,.966,.31,2.56,trim,'wood','du')
                    bx(f,u-.1,u+.1,.80,1.006,.1,.31,accent,'wood','d')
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
    if not lod and edge in (1,3,7):
        for op in openings:
            if op.get('door'):
                continue
            for a in (op['x0']-.34,op['x1']+.04):
                q(f,a,a+.3,sill,lintel,.009,'#314842','wood')
                for k in range(8):
                    z = sill+.12+k*.17
                    q(f,a+.02,a+.28,z,z+.028,.017,'#52655e','wood')
    if not lod and length > 2.7:
        # Service grille at the end of the bay.
        for j in range(5):
            q(f, .06, .32, .32+j*.045, .35+j*.045, .006, '#504f48', 'metal')


NAME = 'cloud_street_boxes_10_ma_122541_897614'
IDS = ['ma-122541_897614']
angle = -20.322
material, body, trim, accent, cover, shingles = ["wall_shingle","#638487","#e7dec3","#873728","roof_asphalt","#9b8b6e"]
window_width, bay, bars, sill, lintel, door_width = 1.72, 3.3, (1,1), 1.14, 2.59, 1.15
front = 1
entries = {1:(.50,),5:(.5,)}
spacing = {0:2,1:5,2:2,3:2,4:0,5:0,6:0,7:2}

def roof(x,y):
    return 6.3-.405*abs(y+1.2)+.28*max(y-4.25,0)

seams = [(0,1,1.2),(0,1,-4.25)]

from shapely import set_precision
from shapely.geometry import Polygon, LineString
from shapely.geometry.polygon import orient
from shapely.ops import split

# Upper sash centres as fractions along the surveyed gable edges.
upper = {0:(.63,),2:(.37,)}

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
        length = math.dist(p,r)
        def point(t):
            return tuple(x+(y-x)*t for x,y in zip(p,r))
        for center in upper.get(i, ()):
            left,right = center-.78/length,center+.78/length
            face(shell,point(left),point(right),
                 lambda f,L: wall(f,L,base,5.1,body,[W(L/2,1.11,3.65,4.98,
                                    frame=trim,bars=(1,1),head=None)],lod,material))
        for a,c in parts:
            lo,hi = math.dist(p,a)/length,math.dist(p,c)/length
            marks = [v+d/length for v in upper.get(i,()) for d in (-.78,.78)]
            ts = [lo]+sorted(v for v in marks if lo<v<hi)+[hi]
            for u,v in zip(ts,ts[1:]):
                z = 5.1 if any(abs((u+v)/2-w)*length < .78 for w in upper.get(i,())) else base
                l,h = point(u),point(v)
                shell.poly([(*l,z),(*h,z),(*h,roof(*h)-.09),(*l,roof(*l)-.09)],material,body)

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
