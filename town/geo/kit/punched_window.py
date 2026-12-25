# Deep-set aluminium window in a precast surround: heavy lintel and sloped sill, slim jambs, awning light below.
NAME='punched_window';SIZE=(1.4,1.7);KIND='window'      # SIZE is the glazed opening
W,H=SIZE;F='#9aa1a6';G='#26313a';P='#cbc5b7'
def lod0(m):
    w=W/2;f=.055
    m.poly([(-w,-.012,0),(w,-.012,0),(w,-.012,H),(-w,-.012,H)],'glass',G)
    for t in(-1,1):
        m.box(t*w,t*(w+.075),-.13,0,0,H,'concrete',P,skip='bdu')                   # jambs
        m.box(t*w,t*(w-f),-.045,-.012,0,H,'metal',F,skip='bdu')
    for z0,z1 in((0,f),(.5,.56),(H-f,H)):m.box(-w+f,w-f,-.045,-.012,z0,z1,'metal',F,skip='blr')
    m.box(-.028,.028,-.04,-.012,.56,H-f,'metal',F,skip='bdu')
    for x0,x1 in((-w+f,-w+f+.04),(w-f-.04,w-f)):m.box(x0,x1,-.035,-.012,f,.5,'metal','#8d9396',skip='bdu')
    for z0,z1 in((f,f+.04),(.46,.5)):m.box(-w+f+.04,w-f-.04,-.035,-.012,z0,z1,'metal','#8d9396',skip='blr')
    m.box(-w-.075,w+.075,-.145,0,H,H+.22,'concrete',P,skip='b')                   # lintel
    m.extrude([(0,-.13),(-.14,-.13),(-.17,-.1),(-.17,-.045),(0,0)],-w-.11,w+.11,'concrete',P)   # sill
def lod1(m):
    w=W/2
    m.poly([(-w,-.02,0),(w,-.02,0),(w,-.02,H),(-w,-.02,H)],'glass',G)
    m.box(-w-.075,w+.075,-.145,0,H,H+.22,'concrete',P,skip='b')
    m.box(-w-.11,w+.11,-.17,0,-.13,0,'concrete',P,skip='b')
    for t in(-1,1):m.box(t*w,t*(w+.075),-.13,0,0,H,'concrete',P,skip='bdu')
    m.poly([(-w,-.04,.5),(w,-.04,.5),(w,-.04,.56),(-w,-.04,.56)],'metal','#9aa1a6')
    m.poly([(-.03,-.04,.56),(.03,-.04,.56),(.03,-.04,H),(-.03,-.04,H)],'metal','#9aa1a6')
