# Low basement or ranch awning window: one sash hung at the top, two panes side by side, thin flat trim, no crown. Built like win_dh_6x6.py.
NAME='win_awning_low';SIZE=(.9,.45);KIND='window'      # SIZE is the glazed opening; trim projects past it
W,H=SIZE
S=.04;BAR=.02
def sash(m,cx,wu,z0,z1,y,cols,rows,s=S):
    w=wu/2;L,R=cx-w,cx+w
    for a,b,c,d,k in((L,L+s,z0,z1,'bl'),(R-s,R,z0,z1,'br'),(L+s,R-s,z0,z0+s*1.3,'blr'),(L+s,R-s,z1-s,z1,'blr')):m.box(a,b,y-.01,y+.01,c,d,'paint','sash',skip=k)
    m.poly([(L+s,y,z0+s),(R-s,y,z0+s),(R-s,y,z1-s),(L+s,y,z1-s)],'glass','#26313a')
    for i in range(1,cols):x=L+s+(wu-2*s)*i/cols;m.box(x-BAR/2,x+BAR/2,y-.009,y,z0+s,z1-s,'paint','sash',skip='bdu')
    for j in range(1,rows):z=z0+s+(z1-z0-2*s)*j/rows;m.box(L+s,R-s,y-.005,y,z-BAR/2,z+BAR/2,'paint','sash',skip='blr')
def lod0(m):
    w=W/2;c=.06
    for s in(-1,1):m.box(s*w,s*(w+c),-.03,0,-.01,H+.01,'paint','trim',skip='bd')
    m.box(-w-c-.01,w+c+.01,-.03,0,H+.01,H+.05,'paint','trim',skip='b')
    m.extrude([(0,0),(-.05,-.02),(-.05,-.04),(0,-.04)],-w-c-.02,w+c+.02,'paint','trim')          # small sill
    sash(m,0,W,0,H,-.03,2,1)                    # one hung sash, two panes side by side
def lod1(m):
    w=W/2;c=.06
    m.box(-w-c,w+c,-.03,0,-.04,H+.05,'paint','trim',skip='b')
    m.poly([(-w+.03,-.04,.03),(w-.03,-.04,.03),(w-.03,-.04,H-.03),(-w+.03,-.04,H-.03)],'glass','#26313a')
