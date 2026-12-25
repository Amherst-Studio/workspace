# Farmhouse door: upper half glazed, nine lights, two upright panels below, plain wide boards around. Built like win_dh_6x6.py.
NAME='door_half_glass';SIZE=(.91,2.05);KIND='door'
W,H=SIZE
def raised(m,x0,x1,z0,z1,yb,yf,col,b=.028):
    A=[(x0,z0),(x1,z0),(x1,z1),(x0,z1)];B=[(x0+b,z0+b),(x1-b,z0+b),(x1-b,z1-b),(x0+b,z1-b)]
    m.poly([(x,yf,z) for x,z in B],'paint',col)
    for i in range(4):
        j=(i+1)%4;m.poly([(A[i][0],yb,A[i][1]),(A[j][0],yb,A[j][1]),(B[j][0],yf,B[j][1]),(B[i][0],yf,B[i][1])],'paint',col)
def lod0(m):
    w=W/2;st=.12;mu=.05;yb,yf=-.022,-.044;g0,g1=1.07,1.91
    m.poly([(-w,yb,0),(w,yb,0),(w,yb,g0),(-w,yb,g0)],'paint','door')
    for a,b in((-w,-w+st),(w-st,w)):m.box(a,b,yf,yb,0,H,'paint','door',skip='bdu')
    for z0,z1,sk in((0,.24,'blr'),(.86,g0,'blr'),(g1,H,'blr')):m.box(-w+st,w-st,yf,yb,z0,z1,'paint','door',skip=sk)
    m.box(-mu,mu,yf,yb,.24,.86,'paint','door',skip='bdu')
    for a,b in((-w+st,-mu),(mu,w-st)):raised(m,a+.022,b-.022,.262,.838,yb,-.036,'door')
    m.poly([(-w+st,-.028,g0),(w-st,-.028,g0),(w-st,-.028,g1),(-w+st,-.028,g1)],'glass','#26313a')
    gw=W-2*st
    for i in(1,2):
        x=-w+st+gw*i/3;m.box(x-.011,x+.011,-.04,-.028,g0,g1,'paint','door',skip='bdu')
        z=g0+(g1-g0)*i/3;m.box(-w+st,w-st,-.035,-.028,z-.011,z+.011,'paint','door',skip='blr')
    m.box(w-.085,w-.04,-.088,-.044,.93,.99,'metal','#3a3936',skip='b')
    c=.12
    for t in(-1,1):m.box(t*w,t*(w+c),-.066,0,0,H,'paint','trim',skip='bdu')
    m.box(-w-c-.015,w+c+.015,-.072,0,H,H+.16,'paint','trim',skip='b')
    m.extrude([(0,H+.16),(-.1,H+.16),(-.1,H+.175),(0,H+.205)],-w-c-.045,w+c+.045,'paint','trim')
    m.box(-w-c,w+c,-.11,0,-.04,0,'wood','#8a7b66',skip='b')
def lod1(m):
    w=W/2;c=.12
    m.poly([(-w,-.044,0),(w,-.044,0),(w,-.044,1.07),(-w,-.044,1.07)],'paint','door')
    m.poly([(-w,-.044,1.07),(w,-.044,1.07),(w,-.044,H),(-w,-.044,H)],'paint','door')
    m.poly([(-w+.12,-.054,1.07),(w-.12,-.054,1.07),(w-.12,-.054,1.91),(-w+.12,-.054,1.91)],'glass','#26313a')
    for t in(-1,1):m.box(t*w,t*(w+c),-.066,0,-.04,H,'paint','trim',skip='bdu')
    m.box(-w-c,w+c,-.072,0,H,H+.2,'paint','trim',skip='b')
