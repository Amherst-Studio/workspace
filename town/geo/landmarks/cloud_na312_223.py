"""Isolated field barn. Rust and pale repairs visible overhead. Timber shutter layout inferred. See the matching research note for evidence and inference."""
NAME = "cloud_na312_223"
IDS = ["na312-223"]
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
    a=Mesh()
    for x in (-22.85,22.85):
        end(a,x,5.07,4.94,7.96,'#755546','#59453a',1.76,lod)
    for s in (-1,1):
        sheet(a,-23.11,23.11,0,8.09,s*5.43,4.83,'#886655')
        a.box(-22.65,22.65,s*4.94,s*5.07,-.4,4.98,'board_batten','#765245')
        if lod: continue
        for j in range(18):
            x=-22.63+j*2.51
            a.box(x,x+.11,s*5.06,s*5.18,-.23,4.94,'wood','#5c463c')
            a.box(x+.25,x+2.33,s*5.07,s*5.12,.43,4.35,'board_batten','#815d4a' if j%4 else '#705041')
            for z in (.6,4.04):
                a.box(x+.22,x+2.36,s*5.12,s*5.19,z,z+.13,'wood','#60483b')
            a.box(x+1.23,x+1.31,s*5.12,s*5.17,.46,4.31,'wood','#574436')
        a.box(-23.1,23.1,s*5.4,s*5.46,4.69,4.84,'metal','#644d42')
    if not lod:
        for x,w,y,d in [(11,1.2,-4.6,2.5),(13,.8,-4.3,2.4),(17,2.9,-5.2,4.6),(20,1.4,-3.8,3),(-2,1,-2,1.4)]:
            sheet(a,x,x+w,y,8.121+.6*y,y+d,8.121+.6*(y+d),'#a9a699')
    a.box(-23.12,23.12,-.1,.1,8,8.13,'metal','#afa493')
    m.add(a,yaw=-.03104)
