# Precast concrete fin: chamfered nose with one shallow channel, a thin shadow joint at the foot so stacked storeys read.
NAME='fin_concrete';SIZE=(.3,3.8);KIND='trim'
W,H=SIZE;P='#c6c0b2';J=.025
def prism(m,pts,z0,z1,col,top=True,bottom=True):
    for a,b in zip(pts,pts[1:]):m.poly([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],'concrete',col)
    if top:m.poly([(*p,z1) for p in pts],'concrete',col)
    if bottom:m.poly([(*p,z0) for p in reversed(pts)],'concrete',col)
NOSE=[(-.15,0),(-.15,-.465),(-.115,-.5),(-.06,-.5),(-.04,-.44),(.04,-.44),(.06,-.5),(.115,-.5),(.15,-.465),(.15,0)]
def lod0(m):
    prism(m,[(-.125,0),(-.125,-.47),(.125,-.47),(.125,0)],0,J,'#8f8a80',top=False)
    prism(m,NOSE,J,H,P)
def lod1(m):m.box(-.15,.15,-.495,0,0,H,'concrete',P,skip='b')
