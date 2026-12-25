# Collegiate eight-over-twelve sash in a brick wall: wood brickmould, splayed flat brick arch with limestone keystone, limestone sill.
NAME='win_colleg';SIZE=(1.1,2.1);KIND='window'
W,H=SIZE;w=W/2;C=.065
ST='#d2ccba';BR=('#8c4232','#9c5040');MORTAR='#c4b9a8';GL='#26313a'
def prism(m,Q,y,slot,color,sides=True):
    m.poly([(x,y,z) for x,z in Q],slot,color)
    if sides:
        for p,q in zip(Q,Q[1:]+Q[:1]):m.poly([(p[0],0,p[1]),(q[0],0,q[1]),(q[0],y,q[1]),(p[0],y,p[1])],slot,color)
def sash(m,z0,z1,y,rows):
    s=.05
    for a,b,c,d,k in((-w,-w+s,z0,z1,'bl'),(w-s,w,z0,z1,'br'),(-w+s,w-s,z0,z0+s*1.3,'blr'),(-w+s,w-s,z1-s,z1,'blr')):m.box(a,b,y-.01,y+.01,c,d,'paint','sash',skip=k)
    m.poly([(-w+s,y,z0+s*1.3),(w-s,y,z0+s*1.3),(w-s,y,z1-s),(-w+s,y,z1-s)],'glass',GL)
    a,b=z0+s*1.3,z1-s
    for i in range(1,4):x=-w+s+(W-2*s)*i/4;m.box(x-.011,x+.011,y-.01,y,a,b,'paint','sash',skip='bdu')
    for j in range(1,rows):z=a+(b-a)*j/rows;m.box(-w+s,w-s,y-.0055,y,z-.011,z+.011,'paint','sash',skip='blr')
T=H+C;A=T+.32;k=.2          # arch bottom, top, and the splay of its ends
def lod0(m):
    for s in(-1,1):m.box(s*w,s*(w+C),-.05,0,0,H,'paint','trim',skip='bdu')
    m.box(-w-C,w+C,-.05,0,H,T,'paint','trim',skip='b')
    x0=w+C+.03;x1=x0+.32*k
    prism(m,[(-x0,T),(x0,T),(x1,A),(-x1,A)],-.012,'stone',MORTAR)
    n=13
    for i in range(n):
        if i==n//2:continue
        a,b=i/n,(i+1)/n;g=.006
        prism(m,[(-x0+2*x0*a+g,T+.008),(-x0+2*x0*b-g,T+.008),(-x1+2*x1*b-g,A-.008),(-x1+2*x1*a+g,A-.008)],-.022,'brick',BR[i%2])
    prism(m,[(-.07,T-.015),(.07,T-.015),(.098,A+.035),(-.098,A+.035)],-.07,'stone',ST)       # keystone
    m.extrude([(0,-.13),(-.085,-.13),(-.11,-.035),(0,0)],-w-C-.07,w+C+.07,'stone',ST)        # sill
    mid=H*.52
    sash(m,mid-.025,H,-.042,2);sash(m,0,mid+.025,-.018,3)
def lod1(m):
    x0=w+C+.03;x1=x0+.32*k
    prism(m,[(-x0,T),(x0,T),(x1,A),(-x1,A)],-.022,'brick',BR[0],False)
    m.poly([(-.06,-.05,T-.02),(.06,-.05,T-.02),(.085,-.05,A+.06),(-.085,-.05,A+.06)],'stone',ST)
    m.box(-w-C,w+C,-.04,0,0,T,'paint','trim',skip='bdu')
    m.box(-w-C-.07,w+C+.07,-.1,0,-.13,0,'stone',ST,skip='bdlr')
    m.poly([(-w+.04,-.045,.05),(w-.04,-.045,.05),(w-.04,-.045,H-.04),(-w+.04,-.045,H-.04)],'glass',GL)
