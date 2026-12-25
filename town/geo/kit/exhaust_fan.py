# Mushroom roof exhaust fan, 0.9 m across, on a 0.25 m curb. z=0 is the roof surface; the curb reaches 0.4 m below it.
NAME='exhaust_fan';SIZE=(.9,.9);KIND='unit'
CURB='#6e7377';DOME='#b4bac0'
def lod0(m):
    m.lathe([(.37,-.4),(.37,.25),(.45,.25)],n=16,slot='metal',color=CURB)
    m.lathe([(.45,.25),(.45,.28),(.32,.31),(.32,.45),(.36,.50),(.44,.58),(.45,.67),(.43,.80),(.36,.92),(.20,1.0),(0.,1.03)],n=16,slot='metal',color=DOME)
def lod1(m):
    m.lathe([(.37,-.4),(.37,.25),(.45,.25)],n=5,slot='metal',color=CURB)
    m.lathe([(.45,.25),(.38,.46),(.45,.67),(.34,.93),(0.,1.03)],n=5,slot='metal',color=DOME,smooth=False)
