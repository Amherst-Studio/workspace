"""Sunderland. Offset gables with shed dormer, covered diagonal link and lower eastern roof. See the matching research note for evidence and inference."""
NAME = "cloud_na312_205"
IDS = ["na312-205"]
from mesh import Mesh
import math

import numpy as np
from shapely.geometry import Polygon,box
from shapely.geometry.polygon import orient

def envelope(b,m,angle,planes,material,colour,facades,lod,trim):
    # Planes are bounded in survey axes. At a junction only the exposed
    # height difference forms a wall. Clip to the full surveyed outline.
    c,s=math.cos(angle),math.sin(angle)
    outline=Polygon(np.array(b['ring']) @ [[c,-s],[s,c]])
    tiles=[]
    for x,X,y,Y,h,slot,tint in planes:
        patch=outline.intersection(box(x,y,X,Y))
        for p in getattr(patch,'geoms',[patch]):
            if p.area<.0001: continue
            ring=list(orient(p).exterior.coords)
            m.poly([(a,d,h(a,d)) for a,d in ring[:-1]],slot,tint)
            tiles.append((ring,h))
    cuts=[z for r,h in tiles for z in r[:-1]]
    edges={}
    for r,h in tiles:
        for a,d in zip(r,r[1:]):
            dx,dy=d[0]-a[0],d[1]-a[1]
            def along(p):
                return (p[0]-a[0])*dx+(p[1]-a[1])*dy
            nodes=[a]+sorted(set(p for p in cuts if 1e-6<along(p)<dx*dx+dy*dy-1e-6 and
                     abs((p[0]-a[0])*dy-(p[1]-a[1])*dx)<1e-7),key=along)+[d]
            for u,v in zip(nodes,nodes[1:]):
                edges[u,v]=h
    for (a,d),h in edges.items():
        internal=(d,a) in edges
        low=edges.get((d,a),lambda x,y:-.72)
        u,v=h(*a)-low(*a),h(*d)-low(*d)
        if max(u,v)<.002: continue
        if min(u,v)<0:
            p=tuple(x+(y-x)*u/(u-v) for x,y in zip(a,d))
            if u<0:a=p
            else:d=p
        pts=[(*a,low(*a)),(*d,low(*d))]
        if h(*d)-low(*d)>.001:pts.append((*d,h(*d)))
        if h(*a)-low(*a)>.001:pts.append((*a,h(*a)))
        if internal:
            m.poly(pts,material,colour)
            continue
        # Cut the openings in wall coordinates, even across roof valley lines.
        for index,(p,q) in enumerate(zip(list(outline.exterior.coords),list(outline.exterior.coords)[1:])):
            vec=np.subtract(q,p)
            length=np.linalg.norm(vec)
            axis=vec/length
            mid=np.subtract(np.mean([a,d],axis=0),p)
            if abs(axis[0]*mid[1]-axis[1]*mid[0])<.00001 and 0<=mid@axis<=length:
                break
        holes=facades.get(index,[])
        if not lod and np.linalg.norm(np.subtract(a,d))>.25:
            eave=Mesh()
            span=np.linalg.norm(np.subtract(a,d))
            z0,z1=h(*a),h(*d)
            eave.poly([(0,-.2,z0+.025),(span,-.2,z1+.025),(span,0,z1+.025),(0,0,z0+.025)],'metal',trim)
            eave.poly([(0,-.2,z0-.16),(span,-.2,z1-.16),(span,-.2,z1+.025),(0,-.2,z0+.025)],'paint',trim)
            eave.poly([(0,0,z0-.16),(span,0,z1-.16),(span,-.2,z1-.16),(0,-.2,z0-.16)],'wood',trim)
            m.add(eave,at=(*a,0),yaw=math.atan2(d[1]-a[1],d[0]-a[0]))
        if not holes:
            m.poly(pts,material,colour)
            continue
        import shapely
        wall=Polygon([(np.subtract((x,y),p)@axis,z) for x,y,z in pts])
        for centre,width,z,top,kind in holes:
            wall=wall.difference(box(centre-width/2,z,centre+width/2,top))
        for tri in shapely.constrained_delaunay_triangles(wall).geoms:
            m.poly([(p[0]+axis[0]*t,p[1]+axis[1]*t,z)
                    for t,z in list(orient(tri).exterior.coords)[:-1]],material,colour)
    for index,holes in facades.items():
        p,q=list(outline.exterior.coords)[index:index+2]
        theta=math.atan2(q[1]-p[1],q[0]-p[0])
        face=Mesh()
        for centre,width,z,top,kind in holes:
            l,r=centre-width/2,centre+width/2
            glass=kind=='window'
            if lod:
                face.poly([(l,0,z),(r,0,z),(r,0,top),(l,0,top)],"glass" if glass else "metal_panel","#465a61" if glass else "#656860")
                continue
            face.box(l,r,.135,.18,z,top,'glass' if glass else 'metal_panel',
                     '#475c62' if glass else '#62695e' if kind=='door' else '#989894')
            for t in (l,r):
                face.box(t-.05,t+.05,-.061,.14,z,top,'paint',trim)
            face.box(l-.08,r+.08,-.08,.14,top,top+.095,'paint',trim)
            face.box(l-.085,r+.085,-.14,.14,z-.075,z,'stone','#b4aea0')
            if glass:
                for h in (.25,.5,.75):
                    level=z+(top-z)*h
                    face.box(l,r,.09,.135,level-.018,level+.018,'paint',trim)
                face.box(centre-.02,centre+.02,.08,.136,z,top,'paint',trim)
            elif kind=='door':
                face.box(l+.15,r-.15,.1,.13,top-.91,top-.16,'glass','#38484f')
                face.box(r-.19,r-.14,-.04,.13,z+.89,z+1.14,'metal','#a89772')
                face.box(l-.19,r+.19,-.53,.04,z-.2,z-.076,'concrete','#938c83')
            else:
                for h in np.arange(z+.37,top-.1,.39):
                    face.box(l,r,.09,.135,h,h+.026,'metal','#5b5e59')
                for t in np.linspace(l+.46,r-.46,4):
                    face.box(t-.26,t+.26,.072,.127,top-.94,top-.61,'glass','#3c5057')
        m.add(face,at=(*p,0),yaw=theta)
