# Ranch picture window: fixed centre light with a narrow one-over-one double-hung each side, mulled. 2.6 x 1.45.
NAME='win_picture_flank';SIZE=(2.6,1.45);KIND='window'
W,H=SIZE
F=.5;M=.07;C=W/2-F-M                                   # flank width, mull width, half width of the centre light
def sash(m,x0,x1,z0,z1,y,s=.045,rail=None):
    b=rail or s*1.3
    for a,c,d,e,k in((x0,x0+s,z0,z1,'bl' if x0<-W/2+.01 else 'b'),(x1-s,x1,z0,z1,'br' if x1>W/2-.01 else 'b'),(x0+s,x1-s,z0,z0+b,'blr'),(x0+s,x1-s,z1-s,z1,'blr')):
        m.box(a,c,y-.01,y+.01,d,e,'paint','sash',skip=k)
    m.poly([(x0+s,y,z0+b),(x1-s,y,z0+b),(x1-s,y,z1-s),(x0+s,y,z1-s)],'glass','#26313a')
def lod0(m):
    w=W/2;c=.09
    for s in(-1,1):
        m.box(s*w,s*(w+c),-.045,0,-.02,H,'paint','trim',skip='bdu')
        m.box(s*C,s*(C+M),-.05,0,0,H,'paint','trim',skip='bdu')                    # mulls
    m.box(-w-c-.015,w+c+.015,-.05,0,H,H+.12,'paint','trim',skip='b')                # head casing
    m.extrude([(0,H+.12),(-.085,H+.12),(-.085,H+.135),(0,H+.165)],-w-c-.04,w+c+.04,'paint','trim')
    m.extrude([(0,-.07),(-.075,-.07),(-.095,-.03),(0,0)],-w-c-.03,w+c+.03,'paint','trim')
    sash(m,-C,C,0,H,-.028,s=.055)                                                    # fixed centre
    for x0,x1 in((-w,-w+F),(w-F,w)):
        sash(m,x0,x1,H/2-.02,H,-.036);sash(m,x0,x1,0,H/2+.02,-.014)
def lod1(m):
    w=W/2;c=.09
    m.box(-w-c,w+c,-.04,0,-.06,H+.15,'paint','trim',skip='b')
    for x0,x1 in((-w+.03,-C-M-.03),(-C+.04,C-.04),(C+M+.03,w-.03)):
        m.poly([(x0,-.046,.05),(x1,-.046,.05),(x1,-.046,H-.04),(x0,-.046,H-.04)],'glass','#26313a')
