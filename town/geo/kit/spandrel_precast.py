# Ribbed precast spandrel panel between window bands. Ribs on a 0.25 m pitch so panels butt without a seam.
NAME='spandrel_precast';SIZE=(3.0,1.1);KIND='trim'
W,H=SIZE;P='#c6c0b2';B,T=.13,.94
def lod0(m):
    m.box(-1.5,1.5,-.05,0,B,T,'concrete',P,skip='bdu')
    for i in range(12):
        x=-1.375+.25*i;A=(x-.075,-.05);C=(x-.045,-.115);D=(x+.045,-.115);E=(x+.075,-.05)
        for a,b in((A,C),(C,D),(D,E)):m.poly([(*a,B),(*b,B),(*b,T),(*a,T)],'concrete',P)
    m.extrude([(0,0),(-.11,0),(-.12,.01),(-.12,B-.025),(-.1,B),(0,B)],-1.5,1.5,'concrete',P)          # lower band
    m.extrude([(0,T),(-.11,T),(-.14,T+.03),(-.14,H-.03),(0,H)],-1.5,1.5,'concrete',P)                  # coping with drip
def lod1(m):
    m.box(-1.5,1.5,-.075,0,B,T,'concrete',P,skip='bdu')
    for a,b,y in((0,B,-.12),(T,H,-.14)):m.box(-1.5,1.5,y,0,a,b,'concrete',P,skip='blr')
