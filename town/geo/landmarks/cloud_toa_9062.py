"""North approach ranch. LOOKS UNPROVEN. No source for window or leaf placement."""
from math import pi
from mesh import Mesh

NAME, IDS = 'cloud_toa_9062', ['toa-9062']


def build(b,lod,m,pieces):
    house=Mesh()
    vinyl, edge, asphalt = '#abaeac','#a1a29f','#67686b'
    def plane(points,a,b):
        profile=points+[(y,z-.14) for y,z in points[::-1]]
        house.extrude(profile,a,b,'roof_asphalt',asphalt)
        for x in (a-.035,b):
            house.extrude(profile,x,x+.035,'paint',edge)

    # Stepped northern eave. The central portion has a longer run.
    plane([(-5.69,2.59),(-.42,5.70),(4.33,2.72)],-9.72,3.35)
    plane([(-4.43,2.58),(.10,5.24),(4.47,2.56)],3.09,10.47)
    # The gable cuts follow the underside, including the set-back faces.
    def long_section(x,X,f,r):
        def underside(u):
            return 5.56-abs(u+.42)*(3.11/5.27 if u<-.42 else 2.98/4.75)
        section=[(f,-.22),(r,-.22),(r,underside(r)),(-.42,5.56),(f,underside(f))]
        house.extrude(section,x,X,'clapboard',vinyl)
        house.box(x,X,f,r,-1.55,-.22,'concrete','#858580')
    long_section(-9.34,-5.36,-4.58,3.95)
    long_section(-5.36,3.12,-5.36,3.96)

    # Rear transverse section peaks over the east end of the main range.
    return_roof=Mesh()
    return_roof.extrude([(2.58,2.57),(9.69,2.57),(9.69,2.71),(6.22,4.72),(2.58,2.71)],
                        1.21,6.13,'roof_asphalt',asphalt)
    return_roof.extrude([(2.93,-1.51),(9.33,-1.51),(9.33,2.779),(6.22,4.58),(2.93,2.764)],
                        3.95,5.78,'clapboard',vinyl)
    house.add(return_roof,yaw=pi/2)

    # The narrow west end steps around the rear notch. Preserve the open
    # canopy on the north, leaving garage openings and porch joinery unresolved.
    def low(x,X,l,r):
        outline=[(l,-.26),(r,-.26),(r,5.10-(r-.10)*2.68/4.37),
                 (.10,5.10),(l,5.10-(.10-l)*2.66/4.53)]
        house.extrude(outline,x,X,'clapboard',vinyl)
        house.box(x,X,l,r,-1.52,-.26,'concrete','#797a78')
    low(3.12,5.91,-2.18,2.17)
    low(5.91,9.41,-2.21,4.23)
    low(9.41,10.18,-4.08,4.24)
    house.box(3.13,9.43,-4.07,-2.16,2.39,2.64,'paint',edge)
    house.extrude([(4.23,-1.48),(4.96,-1.48),(4.96,2.308),(4.23,2.49)],5.97,10.16,'clapboard',vinyl)
    plane([(4.25,2.65),(5.29,2.35)],5.83,10.27)
    house.box(2.69,3.45,-3.05,-1.77,3.46,6.51,'brick','#827a72')
    house.box(2.64,3.50,-3.1,-1.72,6.51,6.62,'concrete','#adaba8')

    if not lod:
        # Rake and drip returns continue to the ends of the measured planes.
        for a,b,y,z in [(-9.72,3.35,-5.69,2.59),(3.24,10.47,-4.43,2.58),
                         (-9.72,3.35,4.33,2.72),(3.24,10.47,4.47,2.56)]:
            house.box(a+.008,b-.008,y-.035,y+.035,z-.185,z-.015,'paint',edge)
        for a,b,y in [(-9.34,-5.36,-4.58),(-5.36,3.12,-5.36),(9.41,10.18,-4.08)]:
            for i in range(19):
                z=-.16+i*.14
                house.box(a+.02,b-.02,y-.014,y+.01,z,z+.014,'clapboard','#939592')
    m.add(house,yaw=3.426)
