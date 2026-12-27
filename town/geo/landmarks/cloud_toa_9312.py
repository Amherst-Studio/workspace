"""Gaylord gabled house, card 3187 looking north. Sloping metal east roof,
cross ridge and clipped high north roof from B24. Unseen bays inferred.
"""
from math import pi
from mesh import Mesh

NAME = 'cloud_toa_9312'
IDS = ['toa-9312']


def build(b,lod,m,pieces):
    h=Mesh()
    box=h.box
    trim,siding,blue='#e1dfd3','#728593','#48545e'
    seam,light,stone='#a49e93','#d6d2c6','#777670'
    glass='#313d40'

    def section(mesh,x,X,profile,material,base):
        mesh.extrude([(profile[0][0],base),(profile[-1][0],base)]+profile[::-1],x,X,'clapboard',siding)
        for (u,z),(v,w) in zip(profile,profile[1:]):
            mesh.extrude([(u,z),(v,w),(v,w+.13),(u,z+.13)],x-.16,X+(.45 if mesh is h else .16),'roof_seam',material)
            for end,d in [(x,-1),(X,1)]:
                t=end+d*(.45 if mesh is h and d>0 else .16)
                mesh.extrude([(u,z-.15),(v,w-.15),(v,w),(u,z)],t-.04,t+.04,'wood',trim)

    def lengthwise(y,Y,profile,material,base):
        a=Mesh()
        section(a,y,Y,[(-x,z) for x,z in reversed(profile)],material,base)
        h.add(a,yaw=pi/2)

    # Cross ridge and the projecting south gable over the open porch.
    section(h,-5.91,2.94,[(-7.13,6.09),(-3.09,10.02),(.28,6.71)],seam,.29)
    box(-5.91,2.94,-7.13,.28,-.97,.29,'concrete',stone)
    lengthwise(-10.33,-4.86,[(-5.89,5.85),(-2.76,9.03),(.25,5.91)],seam,3.57)
    box(-5.89,.25,-9.02,-7.13,-.94,3.58,'clapboard',siding)
    box(-5.91,.25,-10.36,-9.02,.54,.72,'wood',blue)
    box(-5.97,.31,-10.48,-10.27,5.65,5.9,'wood',trim)
    # High back roof breaks from the east pitch to a shallow crown.
    lengthwise(-2.71,3.38,[(-5.39,8.73),(-.48,9.66),(.6,9.37),(3.36,6.57)],light,5.98)
    box(-6.53,2.88,.28,3.38,.33,6.12,"clapboard",siding)
    h.extrude([(.28,6.1),(3.38,6.1),(3.38,6.39),(.28,6.39)],-6.62,-5.38,"roof_seam",light)
    lengthwise(3.38,7.81,[(-7.66,6.34),(-4.95,8.45),(-4.93,9.49),(.35,9.46),(2.88,7.05)],light,.34)
    box(-6.53,2.92,.28,3.38,-.83,.33,'stone',stone)
    box(-7.66,2.92,3.38,7.81,-.89,.34,'stone',stone)
    # Stepped eaves on the east. The right-hand return is lower than the ridge.
    for y,Y,r,z in [(-7.13,-.72,5.38,3.56),(-.72,1.2,6.46,3.03),
                    (1.2,4.48,7.75,3.39),(4.48,7.81,9.28,2.5)]:
        top=5.24 if y<1 else 7.08
        q=Mesh()
        q.extrude([(-r,.35),(-2.875,.35),(-2.875,top),(-r,z)],y,Y,'clapboard',siding)
        q.extrude([(-r-.19,z-.12),(-2.875,top),(-2.875,top+.13),(-r-.19,z+.01)],y,Y,'roof_seam',seam)
        q.box(y,Y,-r-.24,-r-.14,z-.27,z-.11,'metal',trim)
        h.add(q,yaw=pi/2)
        box(2.875,r,y,Y,-.98,.35,'concrete',stone)
    box(.25,2.94,-8.77,-7.13,-.89,3.44,'clapboard',siding)
    h.extrude([(-8.94,3.44),(-7.08,3.76),(-7.08,3.9),(-8.94,3.58)],.21,3.08,'roof_seam',seam)
    h.extrude([(-10.62,3.46),(-8.98,4.01),(-8.98,4.15),(-10.62,3.6)],-5.99,.33,'roof_asphalt','#635e57')
    box(-5.99,.33,-10.68,-10.56,3.33,3.49,'wood',trim)
    # Louvered upper light and board panel below, as on the card.
    box(-3.28,-2.22,-10.4,-10.31,6.17,7.97,'glass',glass)
    for x in (-3.31,-2.19):
        box(x-.045,x+.045,-10.46,-10.3,6.11,8.01,'wood',trim)
    for j in range(6):
        box(-3.285,-2.215,-10.52,-10.39,6.14+j*.355,6.19+j*.355,'metal','#aba99d')
    box(-3.49,.19,-10.391,-10.32,4.29,5.55,'wood','#cb9048')
    if not lod:
        for x in (-2.58,-1.65,-.72):
            box(x-.02,x+.02,-10.406,-10.39,4.3,5.53,'wood','#84654b')
        for j in range(13):
            x=-5.56+j*.68
            h.tube((x,-7.11,6.25),(x,-3.1,10.16),.021,slot='metal',color='#847e77')
    # Flush roof lights on the steep south face.
    for x,y in [(-.32,-4.36),(1.85,-4.28),(2.39,-6.31)]:
        z=6.22+(y+7.13)*.973
        h.extrude([(y,z),(y+.49,z+.477),(y+.49,z+.575),(y,z+.098)],x-.4,x+.4,'metal',trim)
        h.extrude([(y+.05,z+.14),(y+.44,z+.52),(y+.44,z+.54),(y+.05,z+.16)],x-.34,x+.34,'glass',glass)

    def window(x,y,yaw,z,w=1.04,height=1.31):
        f=Mesh()
        r=w/2
        f.box(-r,r,-.046,.012,0,height,'glass',glass)
        if not lod:
            for u in (-r,0,r):
                f.box(u-.041,u+.041,-.117,.018,.01,height-.01,'wood',trim)
            for v in (0,height):
                f.box(-r-.082,r+.082,-.145,.003,v-.05,v+.05,'wood',trim)
        h.add(f,(x,y,z),yaw)

    for x in (-3.46,-2.18,-.89):
        window(x,-9.02,0,1.45,1.11,1.78)
    for x in (3.59,4.83):
        window(x,-7.13,0,1.13,.96,1.12)
    for x in (-4.93,1.52):
        window(x,7.81,pi,1.1,1.51)
        window(x,7.81,pi,4.32,1.51)
    for x in (-1.92,4.61,7.54):
        window(x,7.81,pi,.94,1.24)
    for y in (-7.96,-5.19,-2.06):
        window(-5.91,y,-pi/2,1.22)
        window(-5.91,y,-pi/2,4.22)
    for x,y in [(-6.53,1.83),(-7.66,5.59)]:
        for z in (1.12,4.38):
            window(x,y,-pi/2,z,1.4)
    for x,y in [(5.38,-5.75),(5.38,-2.06),(6.46,.36),(7.75,2.89),(9.28,6.19)]:
        window(x,y,pi/2,.98,1.32,1.08)

    for x,y,z in [(-4.98,-9.02,.72),(1.94,-8.77,.11)]:
        box(x-.51,x+.51,y-.07,y+.02,z,z+2.22,'wood','#673934' if x<0 else trim)
        window(x,y-.07,0,z+.95,.75,1.11)
        for u in (-.562,.562):
            box(x+u-.059,x+u+.059,y-.16,y+.01,z,z+2.23,'wood',trim)
        box(x-.68,x+.68,y-.2,y+.02,z+2.22,z+2.36,'wood',trim)
        if not lod:
            for t in (.18,.54):
                box(x-.37,x+.37,y-.1,y-.07,z+t,z+t+.26,'wood',blue)
            h.tube((x+.42,y-.07,z+.86),(x+.42,y-.23,z+.86),.05,slot='metal',color='#9f8969')
            box(x-.93,x-.73,y-.19,y,z+1.78,z+2.08,'metal','#676154')
    for x in (-5.74,-2.9,.07):
        box(x-.086,x+.086,-10.33,-10.15,-.97,3.62,'wood',trim)
        box(x-.13,x+.13,-10.37,-10.11,3.21,3.41,'wood','#c5c1b6')
    box(-5.91,.25,-10.31,-10.2,-.92,.54,'wood','#4e5555')
    box(-5.81,.12,-10.32,-10.17,1.55,1.63,'wood',trim)
    if not lod:
        for j in range(38):
            x=-5.65+j*.153
            box(x-.018,x+.018,-10.29,-10.23,.72,1.55,'wood',trim)
            box(x-.021,x+.021,-10.35,-10.3,-.88,.52,'wood','#b5b3ad')
        for j in range(8):
            z=-.77+j*.162
            box(-5.82,.18,-10.38,-10.345,z,z+.041,'wood','#acaea9')
    # The toe meets a short warped pad at the west end of the porch.
    for y,Y,z,Z in [(-10.19,-9.59,-.92,-.861),(-9.59,-8.99,-.861,-.801)]:
        v=[(-8.734,y,z),(-8.394,y,-.84),(-8.394,Y,-.84),(-8.734,Y,Z)]
        for tri in (v[:3],[v[0],v[2],v[3]]):
            h.poly(tri,'concrete',stone)
    for j in range(9):
        box(-6.186-j*.276,-5.91-j*.276,-10.19,-8.99,-1.05,.564-j*.156,'wood','#7f776c')
    for y in (-10.14,-9.04):
        h.tube((-5.9,y,1.58),(-8.36,y,.18),.039,n=6,color=trim)
        for j in range(9):
            x=-6.048-j*.276
            box(x-.025,x+.025,y-.025,y+.025,.564-j*.156,1.5-j*.155,'wood',trim)
    for y in (-10.14,-9.04):
        box(-5.95,-5.86,y-.047,y+.047,.56,1.59,"wood",trim)
        box(-8.37,-8.29,y-.047,y+.047,-.69,.23,"wood",trim)
    for j in range(3):
        box(1.24,2.64,-9.07-j*.3,-8.77-j*.3,-.72,-.055-j*.165,'concrete',stone)
    m.add(h,yaw=.287)
