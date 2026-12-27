"""Lincoln Avenue tower house. Arched front lights and square porch piers
from the assessment image. Hidden north and rear openings inferred."""
from mesh import Mesh
from math import pi, sin, cos

IDS=['toa-9042']
NAME='lincoln_belvedere'


def build(b,lod,m,pieces):
    villa=Mesh()
    cream='#cfc8ad'
    trim='#fff9e9'
    graphite='#7b7d70'
    def board(x,X,y,Y,z,Z):
        villa.box(x,X,y,Y,z,Z,'paint',trim)
    def wing(x,X,y,Y,e):
        villa.box(x,X,y,Y,-1.01 if e>11 else -.95,.92 if e>11 else .90,'stone','#716960')
        villa.box(x,X,y,Y,.92 if e>11 else .90,e,'clapboard',cream)
        board(x-.08,X+.08,y-.08,Y+.08,.891 if e>11 else .88,1.07 if e>11 else 1.04)
        board(x-.16,X+.16,y-.16,Y+.16,e-.37,e-.16)
        villa.box(x-.38,X+.38,y-.38,Y+.38,e-.16,e,'paint',trim,'u')
    def facets(x,X,y,Y,e,a,A,c,C,r):
        f=[(x,y,e),(X,y,e),(X,Y,e),(x,Y,e)]
        t=[(a,c,r),(A,c,r),(A,C,r),(a,C,r)]
        for k in range(4):
            villa.poly([f[k-1],f[k],t[k],t[k-1]],'roof_asphalt',graphite)
        villa.poly(t,'roof_membrane',graphite)

    wing(-5.21,7.58,-5.35,1.56,8.01)
    facets(-5.68,8.05,-5.82,2.03,8.01,-1.88,4.23,-2.18,-1.92,9.43)
    wing(1.68,7.59,-11.13,-5.35,8.06)
    facets(1.21,8.06,-11.6,-1.96,8.06,3.75,4.34,-7.91,-3.45,9.34)
    wing(-3,5.58,1.56,14.93,7.31)
    facets(-3.46,6.04,1.1,15.39,7.31,1.53,2.27,2.18,10.96,8.23)
    wing(-11.84,-5.21,-4.08,1.04,4.19)
    facets(-12.29,-4.76,-4.53,1.49,4.19,-9.65,-7.33,-1.86,-1.44,4.82)
    # Belvedere over the recess
    wing(-2.81,1.72,-8.41,-3.69,11.85)
    facets(-3.21,2.12,-8.84,-3.26,11.85,-.89,-.21,-6.39,-5.73,12.62)
    for a in (-2.86,1.57):
        board(a,a+.19,-8.49,-8.39,1.07,11.67)
    for z in (7.78,8.24,11.29):
        board(-2.94,1.85,-8.55,-8.36,z,z+.14)
        board(-2.96,-2.76,-8.41,-3.61,z+.01,z+.15)
    for x in (-2.66,-1.87,-1.08,-.29,.5,1.29):
        board(x,x+.19,-8.72,-8.47,11.35,11.71)

    def arch(x,y,z,w,h,r):
        f=Mesh()
        a=w/2
        n=6 if lod else 13
        arc=[(a*cos(pi*j/n),h-a+a*sin(pi*j/n)) for j in range(n+1)]
        f.poly([(-a,-.045,0),(a,-.045,0)]+[(u,-.045,v) for u,v in arc],'glass','#30393d')
        for i in (-a,a):
            f.box(i-.065,i+.065,-.16,.01,0,h-a,'paint',trim)
        for (u,v),(U,V) in zip(arc,arc[1:]):
            f.poly([(u,-.13,v),(1.13*u,-.13,h-a+1.13*(v-h+a)),
                    (1.13*U,-.13,h-a+1.13*(V-h+a)),(U,-.13,V)],'paint',trim)
        f.box(-a-.14,a+.14,-.18,.01,-.12,0,'stone','#d2c6ac')
        if not lod:
            f.box(-.022,.022,-.086,-.04,0,h-.02,'wood','#5b5042')
            for t in (h-a,h*.43):
                f.box(-a,a,-.097,-.041,t-.023,t+.023,'wood','#655747')
            for j in (3,10):
                u,v=arc[j]
                f.tube((0,-.084,h-a),(u,-.084,v),.022,n=5,color='#544940')
            f.box(-.083,.083,-.17,-.11,h-.024,h+.16,'paint',trim)
        villa.add(f,(x,y,z),r)
    arch(-.55,-8.41,5.04,1.07,2.47,0)
    arch(-2.81,-6.82,5.08,1.01,2.38,-pi/2)
    for x in (-1.65,.53):
        arch(x,-8.41,8.95,1.09,2.11,0)
    for y in (-7.27,-5.02):
        arch(-2.81,y,8.95,1.09,2.11,-pi/2)
        arch(1.72,y,8.95,1.09,2.11,pi/2)
    def sash(x,y,z,r=0,w=1.19,h=1.95):
        f=Mesh()
        a=w/2
        f.box(-a-.1,a+.1,-.07,.01,-.08,h+.09,'paint',trim,'b')
        f.box(-a,a,-.09,-.065,0,h,'glass','#414542','b')
        if not lod:
            for i in (-a,a):
                f.box(i-.04,i+.04,-.16,-.059,.018,h-.019,'paint',trim)
            f.box(-a-.17,a+.17,-.22,-.04,-.14,-.03,'paint',trim)
            f.box(-a-.14,a+.14,-.19,-.04,h+.01,h+.16,'paint',trim)
            f.box(-.018,.018,-.106,-.08,.018,h-.019,'paint',trim)
            f.box(-a,a,-.123,-.078,h*.5,h*.5+.049,'paint',trim)
        villa.add(f,(x,y,z),r)
    for x in (-10.38,-8.42,-6.57):
        sash(x,-4.08,1.65,w=1.24,h=1.72)
    for z in (1.73,5.19):
        for x in (3.29,6.07):
            sash(x,-11.13,z)
        for y in (-9.39,-6.88,-3.54,-.57):
            sash(7.59,y,z,pi/2)
        for y in (3.36,6.51,9.72,13.07):
            for x,t in [(-3,-pi/2),(5.58,pi/2)]:
                sash(x,y,z-.21,t,1.05,1.72)
        for x in (-1.41,1.26,4.03):
            sash(x,14.93,z-.21,pi,1.05,1.72)
    # Low pitched veranda around the southeast corner
    for x,X,y,Y in [(-5.64,1.74,-12.42,-8.4),(-5.64,-2.8,-8.4,-5.35)]:
        villa.box(x,X,y,Y,.76,1,'wood','#a99884')
        p=y-.21 if y< -10 else y
        def cap(a):
            return 4.26+.043*(a+12.63)
        villa.extrude([(p,3.99),(Y,3.99),(Y,cap(Y)-.09),(p,cap(p)-.09)],x-.13,X+.13,'paint',trim)
        villa.extrude([(p,cap(p)-.09),(Y,cap(Y)-.09),(Y,cap(Y)),(p,cap(p))],x-.2,X+.2,'roof_seam',graphite)
    for x,y in [(-5.46,-12.23),(-5.46,-9.01),(-5.46,-5.62),(-2.16,-12.23),(1.48,-12.23)]:
        villa.box(x-.23,x+.23,y-.23,y+.23,-.52,.76,'brick','#785745')
        board(x-.11,x+.11,y-.11,y+.11,1.12,4.03)
        for z in (1.01,3.76):
            board(x-.17,x+.17,y-.17,y+.17,z,z+.19)
    board(-5.43,-2.19,-12.31,-12.17,1.02,1.94)
    board(-5.53,-5.39,-12.12,-5.61,1.03,1.93)
    board(-5.44,-2.23,-12.365,-12.087,1.94,2.045)
    board(-5.56,-5.34,-12.12,-5.56,1.93,2.03)
    arch(-.48,-8.41,1.08,2.09,2.86,0)
    villa.box(-1.11,.15,-8.56,-8.44,1.01,3.12,'wood','#504135')
    board(-1.23,.28,-8.61,-8.54,3.12,3.21)
    for x in (-1.14,.18):
        board(x-.06,x+.06,-8.61,-8.52,1,3.13)
    if not lod:
        for x in (-.75,-.21):
            villa.box(x-.21,x+.21,-8.58,-8.55,2.01,3,'glass','#323c3c')
            villa.box(x-.2,x+.2,-8.59,-8.55,1.14,1.86,'wood','#604c3d')
        villa.tube((.05,-8.57,1.94),(.05,-8.71,1.94),.056,slot='metal',color='#af884c')
        villa.box(-.64,-.34,-10.56,-10.26,3.61,3.99,'metal','#41372b')
        villa.box(-.6,-.38,-10.59,-10.23,3.65,3.9,'lit_glass','#f1ddaa')
    for i in range(1,7):
        villa.box(-1.64,.97,-12.42-i*.32,-12.42-(i-1)*.32,-.48,1-i*.158,'concrete','#a19a8a')
    for x in (-1.59,.92):
        for y,z in [(-12.26,1),(-14.18,.052)]:
            villa.tube((x,y,z-.03),(x,y,z+.91),.029,n=6,slot='metal',color='#363735')
        villa.tube((x,-12.26,1.91),(x,-14.18,.962),.034,n=6,slot='metal',color='#363735')
    board(-1.28,.31,-8.76,-8.43,1.003,1.067)
    m.add(villa,yaw=1.75622755)
