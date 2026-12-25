# One 1.2 m run of contemporary metal rail: flat hand rail, five horizontal bars, a half post at each end
# (two sections side by side make one whole post).
NAME='rail_modern';SIZE=(1.2,.9);KIND='rail'
METAL='#3b3f43';BAR='#8d9296'
def lod0(m):
    m.box(-.6,.6,-.035,.035,.865,.9,'metal',METAL)
    for a,b in((-.6,-.575),(.575,.6)):m.box(a,b,-.025,.025,0,.865,'metal',METAL,skip='ud')
    for i in range(5):
        z=.14+i*.145;m.box(-.575,.575,-.008,.008,z-.008,z+.008,'metal',BAR,skip='lr')
def lod1(m):
    m.box(-.6,.6,-.035,.035,.865,.9,'metal',METAL,skip='lr')
    for a,b in((-.6,-.575),(.575,.6)):m.poly([(a,-.025,0),(b,-.025,0),(b,-.025,.865),(a,-.025,.865)],'metal',METAL)
    for i in(0,2,4):
        z=.14+i*.145
        m.poly([(-.575,-.008,z-.013),(.575,-.008,z-.013),(.575,-.008,z+.013),(-.575,-.008,z+.013)],'metal',BAR)
        m.poly([(.575,.008,z-.013),(-.575,.008,z-.013),(-.575,.008,z+.013),(.575,.008,z+.013)],'metal',BAR)
