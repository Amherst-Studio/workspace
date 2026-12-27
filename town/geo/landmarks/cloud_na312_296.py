"""Whately 296. Roof breaks from USGS lidar, footprint and finish from plan views.
Wall finishes, joinery and bay spacing inferred. See research for the side inventory.
"""
import math
import numpy as np
import shapely as s
from mesh import Mesh

NAME = "whately_296"
IDS = ["na312-296"]
# Local survey zero relative to the game foundation datum.
SEAT = {"na312-296": 1.06}


def build(b, lod, m, pieces):
    yaw = 0.07131
    co, si = math.cos(yaw), math.sin(yaw)
    ring = np.array(b["ring"]) @ [[co,-si],[si,co]]
    outline = s.Polygon(ring)
    shell = Mesh()
    siding, roof = "#b5ac97", "#7e7464"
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
                shell.poly([(*a,-3.5),(*c,-3.5),(*c,zc-.15),(*a,za-.15)],"clapboard",siding)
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

    # Shallow west cap, high house, link, saltbox and low terminal shed.
    plane(-29,-24,-10,4,7.31,.06,0)
    gable(-24,-12.25,-10,4,-3.55,10.99,.9)
    gable(-12.25,-3,-10,4,-1.21,6.96,.67)
    gable(-3,20,-10,9,1.55,7.78,.677)
    gable(20,29,-10,9,3.48,3.43,.78)

    for edge, pattern in {0: "", 1: "w", 3: '', 4: 'wwwwwww', 6: 'wwdww', 7: "ww", 8: 'wwdww', 10: 'wwdb', 11: 'w'}.items():
        start = ring[edge]
        x,y = ring[(edge+1)%len(ring)] - start
        span = math.hypot(x,y)
        face = Mesh()
        grade = {0:-1.1,1:-1.52,4:-.43,6:1.87,7:2.05,8:1.72,10:-.33,11:-.71}.get(edge,0)
        face.box(.04,span-.04,-.055,.02,-3.51,(-1.1 if edge==4 else .58 if edge==6 else grade+.19),"stone","#837d73")
        # Step window groups down the hillside. Keep the wagon leaf at the yard.
        for j,kind in enumerate(pattern):
            if edge == 4:
                grade = (-1.03,-.78,-.55,-.3,-.05,.21,.43)[j]
            elif edge == 10:
                grade = (.93,.48,.08,-.24)[j]
            center = span*(j+.5)/len(pattern)
            if edge == 4:
                center = 8.4 + (span-8.4)*(j+.5)/len(pattern)
            for level in range(2 if edge in [7, 8] else 1):
                door = kind!="w" and not level
                wide = kind=="b" and not level
                w = 1.48 if wide else .5
                sill = .06 if door else .79+level*2.83
                head = 3.42 if wide else 2.20+level*2.83
                sill += grade
                head += grade
                l,r = center-w,center+w
                face.box(l,r,-.075,.01,sill,head,"wood" if door else "glass","#58473b" if door else "#40535c")
                if lod:
                    continue
                for a in [l,r]:
                    face.box(a-.06,a+.06,-.21,-.07,sill,head,"paint",trim)
                face.box(l-.09,r+.09,-.24,-.05,head,head+.11,"paint",trim)
                face.box(l-.1,r+.1,-.26,-.06,sill-.075,sill,"stone","#aaa59b")
                if door:
                    face.box(l-.17,r+.17,-.7,-.02,-2.5,grade+.05,"concrete","#89857d")
                    face.box(r-.2,r-.15,-.18,-.075,grade+.87,grade+1.16,"metal","#413f38")
                    if wide:
                        for k in range(1,6):
                            face.box(l,r,-.109,-.07,grade+k*.56,grade+k*.56+.036,"wood","#352f2b")
                    else:
                        face.box(l+.13,r-.13,-.09,-.07,grade+1.24,grade+2,"glass","#455457")
                else:
                    face.box(l,r,-.16,-.07,sill+.65,sill+.73,"paint",trim)
                    face.box(center-.02,center+.02,-.12,-.07,sill,head,"paint",trim)
        shell.add(face,(*start,0),math.atan2(y,x))
    m.add(shell,yaw=yaw)
