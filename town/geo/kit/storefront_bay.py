# Aluminium storefront bay: painted bulkhead, three tall lights, transom bar and upper lights. Bays butt side by side.
NAME='storefront_bay';SIZE=(3.0,2.9);KIND='window'      # SIZE is the whole bay; nothing projects past it sideways
W,H=SIZE;F='#40464b';G='#26313a'
SILL,TB,TT,HEAD=.46,2.2,2.29,2.82
XS=((-1.5,-1.465),(-.53,-.47),(.47,.53),(1.465,1.5))     # half jambs at the ends make one mullion at a joint
def lod0(m):
    m.poly([(-1.5,-.012,SILL),(1.5,-.012,SILL),(1.5,-.012,H),(-1.5,-.012,H)],'glass',G)
    for a,b in XS:m.box(a,b,-.085,0,0,H,'metal',F,skip='bd')
    for (_,a),(b,_) in zip(XS,XS[1:]):
        m.box(a,b,-.085,0,HEAD,H,'metal',F,skip='blr')
        m.box(a,b,-.07,0,TB,TT,'metal',F,skip='blr')
        m.box(a,b,-.06,0,0,.09,'metal',F,skip='bdlr')                         # base channel
        m.box(a,b,-.035,0,.09,SILL-.06,'metal_panel','accent',skip='bdulr')     # bulkhead
        m.box(a+.07,b-.07,-.052,-.035,.15,SILL-.12,'metal_panel','accent',skip='b')
        m.extrude([(0,SILL-.06),(-.11,SILL-.06),(-.11,SILL-.025),(0,SILL+.01)],a,b,'metal',F,caps=False)
        for z0,z1 in((SILL+.01,SILL+.045),(TB-.03,TB),(TT,TT+.03),(HEAD-.03,HEAD)):m.box(a,b,-.04,-.012,z0,z1,'metal',F,skip='blr')   # glazing beads
def lod1(m):
    m.poly([(-1.5,-.03,SILL),(1.5,-.03,SILL),(1.5,-.03,H),(-1.5,-.03,H)],'glass',G)
    m.poly([(-1.5,-.06,0),(1.5,-.06,0),(1.5,-.06,SILL),(-1.5,-.06,SILL)],'metal_panel','accent')
    for a,b in((TB,TT),(HEAD,H)):m.poly([(-1.5,-.07,a),(1.5,-.07,a),(1.5,-.07,b),(-1.5,-.07,b)],'metal',F)
    for a,b in((-1.5,-1.465),(1.465,1.5)):m.poly([(a,-.08,0),(b,-.08,0),(b,-.08,H),(a,-.08,H)],'metal',F)
    for x in(-.5,.5):m.poly([(x-.03,-.08,SILL),(x+.03,-.08,SILL),(x+.03,-.08,H),(x-.03,-.08,H)],'metal',F)
