# Aluminium horizontal slider of a 1960s ranch or apartment: thin mill-finish frame, two panes on offset tracks. 1.5 x 1.05.
NAME='win_slider';SIZE=(1.5,1.05);KIND='window'
W,H=SIZE
AL='#aeb3b6';DK='#868b8f'
def frame(m,x0,x1,z0,z1,y0,y1,s,color,ends='b'):
    m.box(x0,x0+s,y0,y1,z0,z1,'metal',color,skip=ends);m.box(x1-s,x1,y0,y1,z0,z1,'metal',color,skip=ends)
    m.box(x0+s,x1-s,y0,y1,z0,z0+s,'metal',color,skip='blr');m.box(x0+s,x1-s,y0,y1,z1-s,z1,'metal',color,skip='blr')
def pane(m,x0,x1,y,z0,z1,s):
    frame(m,x0,x1,z0,z1,y-.008,y+.008,s,AL)
    m.poly([(x0+s,y,z0+s),(x1-s,y,z0+s),(x1-s,y,z1-s),(x0+s,y,z1-s)],'glass','#2d3a42')
def lod0(m):
    w=W/2;f=.035;c=.055
    frame(m,-w,w,0,H,-.05,0,f,AL)                                                  # outer aluminium frame
    pane(m,-w+f,.022,-.034,f,H-f,.032)                                               # left pane rides in front
    pane(m,-.022,w-f,-.017,f,H-f,.032)
    m.box(-.012,.012,-.052,-.042,H*.42,H*.58,'metal',DK,skip='b')                   # pull at the meeting stile
    for s in(-1,1):m.box(s*w,s*(w+c),-.028,0,0,H,'paint','trim',skip='bdu')        # narrow wood trim
    m.box(-w-c,w+c,-.03,0,H,H+.065,'paint','trim',skip='b')
    m.extrude([(0,-.055),(-.06,-.055),(-.07,-.022),(0,0)],-w-c-.015,w+c+.015,'paint','trim')
def lod1(m):
    w=W/2;c=.055
    m.box(-w-c,w+c,-.03,0,-.05,H+.065,'paint','trim',skip='b')
    m.poly([(-w,-.035,0),(w,-.035,0),(w,-.035,H),(-w,-.035,H)],'metal',AL)
    for x0,x1 in((-w+.06,-.02),(.02,w-.06)):m.poly([(x0,-.042,.07),(x1,-.042,.07),(x1,-.042,H-.07),(x0,-.042,H-.07)],'glass','#2d3a42')
