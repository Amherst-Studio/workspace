# Loading dock door: slatted roll-up curtain in steel guides, drum hood above, steel dock edge and two rubber bumpers below the sill.
NAME='dock_door';SIZE=(3.0,3.2);KIND='door'
W,H=SIZE;w=W/2
CUR='#a9adae';STEEL='#56595c';RUB='#1d1d1e';YEL='#c9a227'
def lod0(m):
    n=16;t=(H-.14)/n
    for i in range(n):
        z0=.14+i*t;z1=z0+t
        for (ya,za),(yb,zb) in(((-.02,z0),(-.05,z0+.03)),((-.05,z0+.03),(-.05,z1-.03)),((-.05,z1-.03),(-.02,z1))):
            m.poly([(-w,ya,za),(w,ya,za),(w,yb,zb),(-w,yb,zb)],'metal',CUR)
    m.box(-w,w,-.075,0,0,.14,'metal',STEEL,skip='blr')                                   # bottom bar
    m.box(-.14,.14,-.095,-.075,.05,.09,'metal',RUB,skip='b')                             # lift handle
    for s in(-1,1):
        m.box(s*w,s*(w+.11),-.11,0,0,H,'metal',STEEL,skip='bdu')                          # guides
        m.box(s*(w+.2),s*(w+.32),-.09,0,0,1.1,'metal',YEL,skip='bd')                      # guard posts on the wall
        x=s*(w-.22)
        m.box(x-.15,x+.15,-.04,0,-.5,-.04,'metal',STEEL,skip='bu')                        # bumper plate
        for z in(-.47,-.33,-.19):m.box(x-.12,x+.12,-.17,-.04,z,z+.11,'metal',RUB,skip='b') # laminated rubber
    m.extrude([(0,H),(-.3,H),(-.36,H+.08),(-.36,H+.3),(-.26,H+.42),(0,H+.42)],-w-.14,w+.14,'metal',STEEL)
    m.box(-w-.05,w+.05,-.09,0,-.09,0,'metal',STEEL,skip='bd') 
def lod1(m):
    m.poly([(-w,-.04,0),(w,-.04,0),(w,-.04,H),(-w,-.04,H)],'metal',CUR)
    for s in(-1,1):
        m.box(s*w,s*(w+.11),-.11,0,0,H,'metal',STEEL,skip='bdulr')
        x=s*(w-.22);m.box(x-.13,x+.13,-.17,0,-.5,-.05,'metal',RUB,skip='bdlr')
        a,b=sorted((s*(w+.2),s*(w+.32)));m.poly([(a,-.09,0),(b,-.09,0),(b,-.09,1.1),(a,-.09,1.1)],'metal',YEL)
    m.box(-w-.14,w+.14,-.36,0,H,H+.42,'metal',STEEL,skip='blr')
