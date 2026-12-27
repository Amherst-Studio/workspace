"""Former tavern, tour pp61-62. West and south photographed, north entry
documented. Rear rhythm and fine joinery inferred. Ground falls at west."""
from math import pi
from mesh import Mesh

NAME='common_tavern'
IDS=['ma-109686_899610']

def build(b,lod,m,pieces):
    h=Mesh()
    B=h.box
    milk='#fbf7fc'
    ivory='#fffdf7'
    shutter='#272f2c'
    glass='#37454d'
    B(-6.02,6.02,-6.68,6.68,-.78,.32,'stone','#726959')
    B(-6.02,6.02,-6.68,6.68,.32,6.86,'clapboard',milk)
    # N-S ridge shifted slightly east. Wide continuous entablature under returns.
    B(-6.14,6.14,-6.8,6.8,6.43,6.94,'paint',ivory)
    B(-6.31,6.31,-6.94,6.94,6.91,7.08,'paint',milk)
    B(-6.17,6.17,-6.83,6.83,6.39,6.53,'paint',ivory)
    roof=Mesh()
    roof.extrude([(-6.17,7.08),(-.56,10.31),(6.17,7.08)],-6.75,6.75,'clapboard',milk)
    roof.extrude([(-6.47,6.91),(-.56,10.34),(6.47,6.91),(6.47,7.08),(-.56,10.51),(-6.47,7.08)],-7,7,'roof_slate','#615f60')
    for y in [-6.95,6.78]:
        roof.extrude([(-6.34,6.81),(-.56,10.16),(6.34,6.81),(6.34,6.99),(-.56,10.34),(-6.34,6.99)],y,y+.16,'paint',ivory)
    h.add(roof,yaw=pi/2)
    for x in [-1,1]:
        for y in [-1,1]:
            B(x*5.54,x*6.145,y*6.19,y*6.81,-.75,.26,"stone","#766e65")
            B(x*5.58,x*6.13,y*6.23,y*6.79,.31,6.42,'paint',ivory)
            B(x*5.5,x*6.18,y*6.16,y*6.84,6.17,6.38,'paint',milk)
            B(x*5.51,x*6.17,y*6.17,y*6.82,.25,.55,'paint',milk)
    for y in [-3.93,3.74]:
        B(-3.78,-2.97,y-.43,y+.43,8.04,10.26,'brick','#734032')
        B(-3.86,-2.89,y-.51,y+.51,10.18,10.38,'brick','#794b3d')
        B(-3.7,-3.03,y-.35,y+.35,10.37,10.42,'metal','#443b34')

    def elevation(x,y,angle,bays,entry=False,attic=False):
        f=Mesh()
        F=f.box
        for u in bays:
            for z in [1.03,4.04]:
                if u==0 and entry and z<2:continue
                if not lod:F(u-.55,u+.55,-.084,.015,z,z+1.85,'paint',ivory)
                F(u-.45,u+.45,-.101,.01 if lod else -.08,z+.105,z+1.75,'glass',glass)
                for s in [-1,1]:
                    F(u+.58*s,u+1.0*s,-.11,.01,z,z+1.84,'wood',shutter)
                    if not lod:
                        for j in range(2):
                            F(u+.64*s,u+.94*s,-.127,-.105,z+.09+j*.9,z+.85+j*.9,"wood","#1e2827")
                        F(u+.46*s,u+.54*s,-.154,-.078,z+.05,z+1.83,'paint',ivory)
                if not lod:
                    F(u-.63,u+.63,-.19,.02,z-.065,z+.04,'paint',milk)
                    F(u-.48,u+.48,-.16,-.099,z+.89,z+.965,'paint',ivory)
                    F(u-.014,u+.014,-.12,-.095,z+.11,z+1.74,'paint',milk)
                    for j in [.37,.64,1.21,1.48]:
                        F(u-.44,u+.44,-.118,-.098,z+j,z+j+.016,'paint',milk)
        if attic:
            F(-.51,.51,-.17,-.05,7.49,9.08,'paint',ivory)
            F(-.41,.41,-.19,-.165,7.58,8.97,'glass',glass)
            F(-.43,.43,-.22,-.18,8.21,8.28,'paint',ivory)
            for s in [-1,1]:F(.54*s,.95*s,-.18,-.055,7.5,9.04,'wood',shutter)
        if entry:
            # Recess between paired pilasters, glazed sidelights and transom
            F(-1.34,1.34,-.12,.03,.38,3.29,'paint',ivory)
            F(-.98,.98,-.142,-.11,.58,2.96,'glass',glass)
            F(-.63,.63,-.17,-.14,.475,2.54,'wood','#513125')
            F(-1.42,1.42,-.37,.02,3.05,3.24,'paint',milk)
            F(-1.52,1.52,-.45,.04,3.23,3.36,'paint',ivory)
            F(-1,1,-.23,-.13,2.49,2.62,'paint',ivory)
            for s in [-1,1]:
                F(.58*s,.69*s,-.25,-.13,.465,2.57,'paint',ivory)
                F(1.01*s,1.29*s,-.29,-.09,.41,3,'paint',milk)
                if not lod:
                    F(.93*s,1.37*s,-.34,-.08,2.79,3.01,'paint',ivory)
                    for j in range(2):
                        F(s*.08,s*.49,-.21,-.164,.62+j*.92,1.39+j*.92,'wood','#693e2a')
                    for j in range(4):
                        v=s*(1.045+.067*j)
                        F(v-.018,v+.018,-.324,-.27,.58,2.76,"paint",ivory)
                    F(.97*s,1.34*s,-.35,-.1,.42,.64,"paint",milk)
                    for j in range(6):
                        F(.68*s,.99*s,-.197,-.14,.71+j*.31,.75+j*.31,'paint',ivory)
                    for j in range(3):
                        F(s*(.13+j*.32),s*(.17+j*.32),-.19,-.14,2.61,2.95,'paint',ivory)
            if not lod:F(.44,.52,-.28,-.17,1.29,1.48,'metal','#bd9954')
            for j in range(0 if attic else 2,4):
                F(-1.31,1.31,-1.56+.32*j,.015,-.7 if j==(0 if attic else 2) else -.23+.17*(j-1),-.23+.17*j,'stone','#948e84')
            F(-1.29,1.29,-.38,.014,.28,.47,'stone','#aaa29a')
        h.add(f,(x,y,0),angle)
    elevation(-6.02,0,-pi/2,[-4.75,-2.5,0,2.5,4.75],True)
    elevation(0,-6.68,0,[-4.37,-2.19,0,2.19,4.37],False,True)
    elevation(0,6.68,pi,[-4.37,-2.19,0,2.19,4.37],True,True)
    elevation(6.02,0,pi/2,[-4.6,-2.32,0,2.32,4.6])
    m.add(h,yaw=.0424)
