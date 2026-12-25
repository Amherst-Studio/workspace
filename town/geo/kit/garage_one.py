# Single-car sectional overhead garage door: four sections of raised panels, the top one glazed. Built like win_dh_6x6.py.
NAME='garage_one';SIZE=(2.45,2.1);KIND='door'
W,H=SIZE;COLS=4
def raised(m,x0,x1,z0,z1,yb,yf,col,b=.035):
    A=[(x0,z0),(x1,z0),(x1,z1),(x0,z1)];B=[(x0+b,z0+b),(x1-b,z0+b),(x1-b,z1-b),(x0+b,z1-b)]
    m.poly([(x,yf,z) for x,z in B],'paint',col)
    for i in range(4):
        j=(i+1)%4;m.poly([(A[i][0],yb,A[i][1]),(A[j][0],yb,A[j][1]),(B[j][0],yf,B[j][1]),(B[i][0],yf,B[i][1])],'paint',col)
def lod0(m):
    w=W/2;h=H/4;cw=W/COLS
    m.poly([(-w,-.018,0),(w,-.018,0),(w,-.018,H),(-w,-.018,H)],'paint','#3c3a37')            # shadow in the section joints
    for r in range(4):
        m.box(-w,w,-.044,-.018,r*h+.006,(r+1)*h-.006,'paint','door',skip='blr')
        for i in range(COLS):
            x0,x1=-w+i*cw+.065,-w+(i+1)*cw-.065;z0,z1=r*h+.095,(r+1)*h-.095
            if r<3:raised(m,x0,x1,z0,z1,-.044,-.058,'door')
            else:
                m.poly([(x0,-.05,z0),(x1,-.05,z0),(x1,-.05,z1),(x0,-.05,z1)],'glass','#26313a')
                for a,b,c,d,k in((x0-.02,x1+.02,z0-.02,z0,'b'),(x0-.02,x1+.02,z1,z1+.02,'b'),(x0-.02,x0,z0,z1,'bdu'),(x1,x1+.02,z0,z1,'bdu')):
                    m.box(a,b,-.058,-.044,c,d,'paint','door',skip=k)
    m.box(-.07,.07,-.09,-.058,h-.045,h-.01,'metal','#2b2b2c',skip='b')                       # handle
    c=.11
    for t in(-1,1):m.box(t*w,t*(w+c),-.085,0,0,H,'paint','trim',skip='bdu')
    m.box(-w-c,w+c,-.085,0,H,H+.15,'paint','trim',skip='b')
    m.extrude([(0,H+.15),(-.11,H+.15),(-.11,H+.165),(0,H+.2)],-w-c-.02,w+c+.02,'paint','trim')
def lod1(m):
    w=W/2;cw=W/COLS;c=.11
    m.poly([(-w,-.044,0),(w,-.044,0),(w,-.044,H),(-w,-.044,H)],'paint','door')
    m.poly([(-w+.07,-.054,H*.75+.095),(w-.07,-.054,H*.75+.095),(w-.07,-.054,H-.095),(-w+.07,-.054,H-.095)],'glass','#3a444b')
    for t in(-1,1):m.box(t*w,t*(w+c),-.085,0,0,H,'paint','trim',skip='bdu')
    m.box(-w-c,w+c,-.085,0,H,H+.19,'paint','trim',skip='b')
