"""Field barn. Lidar pitches and aerial roof tone. Vent shutters and door hardware inferred."""
NAME="sunderland_road_barn"
IDS=["na312-160"]
BEARING=73
ROOF=("roof_seam","#8f8881")
WALL=("board_batten","#71645b")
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
        patch=plan.intersection(s.box(*bounds))
        for triangle in s.constrained_delaunay_triangles(patch).geoms:
            pts=s.orient_polygons(triangle).exterior.coords[:-1]
            m.poly([(x,y,height(x,y)) for x,y in pts],*ROOF)
        for edge in s.get_parts(plan.boundary.intersection(s.box(*bounds))):
            for a,b1 in zip(edge.coords,edge.coords[1:]):
                m.poly([(*a,-1.2),(*b1,-1.2),(*b1,height(*b1)),(*a,height(*a))],*WALL)

    def panel(edge,center,width,lo,hi,depth,color,slot='paint',start=-.015):
        # Distance along the counterclockwise outline, from the edge midpoint.
        a,b1=corners[[edge,(edge+1)%len(corners)]]
        u=(b1-a)/np.linalg.norm(b1-a)
        v=np.array([-u[1],u[0]])
        k=len(m.v)
        m.box(-width/2,width/2,-depth,-start,lo,hi,slot,color,skip='b')
        for i in range(k,len(m.v)):
            x,y,z=m.v[i]
            m.v[i]=(*((a+b1)/2+(center+x)*u+y*v),z)
    plane((-20,-6,20,-.04),lambda x,y:8.34+.69*(y+.04))
    plane((-20,-.04,20,6),lambda x,y:8.34-.69*(y+.04))
    for e in (1,3):
        panel(e,0,37.5,5.01,5.19,.16,'#605953')
        panel(e,0,37.4,-.5,.18,.05,'#767267','stone')
        if not lod:
            for bay in range(12):
                x=-17.16+3.12*bay
                for offset in (-.83,.83):
                    panel(e,x+offset,.3,.36,4.82,.04,'#272626')
                    panel(e,x+offset-.09,.24,.4,4.79,.085,'#63574f','wood')
                panel(e,x,.085,.2,5,.06,'#857970','wood')
            for h in (.24,4.84):
                panel(e,0,37.37,h,h+.11,.1,'#50473e')
    for e,x in ((0,-.48),(2,.48)):
        panel(e,x,3.7,-.2,3.85,.08,'#50443b','wood')
        panel(e,x,6.4,3.92,4.07,.17,'#3b3732','metal')
        panel(e,0,1.8,4.5,6.31,.07,'#473d36','wood')
        if not lod:
            for a in (-1.88,0,1.88):
                panel(e,x+a,.11,.02,3.88,.14,'#a0927d')
            for h in (.22,1.96,3.62):
                panel(e,x,3.68,h,h+.12,.16,'#73685b')
            for a in (-.92,.92):
                panel(e,a,.1,4.44,6.36,.12,'#998e7e')
            panel(e,0,2.04,6.36,6.49,.16,'#958776')
    for i,(x,y,z) in enumerate(m.v):
        m.v[i]=(c*x-d*y,d*x+c*y,z)
