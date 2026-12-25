# Round stainless flue: roof boot, storm collar, open struts and a conical rain cap.
NAME='chimney_metal';SIZE=(.44,1.35);KIND='roof'
STEEL='#b9bec2';BOOT='#55595d';DARK='#1b1b1c'
import math
def lod0(m):
    m.lathe([(.25,-.14),(.135,.17)],n=14,slot='metal',color=BOOT)
    m.tube((0,0,-.6),(0,0,1.12),.11,n=14,slot='metal',color=STEEL,caps=False)
    m.lathe([(.11,.24),(.175,.21),(.11,.29)],n=14,slot='metal',color=STEEL,smooth=False)      # storm collar
    for z in(.70,):m.lathe([(.11,z),(.122,z+.01),(.122,z+.04),(.11,z+.05)],n=14,slot='metal',color=STEEL,smooth=False)
    m.poly([(.11*math.cos(i*2*math.pi/14),.11*math.sin(i*2*math.pi/14),1.12) for i in range(14)],'paint',DARK)
    for i in range(3):
        a=i*2*math.pi/3+.5;x,y=.10*math.cos(a),.10*math.sin(a)
        m.tube((x,y,1.10),(x,y,1.25),.009,n=4,slot='metal',color=STEEL,caps=False)
    m.lathe([(.20,1.23),(.205,1.245),(0,1.35)],n=14,slot='metal',color=STEEL,smooth=False)
    m.poly([(.20*math.cos(-i*2*math.pi/14),.20*math.sin(-i*2*math.pi/14),1.23) for i in range(14)],'metal',BOOT)
def lod1(m):
    m.lathe([(.25,-.14),(.115,.17)],n=6,slot='metal',color=BOOT)
    m.tube((0,0,-.6),(0,0,1.23),.11,n=6,slot='metal',color=STEEL,caps=False)
    m.lathe([(.20,1.23),(0,1.35)],n=6,slot='metal',color=STEEL,smooth=False)
    m.poly([(.20*math.cos(-i*math.pi/3),.20*math.sin(-i*math.pi/3),1.23) for i in range(6)],'metal',BOOT)
