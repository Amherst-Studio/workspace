# Institutional entrance: paired glazed doors, fixed sidelights and a divided transom in dark aluminium, inside a limestone surround.
NAME='entry_glass';SIZE=(3.6,2.8);KIND='door'
W,H=SIZE;w=W/2;T=2.2;J=.95          # transom bar height, half width of the door pair
ST='#d2ccba';FR='#43474b';AL='#b9bcbe';GL='#26313a';MAT='#55524d'
def glass(m,x0,x1,z0,z1,y):m.poly([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],'glass',GL)
def lod0(m):
    for s in(-1,1):m.box(s*w,s*(w+.18),-.13,0,0,H,'stone',ST,skip='bd')
    m.box(-w-.18,w+.18,-.13,0,H,H+.26,'stone',ST,skip='b')
    m.box(-w-.24,w+.24,-.18,0,H+.26,H+.34,'stone',ST,skip='b')
    f=.07
    for x in(-w+f/2,-J-f/2,J+f/2,w-f/2):m.box(x-f/2,x+f/2,-.085,0,0,H-f,'metal',FR,skip='bdu')
    m.box(-w,w,-.085,0,H-f,H,'metal',FR,skip='bu')
    for a,b in((-w+f,-J-f),(-J,J),(J+f,w-f)):m.box(a,b,-.085,0,T,T+.09,'metal',FR,skip='blr')
    for x in(-J,0,J):
        x0,x1=(x-.025,x+.025) if x==0 else ((x,x+.05) if x<0 else (x-.05,x))
        m.box(x0,x1,-.075,0,T+.09,H-f,'metal',FR,skip='bdu')                                # transom mullions
    for s in(-1,1):
        a,b=sorted((s*(J+f),s*(w-f)))
        m.box(a,b,-.065,0,0,.28,'metal',FR,skip='bdlr')
        m.box(a,b,-.06,0,1.02,1.08,'metal',FR,skip='blr')
        glass(m,a,b,.28,T,-.02)
    glass(m,-J,0,T+.09,H-f,-.018);glass(m,0,J,T+.09,H-f,-.018);glass(m,-w+f,-J-f,T+.09,H-f,-.018);glass(m,J+f,w-f,T+.09,H-f,-.018)
    for s in(-1,1):                                                                           # the two leaves
        a,b=sorted((s*.006,s*J))
        for c,d in((a,a+.085),(b-.085,b)):m.box(c,d,-.06,-.02,.012,T,'metal',FR,skip='bd')
        m.box(a+.085,b-.085,-.06,-.02,.012,.26,'metal',FR,skip='blr')
        m.box(a+.085,b-.085,-.06,-.02,T-.09,T,'metal',FR,skip='blr')
        glass(m,a+.085,b-.085,.26,T-.09,-.035)
        x=s*.13;m.box(x-.016,x+.016,-.125,-.1,.82,1.42,'metal',AL)                             # pull handle
        for z in(.9,1.34):m.box(x-.012,x+.012,-.1,-.06,z-.012,z+.012,'metal',AL,skip='fb')
    m.box(-J,J,-.16,0,-.02,.012,'metal',AL,skip='bd')                                          # threshold
def lod1(m):
    for s in(-1,1):m.box(s*w,s*(w+.18),-.13,0,0,H,'stone',ST,skip='bdu')
    m.box(-w-.18,w+.18,-.13,0,H,H+.34,'stone',ST,skip='bd')
    m.poly([(-w,-.04,0),(w,-.04,0),(w,-.04,H),(-w,-.04,H)],'metal',FR)
    for a,b,c,d in((-w+.08,-J-.08,.28,T),(-J+.09,-.09,.26,T-.09),(.09,J-.09,.26,T-.09),(J+.08,w-.08,.28,T),(-w+.08,w-.08,T+.09,H-.08)):glass(m,a,b,c,d,-.048)
