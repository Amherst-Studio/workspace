"""Whately 252. Roof breaks from USGS lidar, footprint and finish from plan views.
Wall finishes, joinery and bay spacing inferred. See research for the side inventory.
"""
import math
import numpy as np
import shapely as s
from mesh import Mesh

NAME = "whately_252"
IDS = ["na312-252"]


def build(b, lod, m, pieces):
    yaw = 1.63061
    co, si = math.cos(yaw), math.sin(yaw)
    ring = np.array(b["ring"]) @ [[co,-si],[si,co]]
    outline = s.Polygon(ring)
    shell = Mesh()
    siding, roof = "#a19782", "#abb4ba"
    trim = "#ded8c7"

    def plane(x0,x1,y0,y1,height,dx,dy):
        # Clip each measured pitch at all setbacks before closing its sides.
        region = outline.intersection(s.box(x0,y0,x1,y1))
        def z(x,y):
            return height + dx*(x-x0) + dy*(y-y0)
        for part in s.get_parts(s.orient_polygons(region)):
            if part.area < .0001:
                continue
            for tri in s.get_parts(s.constrained_delaunay_triangles(part)):
                pts = list(s.orient_polygons(tri).exterior.coords[:-1])
                shell.poly([(x,y,z(x,y)) for x,y in pts],"roof_seam",roof)
            path = list(part.exterior.coords)
            for a,c in zip(path,path[1:]):
                za,zc = z(*a),z(*c)
                shell.poly([(*a,-1.2),(*c,-1.2),(*c,zc-.15),(*a,za-.15)],"clapboard",siding)
                shell.poly([(*a,za-.15),(*c,zc-.15),(*c,zc),(*a,za)],"paint",trim)

    def gable(x0,x1,y0,y1,r,h,p,cross=False):
        if cross:
            plane(x0,r,y0,y1,h-p*(r-x0),p,0)
            plane(r,x1,y0,y1,h,-p,0)
        elif r>y1:
            plane(x0,x1,y0,y1,h-p*(r-y0),0,p)
        else:
            plane(x0,x1,y0,r,h-p*(r-y0),0,p)
            plane(x0,x1,r,y1,h,0,-p)

    # Staggered ridges along the road, lower apron over the east entrance.
    gable(-18,-5,-7,8,1.63,6.10,.68)
    gable(-5,8.14,-3.85,8,.4,6.01,.7)
    plane(-5,8.14,-8,-3.85,2.38,0,.17)
    gable(8.14,18,-7,8,1.86,5.51,.655)

    # Paired short shed dormers above the east apron.
    for x in (-3.1, 5.2):
        shell.extrude([(-3.38,3.3),(-3.38,4.96),(-.72,5.31),(-.72,4.8)], x-.79,x+.79,"metal_panel","#aab1b3")
        shell.box(x-.59,x+.59,-3.45,-3.37,4.1,4.79,"glass","#4a5b61")
        shell.box(x-.04,x+.04,-3.51,-3.43,4.1,4.79,"paint",trim)
    for edge, pattern in {0: 'www', 2: 'wwdww', 4: 'dw', 5: 'ww', 6: "wwwwwww", 7: 'ww'}.items():
        start = ring[edge]
        x,y = ring[(edge+1)%len(ring)] - start
        span = math.hypot(x,y)
        face = Mesh()
        face.box(.04,span-.04,-.055,.02,-1.21,.21,"stone","#837d73")
        for j,kind in enumerate(pattern):
            center = span*(j+.5)/len(pattern)
            for level in range(2 if edge in [] else 1):
                door = kind!="w" and not level
                wide = kind=="b" and not level
                w = 1.48 if wide else .5
                sill = .06 if door else .56 if edge == 6 else .79
                head = 1.84 if edge == 6 else 2.20
                l,r = center-w,center+w
                face.box(l,r,-.075,.01,sill,head,"wood" if door else "glass","#58473b" if door else "#40535c")
                if lod:
                    continue
                for a in [l,r]:
                    face.box(a-.06,a+.06,-.21,-.07,sill,head,"paint",trim)
                face.box(l-.09,r+.09,-.24,-.05,head,head+.11,"paint",trim)
                face.box(l-.1,r+.1,-.26,-.06,sill-.075,sill,"stone","#aaa59b")
                if door:
                    face.box(l-.17,r+.17,-.7,-.02,-.2,.05,"concrete","#89857d")
                    face.box(r-.2,r-.15,-.18,-.075,.87,1.16,"metal","#413f38")
                    if wide:
                        for k in range(1,6):
                            face.box(l,r,-.109,-.07,k*.56,k*.56+.036,"wood","#352f2b")
                    else:
                        face.box(l+.13,r-.13,-.09,-.07,1.24,2,"glass","#455457")
                else:
                    face.box(l,r,-.16,-.07,sill+.65,sill+.73,"paint",trim)
                    face.box(center-.02,center+.02,-.12,-.07,sill,head,"paint",trim)
        shell.add(face,(*start,0),math.atan2(y,x))
    m.add(shell,yaw=yaw)
