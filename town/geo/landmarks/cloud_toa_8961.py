"""Card 2111 shows the south door hood and dark-trimmed east hip.
Garage access, north screens and west windows inferred from sketch and scan."""
from mesh import Mesh
from math import pi
NAME='low_west_ell'
IDS=['toa-8961']


def build(b,lod,m,pieces):
    home=Mesh()
    cream='#e7e5d8'
    dark='#514a40'
    brown='#d5c7ad'
    def box(l,r,f,g,h,t,c=cream,s='paint'):
        home.box(l,r,f,g,h,t,s,c)
    def hip(l,r,f,g,z,x,X,y,t,c):
        A,B,C,D=(l,f,z),(r,f,z),(r,g,z),(l,g,z)
        U,V=(x,y,t),(X,y,t)
        for q in ([A,B,V,U],[B,C,V],[C,D,U,V],[D,A,U]):
            home.poly(q,'roof_asphalt',c)
        box(l,r,f,g,z-.21,z,dark)
    box(-5.05,4.36,-7.94,.79,-2.29,6.34,cream,'clapboard')
    hip(-5.28,4.53,-8.13,.98,6.39,-.94,.04,-3.66,8.79,brown)
    # North screen porch
    box(4.31,6.7,-7.2,-2.52,-2.21,3.49,'#d2cbbb','clapboard')
    screen=Mesh()
    screen.extrude([(4.3,3.42),(6.82,3.42),(6.82,3.6),(4.3,4.17)],2.42,7.31,'roof_asphalt',brown)
    home.add(screen,yaw=-pi/2)
    # West garage ridge and infill
    q=Mesh()
    q.extrude([(-4.84,-2.43),(-4.84,3.65),(-.44,5.12),(4.33,3.58),(4.33,-2.43)],-9.16,-.76,'clapboard',cream)
    for x,X,h,H in [(-4.84,-.44,3.65,5.12),(-.44,4.33,5.12,3.58)]:
        q.extrude([(x,h-.02),(X,H-.02),(X,H+.15),(x,h+.15)],-9.32,-.72,'roof_asphalt','#827a75')
    home.add(q,yaw=-pi/2)
    hip(-3.42,-.91,-9.15,-7.91,3.19,-2.25,-2.08,-8.13,3.98,'#97a6aa')
    # Solar field visible on the south side of both roof masses in 2025.
    pv=Mesh()
    for i in range(5):
        for j in range(3):
            x=-4.31+j*1.02
            y=2.0+i*1.21
            z=3.815+(x+4.31)*.334+.15
            pv.extrude([(x,z),(x+.99,z+.33),(x+.99,z+.38),(x,z+.05)],-y-1.18,-y,'metal_panel','#35434b')
    home.add(pv,yaw=-pi/2)
    for i in range(3):
        for j in range(2):
            x=-4.25+j*1.08
            y=-4.86+i*.91
            z=6.39+(x+5.28)*2.40/4.34+.066
            box(x+.15,x+.21,y+.2,y+.68,z-.07,z+.098,dark)
            box(x+.81,x+.87,y+.2,y+.68,z+.32,z+.46,dark)
            home.poly([(x,y,z),(x+1.04,y,z+.575),(x+1.04,y+.88,z+.575),(x,y+.88,z)],'metal_panel','#36404a')
    home.tube((-.98,-4.45,8.15),(-.98,-4.45,9.1),.084,n=8,color=dark)

    def window(x,y,z,angle=0,w=.88,h=1.36):
        q=Mesh()
        d=w/2
        q.box(-d,d,-.03,.015,0,h,'glass','#384341')
        for k in (-d,d):
            q.box(k-.075,k+.075,-.135,.032,-.077,h+.075,'wood',dark)
        for k in ((h,) if lod else (0,h)):
            q.box(-d,d,-.12,-.025,k-.06,k+.06,'paint',dark)
        if not lod:
            q.box(-d-.11,d+.11,-.19,.02,-.105,-.052,'wood',dark)
            q.box(-d+.02,d-.02,-.109,-.021,h*.48,h*.48+.05,'paint',cream)
            for k in (-w/6,w/6):
                q.box(k-.012,k+.012,-.056,-.017,h*.51,h-.05,'paint',cream)
            q.box(-d+.06,d-.06,-.062,-.029,h*.76,h*.76+.023,'paint',cream)
        home.add(q,(x,y,z),angle)

    for x in (-2.83,.37,2.97):
        window(x,-7.94,4.43)
    for x in (.2,2.92):
        window(x,-7.94,1.24)
    for y in (-6.12,-2.1):
        window(-5.05,y,4.31,-pi/2)
        window(4.36,y,4.4,pi/2)
    for x in (-3.4,2.91):
        window(x,.79,4.98,pi,h=1.04)
    for y in (-6.31,-5.25,-4.19,-3.13):
        window(6.7,y,.82,pi/2,.91,2.17)
    for y in (2.27,5.0,7.56):
        window(4.33,y,1.04,pi/2)
    for y in (2.32,5.78):
        window(-4.84,y,1.33,-pi/2)

    # West grade falls northward. Two thresholds below the house datum.
    for x,z,left,mid,right in [(-.75,-1.61,-1.736,-1.817,-1.914),(2.43,-1.77,-1.943,-2.026,-2.064)]:
        l,r=x-1.32,x+1.32
        box(l,r,9.12,9.21,z,z+2.37,'#bdb9ad','metal_panel')
        for u in (l,r):
            box(u-.07,u+.07,9.14,9.31,-2.38,z+2.47,dark)
        box(l-.09,r+.09,9.13,9.33,z+2.37,z+2.5,dark)
        if not lod:
            for j in range(1,5):
                v=z+j*.467
                box(l+.06,r-.06,9.2,9.23,v,v+.034,'#898579')
        p=[(l,9.16,z),(r,9.16,z),(r,10.66,right),(x,10.66,mid),(l,10.66,left)]
        for j in (1,2,3):
            home.poly([p[0],p[j],p[j+1]],'concrete','#817e78')
        for u,v in zip(p,p[1:]+p[:1]):
            home.poly([(*u[:2],-2.46),(*v[:2],-2.46),v,u],'concrete','#757169')

    # Street porch and shallow southern service hood
    box(-3.24,-1.06,-8.97,-7.92,-.54,.52,'#888278','stone')
    for i in (1,2):
        box(-3.16-.012*i,-1.14+.012*i,-8.97-.31*i,-8.64-.31*i,-.46-.01*i,.52-.16*i,'#a09887','stone')
    for x in (-3.08,-1.22):
        box(x-.075,x+.075,-8.87,-8.72,.5,3.08)
        for z in (.52,2.85):
            box(x-.114,x+.114,-8.91,-8.68,z,z+.14)
    box(-2.68,-1.62,-8.01,-7.9,.52,2.8,'#433a2e','wood')
    box(-2.59,-1.71,-8.04,-7.99,1.57,2.65,'#24302e','glass')
    for x in (-2.73,-1.57):
        box(x-.07,x+.07,-8.13,-7.92,.51,2.86)
    box(-2.84,-1.46,-8.14,-7.91,2.8,2.91)
    box(-1.74,-1.68,-8.11,-7.98,1.43,1.54,'#967c56','metal')
    box(-2.95,-2.82,-8.18,-7.92,2.11,2.42,dark)
    box(-2.93,-2.84,-8.2,-8.16,2.16,2.37,'#ecd4a3','lit_glass')
    box(-5.12,-5.01,-4.52,-3.49,0,2.24,dark,'wood')
    box(-5.81,-5.03,-4.86,-3.04,-.53,.01,'#908e84','stone')
    box(-5.92,-5.0,-4.98,-2.97,2.55,2.71,dark)
    for y in (-4.73,-3.22):
        home.tube((-5.04,y,1.92),(-5.74,y,2.61),.062,n=6,color=dark)
    m.add(home,yaw=1.877)
