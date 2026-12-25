# Continuous strip window: 1 m lights, a low transom line, metal sill and head. Butts end to end.
NAME='ribbon_window';SIZE=(3.0,1.5);KIND='window'
W,H=SIZE;F='#737b81';G='#26313a';S='#aeb3b6'
XS=((-1.5,-1.475),(-.525,-.475),(.475,.525),(1.475,1.5))
def lod0(m):
    m.poly([(-1.5,-.012,0),(1.5,-.012,0),(1.5,-.012,H),(-1.5,-.012,H)],'glass',G)
    for a,b in XS:m.box(a,b,-.065,0,0,H,'metal',F,skip='bdu')
    for i,((_,a),(b,_)) in enumerate(zip(XS,XS[1:])):
        for z0,z1,y in((0,.05,-.055),(.42,.47,-.05),(H-.05,H,-.055)):m.box(a,b,y,-.012,z0,z1,'metal',F,skip='blr')
        if i==1:                                                                 # operable vent in the middle light
            for x0,x1 in((a,a+.045),(b-.045,b)):m.box(x0,x1,-.045,-.012,.05,.42,'metal',S,skip='bdu')
            for z0,z1 in((.05,.095),(.375,.42)):m.box(a+.045,b-.045,-.045,-.012,z0,z1,'metal',S,skip='blr')
    m.extrude([(0,-.09),(-.09,-.09),(-.12,-.055),(-.12,-.04),(0,0)],-1.5,1.5,'metal',S)        # sill
    m.extrude([(0,H),(-.1,H),(-.1,H+.05),(0,H+.09)],-1.5,1.5,'metal',S)                        # head flashing
def lod1(m):
    m.poly([(-1.5,-.02,0),(1.5,-.02,0),(1.5,-.02,H),(-1.5,-.02,H)],'glass',G)
    for x in(-.5,.5):m.poly([(x-.025,-.05,0),(x+.025,-.05,0),(x+.025,-.05,H),(x-.025,-.05,H)],'metal',F)
    for t in(-1,1):a,b=sorted((t*1.5,t*1.475));m.poly([(a,-.05,0),(b,-.05,0),(b,-.05,H),(a,-.05,H)],'metal',F)
    for a,b in((-.09,0),(H,H+.08)):m.poly([(-1.5,-.07,a),(1.5,-.07,a),(1.5,-.07,b),(-1.5,-.07,b)],'metal',S)
    m.poly([(-1.5,-.045,.42),(1.5,-.045,.42),(1.5,-.045,.47),(-1.5,-.045,.47)],'metal',F)
