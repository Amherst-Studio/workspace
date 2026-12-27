"""Linked farmstead ranges, Whately.
MEASURED  South gable 8.93 m with lower west lean-to, link 4.7 m and shallow north pitch 5.7 m.
FOUND  Pale north roof, darker southern range with a bright strip, western apron.
https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/orthos2023/MapServer
INFERRED  Vehicle access from the west, service door in the link.
MADE UP  Cladding, windows, door styles and hardware.
"""
import math
import numpy as np
import shapely as sh
from shapely.ops import polygonize
from mesh import Mesh

NAME='na312_213'
IDS=['na312-213']


def aperture(m, x, width, bottom, top, style, trim, lod):
    """Finish a wall cut in local coordinates, street toward negative Y."""
    a,b=x-width/2,x+width/2
    garage=style=='bay'
    door=style=='door'
    material='metal_panel' if garage else 'glass'
    color='#80796b' if garage else '#364c56'
    if lod:
        m.poly([(a,0,bottom),(b,0,bottom),(b,0,top),(a,0,top)],material,color)
        return
    m.poly([(a,.16,bottom),(b,.16,bottom),(b,.16,top),(a,.16,top)],material,color)
    for u,v in [(a-.065,a+.045),(b-.045,b+.065)]:
        m.box(u,v,-.06,.18,bottom,top,'paint',trim,skip='b')
    m.box(a-.077,b+.077,-.079,.18,top-.05,top+.08,'paint',trim,skip='b')
    m.box(a-.084,b+.084,-.14,.18,bottom-.065,bottom+.04,'concrete','#b7ad95',skip='b')
    if lod:
        return
    if garage:
        for h in np.arange(bottom+.5,top-.1,.5):
            m.box(a+.04,b-.04,.115,.165,h,h+.04,'metal','#544f46')
        for u in np.linspace(a+.48,b-.48,4):
            m.box(u-.31,u+.31,.088,.145,bottom+2.11,bottom+2.41,'glass','#354651')
        return
    for k in range(1,math.ceil(width/1.12)):
        u=a+k*width/math.ceil(width/1.12)
        m.box(u-.032,u+.032,.026,.17,bottom+.03,top-.035,'paint',trim,skip='b')
    mid=bottom+(top-bottom)*(.32 if door else .52)
    m.box(a+.03,b-.03,.062,.175,mid-.026,mid+.026,'metal',trim,skip='b')
    if door:
        m.box(a+.034,b-.034,.053,.17,bottom+.035,mid-.03,'metal',trim)
        m.box(a-.12,b+.12,-.39,.03,bottom-.21,bottom-.04,'concrete','#8c887e')
        for u in ([x-.11,x+.11] if width>1.4 else [b-.17]):
            m.tube((u,-.047,bottom+.88),(u,-.047,bottom+1.26),.022,n=6,slot='metal',color='#c9c7b9')
            for h in (.9,1.24):
                m.box(u-.018,u+.018,-.06,.17,h+bottom,h+bottom+.03,'metal','#857e72')
        m.box(a+.08,a+.32,.01,.14,top-.17,top-.06,'metal','#565553')
        m.box(x-.16,x+.16,-.22,.01,top+.19,top+.31,'metal','#494842')
        m.box(x-.14,x+.14,-.19,-.04,top+.14,top+.2,'lit_glass','#ded5ae')


