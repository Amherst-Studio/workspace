# Pair of outswing casements, three lights each, centre post and lever handles. 1.3 x 1.2.
NAME='win_casement_pair';SIZE=(1.3,1.2);KIND='window'
W,H=SIZE
M=.05
def sash(m,x0,x1,hinge):
    s=.06;y=-.026
    for a,b,c,d,k in((x0,x0+s,0,H,'b'),(x1-s,x1,0,H,'b'),(x0+s,x1-s,0,s,'blr'),(x0+s,x1-s,H-s,H,'blr')):m.box(a,b,y-.01,y+.01,c,d,'paint','sash',skip=k)
    m.poly([(x0+s,y,s),(x1-s,y,s),(x1-s,y,H-s),(x0+s,y,H-s)],'glass','#26313a')
    for j in(1,2):z=s+(H-2*s)*j/3;m.box(x0+s,x1-s,y-.008,y,z-.011,z+.011,'paint','sash',skip='blr')
    hx=x1-s/2 if hinge<0 else x0+s/2
    m.box(hx-.012,hx+.012,-.052,-.036,.36,.47,'metal','#8a8e90',skip='b')          # lever handle on the meeting stile
    for z in(.14,H-.2):
        ex=x0 if hinge<0 else x1
        m.box(ex-.008,ex+.008,-.056,-.036,z,z+.07,'metal','#8a8e90',skip='b')       # hinges
def lod0(m):
    w=W/2;c=.08
    for s in(-1,1):m.box(s*w,s*(w+c),-.045,0,-.01,H,'paint','trim',skip='bdu')
    m.box(-M/2,M/2,-.048,0,0,H,'paint','trim',skip='bdu')
    m.box(-w-c-.015,w+c+.015,-.05,0,H,H+.1,'paint','trim',skip='b')
    m.extrude([(0,H+.1),(-.075,H+.1),(-.075,H+.115),(0,H+.14)],-w-c-.035,w+c+.035,'paint','trim')
    m.extrude([(0,-.06),(-.07,-.06),(-.085,-.028),(0,0)],-w-c-.025,w+c+.025,'paint','trim')
    sash(m,-w,-M/2,-1);sash(m,M/2,w,1)
def lod1(m):
    w=W/2;c=.08
    m.box(-w-c,w+c,-.04,0,-.05,H+.12,'paint','trim',skip='b')
    for x0,x1 in((-w+.04,-.06),(.06,w-.04)):m.poly([(x0,-.046,.05),(x1,-.046,.05),(x1,-.046,H-.05),(x0,-.046,H-.05)],'glass','#26313a')
