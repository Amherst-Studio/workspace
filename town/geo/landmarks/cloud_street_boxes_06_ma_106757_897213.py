"""Northampton District Court

MEASURED 2024 scan, capped hip, tall west tower, lower connector and east pavilion.
FOUND https://www.mass.gov/locations/northampton-district-court stone entrance,
dark glazing, three rows of punched windows and a pale belt on Gothic Street.
INFERRED rear service functions. MADE UP unseen elevations and tower details.
"""
import math
import numpy as np
import shapely as s
from mesh import Mesh


NAME = 'cloud_street_boxes_06_ma_106757_897213'
IDS = ['ma-106757_897213']
ANGLE, EAVE = -34.53, 0
SIDING, WALL, TRIM, DOOR, ROOF, TILE = ('brick', '#a26946', '#dfd5bc', '#363a39', 'roof_slate', '#85837f')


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

    roof((-50,-30,-24.4,30),(15.25,-.044,0))
    roof((-24.4,-30,-14,30),(11.64,0,-.025))
    roof((-14,-30,-4.5,30),(11.09,0,0))
    roof((-4.5,-30,24.6,30),(14.72,0,0),(13.85,.60,0),(26.82,-.61,0),(17.62,0,.59),(18.74,0,-.58))
    roof((24.6,-30,28.75,30),(11.37,0,0))
    roof((28.75,-30,50,30),(14.1,0,0))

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

        from letters import sign
        stone='#a58b69'
        dark='#302f30'
        if edge<16 or edge>=32:
            material,colour='block',stone
        if edge==15:
            opening(L*.57,4.15,.025,3.1,'portal',stone,1.45)
            for x in (L*.57-.56,L*.57+.56):
                B(x-.54,x+.54,1.36,1.42,.05,2.18,'glass','#1f272a')
                B(x-.02,x+.02,1.23,1.34,.9,1.29,'metal',TRIM)
                B(x-.49,x+.49,1.32,1.36,2.04,2.16,'metal',dark)
                B(x-.47,x+.47,1.32,1.36,.05,.17,'metal',dark)
            openings.append(s.box(.24,5,L-.24,5.96))
            for x,step in [(.24,1),(L-.24,-1)]:
                wall.poly([(x,0,5),(x,.11,5),(x,.11,5.96),(x,0,5.96)][::step],'block',stone)
            for z,step in [(5,1),(5.96,-1)]:
                wall.poly([(.24,0,z),(L-.24,0,z),(L-.24,.11,z),(.24,.11,z)][::step],'block',stone)
            wall.poly([(.24,.11,5),(L-.24,.11,5),(L-.24,.11,5.96),(.24,.11,5.96)],'block',stone)
            sign(wall,'HAMPSHIRE COUNTY COURTHOUSE',L/2,.11,5.25,.41,color=dark,lod=lod)
        elif edge in (13,17):
            opening(L/2,L-.16,.12,10.37,'link',dark)
            if not lod:
                for j in range(1,round(L)):
                    B(j-.04,j+.04,.028,.056,.13,10.42,"metal",dark)
                for j in range(1,7):
                    B(.15,L-.15,.06,.08,j*1.49,j*1.49+.065,'metal',dark)
        elif edge==19:
            for x in [1.75,5,7.3,9.6,11.9,14.2,17.6,20,22.4,24.8,27.2]:
                for z,H in ((.38,1.62),(3.64,2.3),(7.67,2.2)):
                    opening(x,1.23,z,H)
            if not lod:
                for z in (2.55,10.73):
                    openings.append(s.box(0,z,L,z+.18))
                    wall.poly([(0,0,z),(L,0,z),(L,0,z+.18),(0,0,z+.18)],'stone',TRIM)
        elif L>3 and edge not in (8,9,10,11):
            count=max(1,round(L/3.55))
            for j in range(count):
                x=(j+.5)*L/count
                if edge in (29,27,5) and j==1:
                    opening(x,1.15,.1,2.12,'door')
                elif edge not in (11,9):
                    opening(x,1,.68,1.48)
                for z in (4,7.55):
                    opening(x,1.26,z,1.91,'sash',dark if colour==stone else TRIM)
        for tri in triangles(skin.difference(s.union_all(openings)).simplify(.002)):
            wall.poly([(x,0,z) for x,z in tri],material,colour)
        shell.add(wall,(*start,0),math.atan2(vec[1],vec[0]))
    shell.box(.1,1.4,2.1,4.2,14.58,16.02,'metal_panel','#82796b')
    shell.box(29.9,33.9,-6,-2,14,17.94,'brick',WALL)
    shell.box(29.8,34,-6.1,-1.9,17.94,18.12,'stone',TRIM)
    m.add(shell,yaw=angle)
