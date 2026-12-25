# Big centre chimney of an old colonial: stepped weathering, corbelled cap, two clay liners.
NAME='chimney_wide';SIZE=(1.3,1.6);KIND='roof'
BRICK='#8d4a3a';CAP='#98938a';CLAY='#a86244';DARK='#1d1a18'
def c(m,hx,hy,z0,z1,slot='brick',color=BRICK,skip=''):m.box(-hx,hx,-hy,hy,z0,z1,slot,color,skip=skip)
def flue(m,x,z0,z1):
    o,i=.14,.095
    m.box(x-o,x+o,-o,o,z0,z1,'paint',CLAY,skip='du')
    O=[(x-o,-o),(x+o,-o),(x+o,o),(x-o,o)];I=[(x-i,-i),(x+i,-i),(x+i,i),(x-i,i)]
    for k in range(4):
        j=(k+1)%4;m.poly([(*O[k],z1),(*O[j],z1),(*I[j],z1),(*I[k],z1)],'paint',CLAY)
        m.poly([(*I[j],z1-.12),(*I[k],z1-.12),(*I[k],z1),(*I[j],z1)],'paint',DARK)
    m.poly([(*p,z1-.12) for p in I],'paint',DARK)
def lod0(m):
    c(m,.65,.375,-.6,1.20,skip='du')
    c(m,.68,.405,1.20,1.27,skip='u');c(m,.71,.435,1.27,1.42);c(m,.66,.385,1.42,1.52,skip='du')
    c(m,.70,.425,1.52,1.60,'stone',CAP)
    flue(m,-.30,1.60,1.82);flue(m,.30,1.60,1.82)
def lod1(m):
    c(m,.65,.375,-.6,1.27,skip='du');c(m,.71,.435,1.27,1.60)
    for x in(-.30,.30):m.box(x-.14,x+.14,-.14,.14,1.60,1.82,'paint',CLAY,skip='d')
