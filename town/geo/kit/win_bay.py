# Three-sided bay: panelled base to floor level, a double-hung in each facet, frieze, cornice and a small hipped asphalt roof.
# 2.3 wide at the wall, projects 0.55 (45 degree sides). z=0 is the window sill; the base reaches 0.75 m below it.
import numpy as np
from mesh import Mesh
NAME='win_bay';SIZE=(2.3,1.45);KIND='bay'
W,H=SIZE
D=.55;PLAN=[(-W/2,0),(-W/2+D,-D),(W/2-D,-D),(W/2,0)];B=-.75;ROOF='#45474b';GL='#26313a'
def offset(d):
    """PLAN pushed outward by d, its ends kept on the wall."""
    P=np.array(PLAN,float);L=[]
    for a,b in zip(P,P[1:]):
        u=(b-a)/np.linalg.norm(b-a);n=np.array([u[1],-u[0]]);L.append((a+n*d,u))
    p,u=L[0];Q=[p-u*(p[1]/u[1])]
    for (p,u),(q,v) in zip(L,L[1:]):
        t=np.linalg.solve(np.column_stack((u,-v)),q-p)[0];Q.append(p+u*t)
    p,u=L[-1];Q.append(p-u*(p[1]/u[1]))
    return [(float(x),float(y)) for x,y in Q]
def prism(m,d,z0,z1,color,slot='paint',top=True,bottom=True):
    Q=offset(d)
    for a,b in zip(Q,Q[1:]):m.poly([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],slot,color)
    if top:m.poly([(*p,z1) for p in Q],slot,color)
    if bottom:m.poly([(*p,z0) for p in Q[::-1]],slot,color)
def facet(m,i,o):
    a,b=np.array(PLAN[i],float),np.array(PLAN[i+1],float);c=(a+b)/2
    m.add(o,at=(c[0],c[1],0),yaw=float(np.arctan2(b[1]-a[1],b[0]-a[0])))
def length(i):return float(np.hypot(*np.subtract(PLAN[i+1],PLAN[i])))
def hung(m,w,cols):
    z0,z1=.06,H-.06;h=w/2;s=.042;mid=(z0+z1)/2
    for k in(-1,1):m.box(k*h,k*(h+.055),-.042,0,z0,z1,'paint','trim',skip='bdu')
    m.box(-h-.055,h+.055,-.046,0,z1,z1+.05,'paint','trim',skip='b')
    m.box(-h-.055,h+.055,-.05,0,z0-.04,z0,'paint','trim',skip='b')
    for a0,a1,y in((mid-.02,z1,-.034),(z0,mid+.02,-.013)):
        for x0,x1,c0,c1,k in((-h,-h+s,a0,a1,'bl'),(h-s,h,a0,a1,'br'),(-h+s,h-s,a0,a0+s*1.3,'blr'),(-h+s,h-s,a1-s,a1,'blr')):m.box(x0,x1,y-.009,y+.009,c0,c1,'paint','sash',skip=k)
        m.poly([(-h+s,y,a0+s),(h-s,y,a0+s),(h-s,y,a1-s),(-h+s,y,a1-s)],'glass',GL)
        for j in range(1,cols):x=-h+s+(w-2*s)*j/cols;m.box(x-.009,x+.009,y-.009,y,a0+s,a1-s,'paint','sash',skip='bdu')
        z=(a0+a1)/2;m.box(-h+s,h-s,y-.005,y,z-.009,z+.009,'paint','sash',skip='blr')
def panel(m,w):
    z0,z1=B+.15,-.17;h=w/2;t=.045
    for k in(-1,1):m.box(k*(h-t),k*h,-.022,0,z0,z1,'paint','trim',skip='b')
    for c,d in((z0,z0+t),(z1-t,z1)):m.box(-h+t,h-t,-.022,0,c,d,'paint','trim',skip='blr')
    m.box(-h+t+.04,h-t-.04,-.014,0,z0+t+.04,z1-t-.04,'paint','trim',skip='b')
def eaves(m,d,z,zr,rx):
    e=offset(d);E=[(*p,z) for p in e];r0,r1=(-rx,0,zr),(rx,0,zr)
    m.poly([E[0],E[1],r0],'roof_asphalt',ROOF);m.poly([E[1],E[2],r1,r0],'roof_asphalt',ROOF);m.poly([E[2],E[3],r1],'roof_asphalt',ROOF)
def lod0(m):
    prism(m,0,B,H,'trim',top=False,bottom=False)                      # body
    prism(m,.03,B,B+.09,'trim')                                        # base board
    prism(m,.02,B-.04,B,'trim',top=False)
    prism(m,.04,-.085,-.045,'trim')                                    # apron mould
    prism(m,.075,-.045,.012,'trim')                                    # sill
    prism(m,.03,H,H+.14,'trim',top=False)                              # frieze
    prism(m,.085,H+.14,H+.19,'trim')                                   # cornice
    prism(m,.115,H+.19,H+.215,ROOF,'roof_asphalt')                     # shingle edge
    eaves(m,.115,H+.215,H+.62,.52)
    for i,w,cols in((0,.56,2),(1,.98,3),(2,.56,2)):
        o=Mesh();hung(o,w,cols);panel(o,length(i)-.2);facet(m,i,o)
def lod1(m):
    prism(m,0,B-.04,H,'trim',top=False)
    prism(m,.085,H,H+.215,'trim')
    eaves(m,.115,H+.217,H+.62,.52)
    for i,w in((0,.56),(1,.98),(2,.56)):
        o=Mesh();o.poly([(-w/2,-.01,.08),(w/2,-.01,.08),(w/2,-.01,H-.08),(-w/2,-.01,H-.08)],'glass',GL);facet(m,i,o)
