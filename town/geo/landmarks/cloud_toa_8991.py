"""South-facing duplex with a pedimented middle bay and a long stepped rear ell."""
from mesh import Mesh
from math import pi

NAME='northampton_balustrade'
IDS=['toa-8991']


def build(b,lod,m,pieces):
    home=Mesh()
    chalk='#e5ebef'
    white='#f9f8ef'
    grey='#636f6b'
    def mass(x,X,y,Y,h):
        home.box(x,X,y,Y,-1.25,.94,'stone','#756d62')
        home.box(x,X,y,Y,.94,h,'clapboard',chalk)
        home.box(x-.1,X+.1,y-.1,Y+.1,h-.31,h-.1,'paint',white)
        home.box(x-.32,X+.32,y-.32,Y+.32,h-.1,h,'paint',white,'u')
    def hip(x,X,y,Y,z,a,A,c,C,h):
        foot=[(x,y,z),(X,y,z),(X,Y,z),(x,Y,z)]
        top=[(a,c,h),(A,c,h),(A,C,h),(a,C,h)]
        for i in range(4):
            home.poly([foot[i-1],foot[i],top[i],top[i-1]],'roof_asphalt',grey)
        home.poly(top,'roof_seam',grey)

    mass(-7.05,6.78,-12.94,-1.58,7.71)
    hip(-7.54,7.27,-13.44,-1.09,7.71,-1.25,1.12,-7.83,-7.43,9.32)
    mass(-3.72,2.51,-1.59,3.04,6.35)
    hip(-4.13,2.92,-2.01,3.46,6.35,-.38,.22,-1.48,-1.14,7.36)
    # Continuous roof skin, fascia and cheeks follow the same section.
    def deck(y):
        return 3.81-.47*(y-2.72)/5.76
    home.box(-3.71,2.5,3.04,8.22,-1.25,.94,'stone','#756d62')
    home.extrude([(3.04,.94),(8.22,.94),(8.22,deck(8.22)-.12),
                  (3.04,deck(3.04)-.12)],-3.71,2.5,'clapboard',chalk)
    home.extrude([(2.72,3.69),(8.48,3.22),(8.48,3.34),(2.72,3.81)],
                 -4.04,2.82,'roof_seam',grey)
    mass(-3.72,4.15,8.22,18.02,4.25)
    hip(-4.06,4.49,7.86,18.36,4.25,-.21,.4,11.33,14.94,5.14)
    for x,X,y,Y,h in [(-7.91,-7.04,-6.27,-2.49,4.39),(2.52,5.25,-1.82,2.61,4.12),(2.51,3.72,5.25,8.21,3.78)]:
        home.box(x,X,y,Y,-.86,h-.11,'clapboard',chalk)
        home.box(x-.15,X+.15,y-.16,Y+.16,h-.11,h,'roof_membrane',grey)
    # The raised pediment crosses the front hip
    home.box(-1.98,1.92,-13.51,-12.91,-.65,7.69,'clapboard',chalk)
    home.poly([(-2.21,-13.9,7.7),(2.16,-13.9,7.7),(0,-13.9,8.91)],'clapboard',chalk)
    for x,X,h,H in [(-2.21,0,7.71,8.92),(0,2.16,8.92,7.71)]:
        home.poly([(x,-13.9,h),(X,-13.9,H),(X,-8.8,H),(x,-8.8,h)],'roof_asphalt',grey)
        home.tube((x,-13.9,h),(X,-13.9,H),.11,n=4 if lod else 10,color=white)

    def window(x,y,z,yaw=0,shutters=False,w=1.17,h=1.89):
        frame=Mesh()
        a=w/2
        frame.box(-a-.09,a+.09,-.07,.015,-.09,h+.12,'paint',white,'b')
        frame.box(-a,a,-.092,-.065,0,h,'glass','#34454a','b')
        if shutters:
            for j in (-1,1):
                t=j*(a+.36)
                frame.box(t-.25,t+.25,-.13,.02,-.08,h+.04,'wood','#29332e','b')
                if not lod:
                    for c in (0,h/2):
                        frame.box(t-.195,t+.195,-.15,-.128,c+.05,c+h/2-.06,'wood','#333c36','b')
                    for c in (.12,h-.12):
                        frame.box(t-.235,t+.235,-.165,-.131,c,c+.05,'metal','#292825','b')
        if not lod:
            for j in (-a,a):
                frame.box(j-.04,j+.04,-.15,-.065,-.03,h+.04,'paint',white,'b')
            frame.box(-a-.15,a+.15,-.21,.01,-.13,-.04,'paint',white)
            frame.box(-a-.11,a+.11,-.17,0,h+.03,h+.14,'paint',white)
            frame.box(-a,a,-.117,-.09,h*.5,h*.5+.052,'paint',white,'b')
            frame.box(-.018,.018,-.106,-.089,0,h,'paint','#c5c6ba','b')
        home.add(frame,(x,y,z),yaw)

    for z in (1.52,4.99):
        for x in (-4.63,4.34):
            window(x,-12.94,z,shutters=True,w=1.41)
        for y in (-10.68,-6.69,-3.48):
            window(6.78,y,z,pi/2,True,1.03)
        for y in (-10.91,-7.99):
            window(-7.05,y,z,-pi/2)
        window(-5.39,-1.58,z,pi)
    for x in (-.57,.56):
        window(x,-13.51,5,0,False,.93,1.95)
    for y in (10.05,12.93,15.96):
        window(-3.72,y,1.39,-pi/2,False,1,1.39)
        window(4.15,y,1.39,pi/2,False,1,1.39)
    for x in (-1.85,1.53):
        window(x,18.02,1.37,pi,False,1,1.39)
    window(-3.72,.74,1.58,-pi/2)
    window(-3.72,5.27,1.36,-pi/2,False,.86,1.24)
    for x in (-6.97,6.56):
        home.box(x,x+.17,-13.01,-12.92,.96,7.49,'paint',white)
    # Recessed centre under projecting balcony
    home.box(-2.11,2.07,-15.38,-13.5,.84,1.07,'wood','#958978')
    home.box(-2.24,2.21,-15.55,-13.46,4.09,4.37,'paint',white)
    home.box(-2.29,2.26,-15.62,-13.39,4.37,4.46,'metal','#848174')
    for x in (-1.92,1.87):
        for y in (-15.18,-13.78):
            home.box(x-.19,x+.19,y-.19,y+.19,-.79,1.06,'stone','#857968')
            home.tube((x,y,1.06),(x,y,4.1),.111,.097,n=6 if lod else 12,color=white)
            for h in (1.07,3.89):
                home.box(x-.15,x+.15,y-.15,y+.15,h,h+.19,'paint',white)
        home.box(x-.1,x+.1,-15.41,-15.21,4.46,5.34,'paint',white)
        home.box(x-.14,x+.14,-15.45,-15.17,5.34,5.42,'paint',white)
        for z in (4.57,5.25):
            home.box(x-.056,x+.056,-15.21,-13.49,z,z+.07,'paint',white)
        if not lod:
            for i in range(11):
                y=-15.09+i*.14
                home.box(x-.027,x+.027,y-.027,y+.027,4.63,5.25,'paint',white)
    for z in (4.57,5.25):
        home.box(-1.82,1.77,-15.36,-15.26,z,z+.07,'paint',white)
    if not lod:
        for i in range(25):
            x=-1.72+i*.14
            home.box(x-.03,x+.03,-15.34,-15.28,4.64,5.25,'paint',white)
    for side in (-.94,.94):
        window(side,-13.51,1.42,w=.41,h=1.88)
    for x in (0,):
        home.box(x-.59,x+.59,-13.61,-13.48,1.075,3.72,'paint',white)
        home.box(x-.49,x+.49,-13.63,-13.6,1.08,3.34,'wood','#55473a')
        home.box(x-.41,x+.41,-13.65,-13.62,2.13,3.23,'glass','#37444a')
        home.box(x-.44,x+.44,-13.66,-13.6,3.41,3.62,'glass','#485459')
        if not lod:
            for a in (x-.22,x+.22):
                home.box(a-.175,a+.175,-13.67,-13.62,1.19,2.02,'wood','#695846')
            home.tube((x+.36,-13.64,2.04),(x+.36,-13.77,2.04),.05,slot='metal',color='#b18b4f')
    home.box(-.11,.11,-14.6,-14.38,3.79,4.1,'metal','#42392f')
    home.box(-.09,.09,-14.62,-14.36,3.81,4.02,'lit_glass','#f6dfb2')
    for j in range(7):
        home.box(-1.39,1.39,-15.69-.31*j,-15.38-.31*j,-.67,1.07-.18*(j+1),'concrete','#92897e')
    for x in (-1.35,1.35):
        for j in (0,3,6):
            y=-15.54-.31*j
            h=.89-.18*j
            home.tube((x,y,h-.056),(x,y,h+.91),.031,n=6,slot='metal',color='#333432')
        home.tube((x,-15.54,1.8),(x,-17.4,.72),.035,n=6,slot='metal',color='#333432')
    home.box(-1.46,1.46,-13.77,-13.56,1.056,1.11,"stone","#998f84")
    home.box(-2.19,2.14,-13.92,-13.47,7.53,7.71,"paint",white)

    for x,y,h in [(-3.98,-7.09,10.34),(3.55,-7.23,10.68)]:
        home.box(x-.36,x+.36,y-.32,y+.32,8.03,h-.18,'brick','#827067')
        home.box(x-.42,x+.42,y-.37,y+.37,h-.18,h,'stone','#b1aba0')
    for x in (-1.92,1.86):
        home.box(x-.095,x+.095,-13.6,-13.47,4.47,7.54,'paint',white)
        for z in (7.06,7.24,7.39):
            home.box(x-.14,x+.14,-13.71,-13.46,z,z+.09,'paint',white)
    for j in range(7):
        home.box(-1.03+.29*j,-.97+.29*j,-13.59,-13.5,7.08,7.14,'paint',white)
        # porch rail returns are anchored in the landing
    for x in (-1.35,1.35):
        home.tube((x,-15.54,1.8),(x,-15.16,1.98),.035,n=6,slot='metal',color='#333432')
        home.tube((x,-15.16,1.03),(x,-15.16,1.98),.031,n=6,slot='metal',color='#333432')
    m.add(home,yaw=.60454808)
