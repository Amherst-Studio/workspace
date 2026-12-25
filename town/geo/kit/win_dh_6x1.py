# Six over one double-hung sash: six panes (three across, two high) in the upper sash, one pane in the lower. Built like win_dh_6x6.py.
NAME='win_dh_6x1';SIZE=(.9,1.45);KIND='window'      # SIZE is the glazed opening; casing projects past it
W,H=SIZE
S=.045;BAR=.02
def sash(m,cx,wu,z0,z1,y,cols,rows,s=S):
    w=wu/2;L,R=cx-w,cx+w
    for a,b,c,d,k in((L,L+s,z0,z1,'bl'),(R-s,R,z0,z1,'br'),(L+s,R-s,z0,z0+s*1.3,'blr'),(L+s,R-s,z1-s,z1,'blr')):m.box(a,b,y-.01,y+.01,c,d,'paint','sash',skip=k)
    m.poly([(L+s,y,z0+s),(R-s,y,z0+s),(R-s,y,z1-s),(L+s,y,z1-s)],'glass','#26313a')
    for i in range(1,cols):x=L+s+(wu-2*s)*i/cols;m.box(x-BAR/2,x+BAR/2,y-.009,y,z0+s,z1-s,'paint','sash',skip='bdu')
    for j in range(1,rows):z=z0+s+(z1-z0-2*s)*j/rows;m.box(L+s,R-s,y-.005,y,z-BAR/2,z+BAR/2,'paint','sash',skip='blr')
def hung(m,cx,wu,cu,ru,cl,rl):
    sash(m,cx,wu,H/2-.02,H,-.036,cu,ru)        # upper sash, six panes
    sash(m,cx,wu,0,H/2+.02,-.014,cl,rl)        # lower sash, one pane, behind it
def lod0(m):
    w=W/2;c=.1
    for s in(-1,1):m.box(s*w,s*(w+c),-.045,0,-.02,H+.02,'paint','trim',skip='bd')
    m.box(-w-c-.02,w+c+.02,-.05,0,H+.02,H+.15,'paint','trim',skip='b')
    m.extrude([(0,H+.15),(-.09,H+.15),(-.09,H+.165),(0,H+.2)],-w-c-.05,w+c+.05,'paint','trim')  # drip cap
    m.extrude([(0,-.07),(-.075,-.07),(-.095,-.03),(0,0)],-w-c-.03,w+c+.03,'paint','trim')       # sloped sill
    hung(m,0,W,3,2,1,1)
def lod1(m):
    w=W/2;c=.1
    m.box(-w-c,w+c,-.04,0,-.06,H+.17,'paint','trim',skip='b')
    m.poly([(-w+.03,-.045,.04),(w-.03,-.045,.04),(w-.03,-.045,H-.03),(-w+.03,-.045,H-.03)],'glass','#26313a')
