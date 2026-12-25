# Tall laboratory window: operable hopper light below, tall fixed light, metal sunshade blade, small light above it.
NAME='lab_window';SIZE=(1.5,2.2);KIND='window'
W,H=SIZE;F='#4a5157';G='#26313a';S='#b4babd'
LOW,SH=.65,1.72
def lod0(m):
    w=W/2;f=.05
    m.poly([(-w,-.012,0),(w,-.012,0),(w,-.012,H),(-w,-.012,H)],'glass',G)
    for t in(-1,1):m.box(t*w,t*(w+.03),-.09,0,0,H,'metal',F,skip='bdu');m.box(t*w,t*(w-f),-.05,-.012,0,H,'metal',F,skip='bdu')
    for z0,z1 in((0,f),(LOW,LOW+.06),(SH-.03,SH+.04),(H-f,H)):m.box(-w+f,w-f,-.05,-.012,z0,z1,'metal',F,skip='blr')
    for a,b in((-w+f,-w+f+.05),(w-f-.05,w-f)):m.box(a,b,-.07,-.012,f,LOW,'metal',S,skip='bdu')   # hopper sash stands proud
    for a,b in((f,f+.05),(LOW-.05,LOW)):m.box(-w+f+.05,w-f-.05,-.07,-.012,a,b,'metal',S,skip='blr')
    m.box(-.07,.07,-.09,-.07,LOW-.04,LOW-.015,'metal','#2e3235',skip='b')          # latch
    m.box(-.022,.022,-.045,-.012,LOW+.06,SH-.03,'metal',F,skip='bdu')
    m.box(-w-.03,w+.03,-.1,0,H,H+.06,'metal',F,skip='b')
    m.extrude([(0,-.07),(-.1,-.07),(-.12,-.045),(0,0)],-w-.05,w+.05,'metal',S)
    m.extrude([(-.09,SH),(-.5,SH-.02),(-.52,SH),(-.5,SH+.025),(-.09,SH+.06)],-w-.03,w+.03,'metal',S)   # blade, held off the glass
    for x in(-w-.015,-.012,w-.009):
        m.extrude([(-.05,SH-.14),(-.09,SH-.14),(-.44,SH-.019),(-.09,SH+.001),(-.05,SH+.001)],x,x+.024,'metal',F)
def lod1(m):
    w=W/2
    m.poly([(-w,-.02,0),(w,-.02,0),(w,-.02,H),(-w,-.02,H)],'glass',G)
    for t in(-1,1):a,b=sorted((t*w,t*(w+.03)));m.poly([(a,-.07,0),(b,-.07,0),(b,-.07,H),(a,-.07,H)],'metal',F)
    for a,b in((-.07,.02),(LOW,LOW+.06),(H-.05,H+.06)):m.poly([(-w,-.06,a),(w,-.06,a),(w,-.06,b),(-w,-.06,b)],'metal',F)
    m.box(-w-.03,w+.03,-.5,-.02,SH,SH+.05,'metal',S,skip='b')
