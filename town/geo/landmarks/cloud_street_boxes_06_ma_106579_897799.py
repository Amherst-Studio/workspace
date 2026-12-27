"""Soup Noodle Bowl

MEASURED 2024 kitchen slab and steepening four-sided roof with a central peak.
FOUND https://www.openstreetmap.org/#map=20/42.325091/-72.633441 restaurant facing King Street.
INFERRED dining room east. MADE UP glazing, warm stucco and canopy sign.
"""
import math
import numpy as np
import shapely as s
from mesh import Mesh


NAME = 'cloud_street_boxes_06_ma_106579_897799'
IDS = ['ma-106579_897799']
ANGLE, EAVE = 6, .32
SIDING, WALL, TRIM, DOOR, ROOF, TILE = ('stucco', '#cca975', '#684030', '#802f22', 'roof_asphalt', '#625d55')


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

    roof((-20,-10,1.38,10),(3.63,.012,0))
    # Lower slopes extend to a square break in pitch around the central peak.
    roof((1.38,-10,20,10),(6.02,.0,-.415),(6.78,0,.415),(3.806,.415,0),(8.994,-.415,0),(5.4,0,0))

    def triangles(poly):
        for tri in s.get_parts(s.constrained_delaunay_triangles(poly)):
            yield list(s.orient_polygons(tri).exterior.coords)[:3]

    for poly,height in faces:
        for tri in triangles(poly):
            shell.poly([(x,y,height(x,y)) for x,y in tri],*( ('roof_membrane','#dedbcd') if poly.centroid.x<1.38 else (ROOF,TILE) ))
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

        from letters import sign
        if edge==7:
            entrance_x=L/2
            opening(entrance_x,1.25,.1,2.14,'door',TRIM,.28)
            opening(entrance_x,1.63,2.3,.52,'light')
            B(entrance_x-.93,entrance_x+.93,-.64,-.1,0,.094,'stone','#ad9983')
            B(entrance_x-.45,entrance_x+.45,.205,.218,.18,.24,'metal','#aca17c')
            for x in (1.99,L-1.99):
                opening(x,2.93,.54,2.24,'light')
            B(.25,L-.25,-1.1,0,2.98,3.84,'metal_panel',DOOR)
            B(.18,L-.18,-1.18,0,3.84,3.93,'metal','#b48b51')
            sign(wall,'SOUP NOODLE BOWL',L/2,-1.1,3.17,.46,color='#f6dfac',lod=lod)
            if not lod:
                for x in (1.5,L/2,L-1.5):
                    B(x-.19,x+.19,-.84,-.47,2.915,2.98,'lit_glass','#ffe4ad')
        elif edge in (0,6):
            for x in (1.7,4.5,7.3):
                opening(x,2.41,.64,2.13,'light')
        elif edge in (2,3,4):
            material,colour='block','#b1a493'
            opening(1.6,1.12,.1,2.12,'door')
            opening(L-2.2,2.16,1.58,.79,'light')
            for j in range(6):
                B(L-3.14,L-1.26,.016,.045,1.66+j*.1,1.71+j*.1,'metal','#6a6153')
        for tri in triangles(skin.difference(s.union_all(openings)).simplify(.002)):
            wall.poly([(x,0,z) for x,z in tri],material,colour)
        shell.add(wall,(*start,0),math.atan2(vec[1],vec[0]))
    # A flared hip rises from the break to a short cap.
    def square(radius,z):
        return [(6.25+dx*radius,-.916+dy*radius,z) for dx,dy in ((-1,-1),(1,-1),(1,1),(-1,1))]
    # The peak is south of the lower roof centre.
    tiers=[square(2.42,5.4),square(1.28,6.76),square(.34,8.68)]
    for lo,hi in zip(tiers,tiers[1:]):
        for j in range(4):
            shell.poly([lo[j-1],lo[j],hi[j],hi[j-1]],ROOF,TILE)
    shell.poly(tiers[-1],'metal','#998263')
    shell.box(-1.9,1.12,.05,1.97,3.56,4.53,'metal_panel','#938f81')
    shell.box(-2,1.21,-.05,2.07,4.53,4.65,'metal','#afaea4')
    m.add(shell,yaw=angle)
