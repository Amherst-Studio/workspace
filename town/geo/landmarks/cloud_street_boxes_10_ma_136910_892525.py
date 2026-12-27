"""Ware gabled house and east ell.
MEASURED 2024 ring, ridge axes and slopes below.
FOUND https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer
Large north-south gable beside a lower grey roof with several small dark openings.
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
            if edge == front and height > 2.65:
                bx(f, x-half-.36, x+half+.36, 0, 1.12, 2.56, 2.73, accent, 'metal', '')
                bx(f, x-.26, x+.26, .32, .52, 2.52, 2.56, '#efe1be', 'lit_glass')
    for j in range(count):
        x = length * (j+.5) / count
        width = min(window_width, length/count-.46)
        if any(abs(x-d*length) < (width+door_width)/2+.23 for d in doors):
            continue
        openings.append(W(x, width, sill, min(lintel,height-.06), depth=.16, frame=trim,
                          glass=('#36474e','#40545c')[j%2], bars=bars, head=None))
    wall(f, length, -1.2, height, shade(body, 1-.022*(edge%3)), openings, lod, material)
    if not lod and length > 2.7:
        # Service grille at the end of the bay.
        for j in range(5):
            q(f, .06, .32, .32+j*.045, .35+j*.045, .006, '#504f48', 'metal')


NAME = 'cloud_street_boxes_10_ma_136910_892525'
IDS = ['ma-136910_892525']
angle = 6.676
material, body, trim, accent, cover, shingles = ["clapboard","#c7994c","#f3e5cb","#30534a","roof_asphalt","#747d80"]
window_width, bay, bars, sill, lintel, door_width = 1.22, 2.84, (1,2), .77, 2.08, 1.08
front = 2
entries = {2:(.5,),4:(.45,)}
spacing = {2:5,1:4,0:4,4:3,5:2,6:0,7:0}

def roof(x,y):
    house = 6.74-(.69 if x < -2.1 else .78)*abs(x+2.1)
    ell = 4.10-.30*abs(y-.12)
    return house if x < -2.1 else max(house,ell)

seams = [(1,0,2.1),(0,1,-.12)]
for t in (-.30,.30):
    seams.append((-.78,-t,2.64-.78*2.1+t*.12))

from shapely import set_precision
from shapely.geometry import Polygon, LineString
from shapely.geometry.polygon import orient
from shapely.ops import split

# Upper sash centres as fractions along the surveyed gable edges.
upper = {2:(.44,.66),0:(.50,.66)}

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
    # Small roof lights visible on the return.
    if not lod:
        for x in (4.5,6.1):
            for y in (-2.1,1.8):
                for w,d,z,slot,col in ((.36,.56,.05,'metal',trim),(.29,.48,.08,'glass','#354553')):
                    shell.poly([(u,v,roof(u,v)+z) for u,v in
                                [(x-w,y-d),(x+w,y-d),(x+w,y+d),(x-w,y+d)]],slot,col)
    m.add(shell,yaw=math.radians(angle))

