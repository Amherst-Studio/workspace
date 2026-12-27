"""Garcia's, East Pleasant Street.
MEASURED B24 shallow double pitch, low plant well and high west screen.
FOUND gis.amherstma.gov/images/cards/4233.pdf corner storefront, patio and bays.
INFERRED threshold, patio gate spacing. MADE UP kitchen door, back grilles and pipes.
"""
import math
from mesh import Mesh
from letters import sign

NAME='cloud_toa_10141'
IDS=['toa-10141']
OCHRE='#d3c18d'
GOLD='#d8bd70'
IRON='#282527'
GLASS='#0e1416'
BAND='#ece7db'
ROOF='#777575'


def build(b,lod,m,pieces):
    q=Mesh()
    # Along the patio to the kitchen. Clear width between yellow jambs follows the four steps.
    def grid(w,x0,x1,y,z,top,n,rows,entry=False):
        w.box(x0,x1,y+.12,y+.22,z,top,'glass',GLASS)
        for i in range(n+1):
            x=x0+(x1-x0)*i/n
            d=.078 if i in (0,n) else .044
            w.box(x-d,x+d,y-.018,y+.17,z-.02,top+.03,'metal_panel',IRON)
        for i in range(rows+1):
            h=z+(top-z)*i/rows
            w.box(x0-.09,x1+.09,y-.047,y+.145,h-.054,h+.054,'metal_panel',IRON)
        if entry:
            center=(x0+x1)/2
            if not lod:
                for x in (center-.16,center+.16):
                    w.box(x-.024,x+.024,y-.168,y+.121,.72,1.21,'metal','#d2c8a0')
            w.box(center-1.09,center+1.09,y-.24,y+.27,-.27,-.073,'concrete','#b6af9f')
            w.box(center-1.05,center+1.05,y-.058,y+.11,.005,.22,'metal',IRON)
            for u in (center-1.04,center+1.04):
                w.box(u-.07,u+.07,y-.08,y+.11,-.045,2.08,'metal_panel',IRON)
            w.box(center-1.1,center+1.1,y-.1,y+.102,2.06,2.18,'metal_panel',IRON)
            if not lod:
                w.box(center-.83,center-.36,y-.08,y+.05,1.92,2.01,'metal','#5b5652')
    q.box(-18.98,19.74,-8.71,9.81,-.49,4.19,'block',GOLD)
    # Roof stops either side of a rectangular equipment recess.
    q.extrude([(-9.3,4.1),(9.98,4.1),(9.98,4.4),(.27,5.99),(-9.3,4.41)],-19.08,12.68,'roof_seam',ROOF)
    q.extrude([(-9.3,4.13),(-5.34,4.13),(-5.34,5.06),(-9.3,4.41)],12.68,19.8,'roof_seam',ROOF)
    q.extrude([(6.12,4.14),(9.98,4.14),(9.98,4.4),(6.12,5.03)],12.68,19.8,'roof_seam',ROOF)
    q.box(12.59,19.77,-5.39,6.16,4.14,4.21,'roof_membrane','#d5d2c8')
    q.box(-19.18,-18.75,-6.81,9.78,3.91,6.29,'block',OCHRE)
    q.box(-19.23,-18.7,-6.85,9.83,6.28,6.37,'metal',BAND)
    q.box(-11.5,19.76,-9.12,-8.6,3.58,4.37,'block',OCHRE)
    q.box(-11.62,19.83,-9.37,-8.96,4.33,4.5,'metal_panel',IRON)
    last=-11.54
    for left,right in [(-9.79,-5.05),(-2.13,2.59),(5.56,10.3),(13.29,18.09)]:
        q.box(last,left,-9.11,-8.64,-.47,3.62,'block',OCHRE)
        grid(q,left+.07,right-.07,-9.09,-.05,3.57,5,4)
        q.box(left,right,-9.86,-8.74,-.34,-.077,'concrete','#b2a48f')
        q.box(left-.08,right+.08,-9.87,-9.04,3.53,3.68,'metal',IRON)
        if not lod:
            x=left-.66
            q.box(x-.081,x+.081,-9.26,-9.09,3.26,3.49,'metal',IRON)
            q.box(x-.066,x+.066,-9.27,-9.13,3.18,3.28,'lit_glass','#ffe1ae')
        last=right
    q.box(last,19.74,-9.11,-8.64,-.47,3.62,'block',OCHRE)
    # Return at the intersection. The corner is glazed in both directions.
    for west in (False,True):
        w=Mesh()
        grid(w,0,6.22,0,-.045,4.08,6,4,west)
        w.box(-.16,6.47,-.12,.29,4.1,4.74,'paint',BAND)
        w.box(-.83,5.62 if west else 6.76,-.83,.6,4.73,4.96,'metal_panel',IRON)
        if not west:w.box(6.26,7.12,-.04,.65,-.45,4.72,'block',OCHRE)
        sign(w,"GARCIA'S",3.14,-.13,4.25,.36,color='#792b2c',depth=.052,lod=lod)
        q.add(w,(-20.15,-4.04,-.006) if west else (-20.15,-10.26,0),-math.pi/2 if west else 0)
    q.box(-20.16,-11.48,-10.27,-1.54,4.97,5.49,'block',OCHRE)
    q.box(-20.42,-19.85,-10.48,-9.91,-.44,4.71,'metal_panel',IRON)
    q.box(-13.88,-11.47,-10.26,-8.67,-.49,4.97,'block',OCHRE)
    q.box(-19.84,-18.91,-4.01,-1.53,-.48,5.01,'block',GOLD)
    q.box(-19.86,-18.87,-10.09,-3.96,4.24,4.99,'metal_panel',IRON)
    w=Mesh()
    for x in [1.7,5.18]:
        grid(w,x,x+3.04,0,.73,3.29,3,2)
    w.box(.24,9.72,.004,.32,3.33,5.55,'block',OCHRE)
    q.add(w,(-19.31,9.75,0),-math.pi/2)
    q.box(-20.13,-19.79,-4.02,-1.51,-.51,4.96,'block',OCHRE)
    q.box(-20.17,-19.74,-9.89,-4.02,4.94,5.02,'metal_panel',IRON)
    # Enclosure piers and rail panels stand on the patio, leaving the first bay open.
    for i in range(8):
        x=-10.6+4.21*i
        q.box(x-.29,x+.29,-12.61,-12.01,-.53,1.21,'block',OCHRE)
        q.box(x-.32,x+.32,-12.64,-11.98,1.2,1.28,'stone','#b6a584')
        if i and i!=4:
            for z in [.14,1.02]:
                q.box(x-3.96,x-.24,-12.34,-12.28,z,z+.046,'metal',IRON)
            if not lod:
                for j in range(1,16):
                    u=x-.27-j*.23
                    q.box(u-.015,u+.015,-12.327,-12.294,.17,1.032,'metal',IRON)
    q.box(-10.96,19.31,-12.62,-9.13,-.43,-.094,'concrete','#c6b9a4')
    q.box(-22.32,-21.86,1.1,8.7,-.46,.94,'block',GOLD)
    q.box(-22.36,-21.81,1.06,8.74,.93,1.03,'stone',BAND)
    for x,y,top,width in [(14.5,-1.65,6.37,3.38),(14.48,1.69,6.19,3.54),(-1.54,5.39,7.41,1.17),(2.17,5.31,7.32,1.15),(.14,1.91,7.12,.93)]:
        r=width/2
        q.box(x-r,x+r,y-.79,y+.79,4.15 if x>10 else 4.97,top-.1,'metal_panel','#b2afa6')
        q.box(x-r-.05,x+r+.05,y-.85,y+.85,top-.11,top,'metal','#dad7cb')
        if not lod:
            for j in range(7):
                z=top-.85+j*.098
                q.box(x-r+.11,x+r-.11,y-.834,y-.754,z,z+.05,'metal',IRON)
            q.tube((x,y,top-.02),(x,y,top+.034),min(.45,r*.74),n=16,slot='metal',color=IRON)
    for x in [-15,-5,7.3,16]:
        q.box(x-.62,x+.62,9.79,9.91,-.04,2.1,'metal_panel','#695747')
        q.box(x-.76,x+.76,9.73,10.21,-.34,-.047,'concrete','#a79f93')
        if not lod:
            q.box(x+.39,x+.43,9.89,10.05,.88,1.2,'metal',BAND)
            q.box(x-.2,x+.2,9.8,10.11,2.39,2.58,'metal',IRON)
    if not lod:
        for x in [-17,-11,1.6,12]:
            q.tube((x,9.93,-.17),(x,9.93,4.42),.083,slot='metal',color=IRON)
        for z in range(12):
            q.box(19.71,19.86,-1,2,1.8+z*.105,1.86+z*.105,'metal',IRON)
    m.add(q,yaw=math.radians(-7.72))
