# Heating-oil fill and vent pipes at a house wall: a fill pipe with a cap, and a vent pipe with a bent top, on one clamp. The pipes stand 0.08 m off the wall; z=0 is the ground.
NAME='oil_fill';SIZE=(.22,.6);KIND='unit'
FILL='#b9b6a7';CAP='#3b3f42';VENT='#c8c8c0'
def lod0(m):
    m.tube((-.08,-.08,0),(-.08,-.08,.42),.025,n=10,slot='metal',color=FILL)          # fill pipe
    m.tube((-.08,-.08,.40),(-.08,-.08,.47),.032,n=10,slot='metal',color=CAP)         # fill cap
    m.tube((.08,-.08,0),(.08,-.08,.50),.018,n=10,slot='metal',color=VENT)            # vent pipe
    m.tube((.08,-.08,.48),(.08,-.16,.56),.018,n=10,slot='metal',color=VENT)          # vent bend
    m.box(-.12,.12,-.1,0,.30,.33,'metal',FILL,skip='b')                              # clamp
def lod1(m):
    m.tube((-.08,-.08,0),(-.08,-.08,.42),.025,n=6,slot='metal',color=FILL)
    m.tube((.08,-.08,0),(.08,-.08,.50),.018,n=6,slot='metal',color=VENT)
    m.box(-.12,.12,-.1,0,.30,.33,'metal',FILL,skip='b')
