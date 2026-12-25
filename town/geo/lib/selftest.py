"""Every closed primitive must enclose positive volume: catches inside-out faces."""
import numpy as np;from mesh import Mesh
def vol(m):
    P=m.arrays()['pos'].reshape(-1,3,3).astype(float);return float((P[:,0]*np.cross(P[:,1],P[:,2])).sum()/6)
def case(name,want,fn):
    m=Mesh();fn(m);v=vol(m);ok=abs(v-want)<.04*want;print('ok  ' if ok else 'FAIL',name,round(v,4),'expected',round(want,4));return ok
L=[(0,0),(-2,0),(-2,1),(-1,1),(-1,3),(0,3)]
r=[case('box',6,lambda m:m.box(0,1,0,2,0,3,'paint','trim')),
 case('extrude',4*5,lambda m:m.extrude(L,0,5,'paint','trim')),case('extrude reversed',4*5,lambda m:m.extrude(L[::-1],0,5,'paint','trim')),
 case('tube z',np.pi*2,lambda m:m.tube((0,0,0),(0,0,2),1,n=40)),case('tube x cone',np.pi*2/3,lambda m:m.tube((0,0,0),(2,0,0),1,0,n=40)),
 case('lathe',np.pi*3,lambda m:m.lathe([(0,0),(1,0),(1,3),(0,3)],n=40))]
def concave(m):
    ring=[(0,0),(4,0),(4,1),(1,1),(1,3),(4,3),(4,4),(0,4)];m.poly([(x,y,1) for x,y in ring],'paint','trim');m.poly([(x,y,0) for x,y in reversed(ring)],'paint','trim')
    for a,b in zip(ring,ring[1:]+ring[:1]):m.poly([(*a,0),(*b,0),(*b,1),(*a,1)],'paint','trim')
r.append(case('concave polygon',10,concave));r.append(case('yawed copy',6,lambda m:(lambda o:(o.box(0,1,0,2,0,3,'paint','trim'),m.add(o,(5,5,0),.7)))(Mesh())))
raise SystemExit(not all(r))
