"""Field barn. Lidar pitches and aerial roof tone. Vent shutters and door hardware inferred."""
NAME="sunderland_field_barn"
IDS=["na312-145"]
BEARING=82.83
ROOF=("roof_seam","#a6b5be")
WALL=("board_batten","#70594a")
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
    # Long pale roof, continuous ridge between two measured 0.67 pitches.
    plane((-30,-8,30,0),lambda x,y:8.49+.67*y)
    plane((-30,0,30,8),lambda x,y:8.49-.67*y)
    m.box(-23.2,23.2,-.12,.12,8.42,8.55,'metal','#9caab1')
    for e in (0,2):
        panel(e,0,4.2,-.2,4.14,.075,'#433831','wood')
        panel(e,0,7.6,4.16,4.28,.17,'#302e2c','metal')
        panel(e,0,1.35,5.46,6.9,.06,'#292a29')
        if not lod:
            for x in (-2.13,0,2.13):
                panel(e,x,.105,0,4.15,.13,'#907865')
            for i in range(8):
                panel(e,0,1.4,5.48+i*.18,5.56+i*.18,.11,'#807262')
            for x in (-.17,.17):
                panel(e,x,.05,1.1,1.47,.18,'#201f1d','metal',.07)
    for e in (1,3):
        panel(e,0,46.44,5.22,5.44,.14,'#9d9e98')
        panel(e,0,46.4,-.5,.29,.06,'#736e63','concrete')
        if not lod:
            for x in np.arange(-22,22.1,2.44):
                panel(e,x,.34,.45,5.06,.035,'#352e28','wood')
                panel(e,x+.09,.22,.46,5.04,.085,'#796354','wood')
            for h in (.48,2.61,5.05):
                panel(e,0,46.37,h,h+.105,.11,'#534537','wood')
    for i,(x,y,z) in enumerate(m.v):
        m.v[i]=(c*x-d*y,d*x+c*y,z)
