"""Sunderland public safety complex. Three laser roof levels. Apparatus bays inferred from aprons."""
NAME='sunderland_public_safety'
IDS=['na312-148']
BEARING=-10.2
ROOF=('roof_seam','#527067')
WALL=('block','#a6927d')
TRIM='#dddac8'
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
    # North annex, office and higher apparatus bay have separate eave lines.
    for low,high,ridge,peak in [(-26,-4.8,-1.2,6.96),(-4.8,15.65,-.7,6.1),(15.65,25,-2.3,4.34)]:
        plane((-20,low,ridge,high),lambda x,y:peak+.128*(x-ridge))
        plane((ridge,low,20,high),lambda x,y:peak-.128*(x-ridge))
    for y,left,right,ridge,peak in [(-4.8,-12.44,9.82,-1.2,6.96),(15.65,-7.21,4.42,-.7,6.1)]:
        for a,bx in [(right,ridge),(ridge,left)]:
            m.poly([(a,y,3),(bx,y,3),(bx,y,peak-.128*abs(bx-ridge)),(a,y,peak-.128*abs(a-ridge))],*WALL)
    # Drive-through truck doors face the paved areas east and west.
    for e in (8,10):
        for x in (-6,0,6):
            panel(e,x,4.94,-.16,4.57,.06,'#504f47')
            panel(e,x,4.6,-.08,4.37,.09,'#c6c8b9','metal_panel',.04)
            panel(e,x,4.41,1.68,2.22,.12,'#293c42','glass',.075)
            if not lod:
                for h in (.55,1.11,2.79,3.35,3.91):
                    panel(e,x,4.56,h,h+.032,.118,'#838a83',start=.08)
                for a in (-1.5,-.75,0,.75,1.5):
                    panel(e,x+a,.08,1.66,2.23,.14,TRIM,start=.09)
    for e,positions in [(9,[-8,-6,6,8]),(6,[-7,-4,4,7]),(3,[-3,0,3]),(0,[-5,-3,3,5])]:
        for x in positions:sash(e,x,1)
    for e in (0,6):
        panel(e,0,2.55,0,2.6,.04,'#24463e')
        sash(e,0,.33,2.16,1.92)
        panel(e,0,3.54,2.68,2.95,1.2,'#47635a','metal')
        if not lod:
            for x in (-1.47,1.47):
                panel(e,x,.18,-.3,2.69,1.08,TRIM,start=.9)
    for x,y in [(-4,1),(-6,3),(-4,10)]:
        m.box(x,x+1.1,y,y+1.3,5.02,6.32,'metal','#adaea4')
    for i,(x,y,z) in enumerate(m.v):
        m.v[i]=(c*x-d*y,d*x+c*y,z)
