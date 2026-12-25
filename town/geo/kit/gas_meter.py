# Gas service at a house wall: a riser from the ground, a shut-off, a diaphragm meter, and a regulator with a bent vent, in iron pipe. 0.62 m wide; the wall is at y=0; z=0 is the ground.
NAME='gas_meter';SIZE=(.62,1.22);KIND='unit'
PIPE='#55595d';CAN='#a9aeb1';REG='#c8cbc7';Y=-.06;R=.017
def lod0(m):
    m.tube((-.22,Y,0),(-.22,Y,1.0),R,n=10,slot='metal',color=PIPE)                 # riser from the ground
    m.box(-.245,-.195,-.085,-.035,.48,.52,'metal',PIPE,skip='b')                    # shut-off
    m.box(-.26,-.18,-.095,0,.30,.34,'metal',PIPE,skip='b')                          # strap
    m.tube((-.22,Y,1.0),(-.11,Y,1.0),R,n=10,slot='metal',color=PIPE)                 # to the meter inlet
    m.box(-.12,.16,-.2,0,.86,1.22,'metal',CAN,skip='b')                              # meter
    m.box(-.09,.13,-.204,-.2,.95,1.15,'glass','#25303a',skip='b')                   # meter window
    m.tube((.14,Y,1.0),(.25,Y,1.0),R,n=10,slot='metal',color=PIPE)                  # meter to regulator
    m.lathe([(.075,.86),(.075,.96),(.06,1.0),(.03,1.04),(0,1.05)],n=16,center=(.30,Y),slot='metal',color=REG)
    m.tube((.30,Y,1.04),(.30,Y,1.14),.01,n=8,slot='metal',color=PIPE)               # regulator vent
    m.tube((.30,Y,1.14),(.30,-.14,1.14),.01,n=8,slot='metal',color=PIPE)            # vent bend
def lod1(m):
    m.tube((-.22,Y,0),(-.22,Y,1.0),R,n=6,slot='metal',color=PIPE)
    m.box(-.12,.16,-.2,0,.86,1.22,'metal',CAN,skip='b')
    for a,b in((-.22,-.12),(.16,.235)):m.poly([(a,Y,.983),(b,Y,.983),(b,Y,1.017),(a,Y,1.017)],'metal',PIPE)
    m.lathe([(.075,.86),(.075,1.0),(0,1.05)],n=6,center=(.30,Y),slot='metal',color=REG)
