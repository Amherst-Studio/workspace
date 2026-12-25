# Pair of glazed aluminium entrance doors with push bars, transom light over, low threshold.
NAME='storefront_door';SIZE=(1.9,2.9);KIND='door'
W,H=SIZE;F='#40464b';L='#4b5257';G='#26313a';BAR='#c3c7ca'
DH,TT,HEAD=2.16,2.24,2.82
def q(m,x0,x1,y,z0,z1,slot,col):m.poly([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],slot,col)
def lod0(m):
    w=W/2;j=.045
    q(m,-w+j,w-j,-.012,0,DH,'glass',G);q(m,-w+j,w-j,-.012,TT,HEAD,'glass',G)
    for a,b in((-w,-w+j),(w-j,w)):m.box(a,b,-.095,0,0,H,'metal',F,skip='bd')
    m.box(-w+j,w-j,-.095,0,HEAD,H,'metal',F,skip='blr');m.box(-w+j,w-j,-.085,0,DH,TT,'metal',F,skip='blr')
    m.box(-.02,.02,-.07,-.012,TT,HEAD,'metal',F,skip='bdu')                     # transom mullion
    for t in(-1,1):
        a,b=sorted((t*.004,t*(w-j-.004)))
        for x0,x1 in((a,a+.085),(b-.085,b)):m.box(x0,x1,-.058,-.012,0,DH-.004,'metal',L,skip='bd')
        for z0,z1 in((0,.25),(DH-.11,DH-.004)):m.box(a+.085,b-.085,-.058,-.012,z0,z1,'metal',L,skip='bdlr' if z0==0 else 'blr')
        m.box(a+.02,b-.02,-.064,-.058,.03,.19,'metal','#8f9497',skip='b')        # kick plate
        m.box(a+.05,b-.05,-.135,-.105,1.0,1.055,'metal',BAR)                     # push bar
        for x in(a+.07,b-.11):m.box(x,x+.04,-.105,-.058,1.005,1.05,'metal',BAR,skip='fb')
        x=t*.045;m.box(x-.014,x+.014,-.068,-.058,1.14,1.2,'metal',BAR,skip='b')   # lock cylinder
    m.box(-w,w,-.16,0,-.05,0,'metal','#7d8184',skip='bd')                        # threshold
def lod1(m):
    w=W/2
    q(m,-w,w,-.03,0,H,'glass',G)
    for a,b in((-w,-w+.09),(-.09,.09),(w-.09,w)):q(m,a,b,-.06,0,DH,'metal',L)
    for a,b in((0,.25),(1.0,1.06),(DH-.11,TT),(HEAD,H)):q(m,-w,w,-.065,a,b,'metal',L if b<HEAD else F)
