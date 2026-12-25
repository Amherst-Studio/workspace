"""Ford Hall, the northern of the four Greenway halls of Amherst College. What is read, measured and invented for all of them stands in
cloud_newer_2_greencommon.py. Here: five storeys, the roof as the mirror image of Greenways C, a glass bay for the stairs that stands out on the
north side up to 14.3 m, a flat-topped lift housing (scan). The hall is 7 m further east and 4.4 m further south in the scan than its outline,
and a path of the game runs through the outline; the model stands 1.5 m west of the place in the scan (MOVE), which keeps it within 6 m of the outline."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_newer_2_greencommon import *
NAME,IDS='cloud_newer_2_ford',['ma-116367_902578']
MOVE=(-1.5,0.);SHIFT=MOVE;ORIGIN=FR['F'][:2];ZERO=FR['F'][3];A=FR['F'][2]
g_,SEAT=ground(IDS[0],'F');g=lambda u,v:g_(u+MOVE[0],v+MOVE[1])
def draw(M_,b,lod,pieces):
    m=Mesh()
    hall(m,lod,-13.6,26.9,-9.95,1.45,14.2,folded(14.2,lambda u:7.2-u,lambda u:9-u,1.6),[(-13.9,-10.3),(27.2,-10.3),(27.2,1.7),(-13.9,1.7)],[2.2,5.05,7.9,10.75,13.55],g,
        cut=[('N',-6.6,-2.5)],glass=[('S',-11.6,-2.6,2.2),('S',9.4,18.4,2.2),('N',6.6,12.6,2.2)],entries=[('S',-7.1,2.2,True),('N',9.6,2.2,True)],pits=[(-3.9,-.4,-2.6,1.2,15.6),(8.6,10.6,-3.6,-2.3,14.8)])
    for a,b_ in (((-2.5,1.45),(-2.5,3.9)),((-2.5,3.9),(-6.6,3.9)),((-6.6,3.9),(-6.6,1.45))):
        def fn(f,L):
            z0=round(max(g(*a),g(*b_))+.12,2);q(f,0,L,-1.9,z0,.0,BK2,'brick');curtain(f,.01,L-.01,z0,13.9,max(2,round(L/1.35)),(2.6,5.3,8.1,10.9),DK,GLZ,y=0,lod=lod,seed=int(L),depth=.1)
            if not lod and L>3:doors(f,L/2,z0,2.0,2.35,d=.06)
        face(m,a,b_,fn)
    m.box(-6.75,-2.35,1.5,4.05,13.9,14.25,'metal_panel',ZN,'')
    M_.add(m,at=(*MOVE,0))
draw.angle=A
build=turned(draw)
