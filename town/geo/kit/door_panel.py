# Six-panel colonial front door with a brass handle. Built like win_dh_6x6.py.
NAME='door_panel';SIZE=(.91,2.05);KIND='door'
W,H=SIZE
def raised(m,x0,x1,z0,z1,yb,yf,col,b=.028):
    """Bevelled raised panel: back edge at yb, smaller front face at yf."""
    A=[(x0,z0),(x1,z0),(x1,z1),(x0,z1)];B=[(x0+b,z0+b),(x1-b,z0+b),(x1-b,z1-b),(x0+b,z1-b)]
    m.poly([(x,yf,z) for x,z in B],'paint',col)
    for i in range(4):
        j=(i+1)%4;m.poly([(A[i][0],yb,A[i][1]),(A[j][0],yb,A[j][1]),(B[j][0],yf,B[j][1]),(B[i][0],yf,B[i][1])],'paint',col)
def lod0(m):
    w=W/2;st=.115;mu=.05;yb,yf=-.022,-.042
    m.poly([(-w,yb,0),(w,yb,0),(w,yb,H),(-w,yb,H)],'paint','door')                  # sunk field
    for a,b in((-w,-w+st),(w-st,w)):m.box(a,b,yf,yb,0,H,'paint','door',skip='bdu')
    rails=((0,.23),(.82,.99),(1.62,1.72),(1.93,H))
    for z0,z1 in rails:m.box(-w+st,w-st,yf,yb,z0,z1,'paint','door',skip='blr')
    for (_,z0),(z1,_) in zip(rails,rails[1:]):
        m.box(-mu,mu,yf,yb,z0,z1,'paint','door',skip='bdu')
        for a,b in((-w+st,-mu),(mu,w-st)):raised(m,a+.022,b-.022,z0+.022,z1-.022,yb,-.036,'door')
    m.box(w-.085,w-.045,-.08,-.042,.93,1.04,'metal','#b59a5a',skip='b')           # handle
    c=.11
    for t in(-1,1):m.box(t*w,t*(w+c),-.075,0,0,H,'paint','trim',skip='bdu')
    m.box(-w-c,w+c,-.08,0,H,H+.14,'paint','trim',skip='b')
    m.extrude([(0,H+.14),(-.12,H+.15),(-.12,H+.17),(0,H+.2)],-w-c-.04,w+c+.04,'paint','trim')
    m.box(-w-c,w+c,-.13,0,-.04,0,'stone','#98948a',skip='b')                         # threshold
def lod1(m):
    w=W/2;c=.11
    m.poly([(-w,-.042,0),(w,-.042,0),(w,-.042,H),(-w,-.042,H)],'paint','door')
    for t in(-1,1):m.box(t*w,t*(w+c),-.075,0,-.04,H,'paint','trim',skip='bdu')
    m.box(-w-c,w+c,-.08,0,H,H+.19,'paint','trim',skip='b')
