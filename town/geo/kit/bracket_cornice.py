# Italianate scrolled bracket: an S-curved console, 0.4 m deep and 0.5 m tall, extruded 0.12 m across. Wall at y=0, outside -Y, z=0 at its foot.
import math
NAME='bracket_cornice';SIZE=(.12,.5);KIND='trim'
WB=.12;D=.4;HB=.5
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
def lod0(m):
    # front edge: an ogee from the wall foot out to the shelf, horizontal at both ends
    n=14;P=[(0.,0.),(-.05,0.)]
    for k in range(1,n):
        t=k/n;P.append((-.05-.35*(.5-.5*math.cos(math.pi*t)),.46*t))
    P+=[(-D,.46),(-D,HB),(0.,HB)]
    prism(m,P,-WB/2,WB/2,'paint','trim')
def lod1(m):
    prism(m,[(0.,0.),(-.05,0.),(-D,.46),(-D,HB),(0.,HB)],-WB/2,WB/2,'paint','trim')
