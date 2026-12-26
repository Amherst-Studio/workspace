"""Connected New England farmstead on West Street, Hadley (ma-109519_900203): house by the street, three lower wings, big barn. A home: outside only.

LOOKS UNPROVEN: no picture of any side from the ground was found (see out/research/ma-109519_900203.md).
READ (text only): National Register nomination of the Hadley Center Historic District, boundary increase (npgallery.nps.gov); its data sheet lists a
 19th century barn and tobacco sheds among the outbuildings along this part of West Street. That an entry is this building is not proven.
SEEN (public aerials, MassGIS 2021 and 2025): plan, light grey roofs, rows of roof windows on the south slopes of two wings, a concrete patio south of
 the house, pale paving south of the small wing by the barn, the drive along the south side.
MEASURED (public laser scans 2015 and 2024, which agree): every roof plane, eave and ridge: the house gable (ridge 7.8, slopes .51/.50), the wing next
 to it (saltbox, 4.5, .22/.50), the carriage wing (5.7, .38), the small wing (4.9, .41), the barn (8.2, .41/.42) with its cross gable at the west
 end (8.4, .82), a low lean-to north of the barn, a small hood over the house's south door.
INFERRED: two floors in the house; the roof windows mean living space in two of the wings.
INVENTED: every wall, window, door and colour (white clapboard, muted red barn boards), front door, carriage doors, barn doors, steps, lamps,
 meters, downpipes, the stone foundation. No chimney: the scans show none above the roofs.
SEAT: 0; the ground falls about .2 m along the drive side."""
import os,sys,math,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_center_common import *

NAME='cloud_hadley_center_farmstead';IDS=['ma-109519_900203'];A=4.33;SEAT={'ma-109519_900203':0.}
WHT='#dddcd4';ELL='#d3d1c6';TR='#ebe9df';RED='#7c453b';RTR='#d8d5c9';STN='#857a70';CON='#97948c';SHU='#3c463d';DOORC='#3f4a43';GAR='#d0cec4'
RH='#9a9c99';RW='#a2a3a0';RB='#939592';IRON_='#3b3a37'
GL=('#2e3b41','#46545a','#303a3c','#29333a','#5f676a')

