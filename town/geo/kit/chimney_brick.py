# Single-flue brick chimney with a corbelled cap and a clay liner. z=0 is the roof at its centre.
NAME='chimney_brick';SIZE=(.6,1.6);KIND='roof'
BRICK='#94503f';CAP='#a9a49a';CLAY='#b4694a';DARK='#1d1a18'
def course(m,hx,hy,z0,z1,slot,color,skip=''):m.box(-hx,hx,-hy,hy,z0,z1,slot,color,skip=skip)
def lod0(m):
    course(m,.30,.30,-.6,1.24,'brick',BRICK,'du')
    course(m,.33,.33,1.24,1.32,'brick',BRICK,'u');course(m,.36,.36,1.32,1.48,'brick',BRICK)
    course(m,.33,.33,1.48,1.54,'brick',BRICK,'du');course(m,.35,.35,1.54,1.60,'concrete',CAP)
    m.lathe([(.135,1.60),(.125,1.84),(.145,1.84),(.145,1.90),(.10,1.90),(.10,1.70)],n=10,slot='paint',color=CLAY,smooth=False)
    m.poly([(.10*c,.10*s,1.70) for c,s in ring(10)],'paint',DARK)
def ring(n):
    import math;return[(math.cos(i*2*math.pi/n),math.sin(i*2*math.pi/n))for i in range(n)]
def lod1(m):
    course(m,.30,.30,-.6,1.30,'brick',BRICK,'du');course(m,.36,.36,1.30,1.60,'brick',BRICK)
    m.box(-.11,.11,-.11,.11,1.60,1.90,'paint',CLAY,skip='d')
