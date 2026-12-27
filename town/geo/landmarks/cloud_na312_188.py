"""Farm complex. West lean-to and east cross wing resolved from the 2024 scan."""
NAME='sunderland_cross_barn'
IDS=['na312-188']
BEARING=-11.25
ROOF=('roof_seam','#e1e3e5')
WALL=('metal_panel','#e0dfdd')
TRIM='#f3f2ef'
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
    plane((-17,-12,-9.6,11),lambda x,y:5.04+.28*(x+9.6))
    m.poly([(-9.6,7.6,5),(-9.6,-10.3,5),(-9.6,-10.3,6.026),(-9.6,7.6,6.026)],*WALL)
    plane((-9.6,-12,-3.8,11),lambda x,y:9.97+.68*(x+3.8))
    wing=s.Polygon([(-1.05,5),(2.45,1.3),(18,1.3),(18,10),(3.68,10)])
    plane(s.box(-3.8,-12,18,11).difference(wing),lambda x,y:9.97-.68*(x+3.8))
    for sign in (-1,1):
        plane(wing.intersection(s.box(-2,min(5,5+6*sign),18,max(5,5+6*sign))),lambda x,y:8.1-sign*.644*(y-5))
    for e in (2,6):
        x=5.16 if e==2 else .2
        panel(e,x,5.36,-.23,4.62,.065,'#aaa8a1','wood')
        panel(e,x,8.9,4.67,4.83,.16,'#383632','metal')
        if e==2:sash(e,x,5.27,1.4,1.23)
        if not lod:
            for u in (-2.7,0,2.7):panel(e,x+u,.12,.02,4.63,.13,TRIM)
            for z in (.25,4.35):panel(e,x,5.32,z,z+.15,.16,TRIM)
    for u in (-4,0,4):
        panel(0,u,3.68,-.12,3.54,.085,'#bcbcb4','wood')
        sash(0,u,4.0,1.06,1.19)
        if not lod:
            panel(0,u,3.93,3.56,3.76,.145,TRIM)
            for z in (.6,1.36,2.12,2.88):panel(0,u,3.62,z,z+.055,.114,'#504d47')
    panel(1,0,2.36,-.1,3.1,.075,'#93938c','wood')
    sash(1,0,4,1.15,1.27)
    # Two square lights between the open-looking bays in the NRCS view.
    for u,width,top in [(-5.18,2.48,2.41),(5.18,3.71,3.09)]:
        panel(3,u,width,-.12,top,.055,'#403f42','metal')
        if not lod:
            panel(3,u,width+.41,top+.01,top+.18,.125,TRIM)
            for post in (-width/2-.06,width/2+.06):
                panel(3,u+post,.155,-.1,top+.04,.135,TRIM)
            panel(3,u,.053,.02,top-.01,.078,'#696566')
    for u in (-1.08,1.08):sash(3,u,1.99,.59,.63)
    # Ridge ventilator resolved above the roof in classed and unclassed returns.
    m.box(-4.4,-3.2,.88,2.05,9.39,10.7,'metal','#aaaeb1')
    m.box(-4.53,-3.07,.78,2.15,10.7,10.89,'metal','#86898e')
    if not lod:
        for i in range(4):
            m.box(-4.46,-3.14,.83,2.1,10.06+i*.15,10.12+i*.15,'metal','#737478')
    for i,(x,y,z) in enumerate(m.v):
        m.v[i]=(c*x-d*y,d*x+c*y,z)
