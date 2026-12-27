"""Whately field barn. Measured gable, inferred ventilating boards and sliders. See the matching research note for evidence and inference."""
NAME = "cloud_na312_246"
IDS = ["na312-246"]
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
    barn = Mesh()
    wall,trim = '#806653','#584940'
    for x in (-22.51,22.51):
        end(barn,x,5.21,5.15,8.58,wall,trim,1.92,lod)
    for s in (-1,1):
        sheet(barn,-22.79,22.79,0,8.71,s*5.56,5.05,'#aaaead' if s<0 else '#c1c1b9')
        barn.box(-22.31,22.31,s*5.07,s*5.21,-.38,5.17,'board_batten',wall)
        if lod: continue
        for j in range(15):
            a=-22.5+j*3
            barn.box(a,a+.115,s*5.2,s*5.31,-.19,5.13,'wood',trim)
            for dx in (.51,1.29,2.07):
                barn.box(a+dx,a+dx+.36,s*5.2,s*5.25,.38,4.72,'wood','#51483f')
                barn.box(a+dx,a+dx+.295,s*5.25,s*5.34,.4,4.7,'wood','#90705a')
        barn.box(-22.56,22.56,s*5.21,s*5.33,.18,.33,'wood',trim)
        barn.box(-22.8,22.8,s*5.55,s*5.6,4.87,5.05,'metal','#848581')
    barn.box(-22.8,22.8,-.12,.12,8.56,8.75,'metal','#c4c3ba')
    m.add(barn,yaw=.13430)
