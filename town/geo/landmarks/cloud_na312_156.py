"""Long residential range. Hipped ends and projecting center from lidar. Fenestration inferred."""
NAME='sunderland_long_range'
IDS=['na312-156']
BEARING=-12.4
ROOF=('roof_asphalt','#969898')
WALL=('clapboard','#ccc5b1')
TRIM='#f1eadb'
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
    # Low hips terminate the long ridge at either end.
    for side in (-1,1):
        hip=s.Polygon([(34.4*side,0),(44*side,-9.6),(44*side,9.6)])
        plane(hip,lambda x,y:9.08-.4*(abs(x)-34.4))
        strip=s.box(min(0,44*side),-9,max(0,44*side),9).difference(hip)
        plane(strip.intersection(s.box(-44,0,44,9)),lambda x,y:9.08-.4*y)
        south=strip.intersection(s.box(-44,-9,44,0))
        center=s.box(-24.1,-9,24.6,0)
        plane(south.difference(center),lambda x,y:9.08+.4*y)
        plane(south.intersection(center).intersection(s.box(-25,-.83,25,0)),lambda x,y:9.08-.4*y)
        plane(south.intersection(center).intersection(s.box(-25,-9,25,-.83)),lambda x,y:9.744+.4*y)
    for x in (-24.1,24.6):
        p=[(x,0,9.08),(x,-.83,9.412),(x,-5.38,7.592),(x,-5.38,6.928)]
        m.poly(p if x>0 else p[::-1],*WALL)
    for e in (1,3):
        for z in (.95,4.04):
            for x in (-2.65,2.65):sash(e,x,z,1.62)
    for e in (0,4):
        for z in (.93,4.02):
            for x in (-5.38,-2.42,2.42,5.38):sash(e,x,z,1.62)
    for i in range(10):
        for x in (-37.4+7.91*i,-34+7.91*i):
            for z in (1,4.05):sash(2,x,z,1.8)
    # The center projection has a collinear break on its southern wall.
    for e,offsets in [(6,[-1.9,1.74]),(7,[-18,-14,-10,-6,-2,2,6,10,14,18])]:
        for x in offsets:
            sash(e,x,4.03,1.85)
            if e==7 and x in (-14,2,14):
                panel(e,x,2.2,0,2.7,.04,'#644d40')
                sash(e,x,.45,1.74,1.81)
                panel(e,x,3.5,2.74,2.96,1.43,'#71675d','metal')
                if not lod:
                    for u in (-1.43,1.43):panel(e,x+u,.14,-.24,2.75,1.3,TRIM,start=1.16)
                    panel(e,x,3.55,-.36,.12,1.64,'#928f89','concrete')
            else:sash(e,x,.94,1.85)
    if not lod:
        for e in (0,1,2,3,4,6,7):
            w=np.linalg.norm(corners[e+1]-corners[e])-.07
            panel(e,0,w,3.29,3.44,.07,TRIM)
            panel(e,0,w,-.5,.35,.055,'#87827a','concrete')
    for i,(x,y,z) in enumerate(m.v):
        m.v[i]=(c*x-d*y,d*x+c*y,z)
