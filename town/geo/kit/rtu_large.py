# Large packaged rooftop unit, 5.5 x 2.2 x 2.0 m on a galvanised curb. z=0 is the roof surface; the curb reaches 0.4 m below it.
NAME='rtu_large';SIZE=(5.5,2.2);KIND='unit'
CASE='#d7dad5';CURB='#6e7377';DARK='#24272a';SLAT='#a9b0b5';HOOD='#c3c7c3';DOOR='#c2c6c0';HANDLE='#4e5358'
def lod0(m):
    m.box(-2.95,2.95,-1.35,1.35,-.4,.35,'metal',CURB)                                      # curb 5.9 x 2.7
    m.box(-2.75,2.75,-1.1,1.1,.35,2.35,'metal_panel',CASE,skip='d')                       # casing 5.5 x 2.2 x 2.0
    m.poly([(-2.3,-1.106,.6),(-.3,-1.106,.6),(-.3,-1.106,1.75),(-2.3,-1.106,1.75)],'paint','#24272a')   # louvred intake
    for i in range(9):
        z=.66+i*.12;m.box(-2.3,-.3,-1.14,-1.10,z,z+.05,'metal',SLAT,skip='bdlr')          # louvre blades
    m.extrude([(-1.10,2.05),(-1.38,1.80),(-1.10,1.80)],-2.4,-.2,'metal',HOOD)               # rain hood over the intake
    for x0,x1 in ((.35,1.4),(1.45,2.5)):                                                   # two service doors
        m.poly([(x0,-1.106,.4),(x1,-1.106,.4),(x1,-1.106,2.2),(x0,-1.106,2.2)],'paint',DOOR)
    for x in (1.25,1.55):
        m.box(x-.035,x+.035,-1.13,-1.106,1.2,1.32,'metal',HANDLE,skip='bdlr')             # door handles
    m.box(1.0,2.2,-.5,.5,2.35,2.6,'metal',HOOD,skip='d')                                    # discharge hood on top
def lod1(m):
    m.box(-2.95,2.95,-1.35,1.35,-.4,.35,'metal',CURB)
    m.box(-2.75,2.75,-1.1,1.1,.35,2.35,'metal_panel',CASE,skip='d')
    m.poly([(-2.3,-1.106,.6),(-.3,-1.106,.6),(-.3,-1.106,1.75),(-2.3,-1.106,1.75)],'paint','#6a7178')
    m.extrude([(-1.10,2.05),(-1.38,1.80),(-1.10,1.80)],-2.4,-.2,'metal',HOOD)
    m.box(1.0,2.2,-.5,.5,2.35,2.6,'metal',HOOD,skip='d')
