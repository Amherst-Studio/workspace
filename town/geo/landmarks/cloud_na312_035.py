"""Sunderland yard shed. MEASURED north gable and lower south shed, 2024.
FOUND pale metal roof and west apron in Esri Wayback 22252. See research.
INFERRED machinery storage. MADE UP doors, lights, vents, colours and glazing.
"""
import os
import sys
import math
import shapely as sh
from shapely.geometry import box, Polygon
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import (Mesh, uv, face, wall, W, bx, q, lamp, downpipe,
                               louvre, shade, FRAME, DARK, METAL)

NAME = 'sunderland_yard_shed'
IDS = ['na312-035']


def cap(m, pitches, skin, siding, roof, finish, base):
    """Clip planar roof faces and close only exposed steps and verges."""
    cells = [(sh.orient_polygons(p), z) for region,z in pitches
             for p in sh.get_parts(region) if p.area > .001]
    nodes = [xy for p,z in cells for xy in list(p.exterior.coords)[:-1]]
    for part,z in cells:
        pts = list(part.exterior.coords)[:-1]
        m.poly([(x,y,z(x,y)) for x,y in pts], roof, finish)
        for a,b in zip(pts, pts[1:]+pts[:1]):
            line = sh.LineString([a,b])
            if line.length < .001:
                continue
            cuts = sorted({0.,line.length,*[line.project(sh.Point(p)) for p in nodes
                                            if line.distance(sh.Point(p)) < .0001]})
            for u,v in zip(cuts,cuts[1:]):
                if v-u < .001:
                    continue
                mid = line.interpolate((u+v)/2)
                lower = next((f for p,f in cells if p is not part and p.distance(mid)<.0001),None)
                l,r = [line.interpolate(t).coords[0] for t in (u,v)]
                h,k = z(*l),z(*r)
                if lower is None:
                    assert min(h,k)>base+.1, (l,r,h,k,base)
                    m.poly([(*l,base),(*r,base),(*r,k-.09),(*l,h-.09)],skin,siding)
                    m.poly([(*l,h-.09),(*r,k-.09),(*r,k),(*l,h)],'metal',shade(finish,.8))
                    continue
                s,t = lower(*l),lower(*r)
                if max(h-s,k-t)<.001:
                    continue
                if (h-s)*(k-t)<0:
                    cross = line.interpolate(u+(v-u)*(h-s)/(h-s-k+t)).coords[0]
                    if h<s:
                        l,h,s = cross,z(*cross),z(*cross)
                    else:
                        r,k,t = cross,z(*cross),z(*cross)
                edge = [(*l,s),(*r,t)]
                if k-t>.001:
                    edge.append((*r,k))
                if h-s>.001:
                    edge.append((*l,h))
                m.poly(edge,skin,siding)


def slider(f, x, width, foot, top, color, lod):
    """Paired plank leaves, meeting stiles and sliding hardware."""
    a,b = x-width/2,x+width/2
    bx(f,a,b,0,.076,foot,top,color,'board_batten')
    if lod:
        return
    for u in (a,x,b):
        bx(f,u-.06,u+.06,.07,.124,foot,top,DARK,'metal')
    for h in (foot+.1,top-.18):
        bx(f,a,b,.124,.15,h,h+.085,DARK,'metal')
    bx(f,a-.48,b+.48,0,.2,top+.02,top+.13,METAL,'metal')
    for u in (x-.21,x+.21):
        bx(f,u-.03,u+.03,.07,.18,foot+.96,foot+1.29,METAL,'metal')
    bx(f,a-.12,b+.12,0,.39,foot-.19,foot,'#999283','concrete')


def entry(f, x, foot):
    for t in (x-.56,x+.56):
        bx(f,t-.055,t+.055,0,.08,foot,foot+2.18,FRAME,'wood')
    bx(f,x-.66,x+.66,0,.114,foot+2.18,foot+2.26,FRAME,'wood')
    bx(f,x-.69,x+.69,0,.54,foot-.26,foot,'#958e83','concrete')
    lamp(f,x+.86,foot+1.84)


def build(b,lod,m,pieces):
    shell = Mesh()
    outline = uv(b['ring'],4.7579)
    plan = Polygon(outline)
    hall = plan.intersection(box(-9,-10.38,9,17))
    # The south bay falls away from the transverse joint.
    pitches = [(hall.intersection(box(-9,-11,.53,17)),lambda x,y:6.912+.412*x),
                    (hall.intersection(box(.53,-11,9,17)),lambda x,y:7.34872-.412*x),
                    (plan.intersection(box(-9,-17,9,-10.38)),lambda x,y:6.26+.202*y)]
    cap(shell,pitches,'metal_panel','#948d7d','roof_seam','#9dafa9',2.95)

    for i,a in enumerate(outline):
        def side(f,L):
            ops = []
            if i==2:
                ops = [W(9,1.08,.16,2.26,door=True,leaf='#455e57')]
                ops += [W(x,1.73,1.08,2.44,bars=(2,0)) for x in (13,18,22)]
            if i==0:
                ops = [W(x,2.08,1.42,2.77,bars=(2,0)) for x in (8,16,24)]
            wall(f,L,-1.2,2.95,'#a39b87',ops,lod,'metal_panel')
            if i==1:
                slider(f,6.35,5.3,.16,4.17,'#59685f',lod)
            if i==2:
                slider(f,4,4.5,.16,3.76,'#59685f',lod)
            if i==3:
                slider(f,4.1,4.4,.06,2.72,'#72796b',lod)
            if lod:
                return
            if i==2:
                entry(f,9,.16)
            if i==1:
                louvre(f,6.35,1.55,4.81,5.72)
                lamp(f,9.65,2.8)
            if i==3:
                louvre(f,10.7,1.86,1.78,2.48)
                lamp(f,6.97,2.1)
            if i in (0,2):
                u,v = (4.6,L) if i==0 else (0,L-4.6)
                h = 4.48 if i==0 else 4.04
                bx(f,u,v,0,.17,h-.14,h,METAL,'metal')
                downpipe(f,v-.44,h-.29)
            bx(f,0,.12,0,.048,0,2.93,FRAME,'metal')
        face(shell,a,outline[(i+1)%4],side)
    m.add(shell,yaw=math.radians(4.7579))
