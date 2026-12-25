# Hollow steel service door in a steel frame, narrow vision lite, lever and kick plate, under a small flat hood with two tie rods.
NAME='service_door';SIZE=(1.0,2.1);KIND='door'
W,H=SIZE;w=W/2
FR='#55595c';AL='#b9bcbe';GL='#26313a';HOOD='#4c5054';CON='#9a968e'
def lod0(m):
    for s in(-1,1):m.box(s*w,s*(w+.07),-.075,0,0,H,'metal',FR,skip='bdu')
    m.box(-w-.07,w+.07,-.075,0,H,H+.07,'metal',FR,skip='b')
    m.box(-w,w,-.035,0,.012,H,'paint','door',skip='bdulr')                                  # leaf
    x0,x1,z0,z1=.13,.31,1.25,1.95
    m.poly([(x0,-.047,z0),(x1,-.047,z0),(x1,-.047,z1),(x0,-.047,z1)],'glass',GL)
    for a,b,c,d in((x0-.03,x0,z0-.03,z1+.03),(x1,x1+.03,z0-.03,z1+.03),(x0,x1,z0-.03,z0),(x0,x1,z1,z1+.03)):m.box(a,b,-.055,-.035,c,d,'metal',FR,skip='b')
    m.box(-w+.04,w-.04,-.042,-.035,.04,.3,'metal',AL,skip='b')                              # kick plate
    m.box(.37,.43,-.05,-.035,.95,1.13,'metal',AL,skip='b')
    m.box(.26,.42,-.1,-.08,1.02,1.05,'metal',AL);m.box(.38,.41,-.08,-.05,1.02,1.05,'metal',AL,skip='fb')
    for z in(.25,1.05,1.85):m.tube((-w+.004,-.042,z-.06),(-w+.004,-.042,z+.06),.012,n=6,slot='metal',color=AL)
    m.box(-w-.07,w+.07,-.2,0,-.05,.012,'concrete',CON,skip='bd')                            # sill
    m.extrude([(0,2.36),(-.7,2.4),(-.7,2.5),(0,2.5)],-.75,.75,'metal',HOOD)
    m.extrude([(0,2.5),(-.66,2.5),(0,2.53)],-.71,.71,'roof_membrane','#3e4042')
    for x in(-.66,.66):
        m.tube((x,-.6,2.52),(x,-.015,2.95),.011,n=5,slot='metal',color=AL,caps=False)
        m.box(x-.035,x+.035,-.02,0,2.9,3.0,'metal',FR,skip='b')
    m.box(-.09,.09,-.09,0,2.2,2.29,'lit_glass','#e8dfc0',skip='b')                           # light under the hood
def lod1(m):
    m.poly([(.1,-.052,1.22),(.34,-.052,1.22),(.34,-.052,1.98),(.1,-.052,1.98)],'glass',GL)
    m.poly([(-w-.07,-.04,0),(w+.07,-.04,0),(w+.07,-.04,H+.07),(-w-.07,-.04,H+.07)],'metal',FR)
    m.poly([(-w,-.047,0),(w,-.047,0),(w,-.047,H),(-w,-.047,H)],'paint','door')
    m.box(-.75,.75,-.7,0,2.38,2.5,'metal',HOOD,skip='b')
