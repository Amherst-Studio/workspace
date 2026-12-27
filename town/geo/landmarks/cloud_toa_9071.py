"""Gambrel with three shed dormers and a lower southern connector."""
from math import radians
from mesh import Mesh

NAME='cloud_toa_9071'
IDS=['toa-9071']


def build(b,lod,m,pieces):
    w=Mesh()
    white='#d6d6cf'
    grey='#d4cdc9'
    charcoal='#30332f'
    def box(x,X,y,Y,z,Z,c=white,s='paint'):
        w.box(x,X,y,Y,z,Z,s,c)

    # East is down the negative local y axis.
    w.extrude([(-5.25,-.5),(3.91,-.5),(3.91,3.61),(3,5.48),(-.8,7.43),(-4.5,5.56),(-5.25,3.58)],-4.26,8,'clapboard',white)
    w.extrude([(-5.59,2.64),(-4.47,5.52),(-.8,7.38),(3,5.42),(4.27,2.76),(4.27,3.07),(3,5.64),(-.8,7.56),(-4.47,5.71),(-5.59,2.99)],-4.47,8.24,'roof_asphalt',grey)
    box(-4.51,8.26,-5.64,-5.48,2.65,2.89)
    box(1.14,2.6,-1.18,.23,6.36,9.22,'#c1bfb3','brick')
    box(1.07,2.67,-1.24,.29,9.21,9.33,'#888785','stone')
    # Rear low return and the offset south wing.
    w.extrude([(3.87,-.46),(6.39,-.46),(6.39,3.28),(3.87,3.65)],3.79,7.99,'clapboard',white)
    w.extrude([(3.7,3.58),(6.56,3.19),(6.56,3.35),(3.7,3.74)],3.63,8.11,'roof_asphalt',grey)
    w.extrude([(-2.26,-.44),(3.57,-.44),(3.57,3.19),(1.06,5.16),(-2.26,2.42)],-10.41,-4.25,'clapboard',white)
    w.extrude([(3.55,-.47),(4.63,-.47),(4.63,2.22),(3.55,3.11)],-10.4,-6.84,'clapboard',white)
    w.extrude([(-2.51,2.08),(1.06,5.06),(4.79,2.06),(4.79,2.29),(1.06,5.3),(-2.51,2.31)],-10.61,-4.24,'roof_asphalt','#b5b2ae')
    # Visible screened connector and partial garage leaf.
    for x in (-6.28,-5.47,-4.66):
        box(x-.36,x+.36,-2.29,-2.25,.28,2.03,'#414646','glass')
        box(x-.41,x+.41,-2.36,-2.28,.87,.93)
        box(x-.42,x-.37,-2.37,-2.25,.17,2.14)
    box(-10.24,-7.02,-2.31,-2.24,-.21,2.13,'#acaea9','wood')
    for x in [-10.25,-7.01]:
        box(x-.06,x+.06,-2.39,-2.25,-.33,2.22)
    box(-10.35,-6.93,-2.38,-2.25,2.13,2.24)
    # Clipped survey and grading surface at edge 9, in pre-yaw metres.
    ground = [
        (-7.34387, -2.3172, -.12217), (-7.02, -2.37986, -.11942),
        (-7.02, -2.3, -.11759), (-7.34054, -2.3, -.12173),
        (-7.35549, -2.3, -.12205), (-7.43279, -2.3, -.12292),
        (-7.02, -2.79645, -.1324), (-7.45662, -2.9, -.13701),
        (-7.02, -2.9, -.13494), (-9.91577, -2.3, -.15503),
        (-9.51031, -2.9, -.16357), (-10.24, -2.3, -.15606),
        (-10.24, -2.9, -.16588),
    ]
    faces = [[0,1,2,3], [0,3,4], [0,4,5], [0,6,1],
             [0,7,8,6], [7,0,5,9,10], [10,9,11,12]]
    paved = [(x,y,z+.009) for x,y,z in ground]
    boundary = set()
    for face in faces:
        for j in range(1,len(face)-1):
            w.poly([paved[i] for i in (face[0],face[j],face[j+1])],'concrete','#84817c')
        for a,d in zip(face,face[1:]+face[:1]):
            if (d,a) in boundary:
                boundary.remove((d,a))
            else:
                boundary.add((a,d))
    # Continue the perimeter below grade, including the garage jambs.
    for a,d in sorted(boundary):
        p,q=paved[a],paved[d]
        w.poly([(*p[:2],-.36),(*q[:2],-.36),q,p],'concrete','#756f67')

    def sash(x,y,z,h,width):
        a=x-width/2
        b=x+width/2
        box(a,b,y-.04,y+.02,z,z+h,'#303839','glass')
        if lod:return
        for u in (a,b):
            box(u-.045,u+.045,y-.09,y+.03,z-.04,z+h+.04)
        box(a-.09,b+.09,y-.16,y+.04,z-.1,z+.01)
        box(a-.07,b+.07,y-.12,y+.07,z+h-.02,z+h+.07)
        box(a,b,y-.068,y-.036,z+h*.5,z+h*.5+.04)
        if not lod:
            for j in (1,2):
                u=a+j*width/3
                box(u-.011,u+.011,y-.055,y-.031,z+.01,z+h-.01)
            for j in (1,3):
                box(a+.01,b-.01,y-.059,y-.032,z+j*h/4,z+j*h/4+.024)
    for x in [-2.49,-.84,4.61,6.26]:
        sash(x,-5.26,.86,1.49,.72)
        for u in (x-.62,x+.62):
            box(u-.17,u+.17,-5.32,-5.24,.82,2.38,charcoal,'wood')
    for x in (-1.61,1.86,5.39):
        w.extrude([(-5.48,3.33),(-4.17,5.78),(-5.48,5.55)],x-.52,x+.52,'clapboard',white)
        w.extrude([(-5.65,5.44),(-4.02,5.76),(-4.02,5.91),(-5.65,5.6)],x-.66,x+.66,'roof_asphalt',grey)
        sash(x,-5.49,3.91,1.31,.7)
    # Centre opening obscured below the belt line in the card.
    box(1.36,2.39,-5.29,-5.23,.02,2.37,'#333732','wood')
    for u in (1.26,2.49):
        box(u-.075,u+.075,-5.39,-5.22,-.23,2.49)
    box(1.09,2.67,-5.42,-5.2,2.38,2.55)
    box(1.12,2.64,-6.55,-5.24,-.37,.006,"#92908b","stone")
    # The sill bridges the 14 mm from the landing to the door.
    box(1.33,2.42,-5.37,-5.22,.002,.021,'#78736a','metal')
    m.add(w,yaw=radians(100.95))
