# Twelve over twelve Georgian double-hung sash: three panes across, four high, in each sash. Wider casing, heavier crown, projecting sill. Built like win_dh_6x6.py.
NAME='win_dh_12x12';SIZE=(.95,1.6);KIND='window'      # SIZE is the glazed opening; casing projects past it
W,H=SIZE
S=.05;BAR=.018                                          # heavier stiles, slimmer muntins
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
    w=W/2;c=.12
    for s in(-1,1):m.box(s*w,s*(w+c),-.05,0,-.02,H+.02,'paint','trim',skip='bd')
    m.box(-w-c-.03,w+c+.03,-.06,0,H+.02,H+.14,'paint','trim',skip='b')
    m.extrude([(0,H+.14),(-.04,H+.14),(-.04,H+.17),(-.1,H+.17),(-.12,H+.2),(-.1,H+.22),(-.06,H+.22),(-.06,H+.25),(0,H+.25)],-w-c-.05,w+c+.05,'paint','trim')  # heavier cornice crown
    m.extrude([(0,0),(-.07,-.02),(-.12,-.05),(-.12,-.08),(0,-.08)],-w-c-.04,w+c+.04,'paint','trim')   # projecting sill
    hung(m,0,W,3,4,3,4)                        # twelve panes in each sash
def lod1(m):
    w=W/2;c=.12
    m.box(-w-c,w+c,-.05,0,-.08,H+.25,'paint','trim',skip='b')
    m.poly([(-w+.03,-.055,.04),(w-.03,-.055,.04),(w-.03,-.055,H-.03),(-w+.03,-.055,H-.03)],'glass','#26313a')
