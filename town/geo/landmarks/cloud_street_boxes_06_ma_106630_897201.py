"""Center Court institutional block

MEASURED 2024 returns along the long ridge and lower rear ell.
FOUND https://www.openstreetmap.org/#map=19/42.319723/-72.632723 community use.
INFERRED three main storeys. MADE UP all elevations and finishes.
"""
import math
import numpy as np
import shapely as s
from mesh import Mesh


NAME = 'cloud_street_boxes_06_ma_106630_897201'
IDS = ['ma-106630_897201']
ANGLE, EAVE = -14.87, .32
SIDING, WALL, TRIM, DOOR, ROOF, TILE = ('brick', '#884f3e', '#d3c5ac', '#384f4a', 'roof_slate', '#726f63')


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

    # Cross ridge over the wider middle hall.
    def cross(bounds,x,y,z,sx,sy):
        """Equal ridge heights. Four valleys meet at the ridge crossing."""
        x0,y0,x1,y1=bounds
        reach=80
        for sign in (-1,1):
            wing=s.Polygon([(x,y),(x+reach/sx,y+sign*reach/sy),(x-reach/sx,y+sign*reach/sy)])
            patch=s.box(*bounds).intersection(wing)
            roof(patch,(z+sign*sx*x,-sign*sx,0),(z-sign*sx*x,sign*sx,0))
            wing=s.Polygon([(x,y),(x+sign*reach/sx,y+reach/sy),(x+sign*reach/sx,y-reach/sy)])
            roof(s.box(*bounds).intersection(wing),(z+sy*y,0,-sy),(z-sy*y,0,sy))
    cross((-20,-30,20,11.34),-.94,3.62,14.58,.51,.565)
    gable((-20,11.34,20,30),8.65,"x",2.7,.51)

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

        if edge==8:
            opening(L/2,1.26,.1,2.12,'door',TRIM,.36)
            for x in (L/2-1.09,L/2+1.09):
                opening(x,.69,.39,1.84,'light')
            opening(L/2,3.05,2.39,.65,'light')
            B(L/2-2,L/2+2,-.97,0,3.19,3.35,'stone',TRIM)
            opening(L/2,1.04,11.45,1.4)
        if L>2.3:
            count=round(L/2.86)
            for j in range(count):
                x=L*(j+.5)/count
                for row in range(2 if edge in (0,1,13) else 3):
                    if edge==8 and row==0 and abs(x-L/2)<2.5:
                        continue
                    if row==0 and j==count//2 and edge in (0,7):
                        opening(x,1.14,.1,2.12,'door')
                    else:
                        opening(x,1.47 if edge==8 else 1.17,.84+3.54*row,1.93)
            if not lod:
                for z in (3.32,6.83):
                    if skin.covers(s.box(.01,z,L-.01,z+.1)):
                        openings.append(s.box(0,z,L,z+.1))
                        wall.poly([(0,0,z),(L,0,z),(L,0,z+.1),(0,0,z+.1)],'stone',TRIM)
        for tri in triangles(skin.difference(s.union_all(openings)).simplify(.002)):
            wall.poly([(x,0,z) for x,z in tri],material,colour)
        shell.add(wall,(*start,0),math.atan2(vec[1],vec[0]))
    # West mechanical well and paired small dormers.
    shell.box(-6.9,-4.2,-6,-3.5,11.5,14.97,'metal_panel','#645f56')
    shell.box(-6.65,-4.48,-5.76,-3.75,14.97,15.16,'metal','#383632')
    for x in (-7.55,3.1):
        for y in (-15.45,-6):
            if x<0 and y>-8:
                continue
            shell.box(x,x+2.35,y-1.3,y+1.3,11.25,13.11,SIDING,WALL)
            shell.box(x-.12,x+2.47,y-1.42,y+1.42,13.11,13.27,ROOF,TILE)
            side=x-.025 if x<0 else x+2.36
            shell.box(side,side+.015,y-.72,y+.72,11.92,12.91,'glass','#3a4651')
    m.add(shell,yaw=angle)
