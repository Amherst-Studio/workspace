"""Park Avenue twin-gabled house

MEASURED two parallel ridges and a high transverse roof above lower projections.
FOUND https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer dark roofs beside lane.
INFERRED two upper wings. MADE UP blue siding, cream frames and entrance.
"""
import math
import numpy as np
import shapely as s
from mesh import Mesh


NAME = 'cloud_street_boxes_06_ma_106573_897497'
IDS = ['ma-106573_897497']
ANGLE, EAVE = 9.28, .36
SIDING, WALL, TRIM, DOOR, ROOF, TILE = ('clapboard', '#7b93a1', '#ede0c7', '#842f27', 'roof_asphalt', '#61605b')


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
    roof((-15,-15,-7.13,15),(6.58,.38,0))
    roof((-7.13,-2.31,-4.31,15),(12.005,.79,0))
    cross((-4.31,-2.31,1.17,15),-4.31,1.01,8.6,.78,.73)
    roof((-7.13,-15,1.17,-2.31),(4.82,0,.262))
    cross((1.17,-5.88,4.9,15),4.9,1.01,8.21,.76,.76)
    roof((4.9,-5.88,15,15),(11.934,-.76,0))
    roof((1.17,-15,15,-5.88),(5.31,0,.217))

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
        if edge==8:
            entrance(L/2,2)
            for x in (.57,L-.57):
                opening(x,.72,.78,1.46,'light')
        if edge==12:
            opening(1.03,1.02,.10,2.1,'door')
            for x in (2.78,4.2,5.62):
                opening(x,1.25,.77,1.56)
        if edge in (0,5,13,16,3):
            count=max(1,round(L/2.55))
            for j in range(count):
                x=(j+.5)*L/count
                if edge==0 and j==0:
                    opening(x,1.04,.1,2.12,'door')
                else:
                    opening(x,1.34,.78,1.58)
                opening(x,1.07,3.75,1.52,'light')
        if edge==0:
            opening(L/2,.9,6,1.29,'light')
        if edge==6:
            opening(L*.46,1.03,4.3,1.51)
        if edge in (6,7,15):
            opening(L/2,.9,1.02,1.24)
        for tri in triangles(skin.difference(s.union_all(openings)).simplify(.002)):
            wall.poly([(x,0,z) for x,z in tri],material,colour)
        shell.add(wall,(*start,0),math.atan2(vec[1],vec[0]))
    # Project the two front rake boards over the lower roofs.
    for y,xs in [(-2.31,[-6.79,-4.31,-1.76]),(-5.88,[1.25,4.9,8.32])]:
        for a,bx in zip(xs,xs[1:]):
            for poly,h in faces:
                if poly.contains(s.Point((a+bx)/2,y+.01)):
                    shell.poly([(a,y-.015,h(a,y)-.17),(bx,y-.015,h(bx,y)-.17),(bx,y-.015,h(bx,y)),(a,y-.015,h(a,y))],'paint',TRIM)
    shell.box(-3.88,-3.21,-2.6,-1.88,3.94,7.96,'brick','#935847')
    shell.box(-3.96,-3.13,-2.68,-1.8,7.96,8.09,'stone','#c9b9a3')
    m.add(shell,yaw=angle)
