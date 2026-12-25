# Louvered exterior shutter, one leaf: frame with a middle rail and 26 close-set tilted slats (one visible face each). Accent role. Wall at y=0.
NAME='shutter_louver';SIZE=(.38,1.5);KIND='trim'
W,H=SIZE;F=.05;T=.034
def lod0(m):
    w=W/2
    m.box(-w,-w+F,-T,0,0,H,'paint','accent',skip='b')
    m.box(w-F,w,-T,0,0,H,'paint','accent',skip='b')
    for a,b in((0,.085),(H*.46,H*.46+.07),(H-.065,H)):m.box(-w+F,w-F,-T,0,a,b,'paint','accent',skip='blr')
    for lo,hi in((.085,H*.46),(H*.46+.07,H-.065)):
        n=13;s=(hi-lo)/n
        for i in range(n):
            z=lo+s*i                                  # slat: top edge back at the wall, bottom edge out
            m.poly([(-w+F,-.027,z),(w-F,-.027,z),(w-F,-.006,z+s),(-w+F,-.006,z+s)],'paint','accent')
def lod1(m):
    w=W/2
    m.box(-w,w,-T,0,0,H,'paint','accent',skip='b')
