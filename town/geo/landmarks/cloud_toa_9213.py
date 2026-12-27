"""East gable and south gallery. Local X follows the ridge."""
from mesh import Mesh
from math import radians

IDS=['toa-9213']
NAME='cloud_toa_9213'


def build(b,lod,m,pieces):
    w=Mesh()
    red='#c65e60'
    rail='#853637'
    lip='#b5524d'
    roof='#bfbebb'
    def box(x,X,y,Y,z,Z,c=red,s='paint'):
        w.box(x,X,y,Y,z,Z,s,c)

    # Inset wall follows underside of both slopes.
    w.extrude([(-3.95,-.85),(5.31,-.85),(5.31,6.68),(.7,9.01),(-3.95,6.66)],-3.87,7.95,'clapboard',red)
    w.extrude([(-4.24,6.48),(.7,8.96),(5.65,6.46),(5.65,6.63),(.7,9.13),(-4.24,6.65)],-4.13,8.27,'roof_asphalt',roof)
    # North appendage and asymmetric rear ell.
    w.extrude([(5.28,-.79),(7.59,-.79),(7.59,6.02),(5.28,6.61)],.81,5.65,'clapboard',rail)
    w.extrude([(5.21,6.57),(7.8,5.94),(7.8,6.09),(5.21,6.72)],.68,5.8,'roof_seam','#858480')
    w.extrude([(.8,-.89),(5.3,-.89),(5.3,5.24),(2.12,6.55),(.8,5.74)],-10.27,-3.83,'clapboard',red)
    w.extrude([(-7.31,-.85),(.83,-.85),(.83,5.7),(-.7,4.77),(-7.31,3.92)],-8.87,-2.97,'clapboard',rail)
    w.extrude([(-7.49,3.88),(-.65,4.74),(2.1,6.49),(5.46,5.12),(5.46,5.26),(2.1,6.63),(-.65,4.88),(-7.49,4.02)],-9.005,-3.81,'roof_asphalt','#595959')
    w.extrude([(.65,5.56),(2.1,6.49),(5.46,5.12),(5.46,5.26),(2.1,6.63),(.65,5.7)],-10.44,-9.005,'roof_asphalt','#595959')
    w.extrude([(-7.47,3.87),(-3.92,4.34),(-3.92,4.48),(-7.47,4.01)],-3.81,-2.85,'roof_asphalt','#595959')
    # Wraparound porch.
    box(-2.98,9.79,-5.57,-3.93,-.72,.86,rail,'wood')
    box(7.94,9.78,-3.94,4.82,-.68,.865,rail,'wood')
    w.extrude([(-5.84,4.17),(-3.9,4.52),(-3.9,4.67),(-5.84,4.32)],-3.05,8.14,'roof_seam','#64605b')
    front=Mesh()
    front.extrude([(7.9,4.52),(10,4.19),(10,4.34),(7.9,4.67)],-4.96,5.84,'roof_seam','#686462')
    w.add(front,yaw=radians(-90))
    box(7.92,8.12,-3.9,5,6.17,6.32,lip)
    for y in [-5.32,-3.6,-.87,1.85,4.53]:
        box(9.51,9.68,y-.09,y+.09,.84,4.33,rail)
        if not lod:
            box(9.45,9.72,y-.13,y+.13,4.03,4.20,lip)
    for x in [-2.7,.47,3.64,6.81]:
        box(x-.08,x+.08,-5.46,-5.29,.83,4.36,rail)
    box(9.41,9.75,-5.57,4.8,4.09,4.26,rail)
    for z in (1,1.78):
        box(9.6,9.71,-5.39,4.65,z,z+.07,lip)
    for i in range(51 if not lod else 24):
        y=-5.31+i*9.91/(50 if not lod else 23)
        box(9.62,9.67,y,y+.04,1.055,1.8,rail)
    if not lod:
        for sign in (-1,1):
            for i in range(53):
                y=-6.2+i*.22
                lo=max(0,-5.49-y)
                hi=min(.71,4.77-y)
                if hi-lo<.04:
                    continue
                x=9.789+.006*sign
                z=.43-.355*sign
                w.tube((x,y+lo,z+lo*sign),(x,y+hi,z+hi*sign),.021,n=4,slot='wood',color=lip)
    # Only visible sash positions. Right side of tree unresolved.
    for y,z,h in [(.62,6.66,1.45),(.62,4.64,1.39),(-2.05,4.64,1.39),(.62,1.55,1.99),(-2.05,1.55,1.99),(3.25,1.55,1.99)]:
        box(7.94,8.03,y-.49,y+.49,z-.07,z+h+.07,rail)
        box(8.02,8.05,y-.39,y+.39,z,z+h,'#393736','glass')
        for a in (y-.414,y+.414):
            box(8.01,8.09,a-.033,a+.033,z-.04,z+h+.04,'#dbcabb')
        box(8.04,8.11,y-.43,y+.43,z+h*.49,z+h*.52,'#d1bdad')
        box(8.02,8.16,y-.5,y+.5,z-.08,z+.02,lip)
        if not lod:
            for a in [-.13,.13]:
                box(8.045,8.066,y+a-.01,y+a+.01,z+.5*h,z+h,'#b9aa99')
    # Side approach on the south return. Last tread follows crossfall.
    stone='#aba698'
    steps=Mesh()
    for j in range(5):
        d=5.57+.30*j
        left=.86-.164*(j+1)
        right=.86-.153*(j+1)
        base=-.75-.01*j
        steps.extrude([(7.62,base),(9.45,base),(9.45,right),(7.62,left)],d,d+.30,'concrete',stone)
    w.add(steps,yaw=radians(-90))
    box(9.45,9.73,-6.98,-5.56,-.81,.76,'#858278','concrete')
    box(9.43,9.75,-7.01,-5.55,.745,.81,stone,'stone')
    for x in (7.69,9.36):
        for y,z,H in [(-5.49,.83,1.75),(-6.93,.03,.99)]:
            w.tube((x,y,z),(x,y,H),.027,n=8,slot='metal',color='#42413e')
        w.tube((x,-6.93,.99),(x,-5.49,1.75),.031,n=8,slot='metal',color='#474746')
    m.add(w,yaw=radians(13))
