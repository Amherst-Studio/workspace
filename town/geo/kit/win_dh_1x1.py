# One over one vinyl replacement sash: 5 cm sash frame, narrow 5 cm trim, no crown. Built like win_dh_6x6.py.
NAME='win_dh_1x1';SIZE=(.92,1.42);KIND='window'      # SIZE is the glazed opening; trim projects past it
W,H=SIZE
S=.05;BAR=.02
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
    for s in(-1,1):m.box(s*w,s*(w+c),-.03,0,-.01,H+.01,'paint','trim',skip='bd')          # narrow side trim
    m.box(-w-c-.01,w+c+.01,-.03,0,H+.01,H+.05,'paint','trim',skip='b')                        # flat head trim, no crown
    m.extrude([(0,-.045),(-.05,-.045),(-.05,-.02),(0,-.005)],-w-c-.02,w+c+.02,'paint','trim')  # slim sill
    hung(m,0,W,1,1,1,1)                        # one pane per sash
def lod1(m):
    w=W/2;c=.05
    m.box(-w-c,w+c,-.03,0,-.01,H+.05,'paint','trim',skip='b')
    m.poly([(-w+.03,-.045,.03),(w-.03,-.045,.03),(w-.03,-.045,H-.03),(-w+.03,-.045,H-.03)],'glass','#26313a')
