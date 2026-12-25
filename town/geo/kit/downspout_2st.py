# Rectangular downspout, 7 cm square, 5.2 m tall on a two-storey wall: straight run, elbow at the foot turning out 14 cm, two wall straps. Wall at y=0, z=0 at the ground.
NAME='downspout_2st';SIZE=(.08,5.2);KIND='trim'
HT=5.2;STRAPS=(1.2,3.4)
S=.035;D=.07
def prism(m,prof,x0,x1,slot,col):
    """Like Mesh.extrude, but leaves out the face lying on the wall (both points at y=0)."""
    P=list(prof);A=sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P)))
    if A<0:P.reverse()
    n=len(P)
    for i in range(n):
        a,b=P[i],P[(i+1)%n]
        if a[0]==0 and b[0]==0:continue
        m.poly([(x0,*a),(x0,*b),(x1,*b),(x1,*a)],slot,col)
    m.poly([(x1,*p) for p in P],slot,col);m.poly([(x0,*p) for p in reversed(P)],slot,col)
def strap(m,z):
    m.box(-.04,.04,-.012,0,z,z+.03,'metal','trim',skip='b')            # wall plate
    m.box(-.036,.036,-D-.004,-D,z,z+.03,'metal','trim',skip='b')       # band over the pipe front
    for sx in(-1,1):
        x0,x1=sorted((sx*.036,sx*.041))
        m.box(x0,x1,-D-.004,-.012,z,z+.03,'metal','trim',skip='b')    # side arms
def lod0(m):
    m.box(-S,S,-D,0,.28,HT,'metal','trim',skip='bd')
    prism(m,[(0,.28),(-D,.28),(-D,.07),(-.14,.07),(-.14,0.),(0,0.)],-S,S,'metal','trim')
    for z in STRAPS:strap(m,z)
def lod1(m):
    m.box(-S,S,-D,0,.28,HT,'metal','trim',skip='bd')
    prism(m,[(0,.28),(-D,.28),(-D,.07),(-.14,.07),(-.14,0.),(0,0.)],-S,S,'metal','trim')
