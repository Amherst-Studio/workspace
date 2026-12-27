"""Ware connected farmhouse.
MEASURED 2024 ring, ridge axes and slopes below.
FOUND https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer
North to south group with narrow west return and a lower end near trees.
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


NAME = 'cloud_street_boxes_10_ma_133201_892601'
IDS = ['ma-133201_892601']
angle = -89.714
material, body, trim, accent, cover, shingles = ["board_batten","#963e30","#e4ddc7","#374d45","roof_asphalt","#6b6c65"]
window_width, bay, bars, sill, lintel, door_width = 1.08, 2.62, (1,2), .84, 2.19, 1.02
front = 15
entries = {15:(.5,), 3:(.5,), 5:(.5,)}
spacing = {0:0,2:2,7:0,8:0,9:0,10:0,11:0}

# Each tuple describes a separate volume in the chain, from north to south.
# West ell and covered end are divided along their common eave.
def build(b, lod, m, pieces):
    from shapely.geometry import Polygon
    from shapely.geometry.polygon import orient
    from shapely.ops import split
    from shapely.geometry import LineString
    ring = uv(b['ring'],angle)
    shell = Mesh()
    a = (ring[1][0],ring[3][1])
    b0 = (ring[14][0],ring[3][1])
    c = (ring[7][0],ring[10][1])
    wings = [
        ([*ring[1:4],a],3.08,4.98,.64,.64),
        ([ring[0],ring[1],a,b0,*ring[14:]],4.65,6.19,.17,.81),
        ([b0,ring[4],c,*ring[10:15]],2.55,4.65,.36,.55),
        ([*ring[4:8],c],-2.86,4.86,.39,.40),
        ([*ring[7:10],c],-3.4,2.67,.09,.09),
    ]
    for j,(corners,ridge,top,p1,p2) in enumerate(wings):
        part = Polygon(corners)
        def z(y):
            return top - abs(y-ridge)*(p1 if y<ridge else p2)
        def paths(poly):
            path = list(orient(poly).exterior.coords)
            for a,c in zip(path,path[1:]):
                if (a[1]-ridge)*(c[1]-ridge)<0:
                    mid = (a[0]+(c[0]-a[0])*(ridge-a[1])/(c[1]-a[1]),ridge)
                    yield a,mid
                    yield mid,c
                else:
                    yield a,c
        boundary = list(orient(part).exterior.coords)
        for a,c in zip(boundary,boundary[1:]):
            if math.dist(a,c)<.005:
                continue
            edge = -1
            for i,(u,v) in enumerate(zip(ring,ring[1:]+ring[:1])):
                if all(abs(math.dist(u,w)+math.dist(w,v)-math.dist(u,v))<.00001 for w in [a,c]):
                    edge = i
                    break
            h = min(z(a[1]),z(c[1]))-.2
            if edge<0 or j==4 or math.dist(a,c)<2:
                face(shell,a,c,lambda f,L: q(f,0,L,-1.2,h,0,body,material))
            else:
                face(shell,a,c,lambda f,L: facade(f,L,edge,h,lod))
        for a,c in paths(part):
            h = min(z(a[1]),z(c[1]))-.2
            for u,v in zip(boundary,boundary[1:]):
                if all(abs(math.dist(u,w)+math.dist(w,v)-math.dist(u,v))<.00001 for w in (a,c)):
                    h = min(z(u[1]),z(v[1]))-.2
                    break
            shell.poly([(*a,h),(*c,h),(*c,z(c[1])-.08),(*a,z(a[1])-.08)],material,body)
        plan = part.buffer(.36,join_style=2)
        for panel in split(plan,LineString([(-30,ridge),(30,ridge)])).geoms:
            path = list(orient(panel).exterior.coords)[:-1]
            shell.poly([(x,y,z(y)) for x,y in path],cover,shade(shingles,1+.05*j))
            shell.poly([(x,y,z(y)-.15) for x,y in reversed(path)],'wood',trim)
        for a,c in paths(plan):
            u,v = z(a[1]),z(c[1])
            shell.poly([(*a,u-.15),(*c,v-.15),(*c,v),(*a,u)],'wood',trim)
    m.add(shell,yaw=math.radians(angle))


