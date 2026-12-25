# Panelled front door with a glazed sidelight on each side under one entablature. Built like win_dh_6x6.py.
NAME='door_sidelights';SIZE=(1.65,2.05);KIND='door'      # leaf .91 + two .07 posts + two .30 sidelights
W,H=SIZE;LW=.91;POST=.07
def raised(m,x0,x1,z0,z1,yb,yf,col,b=.028):
    A=[(x0,z0),(x1,z0),(x1,z1),(x0,z1)];B=[(x0+b,z0+b),(x1-b,z0+b),(x1-b,z1-b),(x0+b,z1-b)]
    m.poly([(x,yf,z) for x,z in B],'paint',col)
    for i in range(4):
        j=(i+1)%4;m.poly([(A[i][0],yb,A[i][1]),(A[j][0],yb,A[j][1]),(B[j][0],yf,B[j][1]),(B[i][0],yf,B[i][1])],'paint',col)
def leaf(m):
    w=LW/2;st=.115;mu=.05;yb,yf=-.022,-.042
    m.poly([(-w,yb,0),(w,yb,0),(w,yb,H),(-w,yb,H)],'paint','door')
    for a,b in((-w,-w+st),(w-st,w)):m.box(a,b,yf,yb,0,H,'paint','door',skip='bdu')
    rails=((0,.23),(.82,.99),(1.62,1.72),(1.93,H))
    for z0,z1 in rails:m.box(-w+st,w-st,yf,yb,z0,z1,'paint','door',skip='blr')
    for (_,z0),(z1,_) in zip(rails,rails[1:]):
        m.box(-mu,mu,yf,yb,z0,z1,'paint','door',skip='bdu')
        for a,b in((-w+st,-mu),(mu,w-st)):raised(m,a+.022,b-.022,z0+.022,z1-.022,yb,-.036,'door')
    m.box(w-.08,w-.04,-.082,-.042,.91,1.02,'metal','#b59a5a',skip='b')
def lod0(m):
    w=W/2;c=.12;leaf(m)
    for t in(-1,1):
        a,b=sorted((t*LW/2,t*(LW/2+POST)));m.box(a,b,-.065,0,0,H,'paint','trim',skip='bdu')
        a,b=sorted((t*(LW/2+POST),t*w))
        m.box(a,b,-.045,0,0,.72,'paint','trim',skip='bdlr');raised(m,a+.05,b-.05,.12,.64,-.045,-.058,'trim')
        m.poly([(a,-.03,.72),(b,-.03,.72),(b,-.03,H),(a,-.03,H)],'glass','#26313a')
        for x0,x1 in((a,a+.03),(b-.03,b)):m.box(x0,x1,-.044,-.03,.72,H,'paint','sash',skip='bdu')
        for z in(.72,1.05,1.38,1.71,H-.03):m.box(a+.03,b-.03,-.04,-.03,z,z+.03,'paint','sash',skip='blr')
        m.box(t*w,t*(w+c),-.08,0,0,H,'paint','trim',skip='bdu')                       # outer casing
        m.box(t*(w+.02),t*(w+c-.02),-.095,-.08,.16,H-.08,'paint','trim',skip='b')
    m.box(-w-c,w+c,-.075,0,H,H+.21,'paint','trim',skip='b')                           # frieze
    m.extrude([(0,H+.21),(-.11,H+.21),(-.15,H+.27),(-.15,H+.29),(0,H+.32)],-w-c-.07,w+c+.07,'paint','trim')
    m.box(-w-c-.02,w+c+.02,-.095,-.075,H,H+.035,'paint','trim',skip='b')
    m.box(-w-c,w+c,-.14,0,-.04,0,'stone','#98948a',skip='b')
def lod1(m):
    w=W/2;c=.12
    m.poly([(-LW/2,-.042,0),(LW/2,-.042,0),(LW/2,-.042,H),(-LW/2,-.042,H)],'paint','door')
    for t in(-1,1):
        a,b=sorted((t*LW/2,t*w))
        m.poly([(a,-.04,.72),(b,-.04,.72),(b,-.04,H),(a,-.04,H)],'glass','#36414a')
        m.poly([(a,-.045,0),(b,-.045,0),(b,-.045,.72),(a,-.045,.72)],'paint','trim')
        m.box(t*w,t*(w+c),-.08,0,-.04,H,'paint','trim',skip='bdu')
    m.box(-w-c,w+c,-.1,0,H,H+.3,'paint','trim',skip='b')
