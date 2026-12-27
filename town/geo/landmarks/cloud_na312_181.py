"""Court-side cross gables. Surveyed valleys and wing pitches, inferred openings."""
NAME='court_cross_gable'
IDS=['na312-181']
BEARING=-11.4
ROOF=('roof_asphalt','#505153')
WALL=('clapboard','#cac6b9')
TRIM='#ede9da'
import numpy as np
import shapely as s

def build(b,lod,m,pieces):
    # Work in the axes of the surveyed structure.
    theta=np.radians(BEARING)
    c,d=np.cos(theta),np.sin(theta)
    axes=np.array([[c,-d],[d,c]])
    corners=np.array(b['ring'])@axes
    plan=s.Polygon(corners)

    def plane(bounds,height):
        # Clip each measured pitch at the actual outside wall.
        mask=s.box(*bounds) if isinstance(bounds,tuple) else bounds
        patch=plan.intersection(mask)
        for triangle in s.constrained_delaunay_triangles(patch).geoms:
            pts=s.orient_polygons(triangle).exterior.coords[:-1]
            m.poly([(x,y,height(x,y)) for x,y in pts],*ROOF)
        for edge in s.get_parts(plan.boundary.intersection(mask)):
            for a,b1 in zip(edge.coords,edge.coords[1:]):
                m.poly([(*a,-1.2),(*b1,-1.2),(*b1,height(*b1)),(*a,height(*a))],*WALL)

    def panel(edge,center,width,lo,hi,depth,color,slot='paint',start=-.015):
        # Distance along the counterclockwise outline, from the edge midpoint.
        a,b1=corners[[edge,(edge+1)%len(corners)]]
        u=(b1-a)/np.linalg.norm(b1-a)
        v=np.array([-u[1],u[0]])
        k=len(m.v)
        m.box(-width/2,width/2,-depth,-start,lo,hi,slot,color,skip='blrdu' if start>0 and depth-start<.061 else 'b')
        for i in range(k,len(m.v)):
            x,y,z=m.v[i]
            m.v[i]=(*((a+b1)/2+(center+x)*u+y*v),z)
    def sash(edge,x,z,width=1.32,height=1.45):
        panel(edge,x,width+.16,z-.08,z+height+.08,.065,TRIM)
        panel(edge,x,width,z,z+height,.085,'#344750','glass',.05)
        if not lod:
            panel(edge,x,.055,z,z+height,.104,TRIM,start=.075)
            panel(edge,x,width,z+height*.47,z+height*.47+.055,.113,TRIM,start=.075)
            panel(edge,x,width+.24,z-.12,z-.035,.17,TRIM)
    # Intersect the two gables along their rising valleys.
    for sign,limit in [(-1,-16),(1,16)]:
        for side in (-1,1):
            mask=s.box(min(0,side*10),min(0,limit),max(0,side*10),max(0,limit))
            # 10.04 - .73 |y| = 7.55 - .61 |x|
            valley=s.Polygon([(0,sign*3.41),(side*10,sign*11.77),(side*10,limit),(0,limit)])
            plane(mask.difference(valley),lambda x,y:10.04-.73*sign*y)
            plane(valley,lambda x,y:7.55-.61*side*x)
    for e in (2,8):
        for x in (-1.84,1.84):
            sash(e,x,1,1.35,1.54)
            sash(e,x,3.93,1.16,1.25)
    for e in (1,3,7,9):
        for x in (-2.24,1.91):sash(e,x,.94,1.63,1.64)
    for e in (5,11):
        for x in (-4.21,-1.48,1.48,4.21):
            sash(e,x,4.12,1.64,1.72)
            if abs(x)>3:sash(e,x,.84,1.74,1.84)
        sash(e,0,7.04,1.24,1.36)
        level = .22 if e == 5 else -.39
        panel(e,0,2.27,level,level+2.56,.045,'#643c32')
        sash(e,0,level+.52,1.94,1.79)
        panel(e,0,3.66,level+2.8,level+2.99,1.46,'#67544a','wood')
        if not lod:
            for x in (-1.58,1.58):panel(e,x,.16,-1.05,level+2.8,1.34,TRIM,start=1.18)
            panel(e,0,3.62,-1.07,level-.014,1.62,'#99867c','concrete')
            panel(e,0,12,3.4,3.51,.085,TRIM)
    for i,(x,y,z) in enumerate(m.v):
        m.v[i]=(c*x-d*y,d*x+c*y,z)
