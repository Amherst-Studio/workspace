# Sliding glass patio door: a fixed panel and a sliding panel that laps in front of it, in a thin outer frame. Built like win_dh_6x6.py.
NAME='door_patio';SIZE=(1.8,2.03);KIND='door'
W,H=SIZE
def panel(m,x0,x1,y):
    s=.07
    for a,b in((x0,x0+s),(x1-s,x1)):m.box(a,b,y-.016,y,.02,H,'paint','door',skip='bdu')
    m.box(x0+s,x1-s,y-.016,y,.02,.13,'paint','door',skip='blr');m.box(x0+s,x1-s,y-.016,y,H-s,H,'paint','door',skip='blr')
    m.poly([(x0+s,y-.006,.13),(x1-s,y-.006,.13),(x1-s,y-.006,H-s),(x0+s,y-.006,H-s)],'glass','#26313a')
def lod0(m):
    w=W/2;c=.075
    panel(m,-w,.035,-.022);panel(m,-.035,w,-.046)          # the right panel slides in front
    m.box(.01,.035,-.095,-.062,.9,1.12,'metal','#c4c6c4',skip='b')
    for t in(-1,1):m.box(t*w,t*(w+c),-.08,0,0,H,'paint','trim',skip='bdu')
    m.box(-w-c,w+c,-.08,0,H,H+.09,'paint','trim',skip='b')
    m.extrude([(0,H+.09),(-.1,H+.09),(-.1,H+.105),(0,H+.13)],-w-c-.02,w+c+.02,'paint','trim')
    m.box(-w-c,w+c,-.1,0,-.04,.02,'metal','#8d9092',skip='b')                          # track
def lod1(m):
    w=W/2;c=.075
    m.poly([(-w,-.035,0),(w,-.035,0),(w,-.035,H),(-w,-.035,H)],'paint','door')
    for a,b in((-w+.07,-.035),(.035,w-.07)):m.poly([(a,-.048,.13),(b,-.048,.13),(b,-.048,H-.07),(a,-.048,H-.07)],'glass','#26313a')
    for t in(-1,1):m.box(t*w,t*(w+c),-.08,0,-.04,H,'paint','trim',skip='bdu')
    m.box(-w-c,w+c,-.08,0,H,H+.12,'paint','trim',skip='b')
