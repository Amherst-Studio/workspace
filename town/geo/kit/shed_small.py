# Small garden shed, 2.4 m wide and 3.0 m deep, gable roof with the ridge running front to back. The front gable (-Y) carries the door; the back is against the wall at y=0. Clapboard is a texture. z=0 is the ground.
NAME='shed_small';SIZE=(2.4,2.9);KIND='unit'
W=1.2;D=3.0;EAVE=2.1;RIDGE=2.85;OH=.15;DW=.455;DH=2.03;ROOF='#4b4f53'
def zg(x):return EAVE+(W-abs(x))*(RIDGE-EAVE)/W
def walls(m):
    m.poly([(-W,0,0),(-W,-D,0),(-W,-D,EAVE),(-W,0,EAVE)],'clapboard','accent')          # west wall
    m.poly([(W,-D,0),(W,0,0),(W,0,EAVE),(W,-D,EAVE)],'clapboard','accent')              # east wall
    m.poly([(-W,-D,0),(-DW,-D,0),(-DW,-D,zg(DW)),(-W,-D,EAVE)],'clapboard','accent')    # front gable, left of door
    m.poly([(DW,-D,0),(W,-D,0),(W,-D,EAVE),(DW,-D,zg(DW))],'clapboard','accent')        # front gable, right of door
    m.poly([(-DW,-D,DH),(DW,-D,DH),(DW,-D,zg(DW)),(-DW,-D,zg(DW))],'clapboard','accent') # above door
    m.poly([(-DW,-D,zg(DW)),(DW,-D,zg(DW)),(0,-D,RIDGE)],'clapboard','accent')          # gable apex
    m.poly([(W,0,0),(-W,0,0),(-W,0,EAVE),(0,0,RIDGE),(W,0,EAVE)],'clapboard','accent')  # back gable
def roof(m):
    yf=-D-OH;zo=RIDGE-(W+OH)*(RIDGE-EAVE)/W
    m.poly([(0,yf,RIDGE),(0,0,RIDGE),(-W-OH,0,zo),(-W-OH,yf,zo)],'roof_asphalt',ROOF)
    m.poly([(0,yf,RIDGE),(W+OH,yf,zo),(W+OH,0,zo),(0,0,RIDGE)],'roof_asphalt',ROOF)
def door(m):
    m.box(-DW,DW,-D-.012,-D,0,DH,'paint','door',skip='b')
def lod0(m):
    walls(m);roof(m);door(m)
    m.box(-.50,-DW,-D-.03,-D,0,DH+.04,'paint','trim',skip='b')                         # casing
    m.box(DW,.50,-D-.03,-D,0,DH+.04,'paint','trim',skip='b')
    m.box(-DW,DW,-D-.03,-D,DH,DH+.04,'paint','trim',skip='b')                         # head casing, between the side casings
def lod1(m):
    walls(m);roof(m);door(m)
    m.poly([(-.50,-D-.006,0),(.50,-D-.006,0),(.50,-D-.006,DH+.04),(-.50,-D-.006,DH+.04)],'paint','trim')
