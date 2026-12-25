# Two over two double-hung sash (two panes side by side per sash), Victorian: plain flat casing with a small crown. Built like win_dh_6x6.py.
NAME='win_dh_2x2';SIZE=(.86,1.55);KIND='window'      # SIZE is the glazed opening; casing projects past it
W,H=SIZE
S=.045;BAR=.02                                          # sash stile/rail width, muntin thickness
def sash(m,cx,wu,z0,z1,y,cols,rows,s=S):
    w=wu/2;L,R=cx-w,cx+w
    for a,b,c,d,k in((L,L+s,z0,z1,'bl'),(R-s,R,z0,z1,'br'),(L+s,R-s,z0,z0+s*1.3,'blr'),(L+s,R-s,z1-s,z1,'blr')):m.box(a,b,y-.01,y+.01,c,d,'paint','sash',skip=k)
    m.poly([(L+s,y,z0+s),(R-s,y,z0+s),(R-s,y,z1-s),(L+s,y,z1-s)],'glass','#26313a')
    for i in range(1,cols):x=L+s+(wu-2*s)*i/cols;m.box(x-BAR/2,x+BAR/2,y-.009,y,z0+s,z1-s,'paint','sash',skip='bdu')
    for j in range(1,rows):z=z0+s+(z1-z0-2*s)*j/rows;m.box(L+s,R-s,y-.005,y,z-BAR/2,z+BAR/2,'paint','sash',skip='blr')
def hung(m,cx,wu,cu,ru,cl,rl):
    sash(m,cx,wu,H/2-.02,H,-.036,cu,ru)        # upper sash, in front
    sash(m,cx,wu,0,H/2+.02,-.014,cl,rl)        # lower sash slides behind it
def lod0(m):
    w=W/2;c=.1
    for s in(-1,1):m.box(s*w,s*(w+c),-.045,0,-.02,H+.02,'paint','trim',skip='bd')          # flat side casings
    m.box(-w-c-.02,w+c+.02,-.05,0,H+.02,H+.12,'paint','trim',skip='b')                        # head casing
    m.extrude([(0,H+.12),(-.035,H+.12),(-.05,H+.15),(-.035,H+.17),(0,H+.17)],-w-c-.04,w+c+.04,'paint','trim')   # small crown
    m.extrude([(0,-.07),(-.075,-.07),(-.095,-.03),(0,0)],-w-c-.03,w+c+.03,'paint','trim')       # sill
    hung(m,0,W,2,1,2,1)                        # two panes side by side in each sash, one upright bar
def lod1(m):
    w=W/2;c=.1
    m.box(-w-c,w+c,-.04,0,-.06,H+.17,'paint','trim',skip='b')
    m.poly([(-w+.03,-.045,.04),(w-.03,-.045,.04),(w-.03,-.045,H-.03),(-w+.03,-.045,H-.03)],'glass','#26313a')
