# Curtain wall, one storey module: spandrel glass, vision light, upper light and a vertical fin on the joint.
NAME='curtain_panel';SIZE=(1.5,3.8);KIND='window'
W,H=SIZE;F='#4a5157';G='#2b3943';SP='#47606a';FIN='#b4babd'
SPAN,UP=1.0,3.0
def q(m,x0,x1,y,z0,z1,slot,col):m.poly([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],slot,col)
def lod0(m):
    w=W/2;f=.035
    q(m,-w+f,w-f,-.012,0,SPAN,'glass',SP);q(m,-w+f,w-f,-.012,SPAN,H,'glass',G)
    for t in(-1,1):
        a,b=sorted((t*w,t*(w-f)))
        m.box(a,b,-.22,0,0,H,'metal',FIN,skip='b')                               # half fin; the neighbour makes it whole
        a,b=sorted((t*(w-f),t*(w-f-.025)));m.box(a,b,-.05,-.012,0,H,'metal',F,skip='bdu')
    x=w-f-.025
    for z0,z1,y in((0,.03,-.06),(SPAN-.03,SPAN+.03,-.075),(UP-.025,UP+.025,-.06),(H-.03,H,-.06)):
        m.box(-x,x,y,-.012,z0,z1,'metal',F,skip='blr')
    m.extrude([(-.012,SPAN+.03),(-.075,SPAN+.03),(-.012,SPAN+.065)],-x,x,'metal',FIN,caps=False)
def lod1(m):
    w=W/2
    q(m,-w,w,-.02,0,SPAN,'glass',SP);q(m,-w,w,-.02,SPAN,H,'glass',G)
    for t in(-1,1):a,b=sorted((t*w,t*(w-.035)));m.box(a,b,-.2,0,0,H,'metal',FIN,skip='bdu')
    for z in(0,SPAN-.03,H-.04):q(m,-w+.035,w-.035,-.05,z,z+.05,'metal',F)