def windows(*centres):
    return [(x,1.03,.88,2.27,'window') for x in centres]

def door(x):
    return (x,1.02,.13,2.27,'door')

def overhead(x):
    return (x,3.22,.06,3.33,'overhead')

def build(b,lod,m,pieces):
    a=Mesh()
    def roof(x,X,y,Y,h):
        return x,X,y,Y,h,'roof_asphalt','#615d58'
    planes=[
        roof(-20,-4.47,-15,3.33,lambda x,y:7.73+.736*(y-3.33)),
        roof(-20,-11.4,3.33,15,lambda x,y:7.73-.74*(y-3.33)),
        roof(-11.4,-4.47,3.33,5.4,lambda x,y:7.73-.62*(y-3.33)),
        roof(-4.47,1.68,-15,3.64,lambda x,y:4.28+.71*(y-3.64)),
        roof(-4.47,1.68,3.64,5.4,lambda x,y:6.82+.72*(y-5.4)),
        roof(-11.4,1.68,5.4,7.55,lambda x,y:6.82-.31*(y-5.4)),
        roof(-11.4,1.68,7.55,15,lambda x,y:5.14-.65*(y-7.55)),
        roof(1.68,5.62,-15,6.12,lambda x,y:6.01+.84*(y-6.12)),
        roof(1.68,5.62,6.12,15,lambda x,y:6.01-.68*(y-6.12)),
        roof(5.62,8.31,-15,15,lambda x,y:2.76-.04*y),
        roof(8.31,20,-15,-3.27,lambda x,y:5.13+.57*(y+3.27)),
        roof(8.31,20,-3.27,15,lambda x,y:5.13-.61*(y+3.27))]
    envelope(b,a,-.37034,planes,'clapboard','#bdbab0',{
        0: windows(1.65,6.76)+[door(4.2),(4.3,1.2,3.8,5.19,'window')],
        1: windows(1.3,3.51),3: windows(1,3.22),5: windows(1.9),
        7: windows(1.45,6.1,8.18)+[door(3.77)],9: [door(2.)],
        10: [(4.23,4.64,.05,2.29,'overhead')],11: windows(1.95,5.5),12: windows(2,6.25),13: windows(3.28),
        16: windows(1.62,4.67,7.49),18: windows(1.9,4.6,8.22,11.17)
    },lod,'#ede7d8')
    if not lod:
        # Shallow front hood and the pair of short steps at the west entry.
        a.box(-17.15,-16.22,2.56,4.21,2.5,2.62,'roof_seam','#6c6862')
        a.box(-17.29,-16.72,2.6,4.13,-.23,-.06,'concrete','#938b7e')
        for y in (2.67,4.09):
            a.box(-17.05,-16.96,y-.045,y+.045,-.07,2.51,'paint','#e5e2d6')
        for x,y,z in [(-15.78,7.67,4.4),(-11.3,-2.18,3.62),(-3.1,9.96,3.55),(9.42,-7.6,2.62),(16.06,1.46,2.21)]:
            a.tube((x,y,-.17),(x,y,z),.055,slot='metal',color='#ccc7b9')
        for x in (-9.8,-7.37,-5.02,-2.54,.1):
            a.box(x-.4,x+.4,7.55,7.61,5.26,6,'glass','#52676b')
            for dx in (-.41,0,.41):
                a.box(x+dx-.025,x+dx+.025,7.6,7.65,5.23,6.04,'paint','#e9e4db')
    m.add(a,yaw=-.37034)
