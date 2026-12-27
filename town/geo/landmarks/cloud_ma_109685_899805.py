"""Pediment house with a verandah turning onto the south drive."""
from mesh import Mesh
from math import pi

NAME = 'west_wrap_porch'
IDS = ['ma-109685_899805']


def build(b, lod, m, pieces):
    a = Mesh()
    box = a.box
    ivory, wood, gray = '#e2dbc9','#faf3df','#625f5a'
    # Main ridge and two successively lower rear roofs.
    for l,r,s,n,y,e,h,c in [(-13.34,-2.02,-5.53,5.01,-.61,6.27,9.27,gray),
                            (-2.02,7.66,-4.33,3.97,-.53,4.67,7.12,'#716e69'),
                            (7.66,18.07,-2.65,3.96,.26,2.75,4.02,'#827c73')]:
        box(l,r,s,n,-.59,.48,'stone','#77736d')
        a.extrude([(s,.48),(n,.48),(n,e-.13),(y,h-.13),(s,e-.13)],l,r,'clapboard',ivory)
        for u,v,j,k in [(s-.21,y,e-.11,h),(y,n+.21,h,e-.11)]:
            a.extrude([(u,j-.15),(v,k-.15),(v,k),(u,j)],l-.29,r+.13,'roof_asphalt',c)
            a.extrude([(u,j-.33),(v,k-.33),(v,k-.05),(u,j-.05)],l-.34,l-.28,'wood',wood)
        for edge in (s,n):
            box(l-.16,r+.08,edge-.11,edge+.11,e-.3,e-.16,'wood',wood)
    for x,y in [(-8.36,-.52),(-2.08,-1.44)]:
        box(x-.31,x+.31,y-.32,y+.32,7.8,10.56,'brick','#875644')
        box(x-.35,x+.35,y-.36,y+.36,10.56,10.75,'stone','#66594a')
    for j in range(3):
        box(-13.52-.09*j,-13.3,-5.65,5.13,5.87+j*.13,6+j*.13,'wood',wood)

    # Two cross gables project through the south plane of the ell.
    for x in (.37,5.48):
        f=Mesh()
        f.extrude([(x-1,4.48),(x+1,4.48),(x+1,5.89),(x,6.47),(x-1,5.89)],1.54,4.32,'clapboard',ivory)
        f.extrude([(x-1.1,5.79),(x,6.43),(x+1.1,5.79),(x+1.1,5.94),(x,6.58),(x-1.1,5.94)],1.54,4.49,'roof_asphalt',gray)
        a.add(f,yaw=-pi/2)

    def light(x,y,z,angle,w=.79,h=1.54):
        f=Mesh()
        q=f.box
        q(-w/2,w/2,-.045,.008,0,h,'glass','#464945')
        if not lod:
            for u in (-w/2,w/2):
                q(u-.056,u+.056,-.132,.01,.034,h-.034,'wood',wood)
            for v in (0,h/2,h):
                q(-w/2-.07,w/2+.07,-.147,.02,v-.033,v+.033,'paint',wood)
            q(-w/2-.12,w/2+.12,-.19,.027,-.106,-.033,'wood',wood)
            q(-w/2-.139,w/2+.139,-.19,.027,h+.033,h+.122,'wood',wood)

        a.add(f,(x,y,z),angle)

    for y in (3.23,-.07,-3.17):
        light(-13.34,y,3.87,-pi/2,.86,1.65)
    for y in (-.09,-3.2):
        light(-13.34,y,1.24,-pi/2,.84,1.74)
    for x in (-11.64,-8.97,-5.05,-3.32):
        for z in (1.18,3.94):
            light(x,5.01,z,pi)
    for x in (-11.68,-8.75,-5.85,-3.62):
        light(x,-5.53,4.02,0)
        if x!=-8.75:
            light(x,-5.53,1.15,0)
    for x in (.37,5.48):
        light(x,-4.32,4.81,0,.72,.9)
        light(x,-4.33,1.14,0)
    for x in (-.42,2.43,5.74):
        light(x,3.97,1.33,pi)
    for x in (9.77,13.31,16.36):
        light(x,3.96,.96,pi,.82,1.13)
        light(x,-2.65,.96,0,.82,1.13)
    for y in (-1.07,1.95):
        light(18.07,y,.89,pi/2,.74,1.06)

    # Return porch with a break opposite the side door.
    box(-15.29,-13.34,-7.26,5,-.55,.44,'wood','#a39988')
    box(-13.34,-3.05,-7.26,-5.53,-.56,.44,'wood','#a39988')
    # Mitre the roof at the outside corner.
    canopy=Mesh()
    canopy.extrude([(-15.51,3.14),(-13.33,3.63),(-13.33,3.81),(-15.51,3.32)],-5.07,7.41,'roof_asphalt',gray)
    canopy.v=[(x-(y+15.51)*1.92/2.18 if x>7 else x,y,z) for x,y,z in canopy.v]
    a.add(canopy,yaw=-pi/2)
    wing=Mesh()
    wing.extrude([(-7.43,3.14),(-5.51,3.63),(-5.51,3.81),(-7.43,3.32)],-13.35,-2.95,'roof_asphalt',gray)
    wing.v=[(-15.51+(y+7.43)*2.18/1.92 if x<-13 else x,y,z) for x,y,z in wing.v]
    a.add(wing)
    def post(x,y):
        box(x-.093,x+.093,y-.093,y+.093,.43,3.31,'wood',wood)
        if not lod:
            for z in (.44,2.99):
                box(x-.139,x+.139,y-.139,y+.139,z,z+.21,'wood',wood)
    for y in (4.8,1.48,-2.32,-4.87,-7.09):
        post(-15.1,y)
    for x in (-12.6,-9.68,-7.82,-5.31,-3.22):
        post(x,-7.09)
    for x,y,d,angle in [(-15.1,-7.09,8.57,pi/2),(-15.1,-7.09,5.42,0),(-7.82,-7.09,4.6,0)]:
        rail=Mesh()
        for z in (.58,1.36,3.04):
            rail.box(0,d,-.059,.059,z,z+.085,'wood',wood)
        if not lod:
            for j in range(1,int(d/.14)):
                t=d*j/int(d/.14)
                rail.box(t-.022,t+.022,-.022,.022,.665,1.36,'wood',wood)
        a.add(rail,(x,y,0),angle)
    # The northern bay projects under the verandah roof.
    bay = Mesh()
    # Extend 45 mm into the sloping soffit, short of the shingle face.
    def cap(x):
        return 3.14 + (x+15.51)*.49/2.18 + .045
    bay.extrude([(-14.96,.44),(-13.34,.44),(-13.34,cap(-13.34)),
                 (-14.96,cap(-14.96))],-4.74,-1.57,'clapboard',ivory)
    a.add(bay,yaw=-pi/2)
    for y,w in [(2.24,.69),(3.62,1.17)]:
        light(-14.96,y,1.01,-pi/2,w,1.96)
    light(-14.19,1.57,1.14,0,.71,1.61)
    for x,y,angle in [(-8.75,-5.53,0)]:
        door=Mesh()
        door.box(-.54,.54,-.059,.01,.44,2.75,'wood','#584633')
        door.box(-.41,.41,-.078,-.059,1.34,2.64,'glass','#353d3b')
        for u in (-.6,.6):
            door.box(u-.06,u+.06,-.16,.015,.44,2.75,'wood',wood)
        door.box(-.75,.75,-.2,0,2.75,2.89,'wood',wood)
        if not lod:
            for u in (-.212,.212):
                door.box(u-.17,u+.17,-.086,-.059,.59,1.22,'wood','#6d563c')
            door.box(-.42,.42,-.103,-.078,1.94,1.987,'wood',wood)
            door.box(-.61,.61,-.22,0,.445,.47,'metal','#867559')
        door.tube((.44,-.06,1.46),(.44,-.19,1.46),.038,n=6,color='#af9056')
        a.add(door,(x,y,0),angle)
    # Fascia follows both runs of the porch, broken at the flight.
    for l,r in [(-15.28,-9.57),(-7.93,-3.05)]:
        box(l,r,-7.3,-7.26,.294,.437,'paint',wood)
    box(-15.33,-15.29,-7.26,5,.291,.439,'paint',wood)
    for j in range(1,3):
        box(-9.57,-7.93,-7.26-.33*j,-7.26-.33*(j-1),-.46,.44-.17*j,'stone','#948c7f')
    m.add(a,yaw=.0276)
