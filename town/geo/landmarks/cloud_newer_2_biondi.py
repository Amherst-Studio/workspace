"""Nicholas Biondi Hall, the eastern of the four Greenway halls of Amherst College. What is read, measured and invented for all of them stands in
cloud_newer_2_greencommon.py. Here: five storeys on the south side, four and a half on the courtyard side, where the ground is 3 m higher
(scan); the roof is the mirror image of Greenways C, with a flat-topped lift housing; the second half of the low block towards Greenways C, whose
roof runs on over the north door (scan). The hall stands at the place it has in the scan, 1.5 m south of the middle of the outline."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_newer_2_greencommon import *
from cloud_newer_2_greenways import CUTU,near
NAME,IDS='cloud_newer_2_biondi',['ma-116406_902532']
g_,SEAT=ground(IDS[0],'B')
g=lambda u,v:max(g_(u,v),(1.9 if u<14 else 1.9-(u-14)*.25) if v>2 else -9)
def draw(m,b,lod,pieces):
    hall(m,lod,-20.9,20.6,-7.1,4.4,13.9,folded(13.9,lambda u:-u,lambda u:2-u,-1.3),[(-21.2,-7.45),(22.9,-7.45),(20.9,4.65),(-21.2,4.65)],[1.75,4.6,7.45,10.3,13.15],g,
        cut=[('W',2.3,4.4)],glass=[('S',4.0,13.0,1.75),('N',-4.6,3.8,4.6)],entries=[('N',-17.6,4.6,False),('N',9.0,4.6,True)],pits=[(-12.1,-8.5,1.3,4.3,15.25),(.9,2.3,-.6,.6,14.45)])
    c=Polygon(move([(CUTU,-20),(60,-20),(60,9),(CUTU,9)],'C','B')).difference(box(-20.9,-7.1,20.6,4.4))
    big=lambda p:max(parts(p),key=lambda x:x.area).exterior.coords[:-1]
    shut=lambda p:near(move([p],'B','C')[0][0],CUTU) or (near(p[0],-20.9) and p[1]<4.5) or near(p[1],4.4)
    lowblock(m,lod,'B',big(Polygon(move(LOW,'C','B')).intersection(c)),big(Polygon(move(LOWROOF,'C','B')).intersection(c)),shut,g)
    if not lod:
        for u,v in ((-19.2,6.0),(-16.4,5.1)):m.box(u-.09,u+.09,v-.09,v+.09,.8,7.8,'metal',DK,'du')
draw.angle=FR['B'][2]
build=turned(draw)
