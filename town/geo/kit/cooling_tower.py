# Mechanical cooling tower: 3.0 x 3.0 x 3.2 m louvred body with a fan shroud and grille on top. z=0 is the roof surface; the skid reaches 0.4 m below it.
import math
NAME='cooling_tower';SIZE=(3.2,3.2);KIND='unit'
CASE='#c9cdca';SKID='#6e7377';LOUV='#343a40';SLAT='#9ca3a8';SHROUD='#d2d5d1';GRILLE='#1d2023'
SHROUD_P=[(1.02,3.5),(1.12,3.5),(1.12,3.86),(1.24,3.92),(1.24,3.98),(1.08,3.98),(1.08,3.90),(1.02,3.84),(1.02,3.5)]
def louvres(m):
    m.poly([(-1.35,-1.506,.7),(1.35,-1.506,.7),(1.35,-1.506,2.9),(-1.35,-1.506,2.9)],'paint',LOUV)     # front (south) intake panel
    for i in range(9):
        z=.75+i*.25;m.box(-1.35,1.35,-1.56,-1.50,z,z+.12,'metal',SLAT,skip='bdlr')
    m.poly([(-1.506,1.35,.7),(-1.506,-1.35,.7),(-1.506,-1.35,2.9),(-1.506,1.35,2.9)],'paint',LOUV)    # west intake panel
    for i in range(9):
        z=.75+i*.25;m.box(-1.56,-1.50,-1.35,1.35,z,z+.12,'metal',SLAT,skip='bfrd')
    m.poly([(1.506,-1.35,.7),(1.506,1.35,.7),(1.506,1.35,2.9),(1.506,-1.35,2.9)],'paint',LOUV)     # east intake panel
    for i in range(9):
        z=.75+i*.25;m.box(1.50,1.56,-1.35,1.35,z,z+.12,'metal',SLAT,skip='bfld')
def lod0(m):
    m.box(-1.6,1.6,-1.6,1.6,-.4,.3,'metal',SKID)                                  # skid, 3.2 square
    m.box(-1.5,1.5,-1.5,1.5,.3,3.5,'metal_panel',CASE,skip='d')                   # body 3.0 x 3.0 x 3.2
    louvres(m)
    m.lathe(SHROUD_P,n=16,slot='metal_panel',color=SHROUD)                        # fan shroud ring
    pts=[(1.02*math.cos(t*2*math.pi/16),1.02*math.sin(t*2*math.pi/16),3.80) for t in range(16)]
    m.poly(pts,'metal',GRILLE)                                                    # fan guard
def lod1(m):
    MID='#666d73'
    m.box(-1.6,1.6,-1.6,1.6,-.4,.3,'metal',SKID)
    m.box(-1.5,1.5,-1.5,1.5,.3,3.5,'metal_panel',CASE,skip='d')
    m.poly([(-1.35,-1.506,.7),(1.35,-1.506,.7),(1.35,-1.506,2.9),(-1.35,-1.506,2.9)],'paint',MID)
    m.poly([(-1.506,1.35,.7),(-1.506,-1.35,.7),(-1.506,-1.35,2.9),(-1.506,1.35,2.9)],'paint',MID)
    m.poly([(1.506,-1.35,.7),(1.506,1.35,.7),(1.506,1.35,2.9),(1.506,-1.35,2.9)],'paint',MID)
    m.lathe([(1.2,3.5),(1.2,3.98)],n=8,slot='metal_panel',color=SHROUD,smooth=False)
    m.poly([(1.2*math.cos(t*math.pi/4),1.2*math.sin(t*math.pi/4),3.98) for t in range(8)],'metal',GRILLE)
