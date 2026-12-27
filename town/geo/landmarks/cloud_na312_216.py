"""Whately. Broad shallow double pitch with two transverse production halls. See the matching research note for evidence and inference."""
NAME = "cloud_na312_216"
IDS = ["na312-216"]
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
    planes=[]
    for x,X,y in [(-60,1.2,-40),(1.2,18.8,5.7)]:
        if y<0:planes.append((x,X,y,-7,lambda x,y:9.37+.02*(y+7),'roof_membrane','#454548'))
        planes.append((x,X,max(y,-7),40,lambda x,y:9.37-.021*(y+7),'roof_membrane','#454548'))
    def sheet(x,X,y,Y,h):
        planes.append((x,X,y,Y,h,'roof_seam','#b4b3ae'))
    sheet(1.2,22.47,-40,1.84,lambda x,y:9.5+.405*(x-22.47))
    sheet(22.47,35.15,-40,1.84,lambda x,y:9.5-.405*(x-22.47))
    sheet(35.15,55,-40,1.84,lambda x,y:4.36-.066*(x-35.15))
    sheet(1.2,18.8,1.84,5.7,lambda x,y:5.27+.12*y)
    sheet(18.8,28,1.84,6.2,lambda x,y:5.76+.16*(x-28))
    sheet(28,36,1.84,6.2,lambda x,y:5.76-.18*(x-28))
    sheet(36,55,1.84,6.2,lambda x,y:4.31-.035*(x-36))
    sheet(18.8,35.55,6.2,40,lambda x,y:9.59+.403*(x-35.55))
    sheet(35.55,55,6.2,40,lambda x,y:9.59-.4*(x-35.55))
    envelope(b,a,-1.53209,planes,'metal_panel','#b1ada0',{
        0:[door(2.6)],1:[door(7.42),door(44)],
        2:[door(9),door(42)],3:[door(14),door(43)],
        4:[door(6.6)],11:[door(3.45)],13:[door(4.3)],
        15:[overhead(6.1)],16:[overhead(6.3),overhead(11.6),door(19.1)],
        17:[door(5.6)],18:windows(2.4,5.2,8.1,11.2),
        20:windows(3.2,6.6,10,13.4,16.2),21:[door(6),door(23.3)],
        22:[door(4.7)],25:[overhead(4.8),overhead(9.45),overhead(14.13)]
    },lod,'#555958')
    # Plant and loading court
    # Centroids of isolated returns above the membrane, including the west plant.
    equipment=[(-46.1,-6.8,10.4),(-40.5,8.6,10.1),(-36.6,-25.4,10.1),
               (-25.8,-20.6,10.9),(-28.6,8.9,10.1),(-21,-25.1,10.1),
               (-21,-1.5,10.3),(-19.2,8.9,10.1),(-13,-24,11.3),
               (-12,.1,10.1),(-8.7,9.4,10.1),(-7.5,-24.9,10.4),
               (-5.7,1.7,10.2),(-3.3,-4.3,10.3),(-2.7,13.3,10)]
    for x,y,z in equipment:
        if lod and x!=-25.8:continue
        u,v=(3.65,1.3) if x==-25.8 else (.82,.69)
        base=9.37-.021*abs(y+7)
        a.box(x-u,x+u,y-v,y+v,base-.11,z-.08,'metal_panel','#a1a095')
        a.box(x-u-.04,x+u+.04,y-v-.04,y+v+.04,z-.08,z,'metal','#cacac4')
        if not lod:
            for j in range(4):
                h=base+.08+j*.093
                a.box(x-u+.13,x+u-.13,y-v-.04,y-v,h,h+.043,'metal','#494e4d')
    if not lod:
        for x in (3.9,8.55,13.2):
            for side in (-1,1):
                t=x+side*1.71
                a.box(t-.11,t+.11,27.7,28.13,.12,3.59,'paint','#333633')
                a.box(t-.14,t+.14,27.75,28.27,.05,.52,'paint','#262a29')
            a.box(x-1.85,x+1.85,27.71,28.15,3.4,3.74,'metal','#484f51')
            a.box(x-.48,x+.48,27.74,27.94,4.05,4.21,'paint','#dcd7bb')
        for y in (-24,-8,8,20):
            a.box(-50.27,-50.06,y-.08,y+.08,-.31,8.55,'metal','#626665')
        for x in (-46,-31,-16,-1):
            a.box(x-.105,x+.105,-27.45,-27.19,-.26,8.96,'metal','#777972')
        # Long standing seams run downhill on each high gable.
        for ridge,start,stop in ((22.47,-24,1),(35.55,7,31)):
            for y in range(start,stop,2):
                for side in (-1,1):
                    peak=9.5 if ridge<30 else 9.59
                    slope=(.405 if ridge<30 else (.403 if side<0 else .4))
                    a.tube((ridge,y,peak),(ridge+side*12.36,y,peak-slope*12.36),
                           .037,n=5,slot='metal',color='#969b98')
    m.add(a,yaw=-1.53209)
