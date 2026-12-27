"""Board and batten Cape with staggered transverse ridges."""
from math import pi
from mesh import Mesh

NAME, IDS = 'cloud_toa_9074', ['toa-9074']


def build(b,lod,m,pieces):
    s = Mesh()
    batten, wall, casing = '#73604b','#715e45','#725d46'
    shingle, glass = '#847363','#39423e'
    def box(x,X,y,Y,z,Z,color=casing,mat='paint'):
        s.box(x,X,y,Y,z,Z,mat,color)

    # Main rake, rear shed dormer and end stack.
    section=[(-7.36,2.63),(-2.43,7.14),(2.06,2.83)]
    def skin(p,thick=.14):
        return p+[(q,z-thick) for q,z in reversed(p)]
    s.extrude(skin(section),-.21,12.33,'roof_asphalt',shingle)
    for a in (-.26,12.33):
        s.extrude(skin(section,.185),a,a+.05,'paint',casing)
    s.extrude([(-6.99,-.16),(1.69,-.16),(1.69,3.06),(-2.43,7),(-6.99,2.83)],
              .12,11.99,'board_batten',wall)
    box(.12,11.99,-6.99,1.69,-1.24,-.16,'#817a70','concrete')
    rear=[(-.95,5.46),(1.92,5.13)]
    s.extrude(skin(rear),.86,10.74,'roof_asphalt',shingle)
    s.extrude([(-.84,2.88),(1.68,2.88),(1.68,5.02),(-.84,5.30)],1,10.62,'board_batten',wall)
    box(11.43,12.29,-3.41,-2.28,5.28,8.11,'#563c34','brick')
    box(11.39,12.33,-3.45,-2.24,8.11,8.21,'#483832')
    box(.04,12.07,-7.385,-7.32,2.43,2.62)
    s.extrude(skin([(-2.04,6.82),(-.21,5.06)],.09),1.07,10.57,'metal','#41484c')

    # Light strip on the lower edge of the street pitch, broken by the peak.
    for a,b1 in ((.05,4.55),(7.91,12.15)):
        s.extrude(skin([(-7.39,2.65),(-7.03,2.98)],.054),a,b1,'metal_panel','#deded3')

    def cross(profile,y,Y,mat,col):
        wing=Mesh()
        wing.extrude([(-x,z) for x,z in profile],y,Y,mat,col)
        s.add(wing,yaw=pi/2)

    # East return, ending in the narrower rear extension.
    east=[(-9.28,2.83),(-5.19,6.62),(-2.85,4.63),(1.02,2.72)]
    cross(skin(east),-4.61,8.51,'roof_asphalt',shingle)
    cross([(-8.99,-1.25),(.69,-1.25),(.69,2.75),(-2.85,4.49),(-5.19,6.48),(-8.99,2.96)],
          -4.24,8.17,'board_batten',wall)
    extension=[(-9.29,2.8),(-6.05,5.78),(-2.74,2.66)]
    cross(skin(extension),8.13,10.36,'roof_asphalt',shingle)
    cross([(-8.98,-1.22),(-3.02,-1.22),(-3.02,2.78),(-6.05,5.64),(-8.98,2.94)],
          8.17,9.99,'board_batten',wall)
    cross(skin([(-8.95,3.22),(-5.62,6.30)],.096),2,7.76,'metal','#42484b')
    # Lower cross ridge covering the recessed walk and garage.
    fore=[(-8.03,2.59),(-4.47,6.04),(-.76,2.54)]
    cross(skin(fore),-6.60,-2.65,'roof_asphalt',shingle)
    cross(skin(fore,.19),-6.66,-6.60,'paint',casing)
    cross([(-7.66,2.28),(-1.15,2.28),(-1.15,2.77),(-4.47,5.90),(-7.66,2.81)],
          -6.19,-4.15,'board_batten',wall)
    box(-7.66,-3.48,-6.19,-4.23,-1.26,2.28,wall,'board_batten')
    box(-7.44,-3.85,-6.24,-6.18,-.27,2.12,'#52453d')
    for j in range(4):
        x=-7.23+.845*j
        box(x,x+.65,-6.28,-6.23,1.11,1.41,'#272823','glass')
    for x in (-7.51,-3.78):
        box(x-.07,x+.07,-6.29,-6.18,-.28,2.16)
    box(-7.59,-3.7,-6.31,-6.17,2.16,2.24)
    for j in range(2):
        x=-7.43+j*1.79
        h,k=(-.033,-.091,-.153)[j:j+2]
        a,b1,c,d=(x,-7.13,h-.016),(x+1.79,-7.13,k-.016),(x+1.79,-6.23,k),(x,-6.23,h)
        s.poly([a,b1,c,d],'concrete','#726e68')
        s.poly([(x,-7.13,-.48),(x+1.79,-7.13,-.48),b1,a],'concrete','#706961')
    box(-1.38,-1.19,-6.16,-5.97,-.86,2.29)
    box(-3.42,-1.42,-6.25,-4.21,-1.1,-.048,'#928473','stone')
    box(-3.23,-2.21,-4.31,-4.21,-.05,2.12)
    box(-3.14,-2.30,-4.34,-4.3,-.04,2.02,'#443028')
    box(-4.81,-4.16,-6.24,-6.17,4.06,4.91)
    for j in range(6):
        box(-4.74,-4.23,-6.28,-6.23,4.15+j*.113,4.21+j*.113,batten)
    box(-5.72,-5.54,-6.37,-6.18,2.36,2.59,'#4b4237')
    box(-5.69,-5.57,-6.39,-6.36,2.40,2.53,'#bab08a')
    # The central peak dies into the street pitch.
    porch=[(4.52,2.68),(6.23,4.85),(7.94,2.68)]
    cross(skin(porch),-7.52,-4.85,'roof_asphalt',shingle)
    cross(skin(porch,.19),-7.56,-7.52,'paint',casing)
    cross([(4.71,2.59),(7.75,2.59),(7.75,2.78),(6.23,4.71),(4.71,2.78)],
          -7.36,-5.03,'board_batten',wall)
    box(6.125,6.335,-7.4,-7.35,3.19,3.93,'#342e26')
    box(5.31,7.15,-7.88,-6.96,2.34,2.60)
    for x in (5.47,6.99):
        s.tube((x,-7.02,1.88),(x,-7.73,2.38),.061,n=6,color=casing)
    box(5.62,6.84,-7.09,-6.98,-.072,2.22)
    box(5.73,6.73,-7.14,-7.08,-.064,2.11,'#352419')
    box(5.35,7.11,-8.15,-6.98,-1.22,-.236,'#807464','stone')
    box(5.39,7.07,-7.86,-6.97,-.236,-.072,'#978776','stone')
    def sash(mesh,x,y,z,w,h):
        mesh.box(x-w/2,x+w/2,y-.08,y+.015,z,z+h,'paint',casing)
        mesh.box(x-w/2+.075,x+w/2-.075,y-.105,y-.07,z+.07,z+h-.07,'glass',glass)
        mesh.box(x-.024,x+.024,y-.13,y-.09,z+.073,z+h-.073,'paint',batten)
        for f in (.33,.66):
            mesh.box(x-w/2+.08,x+w/2-.08,y-.145,y-.10,z+h*f,z+h*f+.036,'paint',batten)
    sash(s,3.07,-6.99,.81,1.42,1.52)
    sash(s,9.46,-6.99,.81,1.38,1.52)
    cheek=Mesh()
    sash(cheek,5.63,-.12,1.04,.86,1.34)
    sash(cheek,2.61,-.12,3.73,.81,1.43)
    s.add(cheek,yaw=-pi/2)
    if not lod:
        for j in range(39):
            x=.21+.301*j
            box(x,x+.035,-7.027,-6.969,-.135,2.72,batten)
        for j in range(21):
            x=-7.58+.309*j
            box(x,x+.041,-6.223,-6.179,2.30,5.82-abs(x+4.47)*.97,batten)
        for j in range(10):
            x=4.85+.299*j
            box(x,x+.034,-7.386,-7.35,2.61,4.61-1.27*abs(x-6.23),batten)
        for j in range(4):
            box(-7.4,-3.9,-6.255,-6.223,.27+.46*j,.293+.46*j,'#594d40')
    m.add(s,yaw=3.4199)