def planar_shell(m, ring, cuts, plane, walls, openings, trim, lod):
    """Node the surveyed ridges and valleys, then close the exposed faces."""
    outline=sh.Polygon(ring)
    edges=sh.union_all([outline.boundary]+[sh.LineString(q) for q in cuts])
    seams={}
    profiles=[[] for p in ring]
    for patch in polygonize(edges):
        point=patch.representative_point()
        if not outline.contains(point):
            continue
        a,b,c,mat,col=plane(point.x,point.y)
        def height(p):
            return a*p[0]+b*p[1]+c
        poly=sh.orient_polygons(patch)
        for tri in sh.constrained_delaunay_triangles(poly).geoms:
            m.poly([(*p,height(p)) for p in list(sh.orient_polygons(tri).exterior.coords)[:-1]],mat,col)
        pts=list(poly.exterior.coords)
        for p,q in zip(pts,pts[1:]):
            h,k=height(p),height(q)
            if (q,p) in seams:
                t,s=seams.pop((q,p))
                if max(abs(s-h),abs(t-k))<.001:
                    continue
                if (s-h)*(t-k)<0:
                    f=(h-s)/(h-s-k+t)
                    r=tuple(np.array(p)*(1-f)+np.array(q)*f)+(h+f*(k-h),)
                    m.poly([(*p,s),r,(*p,h)],*walls[0])
                    m.poly([r,(*q,t),(*q,k)],*walls[0])
                else:
                    m.poly([(*p,s),(*q,t),(*q,k),(*p,h)],*walls[0])
            else:
                seams[p,q]=h,k
    for (p,q),(h,k) in seams.items():
        i=min(range(len(ring)),key=lambda j:sh.LineString([ring[j],ring[(j+1)%len(ring)]]).distance(sh.Point(np.mean([p,q],axis=0))))
        u=ring[i]
        profiles[i].append((math.dist(p,u),h,math.dist(q,u),k))
    for i,o in enumerate(ring):
        delta=ring[(i+1)%len(ring)]-o
        length=np.linalg.norm(delta)
        parts=sorted(profiles[i])
        assert parts and abs(sum(e-s for s,_,e,_ in parts)-length)<.01
        profile=[(0,-1.2),(length,-1.2)]
        w=Mesh()
        for s,h,e,k in reversed(parts):
            profile.extend([(e,k),(s,h)])
            if not lod:
                w.tube((s,-.04,h-.066),(e,-.04,k-.066),.082,n=4,slot='metal',color=trim,caps=False)
        wall=sh.Polygon(profile).buffer(0)
        for args in openings.get(i,[]):
            x,width,bottom,top,style=args
            hole=sh.box(x-width/2,bottom,x+width/2,top)
            assert wall.contains(hole),(i,args)
            wall=wall.difference(hole)
            aperture(w,*args,trim,lod)
        for t in sh.constrained_delaunay_triangles(wall).geoms:
            w.poly([(x,0,z) for x,z in list(sh.orient_polygons(t).exterior.coords)[:-1]],*walls[i%len(walls)])
        m.add(w,(*o,0),math.atan2(delta[1],delta[0]))


def build(b,lod,m,pieces):
    a=.342
    rot=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]])
    ring=np.round((np.array(b['ring'])+[-.12,.46])@rot*20)/20
    cuts=[((-20,y),(20,y)) for y in (-4.45,3,9.65)]
    cuts.extend([((x,-22),(x,3)) for x in (-3.53,.71)])
    def plane(x,y):
        if y>3:
            slope=.081 if y<9.65 else -.081
            return 0,slope,5.71-9.65*slope,'roof_seam','#dedbd1'
        if y>-4.45:
            s=.417 if x<.71 else -.417
            return s,0,4.72-s*.71,'roof_asphalt','#615d58'
        if x< -3.53:
            return .39,0,5.53,'roof_seam','#a69f90'
        s=.622 if x<.71 else -.63
        return s,0,8.93-s*.71,'roof_asphalt','#56504b'
    windows=lambda *xs:[(x,1.06,.89,2.27,'sash') for x in xs]
    openings={0:[(3.4,4.1,.09,4.25,'bay'),(9,3.65,.09,4.05,'bay')],
              2:[(3,1,.13,2.23,'door')]+windows(5.7),
              4:windows(2,4.55,9.4)+[(7,1,.12,2.22,'door')],
              5:windows(1.45,4.7,8,10.25)+[(u,1.06,3.96,5.39,'sash') for u in (4.9,7.05,9.3)],
              6:windows(2.1,6,10.7)+[(u,.98,3.93,5.33,'sash') for u in (2,6,10.6)],
              8:windows(2.5,5.7),9:[(3.6,1,.09,2.19,'door')],
              10:[(4,1.2,2.85,3.68,'sash'),(9,1.2,2.85,3.68,'sash')],
              11:[(3.2,1,.14,2.24,'door')]+windows(10.4,13.7)}
    shell=Mesh()
    planar_shell(shell,ring,cuts,plane,[('clapboard','#96826c'),('clapboard','#90806f')],openings,'#ddd6bf',lod)
    if not lod:
        for x,y in [(-5.9,14.9),(12.55,4.4),(-6.43,-16.8),(5.15,-5.3)]:
            h=5.1 if y>0 else (3 if x<0 else 5.85)
            shell.tube((x-.12,y,.2),(x-.12,y,h),.058,n=7,slot='metal',color='#80766a')
    m.add(shell,(.12,-.46,0),a)
