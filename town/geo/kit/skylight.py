# Flat-curb skylight, 0.6 x 1.1. z=0 is the roof plane; like solar_row the engine tilts it to the roof pitch.
NAME='skylight';SIZE=(.6,1.1);KIND='roof'
CURB='#6a6e72';FLASH='#4b4e52';GLASS='#34465a'
def ringq(m,a,b,za,zb,slot,color):
    R=lambda h,z:[(-h[0],-h[1],z),(h[0],-h[1],z),(h[0],h[1],z),(-h[0],h[1],z)]
    A,B=R(a,za),R(b,zb)
    for i in range(4):
        j=(i+1)%4;m.poly([A[i],A[j],B[j],B[i]],slot,color)
def lod0(m):
    ringq(m,(.38,.63),(.30,.55),.0,.012,'metal',FLASH)        # flashing flange
    ringq(m,(.30,.55),(.30,.55),-.08,.10,'metal',CURB)        # curb sides
    ringq(m,(.31,.56),(.31,.56),.10,.135,'metal',FRAMEC)      # lid edge
    ringq(m,(.30,.55),(.31,.56),.10,.10,'metal',FRAMEC)       # lid underside lip
    ringq(m,(.31,.56),(.255,.505),.135,.135,'metal',FRAMEC)   # lid top
    ringq(m,(.255,.505),(.255,.505),.135,.12,'metal',FRAMEC)
    m.poly([(-.255,-.505,.12),(.255,-.505,.12),(.255,.505,.12),(-.255,.505,.12)],'glass',GLASS)
FRAMEC='#565a5f'
def lod1(m):
    ringq(m,(.31,.56),(.31,.56),-.08,.135,'metal',CURB)
    ringq(m,(.31,.56),(.255,.505),.135,.135,'metal',FRAMEC)
    m.poly([(-.255,-.505,.135),(.255,-.505,.135),(.255,.505,.135),(-.255,.505,.135)],'glass',GLASS)
