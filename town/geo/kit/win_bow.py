# Five-facet bow on an arc: a three-light sash in every facet, deep sill and cornice, low asphalt roof, shallow apron on three brackets.
# 2.4 wide at the wall, projects 0.45. z=0 is the window sill.
import numpy as np
from mesh import Mesh
NAME='win_bow';SIZE=(2.4,1.4);KIND='bay'
W,H=SIZE
D=.45;HW=W/2;RAD=(HW*HW+D*D)/(2*D);A=np.arcsin(HW/RAD);ROOF='#45474b';GL='#26313a'
PLAN=[(float(RAD*np.sin(a)),float(-(RAD*np.cos(a)-(RAD-D)))) for a in np.linspace(-A,A,6)]
PLAN[0]=(-HW,0.);PLAN[-1]=(HW,0.)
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
def sash(m,w):
    z0,z1=.05,H-.05;h=w/2;s=.042;y=-.022
    for x0,x1,c0,c1,k in((-h,-h+s,z0,z1,'b'),(h-s,h,z0,z1,'b'),(-h+s,h-s,z0,z0+s*1.3,'blr'),(-h+s,h-s,z1-s,z1,'blr')):m.box(x0,x1,y-.012,0,c0,c1,'paint','sash',skip=k)
    m.poly([(-h+s,y,z0+s),(h-s,y,z0+s),(h-s,y,z1-s),(-h+s,y,z1-s)],'glass',GL)
    m.box(-.009,.009,y-.009,y,z0+s,z1-s,'paint','sash',skip='bdu')
    for j in(1,2):z=z0+s+(z1-z0-2*s)*j/3;m.box(-h+s,h-s,y-.005,y,z-.009,z+.009,'paint','sash',skip='blr')
def roof(m,d,z,zr):
    e=offset(d)
    for a,b in zip(e,e[1:]):m.poly([(*a,z),(*b,z),(0,0,zr)],'roof_asphalt',ROOF)
def lod0(m):
    prism(m,0,0,H,'trim',top=False,bottom=False)
    prism(m,.075,-.05,.012,'trim')                                     # sill
    prism(m,.03,-.2,-.05,'trim',top=False)                             # apron
    prism(m,.05,-.24,-.2,'trim')
    prism(m,.025,H,H+.12,'trim',top=False)
    prism(m,.075,H+.12,H+.17,'trim')
    prism(m,.1,H+.17,H+.195,ROOF,'roof_asphalt')
    roof(m,.1,H+.195,H+.5)
    for x,y in((-.72,-.24),(0,-.38),(.72,-.24)):                       # brackets under the apron
        m.extrude([(0,-.24),(y,-.24),(y,-.29),(y*.45,-.36),(0,-.56)],x-.04,x+.04,'paint','trim')
    w=float(np.hypot(*np.subtract(PLAN[1],PLAN[0])))-.11
    for i in range(5):o=Mesh();sash(o,w);facet(m,i,o)
def lod1(m):
    prism(m,0,-.24,H,'trim',top=False)
    prism(m,.075,H,H+.195,'trim')
    roof(m,.1,H+.197,H+.5)
    w=float(np.hypot(*np.subtract(PLAN[1],PLAN[0])))-.11
    for i in range(5):
        o=Mesh();o.poly([(-w/2+.03,-.01,.08),(w/2-.03,-.01,.08),(w/2-.03,-.01,H-.08),(-w/2+.03,-.01,H-.08)],'glass',GL);facet(m,i,o)
