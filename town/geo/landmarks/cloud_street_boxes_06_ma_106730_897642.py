"""Edwards Square hipped house

MEASURED compact hip over two storeys and a low western strip in 2024.
FOUND https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer separate hip south of a small outbuilding.
INFERRED enclosed porch. MADE UP teal siding, copper-coloured entry and paired upper sash.
"""
import math
import numpy as np
import shapely as s
from mesh import Mesh


NAME = 'cloud_street_boxes_06_ma_106730_897642'
IDS = ['ma-106730_897642']
ANGLE, EAVE = 15.59, .37
SIDING, WALL, TRIM, DOOR, ROOF, TILE = ('clapboard', '#537876', '#ece2cb', '#9b502d', 'roof_asphalt', '#696c65')


def build(b,lod,m,pieces):
    angle=math.radians(ANGLE)
    c,t=math.cos(angle),math.sin(angle)
    ring=np.array(b['ring'])@np.array([[c,-t],[t,c]])
    plan=s.Polygon(ring)
    shell=Mesh()
    faces=[]

    def roof(bounds,*planes):
        """Clip a flat, gable or hip to the wing. Planes are z = h + ax + by."""
        patch=plan.buffer(EAVE,join_style=2).intersection(bounds if hasattr(bounds,"area") else s.box(*bounds))
        for h,a,d in planes:
            part=patch
            for H,A,D in planes:
                # Keep the lower side of each pairwise intersection line.
                v=np.array([a-A,d-D])
                if not v.any():
                    continue
                p=v*(H-h)/(v@v)
                normal=v*150/np.linalg.norm(v)
                along=np.array([-normal[1],normal[0]])
                part=part.intersection(s.Polygon([p-along,p+along,p+along-normal,p-along-normal]))
            for poly in s.get_parts(part):
                if poly.area>1e-6:
                    faces.append((s.orient_polygons(poly),lambda x,y,h=h,a=a,d=d:h+a*x+d*y))

    def gable(bounds,z,axis,center,slope):
        a,d=(slope,0) if axis=='x' else (0,slope)
        roof(bounds,(z-center*slope,a,d),(z+center*slope,-a,-d))

    roof((-15,-15,-3.78,15),(4.64,.24,0))
    roof((-3.78,-15,15,15),(9.91,.93,0),(11.64,-.93,0),(11.06,0,1.02),(10.15,0,-.99))

    def triangles(poly):
        for tri in s.get_parts(s.constrained_delaunay_triangles(poly)):
            yield list(s.orient_polygons(tri).exterior.coords)[:3]

    for poly,height in faces:
        for tri in triangles(poly):
            shell.poly([(x,y,height(x,y)) for x,y in tri],ROOF,TILE)
            if EAVE:
                shell.poly([(x,y,height(x,y)-.14) for x,y in tri[::-1]],'paint',TRIM)
        for p,q in zip(poly.exterior.coords, list(poly.exterior.coords)[1:]):
            if plan.buffer(EAVE,join_style=2).boundary.distance(s.Point(np.mean([p,q],axis=0)))>.0001:
                continue
            shell.poly([(*p,height(*p)-.14),(*q,height(*q)-.14),(*q,height(*q)),(*p,height(*p))],'paint',TRIM)

    # At changes in level close only the exposed vertical portion.
    for i,(poly,h) in enumerate(faces):
        for other,k in faces[:i]:
            for line in s.get_parts(poly.boundary.intersection(other.boundary).intersection(plan)):
                if line.length<.001:
                    continue
                for p,q in zip(line.coords,list(line.coords)[1:]):
                    u,v=h(*p)-k(*p),h(*q)-k(*q)
                    cuts=[p,q]
                    if u*v<0:
                        cuts.insert(1,tuple(np.array(p)+(np.array(q)-p)*u/(u-v)))
                    for a,bp in zip(cuts,cuts[1:]):
                        mid=(np.array(a)+bp)/2
                        high,low=(h,k) if h(*mid)>k(*mid) else (k,h)
                        if high(*mid)-low(*mid)<.002:
                            continue
                        delta=np.array(bp)-a
                        left=mid+np.array([-delta[1],delta[0]])*.00001
                        if poly.contains(s.Point(left))!=(high is h):
                            a,bp=bp,a
                        shell.poly([(*a,low(*a)-.015),(*bp,low(*bp)-.015),(*bp,high(*bp)),(*a,high(*a))],SIDING,WALL)

    for edge,(start,end) in enumerate(zip(ring,np.roll(ring,-1,axis=0))):
        L=np.linalg.norm(end-start)
        vec=(end-start)/L
        wall=Mesh()
        B=wall.box
        # Intersect eave and ridge lines with this particular surveyed edge.
        line=s.LineString([start,end])
        strips=[]
        for poly,h in faces:
            for segment in s.get_parts(line.intersection(poly.buffer(.000001))):
                if segment.length<.0001:
                    continue
                p,q=segment.coords[0],segment.coords[-1]
                x,y=line.project(s.Point(p)),line.project(s.Point(q))
                strips.append(s.Polygon([(x,-1.2),(y,-1.2),(y,h(*q)-.13),(x,h(*p)-.13)]))
        skin=s.union_all(strips)
        openings=[]
        material,colour=SIDING,WALL
        def opening(x,w,z,H,kind='sash',trim=TRIM,depth=.17):
            left,right=x-w/2,x+w/2
            top=z+H
            if not skin.buffer(.001).covers(s.box(left,z,right,top)):
                return
            openings.append(s.box(left,z,right,top))
            if lod:
                depth=0
            door=kind=='door'
            glass=['#394851','#30404a','#43505a'][(edge+int(x*3+z))%3]
            wall.poly([(left,depth,z),(right,depth,z),(right,depth,top),(left,depth,top)],'wood' if door else 'glass',DOOR if door else glass)
            if lod:
                return
            for a,bx in [(left,right),(right,left)]:
                wall.poly([(a,0,z),(a,depth,z),(a,depth,top),(a,0,top)][::1 if a==left else -1],'paint',trim)
            for at,direction in ([] if lod else [(z,1),(top,-1)]):
                wall.poly([(left,0,at),(right,0,at),(right,depth,at),(left,depth,at)][::direction],'paint',trim)
            if lod:
                return
            for a in [left+.04,right-.04]:
                B(a-.04,a+.04,.01,depth-.01,z,top,'paint',trim)
            B(left+.08,right-.08,.012,depth-.015,top-.1,top,'paint',trim)
            B(left-.07,right+.07,-.09,0,z-.085,z,'stone',trim)
            if door:
                B(left+.15,right-.15,depth-.04,depth-.02,z+.86,top-.21,'glass',glass)
                B(right-.16,right-.12,depth-.12,depth-.05,z+.91,z+1.2,'metal','#bf9862')
                B(left+.15,left+.42,depth-.09,depth-.01,top-.18,top-.11,'metal','#626362')
                for a in (left+.16,x+.045):
                    B(a,a+w*.5-.205,depth-.026,depth-.01,z+.15,z+.69,'wood',DOOR)
            else:
                for j in range(1,max(1,round(w/.88))+1):
                    a=left+j*w/(max(1,round(w/.88))+1)
                    B(a-.021,a+.021,depth-.075,depth-.01,z,top-.1,'paint',trim)
                for ratio in ([.49,.76] if kind=='sash' else [.73]):
                    a=z+H*ratio
                    B(left+.08,right-.08,depth-.085,depth-.008,a-.027,a+.027,'paint',trim)

        def entrance(x,style):
            opening(x,1.12,.10,2.12,'door',TRIM,.26)
            B(x-.86,x+.86,-1.13,-.10,0,.095,'stone','#aaa295')
            if not style:
                return
            B(x-1.13,x+1.13,-1.24,0,2.58,2.76,'paint',TRIM)
            B(x-1.17,x+1.17,-1.29,0,2.76,2.83,'roof_seam',DOOR)
            if style==2:
                for a in (x-.77,x+.77):
                    B(a-.085,a+.085,-1.08,-.91,.41,2.58,'wood',TRIM)
                    B(a-.13,a+.13,-1.125,-.865,.095,.41,'stone','#9b9285')
                    B(a-.12,a+.12,-1.115,-.875,2.38,2.53,'paint',TRIM)
            if not lod:
                for a in (x-.41,x+.41):
                    B(a-.1,a+.1,-.89,-.7,2.525,2.58,'lit_glass','#fce4ab')
        if edge==4:
            material,colour='wall_shingle','#a19170'
            entrance(L*.72,0)
            for x in (1.01,2.35,3.69,L-.69):
                opening(x,1.14,.81,1.87)
        elif edge in (0,1,5):
            for j in range(3):
                x=(j+.5)*L/3
                if edge==0 and j==1:
                    opening(x,1.16,.08,2.11,'door')
                elif edge!=5 or j>0:
                    opening(x,1.21,.83,1.54)
                if edge!=5 or j>0:
                    opening(x,1.13,3.86,1.55,'light')
            if edge==5:
                opening(2.24,.89,.92,1.35)
                opening(2.24,.89,3.99,1.35)
        for tri in triangles(skin.difference(s.union_all(openings)).simplify(.002)):
            wall.poly([(x,0,z) for x,z in tri],material,colour)
        shell.add(wall,(*start,0),math.atan2(vec[1],vec[0]))
    for y in (-2.28,-.81,1.16,2.63):
        shell.box(-3.86,-3.78,y-.59,y+.59,3.81,5.54,'paint',TRIM)
        shell.box(-3.88,-3.86,y-.49,y+.49,3.9,5.43,'glass','#354550')
        if not lod:
            shell.box(-3.93,-3.88,y-.49,y+.49,4.61,4.68,'wood',TRIM)
            shell.box(-3.91,-3.88,y-.032,y+.032,3.9,5.43,'paint',TRIM)
            shell.box(-3.99,-3.77,y-.64,y+.64,3.72,3.81,'stone',TRIM)
    # Continue the west hip over the projecting sunroom.
    rim=[(-4.14,-4.4),(-3.78,-4.4),(-3.78,3.68),(-4.14,4.02)]
    for dz in (0,-.14):
        shell.poly([(x,y,9.91+.93*x+dz) for x,y in (rim if not dz else rim[::-1])],ROOF if not dz else 'paint',TILE if not dz else TRIM)
    for a,bp in zip(rim,rim[1:]+rim[:1]):
        if a[0]==bp[0]==-3.78:
            continue
        shell.poly([(*p,9.91+.93*p[0]+dz) for p,dz in [(a,-.14),(bp,-.14),(bp,0),(a,0)]],'paint',TRIM)
    m.add(shell,yaw=angle)
