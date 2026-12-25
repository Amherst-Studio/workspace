"""Greenways: the two halls of Amherst College that OpenStreetMap calls Greenways C and Lee, with the raised bridge between them; one building,
two records, so this file makes both models. What is read, measured and invented stands in cloud_newer_2_greencommon.py. Here:
Greenways C has four storeys, Lee five on the south side and four on the north, where the ground is 2.8 m higher (scan). Both stand at the place
they have in the scan, 1.5 to 2.8 m south of the outlines, so that the two halves of the bridge meet. The first half of the low block towards
Biondi Hall belongs to Greenways C."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_newer_2_greencommon import *
NAME,IDS='cloud_newer_2_greenways',['ma-116353_902529','ma-116326_902551']
gC,s1=ground(IDS[0],'C');gL,s2=ground(IDS[1],'L');SEAT={**s1,**s2}
CUTV,CUTU=11.6,25.9                                    # where the halves of the bridge and of the low block meet, frame of C
near=lambda x,y:abs(x-y)<.12

def drawC(m,b,lod,pieces):
    hall(m,lod,-20.1,20.4,-8.2,3.4,12.2,folded(12.2),[(-22.5,-8.5),(20.7,-8.5),(20.7,3.65),(-20.3,3.65)],[2.85,5.68,8.52,11.36],gC,
        cut=[('N',-12.2,-6.4),('E',-8.2,-1.2)],glass=[('N',-5.6,3.2,2.85),('S',9.2,18.6,2.85)],entries=[('N',-9.0,2.5,False),('N',-1.2,2.85,True)],pits=[(6.5,7.6,-1.9,-.8,12.75)])
    bridge(m,lod,'C',Polygon(LINK).intersection(box(-20,3.4,0,CUTV)).exterior.coords[:-1],lambda p:near(p[1],3.4) or near(p[1],CUTV),gC)
    if not lod:
        for u,v in ((-11.7,6.5),(-6.9,6.5),(-11.7,11),(-6.9,11)):m.box(u-.14,u+.14,v-.14,v+.14,-.8,2.76,'concrete','#a9a7a0','du')
    c=box(20.4,-20,CUTU,5);lowblock(m,lod,'C',Polygon(LOW).intersection(c).exterior.coords[:-1],Polygon(LOWROOF).intersection(c).exterior.coords[:-1],lambda p:near(p[0],20.4) or near(p[0],CUTU),gC)

def drawL(m,b,lod,pieces):
    up=lambda u,v:max(gL(u,v),(2.75 if u>-3 else 2.75+(u+3)*.25 if u>-14 else -9) if v>0 else -9)
    hall(m,lod,-19.0,21.9,-8.4,2.9,14.5,folded(14.5),[(-21.9,-8.75),(22.2,-8.75),(22.2,3.15),(-19.2,3.15)],[2.4,5.25,8.1,10.95,13.78],up,
        cut=[('S',11.2,17.8)],glass=[('S',-12.4,-3.6,2.4),('N',4.6,10.4,5.25)],entries=[('N',7.4,5.25,True),('S',14.4,2.0,False)],pits=[(10.1,13.3,.1,2.6,15.75),(-1.2,.2,-1.9,-.6,15.05)])
    half=Polygon(move(LINK,'C','L')).difference(Polygon(move([(-40,-40),(40,-40),(40,CUTV),(-40,CUTV)],'C','L'))).difference(box(-30,-8.4,30,9))
    cut=lambda p:near(move([p],'L','C')[0][1],CUTV) or near(p[1],-8.4)
    bridge(m,lod,'L',half.exterior.coords[:-1],cut,gL)
def draw(m,b,lod,pieces):(drawC if b['id']==IDS[0] else drawL)(m,b,lod,pieces)
def build(b,lod,m,pieces):
    d=lambda *a:draw(*a);d.angle=FR['C' if b['id']==IDS[0] else 'L'][2];turned(d)(b,lod,m,pieces)
