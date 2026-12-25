# Fixed galvanised roof ladder with a safety cage from 2.2 m up. Wall at y=0.
import numpy as np
NAME='ladder_cage';SIZE=(.76,6.0);KIND='trim'
GALV='#8d9194';Y=-.2;X=.23
HOOP=[(X,Y),(.38,-.4),(.33,-.68),(.13,-.86),(-.13,-.86),(-.33,-.68),(-.38,-.4),(-X,Y)]
def band(m,z,pts,t=.05,both=True):
    for (a,b),(c,d) in zip(pts,pts[1:]):
        q=[(c,d,z),(a,b,z),(a,b,z+t),(c,d,z+t)]           # outer face
        m.poly(q,'metal',GALV)
        if both:m.poly(q[::-1],'metal',GALV)
def strap(m,x,y,z0,z1,w=.045,both=True):
    n=np.array([x,y-(Y-.25)]);n/=np.linalg.norm(n);tx,ty=-n[1]*w/2,n[0]*w/2
    q=[(x+tx,y+ty,z0),(x-tx,y-ty,z0),(x-tx,y-ty,z1),(x+tx,y+ty,z1)]
    if np.cross([q[1][0]-q[0][0],q[1][1]-q[0][1],0],[0,0,1])[:2]@n<0:q=q[::-1]
    m.poly(q,'metal',GALV)
    if both:m.poly(q[::-1],'metal',GALV)
def lod0(m):
    for x in(-X,X):m.box(x-.025,x+.025,Y-.012,Y+.012,0,6,'metal',GALV,skip='d')
    for i in range(1,20):
        z=i*.3;m.box(-X+.025,X-.025,Y-.012,Y+.012,z-.012,z+.012,'metal',GALV,skip='blrd')
    for z in(2.2,3.1,4.05,5.0,5.94):band(m,z,HOOP)
    for x,y in((0,-.867),(.33,-.685),(-.33,-.685)):strap(m,x,y,2.2,5.99)
    for z in(.4,3.0,5.6):
        for x in(-X,X):m.box(x-.015,x+.015,Y+.012,0,z,z+.05,'metal',GALV,skip='fbd')
def lod1(m):
    for x in(-X,X):m.poly([(x-.03,Y,0),(x+.03,Y,0),(x+.03,Y,6),(x-.03,Y,6)],'metal',GALV)
    H=[HOOP[0],HOOP[2],HOOP[5],HOOP[7]]
    for z in(2.2,4.05,5.91):band(m,z,H,.08,False)
    for x,y in((0,-.69),(.33,-.685),(-.33,-.685)):strap(m,x,y,2.2,5.99,.05,False)
