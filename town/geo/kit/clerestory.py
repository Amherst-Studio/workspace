# High strip of small lights for gyms, halls and shops. 1 m lights; butts end to end.
NAME='clerestory';SIZE=(3.0,.8);KIND='window'
W,H=SIZE;F='#737b81';G='#33424c';S='#aeb3b6'
XS=((-1.5,-1.475),(-.525,-.475),(.475,.525),(1.475,1.5))
def lod0(m):
    m.poly([(-1.5,-.012,0),(1.5,-.012,0),(1.5,-.012,H),(-1.5,-.012,H)],'glass',G)
    for a,b in XS:m.box(a,b,-.06,0,0,H,'metal',F,skip='bdu')
    for (_,a),(b,_) in zip(XS,XS[1:]):
        for z0,z1 in((0,.05),(H-.05,H)):m.box(a,b,-.05,-.012,z0,z1,'metal',F,skip='blr')
    m.extrude([(0,-.07),(-.08,-.07),(-.1,-.04),(0,0)],-1.5,1.5,'metal',S)
    m.extrude([(0,H),(-.08,H),(-.08,H+.04),(0,H+.07)],-1.5,1.5,'metal',S)
def lod1(m):
    m.poly([(-1.5,-.02,0),(1.5,-.02,0),(1.5,-.02,H),(-1.5,-.02,H)],'glass',G)
    for x in(-.5,.5):m.poly([(x-.025,-.05,0),(x+.025,-.05,0),(x+.025,-.05,H),(x-.025,-.05,H)],'metal',F)
    for t in(-1,1):a,b=sorted((t*1.5,t*1.475));m.poly([(a,-.05,0),(b,-.05,0),(b,-.05,H),(a,-.05,H)],'metal',F)
    for a,b in((-.07,0),(H,H+.06)):m.poly([(-1.5,-.062,a),(1.5,-.062,a),(1.5,-.062,b),(-1.5,-.062,b)],'metal',S)
