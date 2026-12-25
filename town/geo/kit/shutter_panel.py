# Shutter with two raised panels: stiles and three rails frame two panels standing 14 mm proud of the frame. Accent colour role. Wall at y=0.
NAME='shutter_panel';SIZE=(.38,1.5);KIND='trim'
W,H=SIZE;F=.045;T=.03;P=.014
def lod0(m):
    w=W/2
    m.box(-w,-w+F,-T,0,0,H,'paint','accent',skip='b')
    m.box(w-F,w,-T,0,0,H,'paint','accent',skip='b')
    for z0,z1 in((0,.07),(H/2-.035,H/2+.035),(H-.07,H)):m.box(-w+F,w-F,-T,0,z0,z1,'paint','accent',skip='blr')
    for z0,z1 in((.07,H/2-.035),(H/2+.035,H-.07)):m.box(-w+F,w-F,-T-P,-.012,z0,z1,'paint','accent',skip='b')
def lod1(m):
    w=W/2
    m.box(-w,w,-T,0,0,H,'paint','accent',skip='b')
