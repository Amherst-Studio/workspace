# Packaged rooftop air handler, 2.2 x 1.4 x 1.2 m on a galvanised curb. z=0 is the roof surface; the curb reaches 0.4 m below it.
NAME='rtu_small';SIZE=(2.2,1.4);KIND='unit'
CASE='#d3d6d1';CURB='#6e7377';SLAT='#a9b0b5';HOOD='#c3c7c3';DARK='#24272a'
def lod0(m):
    m.box(-1.2,1.2,-.8,.8,-.4,.3,'metal',CURB)                                              # curb 2.4 x 1.6
    m.box(-1.1,1.1,-.7,.7,.3,1.5,'metal_panel',CASE,skip='d')                               # casing 2.2 x 1.4 x 1.2
    m.poly([(-.8,-.706,.45),(.8,-.706,.45),(.8,-.706,1.1),(-.8,-.706,1.1)],'paint',DARK)     # louvred intake, dark behind the blades
    for i in range(6):
        z=.5+i*.1;m.box(-.8,.8,-.74,-.70,z,z+.05,'metal',SLAT,skip='bdlr')                 # louvre blades, 40 mm proud
    m.extrude([(-.70,1.36),(-.94,1.20),(-.70,1.20)],-.9,.9,'metal',HOOD)                    # rain hood over the intake
    m.box(-.4,.4,0,.5,1.5,1.62,'metal',HOOD,skip='d')                                       # discharge hood on top
def lod1(m):
    m.box(-1.2,1.2,-.8,.8,-.4,.3,'metal',CURB,skip='d')
    m.box(-1.1,1.1,-.7,.7,.3,1.5,'metal_panel',CASE,skip='d')
    m.poly([(-.8,-.706,.45),(.8,-.706,.45),(.8,-.706,1.1),(-.8,-.706,1.1)],'paint','#6a7178')
    m.extrude([(-.70,1.36),(-.94,1.20),(-.70,1.20)],-.9,.9,'metal',HOOD)
