"""White cross-gabled house. Amherst card 7765 shows the south bay,
shutters and stepped gables. Roof sections measured from spring 2024 returns.
West garage inferred from sketch and grade. Unseen sashes invented."""
import math
from mesh import Mesh

NAME = 'cloud_toa_16758'
IDS = ['toa-16758']


def build(b, lod, m, pieces):
    house = Mesh()
    B = house.box
    white, ivory, blue = '#f4f4ee', '#f5f5f3', '#414e60'
    # The two front gables overlap. Rotate the transverse rafters so the
    # eaves run along local Y and the ridge projects to the south.
    def pitch(x,y,length,half,h,rise,turn):
        r=Mesh()
        e=h-rise
        inset = half-.24
        shoulder = h-rise*inset/half-.11
        r.extrude([(-inset,e-.16),(inset,e-.16),(inset,shoulder),
                   (0,h-.11),(-inset,shoulder)],.14,length-.12,'wall_shingle',ivory)
        for a in (-half,half):
            r.extrude([(0,h),(a,e),(a,e-.12),(0,h-.12)],0,length,'roof_asphalt','#938e86')
            r.box(.015,length-.015,a-.05,a+.05,e-.14,e-.014,'paint',white)
            r.extrude([(0,h-.025),(a,e-.025),(a,e-.18),(0,h-.18)],-.052,-.006,'paint',white)
        house.add(r,(x,y,0),turn*math.pi/2)
    pitch(-10.97,.41,16.34,4.73,7.07,3.12,0)
    pitch(5.37,-5.49,10.77,4.54,7.05,3.08,1)
    pitch(7.03,-6.72,4.4,2.78,5.98,1.96,1)
    pitch(-4.46,-4.58,1.82,1.44,4.63,.98,1)
    # A short, shallow continuation of the west rake covers the entry
    # return. Its high end beds in the wing and its north end underlaps
    # the main slope. The cut edge is boxed down onto the return walls.
    corner=Mesh()
    corner.extrude([(-.91,3.984),(-.04,3.87),(-.04,3.75),(-.91,3.864)],
                   0,1.47,'roof_asphalt','#938e86')
    corner.extrude([(-1.13,3.96),(-.22,3.79),(-.22,3.67),(-1.13,3.67)],
                   .15,1.43,'wall_shingle',ivory)
    house.add(corner,(0,-5.49,0),math.pi/2)
    B(.015,.095,-5.47,-4.29,3.69,3.86,'paint',white)
    B(.04,.89,-5.54,-5.48,3.72,3.86,'paint',white)
    # Broad concrete exposure west, below the shingled skirt.
    def side(x,y,quarter,length,lights,low=-.63,top=4.12):
        w=Mesh()
        def panel(l,r,z,h,c=ivory,d=0,slot='clapboard'):
            if r>l and h>z:
                w.poly([(l,d,z),(r,d,z),(r,d,h),(l,d,h)],slot,c)
        def stick(l,r,z,h,c=white,d=-.055):
            w.box(l,r,d,.12,z,h,'paint',c,skip='b' if d<-.07 else 'bdu')
        last=0
        for u,width,kind in lights:
            l,r=u-width/2,u+width/2
            z,h={'entry':(.675,3.03),'garage':(-1.74,.47),'cellar':(.26,.58),
                 'pair':(1.72,3.12),'single':(1.72,3.12),'bow':(1.71,3.12)}[kind]
            panel(last,l,low,top)
            panel(l,r,low,z)
            panel(l,r,h,top)
            last=r
            door=kind in ('entry','garage')
            panel(l,r,z,h,white if door else '#283b43',.105,'paint' if door else 'glass')
            for a in (l,r):
                stick(a-.047,a+.047,z,h)
            for k in ((h,) if kind=='garage' else (z,h)):
                stick(l-.064,r+.064,k-.045,k+.045,white,-.095)
            if kind in ('pair','single','bow') and quarter==0:
                for a in (l-.38,r+.06):
                    stick(a,a+.32,z,h,blue,-.035)
                    if not lod:
                        for j in range(12):
                            stick(a+.03,a+.29,z+.08+j*.109,z+.103+j*.109,'#536174',-.061)
            if kind=='bow':
                for j in range(4):
                    a=l+j*width/4
                    depth=-.34 if j in (1,2) else -.18
                    w.box(a,a+width/4,depth,.03,z,h,'glass','#263537',skip='du')
                    stick(a-.026,a+.026,z,h,white,depth-.032)
                stick(l,r,z-.08,z,white,-.41)
                stick(l,r,h,h+.54,white,-.41)
            if kind=='entry':
                if not lod:
                    for k in (.94,1.62):
                        for a in (u-.39,u+.04):
                            stick(a,a+.34,k,k+.57,'#e1dfd6',.065)
                for a in (l+.1,r-.19):
                    w.box(a,a+.09,.071,.11,z+.3,h-.18,'glass','#384449')
                if not lod:
                    w.box(l+.35,r-.35,.068,.11,h-.46,h-.19,'glass','#34404a')
                    stick(r-.33,r-.27,z+.88,z+1.04,'#765c40',.015)
                    for a in (l-.19,r+.19):
                        stick(a-.07,a+.07,2.48,2.77,'#343942',-.13)
                        w.box(a-.053,a+.053,-.15,-.122,2.52,2.73,'lit_glass','#dfd7bd')
            if kind in ('single','pair'):
                stick(l,r,2.39,2.43)
                if kind=='pair':
                    stick(u-.04,u+.04,z,h)
                if not lod:
                    for a in range(1,6 if kind=='pair' else 3):
                        p=l+width*a/(6 if kind=='pair' else 3)
                        stick(p-.012,p+.012,z+.03,h-.03,white,.04)
                    stick(l+.03,r-.03,2.71,2.736,white,.042)
            if kind=='garage' and not lod:
                for j in range(4):
                    stick(l,r,z+.13+j*.51,z+.155+j*.51,'#abaeae',.061)
        panel(last,length,low,top)
        # The lower panels are concrete except for the garage opening.
        if quarter!=3:
            panel(0,length,low,.19,'#97958e',-.018,'concrete')
        for a in (.08,length-.08):
            stick(a-.055,a+.055,.2,min(4,top-.04))
        house.add(w,(x,y,0),quarter*math.pi/2)
    side(-10.65,-3.99,0,10.97,[(2.02,1.08,'single'),(6.19,2.31,'bow'),(9.53,1.39,'entry')],-1.92)
    side(.32,-3.99,3,1.23,[],top=3.845)
    side(.32,-5.22,0,4.15,[(2.18,1.81,'pair')],top=3.845)
    side(4.47,-5.22,3,1.23,[])
    side(4.47,-6.45,0,5.08,[(2.56,1.89,'pair')])
    side(9.55,-6.45,1,11.43,[(4.13,1.05,'single'),(8.5,1.77,'pair')],-.88)
    side(9.55,4.98,2,20.2,[(2.8,2,'pair'),(6.5,1.08,'single'),(10.4,1.86,'pair'),
                          (14.1,1,'single'),(17.9,1.7,'pair')],-2.31)
    side(-10.65,4.98,3,8.97,[(2.18,3.03,'garage'),(6.33,1.22,'single')],-2.36)
    # Drive falls more rapidly at the north jamb.
    for a,c,z,q in [(1.27,2.79,-2.134,-2.14),(2.79,4.31,-2.14,-2.14)]:
        house.poly([(-12.35,a,z),(-10.545,a,-1.74),(-10.545,c,-1.74),(-12.35,c,q)],'concrete','#99958e')
    # Drop the exposed cheeks below the west grade, including the
    # downhill jamb, and carry the slab through the recessed door plane.
    for y,z,reverse in [(1.27,-2.134,False),(4.31,-2.14,True)]:
        cheek=[(-12.35,y,-2.34),(-10.545,y,-2.34),(-10.545,y,-1.74),(-12.35,y,z)]
        house.poly(cheek[::-1] if reverse else cheek,'concrete','#8c8982')
    house.poly([(-12.35,4.31,-2.34),(-12.35,1.27,-2.34),
                (-12.35,1.27,-2.134),(-12.35,4.31,-2.14)],'concrete','#8c8982')
    for x,y in [(-4.46,-3.99),(2.5,-5.22),(7.03,-6.45)]:
        if lod:
            house.poly([(x-.4,y-.054,.31),(x+.4,y-.054,.31),
                        (x+.4,y-.054,.62),(x-.4,y-.054,.62)],"paint",white)
            house.poly([(x-.34,y-.069,.36),(x+.34,y-.069,.36),
                        (x+.34,y-.069,.57),(x-.34,y-.069,.57)],"glass","#273337")
            continue
        B(x-.4,x+.4,y-.054,y+.02,.31,.62,"paint",white)
        B(x-.34,x+.34,y-.069,y-.05,.36,.57,"glass","#273337")
    B(-2.18,-.08,-4.92,-3.94,-.24,.63,'wood','#69645f')
    for j in range(2):
        B(-1.79,-.25,-5.55+j*.315,-5.235+j*.315,-.26,.29+j*.17,'wood','#625e59')
    for x in (-1.86,-.18):
        for y,z in [(-5.48,.29),(-4.87,.63),(-4.09,.63)]:
            B(x-.059,x+.059,y-.06,y+.06,z-.15,z+.87,'wood',white)
        B(x-.054,x+.054,-4.91,-4,1.44,1.53,'wood',white)
        house.tube((x,-5.48,1.14),(x,-4.87,1.47),.049,n=6,slot='wood',color=white)
    if not lod:
        for x,y in [(-10.46,-4.05),(9.37,-6.51),(9.36,5.04)]:
            B(x,x+.08,y-.04,y+.04,.06,3.95,'paint',white)
        B(-10.85,-10.62,-.5,-.19,.12,.66,'metal_panel','#73777a')
    m.add(house,yaw=math.radians(15.45))
