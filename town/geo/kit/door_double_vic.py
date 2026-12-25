# Victorian paired doors: tall glazed upper panels, raised panels below, a transom light and a bracketed hood. Built like win_dh_6x6.py.
NAME='door_double_vic';SIZE=(1.5,2.35);KIND='door'      # leaves 2.03 high, bar .05, transom .27
W,H=SIZE;LH=2.03
def raised(m,x0,x1,z0,z1,yb,yf,col,b=.028):
    A=[(x0,z0),(x1,z0),(x1,z1),(x0,z1)];B=[(x0+b,z0+b),(x1-b,z0+b),(x1-b,z1-b),(x0+b,z1-b)]
    m.poly([(x,yf,z) for x,z in B],'paint',col)
    for i in range(4):
        j=(i+1)%4;m.poly([(A[i][0],yb,A[i][1]),(A[j][0],yb,A[j][1]),(B[j][0],yf,B[j][1]),(B[i][0],yf,B[i][1])],'paint',col)
def leaf(m,x0,x1,side):
    st=.11;yb,yf=-.022,-.046;a,b=x0+st,x1-st;g0,g1=.95,1.88
    m.poly([(x0,yb,0),(x1,yb,0),(x1,yb,g0),(x0,yb,g0)],'paint','door')
    for p,q in((x0,a),(b,x1)):m.box(p,q,yf,yb,0,LH,'paint','door',skip='bdu')
    for z0,z1 in((0,.25),(.78,g0),(g1,LH)):m.box(a,b,yf,yb,z0,z1,'paint','door',skip='blr')
    raised(m,a+.025,b-.025,.275,.755,yb,-.04,'door')
    m.poly([(a,-.028,g0),(b,-.028,g0),(b,-.028,g1),(a,-.028,g1)],'glass','#26313a')
    c=.075                                                                            # shouldered top corners of the light
    m.poly([(a,-.038,g1-c),(a+c,-.038,g1),(a,-.038,g1)],'paint','door');m.poly([(b-c,-.038,g1),(b,-.038,g1-c),(b,-.038,g1)],'paint','door')
    x=(a+b)/2;m.box(x-.009,x+.009,-.036,-.028,g0,g1,'paint','door',skip='bdu')
    h=x1-.065 if side<0 else x0+.025
    m.box(h,h+.04,-.09,-.046,.9,1.02,'metal','#b59a5a',skip='b')
def lod0(m):
    w=W/2;c=.12
    leaf(m,-w,-.003,-1);leaf(m,.003,w,1)
    m.poly([(-.003,-.022,0),(.003,-.022,0),(.003,-.022,LH),(-.003,-.022,LH)],'paint','#1b1a19')
    m.box(-w,w,-.072,0,LH,LH+.05,'paint','trim',skip='blr')
    m.poly([(-w,-.03,LH+.05),(w,-.03,LH+.05),(w,-.03,H),(-w,-.03,H)],'glass','#26313a')
    for x in(-w/3,w/3):m.box(x-.012,x+.012,-.045,-.03,LH+.05,H,'paint','sash',skip='bdu')
    for t in(-1,1):
        m.box(t*w,t*(w+c),-.075,0,0,H,'paint','trim',skip='bdu')
        m.box(t*(w-.005),t*(w+c+.015),-.095,0,0,.2,'paint','trim',skip='bd')                 # plinth block
        m.box(t*(w+.025),t*(w+c-.025),-.09,-.075,.28,H-.12,'paint','trim',skip='b')
        x0,x1=sorted((t*(w+.02),t*(w+.11)))                                                 # hood brackets
        m.extrude([(-.075,H-.06),(-.09,H-.06),(-.22,H+.19),(-.22,H+.22),(-.075,H+.22)],x0,x1,'paint','accent')
    m.box(-w-c,w+c,-.075,0,H,H+.22,'paint','trim',skip='b')
    m.extrude([(0,H+.22),(-.22,H+.22),(-.28,H+.27),(-.28,H+.3),(0,H+.38)],-w-c-.1,w+c+.1,'paint','trim')
    m.box(-w-c,w+c,-.14,0,-.04,0,'stone','#98948a',skip='b')
def lod1(m):
    w=W/2;c=.12
    m.poly([(-w,-.046,0),(w,-.046,0),(w,-.046,LH),(-w,-.046,LH)],'paint','door')
    for a,b in((-w+.11,-.11),(.11,w-.11)):m.poly([(a,-.056,.95),(b,-.056,.95),(b,-.056,1.88),(a,-.056,1.88)],'glass','#26313a')
    m.poly([(-w,-.05,LH),(w,-.05,LH),(w,-.05,H),(-w,-.05,H)],'glass','#36414a')
    for t in(-1,1):m.box(t*w,t*(w+c),-.075,0,-.04,H,'paint','trim',skip='bdu')
    m.box(-w-c,w+c,-.075,0,H,H+.22,'paint','trim',skip='b')
    m.box(-w-c-.1,w+c+.1,-.28,0,H+.22,H+.36,'paint','trim',skip='b')
