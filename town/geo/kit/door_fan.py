# Georgian front door: six panels, elliptical fanlight, two pilasters, entablature and a low pediment. Built like win_dh_6x6.py.
import math
NAME='door_fan';SIZE=(1.0,2.1);KIND='door'      # SIZE is the door itself; the fanlight and pediment rise to about 3.3 m
W,H=SIZE;SPRING=H+.07;RISE=.38;TOP=SPRING+RISE+.05
def raised(m,x0,x1,z0,z1,yb,yf,col,b=.028):
    A=[(x0,z0),(x1,z0),(x1,z1),(x0,z1)];B=[(x0+b,z0+b),(x1-b,z0+b),(x1-b,z1-b),(x0+b,z1-b)]
    m.poly([(x,yf,z) for x,z in B],'paint',col)
    for i in range(4):
        j=(i+1)%4;m.poly([(A[i][0],yb,A[i][1]),(A[j][0],yb,A[j][1]),(B[j][0],yf,B[j][1]),(B[i][0],yf,B[i][1])],'paint',col)
def prism(m,pts,yf,yb,slot,col):
    """Slab from an outline in (x,z), counter-clockwise seen from the street."""
    m.poly([(x,yf,z) for x,z in pts],slot,col)
    for i in range(len(pts)):
        a,b=pts[i],pts[(i+1)%len(pts)];m.poly([(a[0],yf,a[1]),(a[0],yb,a[1]),(b[0],yb,b[1]),(b[0],yf,b[1])],slot,col)
def arc(rx,rz,n):return [(rx*math.cos(math.pi*i/n),SPRING+rz*math.sin(math.pi*i/n)) for i in range(n+1)]
def lod0(m):
    w=W/2;st=.12;mu=.055;yb,yf=-.022,-.042
    m.poly([(-w,yb,0),(w,yb,0),(w,yb,H),(-w,yb,H)],'paint','door')
    for a,b in((-w,-w+st),(w-st,w)):m.box(a,b,yf,yb,0,H,'paint','door',skip='bdu')
    rails=((0,.23),(.84,1.02),(1.66,1.77),(1.98,H))
    for z0,z1 in rails:m.box(-w+st,w-st,yf,yb,z0,z1,'paint','door',skip='blr')
    for (_,z0),(z1,_) in zip(rails,rails[1:]):
        m.box(-mu,mu,yf,yb,z0,z1,'paint','door',skip='bdu')
        for a,b in((-w+st,-mu),(mu,w-st)):raised(m,a+.022,b-.022,z0+.022,z1-.022,yb,-.036,'door')
    m.box(w-.085,w-.045,-.082,-.042,.94,1.0,'metal','#b59a5a',skip='b')
    m.box(-w,w,-.07,0,H,SPRING,'paint','trim',skip='blr')                            # transom bar
    n=12;g=arc(w-.04,RISE-.02,n);o=arc(w+.02,RISE+.04,n)
    m.poly([(x,-.025,z) for x,z in g],'glass','#26313a')
    for i in range(n):                                                               # arch moulding and white spandrels
        prism(m,[g[i],o[i],o[i+1],g[i+1]],-.064,-.02,'paint','trim')
    for i in range(n):
        a,b=o[i],o[i+1];m.poly([(b[0],-.045,TOP),(b[0],-.045,b[1]),(a[0],-.045,a[1]),(a[0],-.045,TOP)],'paint','trim')
    for x0,x1 in((-w-.035,-w-.02),(w+.02,w+.035)):m.poly([(x0,-.045,SPRING),(x1,-.045,SPRING),(x1,-.045,TOP),(x0,-.045,TOP)],'paint','trim')
    for k in(1,2,3,4,5):                                                             # fan bars
        t=math.pi*k/6;e=((w-.04)*math.cos(t),SPRING+(RISE-.02)*math.sin(t));d=(e[0],e[1]-SPRING);L=math.hypot(*d);p=(-d[1]/L*.008,d[0]/L*.008)
        s=(d[0]*.22,SPRING+d[1]*.22)
        prism(m,[(s[0]-p[0],s[1]-p[1]),(e[0]-p[0],e[1]-p[1]),(e[0]+p[0],e[1]+p[1]),(s[0]+p[0],s[1]+p[1])],-.036,-.025,'paint','sash')
    h=arc(.12,.09,6)
    m.poly([(x,-.042,z) for x,z in h],'paint','sash')
    PI=w+.035;PW=.17                                                                 # pilasters
    for t in(-1,1):
        m.box(t*w,t*PI,-.064,0,0,SPRING,'paint','trim',skip='bdu')
        m.box(t*PI,t*(PI+PW),-.085,0,.2,TOP-.1,'paint','trim',skip='bdu')
        m.box(t*(PI+.045),t*(PI+PW-.045),-.098,-.085,.3,TOP-.2,'paint','trim',skip='b')
        m.box(t*(PI-.015),t*(PI+PW+.02),-.11,0,0,.2,'paint','trim',skip='bd')        # plinth
        m.box(t*(PI-.012),t*(PI+PW+.018),-.112,0,TOP-.1,TOP,'paint','trim',skip='bu')  # capital
    e=PI+PW;F=TOP+.17
    m.box(-e,e,-.095,0,TOP,F,'paint','trim',skip='b')                                 # frieze
    C=F+.075
    m.extrude([(0,F),(-.13,F),(-.19,F+.05),(-.19,C),(0,C)],-e-.07,e+.07,'paint','trim')
    a=e+.07;R=.34;T=.085
    m.poly([(-a+.1,-.085,C),(a-.1,-.085,C),(0,-.085,C+R)],'paint','trim')              # tympanum
    for s in(-1,1):
        pts=[(s*(a+.02),C),(s*(a+.02),C+T*.75),(0,C+R+T),(0,C+R-.01),(s*(a-.16),C)]
        if s<0:pts.reverse()
        prism(m,pts,-.175,0,'paint','trim')
    m.box(-e-.03,e+.03,-.16,0,-.04,0,'stone','#98948a',skip='b')
def lod1(m):
    w=W/2;e=w+.205;C=TOP+.245;a=e+.07
    m.poly([(-w,-.042,0),(w,-.042,0),(w,-.042,H),(-w,-.042,H)],'paint','door')
    m.poly([(x,-.05,z) for x,z in arc(w-.04,RISE-.02,6)],'glass','#36414a')
    m.poly([(-w-.035,-.035,H),(w+.035,-.035,H),(w+.035,-.035,TOP),(-w-.035,-.035,TOP)],'paint','trim')
    for t in(-1,1):m.box(t*w,t*e,-.085,0,-.04,TOP,'paint','trim',skip='bdu')
    m.box(-e,e,-.1,0,TOP,C,'paint','trim',skip='b')
    for y,sk in((-.17,0),):m.poly([(-a,y,C),(a,y,C),(0,y,C+.42)],'paint','trim')
    m.poly([(a,-.17,C),(a,0,C),(0,0,C+.42),(0,-.17,C+.42)],'paint','trim')
    m.poly([(-a,0,C),(-a,-.17,C),(0,-.17,C+.42),(0,0,C+.42)],'paint','trim')
