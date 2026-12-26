"""Mather Building, University of Massachusetts Amherst (toa-3536): the undergraduate admissions building north of the campus.

FOUND (one web address per fact)
 - admissions office in the Mather Building: https://catalog.umass.edu/undergradguide/2011-2012/Chapter665.html
 - a photograph of the west end, part of the north side and the entrance porch (two-storey gable end of white painted block, dark
   red-brown eaves, a red panel between an upper and a lower window, dark upright strips along the north side, a low porch on white
   square posts): https://www.umasslocator.com/places/li4tfC6ALuQO2CCjRFyp
 - MassGIS aerial photographs of 2019, 2021 and 2023 (tile services orthos2023, orthos2021, USGS_Orthos_2019 at tiles.arcgis.com):
   darker brown shingles on the south-west wing, greyer ones elsewhere, a brick-paved courtyard with two picnic tables, roof vents.
MEASURED (laser scan): every roof plane and height: the two-storey north range (ridge 7.8 m), its shallower western south slope that
 ends in a step over the south-west wing (ridge 6.2 m), the middle gable (6.75 m), the south-east gable (5.6 m), the low south link
 (4.1 m) and the porch roof (2.85 m).
MEASURED (record): outline, courtyard hole (squared here), porch deck.
INFERRED: window sizes on the west end from the photograph; bay width of the upright strips on the north side.
MADE UP: every wall of the east, south and courtyard sides, which no picture shows, carried on in the manner of the known ones;
 window counts on the north side (hidden by a tree and shrubs in the photograph); doors, lamps, pipes, meters, condensers; the small
 name board by the porch (none is visible in the photograph).
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_college_2_common import *
import letters

NAME='cloud_offices_and_farms_college_mather';IDS=['toa-3536'];A=-9.3
BLK='#d9d8d2';BLK2='#d1d0ca';BASE='#bdbcb5';TRM='#5a3f3a';FIN='#44312d';RED='#984d45';RFS='#5e5042';RFN='#6e716c';DOORC='#3a3431';PAVE='#8d6357'
# ground along the walls of the record's outline, metres above the model floor (scan/ground-offices-and-farms-college.txt)
G0={0:[-.54,-.69],1:[-.69,-.66,-.56,-.37],2:[-.37,-.17,-.02,.04,.03,-.08,-.31,-.36,-.13,.33],3:[.33,-.41,-.57],4:[-.57,-.37],5:[-.37,-.43],
 6:[-.43,-.58],7:[-.58,-.57,-.84],8:[-.84,-.82,-.76,-.73,-.77,-.78,-.82,-.92],9:[-.92,-.72,-.59,-.54]}
CU0,CU1,CV0,CV1=-1.15,7.85,-7.4,10.4          # courtyard, open to the sky
VR,ZR,P=10.35,7.82,.333                        # ridge of the north range

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g0=slope(R,G0)
    g=lambda u,v:-.04 if CU0-.3<u<CU1+.3 and CV0-.3<v<CV1+.3 else g0(u,v)
    k=lambda c:dict(color=c,trim=TRM,thick=.26)
    np_=(0,-P,ZR+P*VR)
    nw=Body((-14.67-.35,CU0,.9-.06,17.42+.45),[np_,(0,.245,ZR-.245*VR)],**k(RFN))
    ne=Body([(CU0,CV1-.25),(CU1-.25,CV1-.25),(CU1-.25,3.3),(22.13,3.3),(22.13,17.87),(CU0,17.87)],[np_,(0,P,ZR-P*VR)],**k(RFN))
    mid=Body([(CU1-.25,-5.56),(22.17,-5.56),(22.17,-.45),(15.65,-.45),(15.65,3.35),(21.6,3.35),(21.6,VR),(CU1-.25,VR)],[S_u(CU1,5.52,P),S_u(11.5,6.74,-P)],**k(RFN))
    se=Body((5.47-.1,21.77+.4,-15.02-.4,-5.3),[S_u(5.47,2.48,P),S_u(11.5,6.74,-P)],**k(RFS))
    cor=Body((-1.0,10.2,-15.02-.35,CV0+.2),[S_(-15.02,2.82,.33),N_(CV0,2.82,.33)],**k(RFS))
    sw=Body((-24.26-.35,-.9,-15.02-.4,2.25),[S_(-6.7,6.2,.337),N_(-6.7,6.2,.32)],**k(RFS))
    for b_ in (nw,ne,mid,se,cor,sw):b_.cheek=('block',BLK)
    Z=tile(R,[('court',(CU0,CU1,CV0,CV1),0,dict(void=True)),
        ('nw',(-14.66,CU0,.9,18),0,dict(bodies=[nw])),
        ('ne',[(CU0,CV1),(CU1,CV1),(CU1,3.4),(22.5,3.4),(22.5,18),(CU0,18)],0,dict(bodies=[ne,mid])),
        ('mid',(CU1,23,-5.3,3.4),0,dict(bodies=[mid])),
        ('se',(5.47,23,-16,-5.3),0,dict(bodies=[se,cor])),
        ('cor',(CU0,5.47,-16,CV0),0,dict(bodies=[cor,se]))],('sw',0,dict(bodies=[sw])))
    win=dict(frame='#4b4440',depth=.14);dr=dict(door=True,frame='#4b4440',leaf=DOORC,depth=.18)
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];X=along(s,p0);out=nb is None
        mu,mv=(p0[0]+p1[0])/2,(p0[1]+p1[1])/2;court=out and CU0-.3<mu<CU1+.3 and CV0-.3<mv<CV1+.3
        gx=lambda x:g(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L)
        def door(x,w_=1.0,h=2.15,**kw):
            z0=round(max(gx(x-w_/2),gx(x+w_/2))+.1,2);return W(x,w_,z0,z0+h,**dict(dr,**kw))
        def row(P_,z0=.55,z1=1.9,w_=1.3,**kw):return [W(x,w_,z0,z1,bars=(1,0),**dict(win,**kw)) for x in P_]
        fins=[];red=[]
        if court:
            P_=bays(L,max(1,round(L/2.6)),.5)
            if s in 'EW':
                o=row(P_,.55,2.1,1.5)
                if L>5:x=P_[len(P_)//2];o=[w for w in o if abs((w['x0']+w['x1'])/2-x)>1]+[door(x,1.6,2.15,solid=False,bars=(1,0))]
                if n=='nw':o+=row(P_,3.35,4.6,1.3)
                if n=='mid' or (n=='ne' and s=='W'):o+=row(P_,3.2,4.35,1.2)
            elif s=='S':o=row(P_,.55,2.1,1.5)+row(P_,3.6,5.0,1.2)
            elif s=='N':x=L/2;o=[door(x,1.7,2.15,solid=False,bars=(1,0))]+row([x-2.7,x+2.7],.55,2.0,1.4)
        elif out and n in('nw','ne') and s=='N':
            x0,x1=p0[0],p1[0];F=[-14.67+36.4*i/15 for i in range(16)]          # the same bays across both zones
            for a,c in zip(F,F[1:]):
                cu=(a+c)/2
                if CU0-.6<cu<CU0+.6:cu=CU0-.62 if cu<CU0 else CU0+.62       # the bay where the two roof zones meet
                if min(x0,x1)+.55<cu<max(x0,x1)-.55:o+=row([X(cu)],.35,1.65,.9)+row([X(cu)],3.25,4.55,.9)
            fins=[X(a) for a in F if min(x0,x1)-.02<a<max(x0,x1)+.02]
        elif out and n=='nw' and s=='W':
            for v,w_ in ((6.2,.95),):o+=row([X(v)],.4,1.85,w_)+row([X(v)],3.65,5.05,w_);red.append((X(v)-w_/2-.03,X(v)+w_/2+.03,1.85,3.65))
            o+=row([X(3.1)],3.75,5.05,.8)
        elif out and n=='ne' and s=='E':
            P_=bays(L,5,.4);o=row(P_,.35,1.65,.9)+row(P_,3.25,4.55,.9);fins=[.4+(L-.8)*i/5 for i in range(6)]
        elif out and n=='ne' and s=='S' and L>3:o=row(bays(L,max(1,round(L/3)),.5),.45,1.8,1.2)+row(bays(L,max(1,round(L/3)),.5),3.35,4.55,1.0)
        elif out and n=='sw':
            if s=='N':o=[door(X(-15.9),1.7,solid=False,bars=(1,0)),door(X(-21.0),1.0)]+row([X(-18.4)],.3,1.85,1.0)+row([X(-23.1)],.45,1.85,1.0)
            elif s=='W' and L>6:P_=bays(L,5,.8);o=row(P_[:2]+P_[3:],.6,2.0)+[door(P_[2],1.0)]
            elif s=='S' and L>6:P_=bays(L,7,.7);o=row(P_,.7,2.15,1.5)
            elif s=='E' and L>3:o=row(bays(L,2,.5),.6,1.95,1.1)
        elif out and n in('cor','se') and s=='S':P_=bays(L,max(1,round(L/3.2)),.4);o=row(P_,.6,1.95,1.3)
        elif out and n in('se','mid') and s=='E':
            P_=bays(L,max(1,round(L/3.0)),.5);o=row(P_,.55,1.9,1.3)
            if n=='mid' and L>2:o=[door(L/2)]
        elif out and n=='se' and s=='N' and L>2:o=[door(L/2)]
        elif out and n=='se' and s=='W' and L>2:o=row(bays(L,max(1,round(L/3)),.5),.5,1.8,1.0)
        def dress(f,L,o):
            for x in fins:
                x=min(max(x,.17),L-.17);zt=at(f.top,x)-.28;zb=max(at(f.low,x),gx(x)+.55)
                if lod:q(f,x-.16,x+.16,zb,zt,.04,FIN,'wood')
                else:bx(f,x-.16,x+.16,0,.13,zb,zt,FIN,'wood','b')
            for x0_,x1_,z0_,z1_ in red:
                q(f,x0_,x1_,z0_+.06,z1_-.06,.035,RED,'paint')
            if lod:return
            if out and n=='nw' and s=='W':
                x=X(7.55);bx(f,x-.22,x+.22,0,.16,4.2,4.6,'#9b8f72','metal')                     # wall light box
                x=X(VR-.6);louvre(f,x,.45,6.5,6.8)
                x=X(3.1);bx(f,x-.02,x+.38,.02,.34,4.3,4.72,'#c9c9c2','metal_panel','')         # window air conditioner
                f.tube((X(8.0),-.05,4.6),(X(8.0),-.05,at(f.top,X(8.0))-.3),.02,n=5,slot='metal',color='#8f9492',caps=False)
                spout(f,L-.25,at(f.top,L-.25,False)-.35,TRM)
            for d in o:
                if d.get('door') and out:
                    x=(d['x0']+d['x1'])/2;bx(f,d['x0']-.08,d['x1']+.08,0,.07,d['z1'],d['z1']+.1,TRM,'wood')
                    if not court:lamp(f,d['x1']+.35,d['z0']+1.55)
                elif not d.get('door'):
                    bx(f,d['x0']-.05,d['x1']+.05,0,.07,d['z0']-.08,d['z0'],BASE,'concrete')
            if not out:return
            if n=='nw' and s=='N':
                for i,w in enumerate(x for x in o if x['z0']<1 ):
                    if i%3==1:x=(w['x0']+w['x1'])/2;bx(f,x-.33,x+.33,0,.3,w['z0']+.02,w['z0']+.42,'#c4c5bf','metal_panel','b')
            if n=='ne' and s=='N':
                for i,w in enumerate(x for x in o if x['z0']>2):
                    if i%2==0:x=(w['x0']+w['x1'])/2;bx(f,x-.33,x+.33,0,.3,w['z0']+.02,w['z0']+.42,'#c4c5bf','metal_panel','b')
            if n=='sw' and s=='S' and L>10:
                for x in (.4,L-.4):spout(f,x,color=TRM)
                condenser(f,bays(L,7,.7)[2]+1.5)
            if n=='sw' and s=='W' and L>6:meter(f,L-.55,n=1)
            if n=='se' and s=='E' and L>6:meter(f,.5,n=2)
            if n=='mid' and s=='E':spout(f,L-.2,color=TRM)
        if court:return dict(color=BLK2,slot='block',ops=o,extra=dress,base=(.3,'concrete',BASE))
        return dict(color=BLK,slot='block',ops=o,extra=dress,base=(round(max(gx(0),gx(L))+.22,2) if out else -9,'concrete',BASE))
    B=stand(m,Z,lod,-1.8,look,g=g)
    # porch: a low roof on white square posts along the north side of the south-west wing
    p=Body((-27.4,-14.69,1.7,4.45),[(0,-.05,2.96)],color=RFS,trim=TRM,thick=.28);p.own=Point(999,999).buffer(.01);roof(m,[p],lod)
    PX=(-27.15,-23.9,-20.0,-17.6,-14.95)
    if lod:
        for u in PX:m.box(u-.14,u+.14,4.04,4.32,-.9,2.5,'wood','#d8d7d0','du')
    else:
        posts(m,[(u,4.18) for u in PX],-.9,2.47,.14,'#d8d7d0')
        floor(m,(-27.3,-24.28,1.75,4.35),g(-25.8,3.2)+.04,-1.4,'#9a978e','concrete','#8f8c84')
        floor(m,(-24.28,-14.7,1.8,4.35),g(-19,2.5)+.04,-1.4,'#9a978e','concrete','#8f8c84')
        posts(m,((-27.15,2.0),),-.9,2.5,.14,'#d8d7d0')
        # name board on the wall between the porch doors (not seen in the photograph)
        m.box(-20.2,-17.2,1.79,1.84,1.85,2.22,'paint',TRM,'f')
        letters.sign(m,'MATHER BUILDING',-18.7,1.86,1.91,.24,yaw=math.pi,depth=.02,color='#f0eee4')
    # courtyard: brick paving, a kerb of planting and two picnic tables
    m.box(CU0,CU1,CV0,CV1,-1.2,.02,'brick',PAVE,'d')
    if not lod:
        for u,v in ((2.7,2.2),(4.9,2.6)):
            m.box(u-.4,u+.4,v-.9,v+.9,.62,.68,'wood','#a89a82','')
            for d in (-.68,.68):m.box(u+d-.14,u+d+.14,v-.9,v+.9,.3,.35,'wood','#a89a82','')
            for e in (-.6,.6):m.box(u-.82,u+.82,v+e-.05,v+e+.05,.24,.296,'wood','#6e6356','');m.box(u-.05,u+.05,v+e-.05,v+e+.05,.02,.62,'wood','#6e6356','du')
        vents(m,B,((-8.6,-13.4),(-8.1,-13.4),(-7.6,-13.4),(14,13),(-6,13.5),(17,-9)),.3,.14,'#d8d8d4')
        stack(m,-12.2,-9.4,4.6,5.75,.6,.6,1,'#b9b7b0')
        vents(m,B,((-12.2,-9.4),),.9,.1)
def S_u(u,z,s):
    """Plane that is z high at u and climbs s per metre towards +u."""
    return (s,0,z-s*u)
draw.angle=A
build=turned(draw,A) if turned.__code__.co_argcount==2 else turned(draw)
