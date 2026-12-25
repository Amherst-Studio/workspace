# Pair of one-over-one vinyl units mulled together: two 0.9 m glazed units and a 5 cm mull between, 1.85 m wide overall. Built like win_dh_6x6.py.
NAME='win_dh_pair';SIZE=(1.85,1.42);KIND='window'      # SIZE is the glazed opening of both units together; casing projects past it
W,H=SIZE
S=.05;BAR=.02;U=.9;M=.05                                # unit glazed width, mull width
CX=(U+M)/2                                              # unit centres at -CX and +CX
def sash(m,cx,wu,z0,z1,y,cols,rows,s=S):
    w=wu/2;L,R=cx-w,cx+w
    for a,b,c,d,k in((L,L+s,z0,z1,'bl'),(R-s,R,z0,z1,'br'),(L+s,R-s,z0,z0+s*1.3,'blr'),(L+s,R-s,z1-s,z1,'blr')):m.box(a,b,y-.01,y+.01,c,d,'paint','sash',skip=k)
    m.poly([(L+s,y,z0+s),(R-s,y,z0+s),(R-s,y,z1-s),(L+s,y,z1-s)],'glass','#26313a')
    for i in range(1,cols):x=L+s+(wu-2*s)*i/cols;m.box(x-BAR/2,x+BAR/2,y-.009,y,z0+s,z1-s,'paint','sash',skip='bdu')
    for j in range(1,rows):z=z0+s+(z1-z0-2*s)*j/rows;m.box(L+s,R-s,y-.005,y,z-BAR/2,z+BAR/2,'paint','sash',skip='blr')
def hung(m,cx,wu,cu,ru,cl,rl):
    sash(m,cx,wu,H/2-.02,H,-.036,cu,ru)
    sash(m,cx,wu,0,H/2+.02,-.014,cl,rl)
def lod0(m):
    w=W/2;c=.05
    for s in(-1,1):m.box(s*w,s*(w+c),-.03,0,-.01,H+.01,'paint','trim',skip='bd')                 # narrow side trim
    m.box(-w-c-.01,w+c+.01,-.03,0,H+.01,H+.05,'paint','trim',skip='b')                          # flat head trim
    m.extrude([(0,-.045),(-.05,-.045),(-.05,-.02),(0,-.005)],-w-c-.02,w+c+.02,'paint','trim')    # slim sill
    m.box(-M/2,M/2,-.045,0,-.005,H+.005,'paint','trim',skip='b')                                # mull between the units
    hung(m,-CX,U,1,1,1,1)
    hung(m,CX,U,1,1,1,1)
def lod1(m):
    w=W/2;c=.05
    m.box(-w-c,w+c,-.03,0,-.01,H+.05,'paint','trim',skip='b')
    for cx in(-CX,CX):m.poly([(cx-U/2+.03,-.045,.03),(cx+U/2-.03,-.045,.03),(cx+U/2-.03,-.045,H-.03),(cx-U/2+.03,-.045,H-.03)],'glass','#26313a')