def draw(m,b,lod,pieces):
    g=ground(IDS[0],square(uv(b['ring'],A)),0.)
    H=dict(slot='roof_asphalt',trim=TR,thick=.2)
    hb=Body((25.2,34.82,-1.35,7.35),[(0,.508,6.247),(0,-.497,9.334)],color=RH,**H)
    cb=Body((17.15,25.72,-4.45,5.7),[(0,.217,3.79),(0,-.499,6.17)],color=RW,**H)
    bb=Body((4.95,17.4,-5.55,5.55),[(0,.385,5.38),(0,-.376,5.973)],color=RH,**H)
    ab=Body((-3.9,5.25,-4.35,5.45),[(0,.408,4.649),(0,-.405,5.095)],color=RW,**H)
    bn=Body((-24.65,-3.6,-9.95,5.55),[(0,.414,9.094),(0,-.419,7.263)],color=RB,**H)
    xg=Body((-28.02,-20.0,-9.95,5.55),[(.831,0,28.93),(-.817,0,-11.69)],color=RB,**H)
    lb=Body((-23.75,-15.85,5.25,6.55),[(0,-.27,3.87)],color='#8f918e',slot='metal_panel',trim=RTR,thick=.1)
    foot=[(25.45,-1.05),(34.5,-1.05),(34.5,7.05),(25.45,7.05),(25.45,5.4),(17.15,5.4),(17.15,5.25),(5.25,5.25),(5.25,5.15),(-3.9,5.15),(-3.9,5.25),
          (-16.0,5.25),(-16.0,6.4),(-23.6,6.4),(-23.6,5.25),(-27.7,5.25),(-27.7,-9.6),(-3.9,-9.6),(-3.9,-4.05),(5.25,-4.05),(5.25,-5.25),(17.15,-5.25),(17.15,-4.15),(25.45,-4.15)]
    Z=[('house',(25.45,34.5,-1.05,7.05),0,dict(bodies=[hb])),('c',(17.15,25.45,-4.15,5.4),0,dict(bodies=[cb])),
       ('b',(5.25,17.15,-5.25,5.25),0,dict(bodies=[bb])),('a',(-3.9,5.25,-4.05,5.15),0,dict(bodies=[ab])),
       ('barn',(-27.7,-3.9,-9.6,5.25),0,dict(bodies=[bn,xg])),('lean',(-23.6,-16.0,5.25,6.4),0,dict(bodies=[lb]))]
    ZZ=tile(foot,Z,('rest',0,dict(open=True,bodies=[])))

    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];o=[]
        gr=nb is None or nb['o'].get('open')
        def win(t,w,z0,z1,v=2,h=2,fr=TR,**kw):
            x=X(t)
            if x-w/2>.22 and x+w/2<L-.22:o.append(shop(x,w,z0,z1,v,h,fr,glass=GL[int(abs(t*3+z0*2))%5],depth=.13,**kw))
        def dr(t,w=.95,leaf=DOORC,glass=False,z0=None,**kw):
            x=X(t)
            if x-w/2>.15 and x+w/2<L-.15:o.append(door(x,g(*( (t,p0[1]) if s in'SN' else (p0[0],t)))+.06 if z0 is None else z0,w,2.1,leaf,TR,glass,**kw))
        def gar(t,w,hh,leaf):
            x=X(t)
            if x-w/2>.2 and x+w/2<L-.2:z0=g(t,p0[1])+.03;o.append(roll(x,w,z0,z0+hh,leaf,case=TR))
        red=n in('barn','lean')
        col=RED if red else WHT if n=='house' else ELL
        slot='wood' if red else 'clapboard'
        base=(max(g(*p0),g(*p1))+(.45 if n=='house' else .28),'stone' if n=='house' or red else 'concrete',STN if n=='house' or red else CON)
        if n=='house':
            W1=(1.05,2.55);W2=(3.55,4.95)
            if s=='E':
                for t in (3.0,5.45):win(t,.95,*W1);win(t,.95,*W2)
                win(.55,.95,*W2);dr(.55,1.0,leaf=DOORC,z0=.42)
                win(3.05,.8,6.05,6.95,2,1)
            elif s=='S':
                for t in (26.8,32.6):win(t,.95,*W1);win(t,.95,*W2)
                win(29.4,.95,*W2);dr(29.4,.92,leaf='#6e3f35',glass=True,z0=.2)
            elif s=='N':
                for t in (27.0,29.9,32.8):win(t,.95,*W1);win(t,.95,*W2)
            elif s=='W' and L>2:
                win((p0[1]+p1[1])/2,.7,3.9,4.7,1,1)
        elif n=='c':
            if s=='S':
                dr(23.6,.92,glass=True,z0=.06,nostep=True)
                for t in (18.8,21.2):win(t,.9,.95,2.3)
            elif s=='N':
                dr(21.0,.92,z0=.12,nostep=True)
                for t in (18.6,23.4):win(t,.9,1.05,2.35)
        elif n=='b':
            if s=='S':
                gar(8.4,2.8,2.55,GAR);gar(12.1,2.8,2.55,GAR)
                dr(15.3,nostep=True,z0=.0)
                win(6.0,.7,1.1,2.2,1,2)
            elif s=='N':
                for t in (7.4,9.2,14.6):win(t,.9,1.1,2.45)
                win(11.9,.6,2.0,2.6,2,1)
            elif s=='W' and L>4:win(-3.2,.65,3.3,3.95,1,1)
        elif n=='a':
            if s=='S':
                dr(-1.9,.95,leaf='#6e3f35',glass=True,z0=-.02,nostep=True)
                for t in (.8,3.4):win(t,.95,.95,2.3)
            elif s=='N':
                for t in (-1.6,3.4):win(t,.85,1.05,2.3)
                dr(.9,.9,leaf='#5d5f58',z0=.12,nostep=True)
        elif n=='barn':
            if s=='S':
                for t in (-18.6,-16.4,-13.0,-9.4,-7.2):win(t,.7,1.15,1.85,2,1,RTR)
                dr(-11.2,1.0,leaf='#68382f',nostep=True)
                for t in (-17.5,-8.3):win(t,.7,3.45,4.25,1,1,RTR)
            elif s=='N':
                for t in (-13.2,-10.6,-8.0,-5.4):win(t,.7,1.15,1.85,2,1,RTR)
                for t in (-25.8,-13.2,-8.0):win(t,.7,3.35,4.15,1,1,RTR)
            elif s=='W' and L>4:
                for t in (-7.2,-4.6,-2.0,.6,3.2):win(t,.7,1.15,1.85,2,1,RTR)
                for t in (-5.9,1.9):win(t,.7,3.4,4.2,1,1,RTR)
                dr(-8.6,1.0,leaf='#68382f',nostep=True)
            elif s=='E' and L>2:
                win((p0[1]+p1[1])/2,.7,3.4,4.3,1,1,RTR)
        elif n=='lean':
            if s=='N':
                for t in (-21.6,-18.0):win(t,.7,.9,1.5,2,1,RTR)
            elif s=='W' and L>.9:dr((p0[1]+p1[1])/2,.8,leaf='#68382f',nostep=True)
        def dress(f,L,o):
            if L<.45 or lod:return
            has=lambda t,r=.5:r<X(t)<L-r
            trim=RTR if red else TR
            for w in o:
                if not w.get('roll'):casing(f,w,trim,.1,.035)
            top=min(at(f.top,.06),at(f.top,L-.06,False))
            if gr:splash(f,o,base[2],base[1],.08,.014)
            low=base[0] if gr else at(f.low,L/2)
            corner_boards(f,low,top-.05,trim,.24 if n=='house' else .15,.035)
            x0,x1=None if f.seam[0] else .26,None if f.seam[1] else L-.26
            if red:
                joints(f,o,.34,max(low,base[0])+.02,top-.08,shade(col,.84),.022)
                rr=random.Random(int(abs(p0[0]*7+p0[1]*13)))              # boards weathered unevenly
                for a,c in free(f,o,f.ends[0]+.3,f.ends[1]-.3,max(low,base[0]),top-.1,.2):
                    x=a+rr.random()
                    while x<c-.3:q(f,x,x+.29,max(low,base[0])+.03,max(low,base[0])+.5+rr.random()*max(.1,top-low-1.3),.008,shade(col,rr.choice((.9,1.09,1.14))),'wood');x+=.7+rr.random()*1.8
            elif gr:band(f,o,base[0]-.02,base[0]+.14,TR,.045,'wood',x0=x0,x1=x1)
            if n=='house':
                if s in'SN':band(f,o,top-.34,top-.03,TR,.045,'wood',x0=x0,x1=x1)
                if s=='E' and L>6:
                    band(f,o,5.42,5.68,TR,.05,'wood',x0=0.02,x1=L-.02)
                    pediment(f,X(.55),1.55,2.68,.42,TR,.2)
                    for x in (X(.55)-.68,X(.55)+.54):bx(f,x,x+.14,0,.07,.42,2.66,TR,'wood','b')
                    q(f,X(.55)-.5,X(.55)+.5,2.54,2.68,.02,TR,'wood')
                    lamp(f,X(1.6),2.1)
                    bx(f,X(.55)-.34,X(.55)-.28,-.19,-.16,1.42,1.47,'#a9924f','metal','b')
                    shutters(f,[w for w in o if not w.get('door') and w['z1']<5.2 and w['z0']>.9],SHU)
                    for t in (3.0,5.45):has(t,.6) and streaks(f,X(t)-.45,X(t)+.45,.97,col,'clapboard',int(t*7),2)
                if s=='S':
                    spout(f,L-.3,top-.3,TR)
                    if has(28.55,.2):lamp(f,X(28.55),2.2)
                    if has(31.4):meter(f,X(31.4))
                    has(26.8,.6) and streaks(f,X(26.8)-.4,X(26.8)+.4,.97,col,'clapboard',5,3)
                if s=='N':
                    spout(f,.3,top-.3,TR)
                    if has(31.4):hood(f,X(31.4),1.5)
                    if has(28.4):gas(f,X(28.4))
            if n=='c':
                if s=='S':
                    if has(24.55,.2):lamp(f,X(24.55),2.0)
                    has(18.8,.6) and streaks(f,X(18.8)-.4,X(18.8)+.4,.87,col,'clapboard',9,2)
                    spout(f,.24,top-.25,TR)
                if s=='N':
                    if has(22.4):meter(f,X(22.4),n=2)
                    spout(f,L-.24,top-.25,TR)
            if n=='b' and s=='S':
                for t in (8.4,12.1):
                    for x in (X(t)-1.0,X(t)+1.0):bx(f,x-.02,x+.02,-.16,-.13,f.g(x)+.9,f.g(x)+1.2,IRON_,'metal','b')
                if has(10.25,.2):lamp(f,X(10.25),2.35)
                spout(f,.2,top-.3,TR);spout(f,L-.2,top-.3,TR)
                for t in (6.95,9.95):bollard(f,X(t),.22,color='#6d6a62') if has(t,.2) else None
            if n=='a' and s=='S':
                if has(-.55,.2):lamp(f,X(-.55),2.05)
                if has(2.1):
                    bx(f,X(2.1)-.55,X(2.1)+.55,.08,.5,.3,.36,'#7a5a40','wood','')
                    for x in (X(2.1)-.5,X(2.1)+.45):bx(f,x,x+.05,.1,.48,f.g(x,.3)-.1,.3,IRON_,'metal','')
            if n=='barn':
                if s=='S':
                    x=X(-24.3)
                    if .2<x<L-2.0:
                        barn_door(f,x,3.6,f.g(x)+.03,3.5,'#6f3d34',RTR,track=.0)
                        bx(f,x-1.95,min(x+3.7,L-.2),.02,.16,f.g(x)+3.57,f.g(x)+3.69,IRON_,'metal','b')
                        bx(f,x-.65,x+.65,0,.05,4.35,5.55,'#6a3a31','wood','b')
                        for a,c,e,h in ((x-.75,x+.75,5.55,5.68),(x-.75,x+.75,4.23,4.35),(x-.75,x-.65,4.34,5.56),(x+.65,x+.75,4.34,5.56),(x-.05,x+.05,4.34,5.56)):bx(f,a,c,0,.07 if c-a<.2 else .08,e,h,RTR,'wood','b')
                        louvre(f,x,.8,6.35,7.05)
                        lamp(f,x+2.2,2.6)
                    if has(-5.2,1.3):
                        x=X(-5.6);barn_door(f,x,2.4,f.g(x)+.03,2.8,'#6f3d34',RTR)
                        bx(f,x-1.35,x+1.35,.02,.15,f.g(x)+2.87,f.g(x)+2.97,IRON_,'metal','b')
                    if has(-20.6):pack(f,X(-20.6),2.9)
                    spout(f,L-.2,top-.3,RTR)
                if s=='N' and L>2:
                    if has(-24.65,1.0):
                        x=X(-25.0);louvre(f,X(-24.65),.8,6.35,7.05)
                        barn_door(f,x,2.4,f.g(x)+.03,2.8,'#6f3d34',RTR) if has(-25.0,1.3) else None
                    for t in (-10.6,-5.4):has(t,.6) and streaks(f,X(t)-.35,X(t)+.35,1.07,col,'wood',int(-t),2)
                if s=='W' and L>4:
                    for t in (-7.2,-2.0,3.2):has(t,.6) and streaks(f,X(t)-.35,X(t)+.35,1.07,col,'wood',int(t+20),3)
                    spout(f,.22,top-.3,RTR);spout(f,L-.22,top-.3,RTR)
        return dict(color=col,slot=slot,ops=o,base=base,extra=dress)
    B=stand(m,ZZ,lod,-1.0,look,cope=TR,g=g)

    # ---- hood over the south door of the house
    def hz(v):return 3.5+.24*(v+1.05)
    P=[(28.45,-2.3,hz(-2.3)),(30.35,-2.3,hz(-2.3)),(30.35,-1.04,hz(-1.04)),(28.45,-1.04,hz(-1.04))]
    m.poly(P,'roof_asphalt',RH);m.poly([(u,v,z-.12) for u,v,z in P[::-1]],'wood',TR)
    for i in range(3):
        a,c=P[i],P[(i+1)%4];m.poly([(a[0],a[1],a[2]-.12),(c[0],c[1],c[2]-.12),c,a],'wood',TR)
    for u in (28.55,30.25):
        if not lod:m.tube((u,-1.08,2.55),(u,-2.15,hz(-2.15)-.14),.035,n=5,slot='wood',color=TR,caps=False)
    # ---- patio south of the house, paving by the small wing, stone step at the barn doors
    floor(m,(27.0,32.7,-6.7,-1.06),.03,-.6,'#aaa69c','concrete','#8d8a82')
    floor(m,(-3.89,5.24,-8.2,-4.07),-.12,-.7,'#b0a894','concrete','#8d887a')
    for bd,c,k,u0,u1,sl in ((hb,RH,.5,25.23,34.79,'roof_asphalt'),(cb,RW,.22,17.17,25.18,'roof_asphalt'),(bb,RH,.38,4.98,17.37,'roof_asphalt'),
                            (ab,RW,.405,-3.87,4.92,'roof_asphalt'),(bn,RB,.416,-23.3,-3.63,'roof_asphalt')):
        (_,a1,c1),(_,a2,c2)=bd.planes;v=(c2-c1)/(a1-a2)
        if not lod:ridgecap(m,u0,u1,v,a1*v+c1,min(abs(a1),abs(a2)),shade(c,.88),.2,sl)
    if lod:return
    # ---- roof windows, vents, gutters
    for u in (19.4,22.0,24.0):skylight(m,u,-1.7,.75,1.0,cb.z)
    for u in (-2.3,.0,2.3,4.1):skylight(m,u,-1.6,.75,.95,ab.z)
    for bd,u0,u1,v,out in ((hb,25.4,34.8,-1.35,-1),(hb,25.4,34.8,7.35,1),(cb,17.45,25.2,-4.45,-1),(cb,17.45,25.2,5.7,1),(bb,4.97,17.38,-5.55,-1),(bb,4.97,17.38,5.55,1),
                           (ab,-3.6,4.93,-4.35,-1),(ab,-3.6,4.93,5.45,1),(bn,-19.9,-3.62,-9.95,-1),(bn,-19.9,-3.62,5.55,1)):
        gutter(m,u0,u1,v,bd.z((u0+u1)/2,v)-.05,out,'#d4d3cb' if bd is not bn else '#c5c4bc',.1,.11)
    vents(m,B,[(28.0,5.0),(31.0,1.2),(9.5,2.6),(-11.0,.3),(-7.4,.5),(20.0,4.3)],.3,.055)

draw.angle=A
build=turned(draw)
