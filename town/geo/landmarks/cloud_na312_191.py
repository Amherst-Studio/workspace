"""Connected farm range. Tall eastern house, lower ell and end shed. Exterior details inferred."""
NAME='sunderland_farm_range'
IDS=['na312-191']
BEARING=-18
ROOF=('roof_asphalt','#646565')
WALL=('clapboard','#d2cec3')
TRIM='#f2edde'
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
    # Steep street gable and its lower two-part western ell.
    plane((-20,-9,-13.3,8),lambda x,y:3.54+.136*(x+13.3))
    for left,right,peak,y0,slope in [(-13.3,3.4,5.61,.49,.58),(3.4,7.6,6.18,.68,.53),(7.6,20,8.36,.06,.65)]:
        plane((left,-9,right,y0),lambda x,y:peak+slope*(y-y0))
        plane((left,y0,right,9),lambda x,y:peak-slope*(y-y0))
        _,south,_,north=plan.intersection(s.LineString([(left,-10),(left,10)])).bounds
        for a,bx in ((south,y0),(y0,north)):
            m.poly([(left,bx,2.1),(left,a,2.1),(left,a,peak-slope*abs(a-y0)),(left,bx,peak-slope*abs(bx-y0))],*WALL)
    # Shed rises above the ell at its outer corners.
    for a,bx in [(-3.45,-3.08),(4.1,4.4)]:
        m.poly([(-13.3,a,2.8),(-13.3,bx,2.8),(-13.3,bx,3.54),(-13.3,a,3.54)],*WALL)
    for z in (.91,3.88):
        for x in (-2.32,0,2.32):
            if x or z>3:sash(7,x,z,1.09,1.53)
    sash(7,0,6.21,.81,.95)
    panel(7,0,1.46,-.1,2.54,.055,'#444d47','wood')
    sash(7,0,1.19,.92,.94)
    panel(7,0,2.47,2.58,2.77,1.36,TRIM)
    if not lod:
        for x in (-1.05,1.05):panel(7,x,.14,-.2,2.58,1.27,TRIM,start=1.13)
        panel(7,0,2.67,-.55,.13,1.58,'#948c7f','stone')
    for e in (0,2):
        for x in (-1.31,1.31):
            sash(e,x,1.02,1.11,1.34)
            if e==0:sash(e,x,3.93,1.11,1.34)
    for x in (-7,-4,0,3):sash(4,x,.96,1.21,1.34)
    for x in (9.38,12.7,16):
        for z in (.91,3.88):sash(6,x,z,1.22,1.48)
    for x in (-3.5,.23,5.4):sash(6,x,.96)
    for x in (-10.8,-7.33):
        panel(6,x,3.12,-.12,2.74,.06,'#9a9a90','wood')
        if not lod:
            for h in (.3,1.28,2.46):panel(6,x,3.04,h,h+.105,.111,TRIM)
    panel(6,2.66,1.25,-.15,2.31,.08,'#625047','wood')
    panel(6,2.66,2.15,2.39,2.58,.84,'#4c514f','metal')
    if not lod:
        for e in (0,2,4,6,7):
            w=np.linalg.norm(corners[(e+1)%8]-corners[e])
            panel(e,0,w-.1,-.6,.26,.065,'#88817a','stone')
    for i,(x,y,z) in enumerate(m.v):
        m.v[i]=(c*x-d*y,d*x+c*y,z)
