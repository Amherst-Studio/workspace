"""Long north–south barn. Scanned ridge and eaves, inferred tall hinged drying panels. See the matching research note for evidence and inference."""
NAME = "cloud_na312_238"
IDS = ["na312-238"]
from mesh import Mesh
import math

def end(m, x, half, eave, peak, wall, trim, width, lod):
    # Coordinates along the gable and out from it. Recess the sliding leaves.
    face = Mesh()
    face.poly([(-half,0,eave),(half,0,eave),(0,0,peak)],'board_batten',wall)
    box = face.box
    box(-half,-width,0,.2,-.45,eave,'board_batten',wall)
    box(width,half,0,.2,-.45,eave,'board_batten',wall)
    box(-width,width,0,.2,4.05,eave,'board_batten',wall)
    box(-width,width,.14,.24,-.3,4.05,'wood',trim)
    if not lod:
        for s in (-1,1):
            box(s*width-.08,s*width+.08,-.09,.13,-.2,4.12,'wood',trim)
            box(s*.022,s*width,.09,.14,.04,4,'board_batten',wall)
            for z in (.26,2.05,3.81):
                box(s*.04,s*(width-.04),.03,.09,z,z+.12,'wood',trim)
            box(s*.19-.024,s*.19+.024,-.035,.1,1,1.32,'metal','#343735')
        box(-width*2,width*2,-.17,0,4.14,4.26,'metal','#514e47')
        box(-width,width,-.21,.22,-.1,.05,'concrete','#898578')
        box(-.45,.45,-.04,0,eave+.34,eave+1.26,'wood','#302c28')
        for i in range(7):
            box(-.46,.46,-.1,-.03,eave+.36+i*.13,eave+.42+i*.13,'wood',trim)
    m.add(face,at=(x,0,0),yaw=math.copysign(math.pi/2,x))

def sheet(m,a,b,ridge,peak,y,z,colour):
    m.extrude([(ridge,peak),(y,z),(y,z-.12),(ridge,peak-.12)],a,b,'roof_seam',colour)

def build(b,lod,m,pieces):
    a = Mesh()
    trim='#625952'
    for x in (-29.81,29.81):
        end(a,x,4.975,5.65,8.62,'#776359',trim,2.14,lod)
    for s in (-1,1):
        sheet(a,-30.04,30.04,0,8.75,5.45*s,5.48,'#c4c5c1')
        a.box(-29.61,29.61,s*4.81,s*4.975,-.55,5.69,'board_batten','#65544c')
        if lod: continue
        for z in (.17,2.69,5.19):
            a.box(-29.8,29.8,s*4.97,s*5.09,z,z+.14,'wood',trim)
        for j in range(20):
            x=-29.6+j*2.96
            for z in (.35,2.87):
                for u in (.08,1.53):
                    a.box(x+u,x+u+1.34,s*4.968,s*5.015,z,z+2.25,'board_batten','#806d61' if j%3 else '#77665b')
                    a.box(x+u,x+u+.07,s*5.01,s*5.09,z,z+2.26,'wood','#958377')
                    for h in (.22,1.96):
                        a.box(x+u,x+u+.33,s*5.08,s*5.12,z+h,z+h+.07,'metal','#453f39')
        for x in (-29.66,29.66):
            a.box(x-.11,x+.11,s*4.96,s*5.16,-.4,5.64,'wood',trim)
        a.box(-30,30,s*5.4,s*5.48,5.29,5.47,'metal','#adafa8')
    a.box(-30,30,-.11,.11,8.65,8.78,'metal','#ddded7')
    m.add(a,yaw=-1.44156)
