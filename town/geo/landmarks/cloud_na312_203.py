"""Sunderland. Three offset ridges, lower lean-to and northern dormer. See the matching research note for evidence and inference."""
NAME = "cloud_na312_203"
IDS = ["na312-203"]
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
    def roof(x,X,y,Y,h,tint='#504e4a'):
        return x,X,y,Y,h,'roof_asphalt',tint
    planes=[
        roof(-20,-14.45,-9,9,lambda x,y:3.15+.26*(x+14.45)),
        roof(-14.45,-3.56,-9,1.55,lambda x,y:6.63+.65*(y-1.55),'#c1c2bd'),
        roof(-14.45,-3.56,1.55,9,lambda x,y:6.63-.7*(y-1.55),'#c1c2bd'),
        roof(-3.56,3.65,-9,-1.13,lambda x,y:3.59+.21*(y+1.13)),
        roof(-3.56,3.65,-1.13,1.94,lambda x,y:5.97+.775*(y-1.94)),
        roof(-3.56,3.65,1.94,9,lambda x,y:5.97-.94*(y-1.94)),
        roof(3.65,20,-9,-.87,lambda x,y:8.66+.94*(y+.87)),
        roof(3.65,20,-.87,9,lambda x,y:8.66-.92*(y+.87))]
    envelope(b,a,-.26684,planes,'clapboard','#bcafa1',{
        0: windows(1.07), 2: windows(1.4,4.6,7.4),
        4: windows(2.1,5.2,8.35,13.1,16.2,19.3),
        5: windows(1.8,5.4), 6: windows(2.1,8.6)+[door(5.5)],
        8: windows(2.2,6.8,12.4,15.6,19.9)+[door(9.73)],
        9: windows(1.16,4.18)+[(2.68,.91,3.67,4.95,'window')]
    },lod,'#ece3ce')
    # North cross gable at the break in the dark roof.
    a.box(6.82,9.14,1.28,3.48,4.64,6.05,'clapboard','#bcafa1')
    gable=Mesh()
    gable.extrude([(-1.29,6.02),(0,7.48),(1.29,6.02)],0,2.97,'roof_asphalt','#524f4d')
    a.add(gable,at=(7.98,.66,0),yaw=math.pi/2)
    if not lod:
        a.box(7.52,8.45,3.48,3.53,4.99,5.88,'glass','#425a5e')
        for x in (7.49,7.98,8.47):
            a.box(x-.035,x+.035,3.51,3.6,4.96,5.93,'paint','#e5dfcf')
        for x,y,z in [(-15.93,-2.83,2.51),(-4.96,-4.62,2.78),(14.33,3.56,4.55),(16.54,-4.61,5.15)]:
            a.tube((x,y,-.21),(x,y,z),.061,slot='metal',color='#ada89b')
        a.box(3.61,5.32,-5.16,-4.43,2.5,2.61,'metal','#777975')
        for x in (3.77,5.16):
            a.box(x-.045,x+.045,-5.09,-5,.02,2.5,'paint','#ddd9cc')
    m.add(a,yaw=-.26684)
