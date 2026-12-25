# Mechanical penthouse, 6 x 4 x 3 m in metal panel, with a louvred intake and a steel door on the south (-Y) face. z=0 is the roof surface; the base reaches 0.4 m below it.
NAME='penthouse';SIZE=(6.0,4.0);KIND='unit'
PANEL='#c4c8c5';LOUV='#2e3338';SLAT='#a2a9ae';DOOR='#5d6a72';CAP='#8c9296'
def lod0(m):
    m.box(-3,3,-2,2,-.4,3.0,'metal_panel',PANEL,skip='d')                          # body 6 x 4, 3 m to the top
    m.box(-3.12,3.12,-2.12,2.12,3.0,3.12,'metal',CAP,skip='d')                     # cornice cap
    m.poly([(-2.5,-2.006,.9),(-.5,-2.006,.9),(-.5,-2.006,2.5),(-2.5,-2.006,2.5)],'paint',LOUV)   # louvred intake
    for i in range(10):
        z=.95+i*.15;m.box(-2.5,-.5,-2.06,-2.0,z,z+.06,'metal',SLAT,skip='bdlr')
    m.poly([(.745,-2.03,0),(1.655,-2.03,0),(1.655,-2.03,2.03),(.745,-2.03,2.03)],'metal_panel','door')   # steel door leaf
    m.box(.66,.745,-2.06,-2.0,0,2.12,'metal_panel','trim',skip='bd')                 # door jambs
    m.box(1.655,1.74,-2.06,-2.0,0,2.12,'metal_panel','trim',skip='bd')
    m.box(.745,1.655,-2.06,-2.0,2.03,2.12,'metal_panel','trim',skip='bd')           # door head, between the jambs
    m.box(1.48,1.52,-2.07,-2.03,.95,1.05,'metal',CAP,skip='bd')                    # lever handle
def lod1(m):
    m.box(-3,3,-2,2,-.4,3.0,'metal_panel',PANEL,skip='d')
    m.box(-3.12,3.12,-2.12,2.12,3.0,3.12,'metal',CAP,skip='d')
    m.poly([(-2.5,-2.006,.9),(-.5,-2.006,.9),(-.5,-2.006,2.5),(-2.5,-2.006,2.5)],'paint','#6a7178')
    m.poly([(.745,-2.03,0),(1.655,-2.03,0),(1.655,-2.03,2.03),(.745,-2.03,2.03)],'metal_panel','door')
