"""Edwards Square gable house

MEASURED tall ridge, projecting front entry, dormer and shallow rear addition.
FOUND https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer longitudinal gable.
INFERRED lane entrance and two storeys. MADE UP cream siding, trim and sash rhythm.
"""
import math
import numpy as np
import shapely as s
from mesh import Mesh


NAME = 'cloud_street_boxes_06_ma_106739_897616'
IDS = ['ma-106739_897616']
ANGLE, EAVE = 15.37, .35
SIDING, WALL, TRIM, DOOR, ROOF, TILE = ('clapboard', '#dfcc95', '#f3e6cd', '#385442', 'roof_slate', '#707375')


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

    gable((-5.37,-15,2.87,3.26),10.23,'y',-1.27,.982)
    roof((-15,-15,-5.37,15),(5.71,.31,0))
    roof((2.87,-15,15,3.26),(7.48,-.19,0))
    roof((-5.37,3.26,15,15),(7.98,0,-.56))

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
        if edge==5:
            entrance(L*.5,0)
            for x in (.71,L-.71):
                opening(x,1,.81,1.87,'light')
        if edge in (2,8,11):
            count=3 if edge!=11 else 4
            for j in range(count):
                x=(j+.5)*L/count
                for row in range(2):
                    if edge==11 and j==2 and row==0:
                        opening(x,1.05,.1,2.12,'door')
                    else:
                        opening(x,1.16,.85+row*2.98,1.76)
        if edge in (0,10):
            colour='#aeab83'
            opening(L/2,1.44,.93,1.45)
            opening(L/2,1.26,3.54,1.51)
        if edge in (3,7):
            opening(L/2,.81,1.18,1.22)
        for tri in triangles(skin.difference(s.union_all(openings)).simplify(.002)):
            wall.poly([(x,0,z) for x,z in tri],material,colour)
        shell.add(wall,(*start,0),math.atan2(vec[1],vec[0]))
    # Upper sash above the projection.
    for y,z in [(-3.12,4.32),(.69,4.32),(-1.22,7.02)]:
        shell.box(-5.46,-5.37,y-.61,y+.61,z,z+1.62,'wood',TRIM)
        shell.box(-5.49,-5.46,y-.5,y+.5,z+.12,z+1.49,'glass','#40505a')
        shell.box(-5.54,-5.49,y-.5,y+.5,z+.75,z+.81,'paint',TRIM)
        shell.box(-5.53,-5.49,y-.025,y+.025,z+.12,z+1.49,'paint',TRIM)
    # Narrow south dormer.
    shell.box(-1.18,.76,-4.85,-2.63,6.29,7.94,SIDING,WALL)
    shell.poly([(-1.18,-4.85,7.94),(.76,-4.85,7.94),(-.21,-4.85,8.66)],SIDING,WALL)
    for x in (-1.3,.88):
        f=[(x,-5.17,7.91),(-.21,-5.17,8.7),(-.21,-2.56,8.7),(x,-2.56,7.91)]
        shell.poly(f if x<0 else f[::-1],ROOF,TILE)
    shell.box(-.72,.3,-4.9,-4.85,6.58,7.8,'paint',TRIM)
    shell.box(-.63,.21,-4.92,-4.9,6.68,7.7,'glass','#485764')
    m.add(shell,yaw=angle)
