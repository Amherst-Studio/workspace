"""Whately 244. Roof breaks from USGS lidar, footprint and finish from plan views.
Wall finishes, joinery and bay spacing inferred. See research for the side inventory.
"""
import math
import numpy as np
import shapely as s
from mesh import Mesh

NAME = "whately_244"
IDS = ["na312-244"]
# Local survey zero relative to the game foundation datum.
SEAT = {"na312-244": -0.08}


def build(b, lod, m, pieces):
    yaw = 0.02629
    co, si = math.cos(yaw), math.sin(yaw)
    ring = np.array(b["ring"]) @ [[co,-si],[si,co]]
    outline = s.Polygon(ring)
    shell = Mesh()
    siding, roof = "#c9bca4", "#535658"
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
                shell.poly([(x,y,z(x,y)) for x,y in pts],"roof_asphalt",roof)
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

    # West two-storey range, lower link, east range and shed end.
    plane(-4.4365,.66,2.57,3,3.127,0,-.69)
    gable(-17,-5.1,-10,2.57,-2.31,9.12,.66)
    gable(-5.1,.66,-8,2.57,-2,6.28,.69)
    gable(.66,12.25,-8,3,-1.96,9.10,.66)
    plane(12.25,17,-8,3,4.5,-.34,0)
    gable(-9.5,-4.4365,2.57,9,-6.97,4.69,.62,True)

    for edge, pattern in {1: 'wd', 4: 'ww', 5: 'wwdww', 7: 'dwwwwww', 8: 'w', 9: 'wwwwww'}.items():
        start = ring[edge]
        x,y = ring[(edge+1)%len(ring)] - start
        span = math.hypot(x,y)
        face = Mesh()
        face.box(.04,span-.04,-.055,.02,-1.21,.21,"stone","#837d73")
        for j,kind in enumerate(pattern):
            center = (span - (1.0 if edge == 5 else 0))*(j+.5)/len(pattern)
            for level in range(2 if edge == 4 or (edge == 5 and j < 4) or (edge == 7 and 2 <= j <= 4) or (edge == 9 and 1 <= j <= 3) else 1):
                door = kind!="w" and not level
                wide = kind=="b" and not level
                w = 1.48 if wide else .5
                sill = .06 if door else .79+level*2.83
                head = 3.42 if wide else 2.20+level*2.83
                l,r = center-w,center+w
                face.box(l,r,-.075,.01,sill,head,"wood" if door else "glass","#58473b" if door else "#40535c")
                if lod:
                    continue
                for a in [l,r]:
                    face.box(a-.06,a+.06,-.21,-.07,sill,head,"paint",trim)
                face.box(l-.09,r+.09,-.24,-.05,head,head+.11,"paint",trim)
                face.box(l-.1,r+.1,-.26,-.06,sill-.075,sill,"stone","#aaa59b")
                if door:
                    face.box(l-.17,r+.17,-.7,-.02,-.38,.05,"concrete","#89857d")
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
