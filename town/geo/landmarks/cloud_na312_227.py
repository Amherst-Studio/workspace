"""Whately cross-gabled house beside the woodlot.
MEASURED USGS MA_Western_1_B24 five pitches and MassGIS 109983_913342.
FOUND East drive, grey shingles and rear terrace in MassGIS 2023/25 orthos.
https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
INFERRED Garage at the drive head, sheltered entry in the jog.
MADE UP Sashes, doors, siding, trim, lamps and rainwater goods.
"""
from math import atan2, hypot
from shapely import Polygon, LineString, constrained_delaunay_triangles
from shapely.ops import split
from shapely.geometry.polygon import orient
from mesh import Mesh

NAME = "cloud_na312_227"
IDS = ["na312-227"]
TRIM = '#d9d4c2'


def surface(x, y):
    west = .336*x - .234*y + 4.64
    east = -.342*x + .239*y + 5.64
    if x-.69*y > 1.96 and y+.5*x > -1.93:
        east = -.356*x + .177*y + 5.08
    return min(9.18-.152*x-.384*y, max(1.87+.153*x+.381*y, min(west, east)))


def build(b, lod, m, pieces):
    ring = b['ring']
    outline = Polygon(ring)
    parts = [outline]
    # Valleys intersect the garage's south pitch. The link steps down
    # along two straight cuts through the east plane.
    for a, d, c in [(.678,-.473,-1),(.305,.765,-7.31),(.183,-.615,2.77),
                    (-.495,-.142,3.77),(-.509,-.204,3.21),(1,-.69,-1.96),(.5,1,1.93)]:
        line = LineString([((-c-d*y)/a,y) for y in [-80,80]])
        parts = [q for p in parts for q in split(p,line).geoms if q.area > 1e-7]
    for p in parts:
        p = orient(p)
        # Evaluate just inside each patch at discontinuities.
        cx, cy = p.representative_point().coords[0]
        def z(x, y):
            return surface(x+(cx-x)*1e-6, y+(cy-y)*1e-6)
        for t in constrained_delaunay_triangles(p).geoms:
            m.poly([(x,y,z(x,y)) for x,y in orient(t).exterior.coords[:-1]],
                   'roof_asphalt','#66625b')
        for u,v in zip(p.exterior.coords,p.exterior.coords[1:]):
            x,y = (u[0]+v[0])/2,(u[1]+v[1])/2
            dx,dy = v[0]-u[0],v[1]-u[1]
            h,k = z(*u),z(*v)
            if outline.boundary.distance(LineString([u,v]).centroid)<1e-6:
                m.poly([(*u,2.58),(*v,2.58),(*v,k-.16),(*u,h-.16)],'clapboard','#a49b86')
                m.poly([(*u,h-.16),(*v,k-.16),(*v,k),(*u,h)],'wood',TRIM)
            elif surface(x+dy*.001,y-dx*.001)<z(x,y)-.15:
                m.poly([(*u,h-1),(*v,k-1),(*v,k),(*u,h)],'metal','#686462')

    # Distances along individual edges, measured from their CCW starts.
    bays = {0:[(2,1.05,1.15),(8.3,1.35,1.12)],1:[(4.1,1.6,1.1)],
            3:[(3.6,1.7,1.35),(8.5,1.1,1.34),(13.6,1.45,1.26)],
            4:[(2.6,1.4,1.04),(6.7,1.4,1.04)],
            5:[(2.4,1.18,1.03),(5,1.18,1.03),(10.2,2.35,.88)],
            7:[(1.45,1.04,-.2),(4.15,1.55,1.02)],
            9:[(2.6,2.95,-.30),(6.15,2.95,-.33),(8.65,.94,-.30)]}
    for i,(u,v) in enumerate(zip(ring,ring[1:]+ring[:1])):
        wall = Mesh()
        dx,dy = v[0]-u[0],v[1]-u[1]
        length = hypot(dx,dy)
        def siding(l,r,z,t):
            wall.poly([(l,0,z),(r,0,z),(r,0,t),(l,0,t)],'clapboard','#afa691')
        last = 0
        for x,w,h in bays.get(i,[]):
            l,r = x-w/2,x+w/2
            garage = w>2.8
            door = h<.5
            top = 2.38 if garage else h+2.1 if door else 2.39
            siding(last,l,-1.15,2.58)
            siding(l,r,-1.15,h)
            siding(l,r,top,2.58)
            last = r
            color = '#bdb6a3' if garage else '#42544c' if door else '#405260'
            wall.box(l,r,.105,.14,h,top,'wood' if door else 'glass',color,skip='blrud')
            if lod:
                wall.poly([(l,0,h),(r,0,h),(r,0,top),(l,0,top)],'wood' if door else 'glass',color)
                continue
            for a in [l,r]:
                wall.box(a-.06,a+.06,-.07,.12,h,top,'wood',TRIM)
            wall.box(l-.1,r+.1,-.09,.12,top,top+.09,'wood',TRIM)
            wall.box(l-.09,r+.09,-.15,.12,h-.07,h,'concrete','#b4ae9e')
            if garage:
                for j in range(1,5):
                    wall.box(l+.06,r-.06,.065,.106,h+j*(top-h)/5,h+j*(top-h)/5+.027,'metal','#857e72')
            elif door:
                wall.box(l+.17,r-.17,.07,.1,h+1.13,h+1.91,'glass','#364757')
                wall.box(r-.2,r-.14,-.035,.11,h+.84,h+1.07,'metal','#a38b5d')
                wall.box(l-.3,r+.3,-.75,-.01,h-.43,h-.06,'concrete','#9c988d')
                wall.box(l-.27,l-.11,-.19,.01,1.82,2.12,'metal','#3d403a')
                wall.box(l-.25,l-.13,-.21,-.18,1.88,2.06,'lit_glass','#ebd7a5')
            else:
                wall.box(l,r,.025,.11,(top+h)/2,(top+h)/2+.05,'wood',TRIM)
                wall.box(x-.03,x+.03,.01,.105,h,top,'wood',TRIM)
        siding(last,length,-1.15,2.58)
        if not lod:
            wall.box(.01,.125,-.05,.01,-.77,2.78,'wood',TRIM)
            if i in (1, 4, 9):
                mid = length*.5
                wall.box(mid-.39,mid+.39,-.045,.02,3.62,4.13,'metal','#504f47')
                for j in range(6):
                    h = 3.64 + .08*j
                    wall.box(mid-.41,mid+.41,-.095,-.04,h,h+.034,'wood',TRIM)
            if i in [0,3,5]:
                wall.tube((.02,-.06,surface(*u)-.12),
                          (length-.02,-.06,surface(*v)-.12),.066,slot='metal',color=TRIM)
                wall.tube((.23,-.06,.02),(.23,-.06,surface(*u)-.12),.048,slot='metal',color=TRIM)
        m.add(wall,(*u,0),atan2(dy,dx))
