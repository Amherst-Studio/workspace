# Double-hung sash, six over six, with a drip cap and a sloped sill. Reference piece: copy this shape of file.
NAME='win_dh_6x6';SIZE=(.92,1.5);KIND='window'      # SIZE is the glazed opening; casing projects past it
W,H=SIZE
def sash(m,z0,z1,y,cols,rows,bars=True):
    s=.045;w=W/2
    for a,b,c,d,k in((-w,-w+s,z0,z1,'bl'),(w-s,w,z0,z1,'br'),(-w+s,w-s,z0,z0+s*1.3,'blr'),(-w+s,w-s,z1-s,z1,'blr')):m.box(a,b,y-.01,y+.01,c,d,'paint','sash',skip=k)
    m.poly([(-w+s,y,z0+s),(w-s,y,z0+s),(w-s,y,z1-s),(-w+s,y,z1-s)],'glass','#26313a')
    if bars:
        for i in range(1,cols):x=-w+s+(W-2*s)*i/cols;m.box(x-.01,x+.01,y-.009,y,z0+s,z1-s,'paint','sash',skip='bdu')
        for j in range(1,rows):z=z0+s+(z1-z0-2*s)*j/rows;m.box(-w+s,w-s,y-.005,y,z-.01,z+.01,'paint','sash',skip='blr')
def lod0(m):
    w=W/2;c=.1
    for s in(-1,1):m.box(s*w,s*(w+c),-.045,0,-.02,H+.02,'paint','trim',skip='bd')           # side casings
    m.box(-w-c-.02,w+c+.02,-.05,0,H+.02,H+.15,'paint','trim',skip='b')                         # head casing
    m.extrude([(0,H+.15),(-.09,H+.15),(-.09,H+.165),(0,H+.2)],-w-c-.05,w+c+.05,'paint','trim')  # drip cap
    m.extrude([(0,-.07),(-.075,-.07),(-.095,-.03),(0,0)],-w-c-.03,w+c+.03,'paint','trim')       # sloped sill
    sash(m,H/2-.02,H,-.036,3,2);sash(m,0,H/2+.02,-.014,3,2)   # the lower sash slides behind the upper one
def lod1(m):
    w=W/2;c=.1
    m.box(-w-c,w+c,-.04,0,-.06,H+.17,'paint','trim',skip='b')
    m.poly([(-w+.03,-.045,.04),(w-.03,-.045,.04),(w-.03,-.045,H-.03),(-w+.03,-.045,H-.03)],'glass','#26313a')
