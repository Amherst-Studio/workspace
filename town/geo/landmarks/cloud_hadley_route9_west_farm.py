"""Connected New England farm on West Street, facing the Hadley common (ma-109699_900020): house, long wing, barn and small shed.

READ (text only): the National Register nomination of the Hadley Center Historic District (boundary increase) lists on this side of the common a
 Federal house of about 1777 and speaks of a large house that formerly had a long ell and carriage sheds. That this entry is this building rests
 on its place alone. No picture of it from the ground was found. See out/research/ma-109699_900020.md.
SEEN (public aerial, MassGIS 2025): roof tones, pale metal on the south slope of the barn and a weathered darker north slope, cars at the west of the barn.
MEASURED (public laser scans, 2015 and 2024): low hip roof of the house (eaves 6.2 m, top 7.45, slope .27), its north-east wing (ridge 6.8),
 the long wing in two parts (single slopes falling north, 4.97-.275v and 5.08-.155v), the barn's saltbox gable (ridge 8.17, slopes .68 and .70)
 with its flatter south lean-to (.45, eave 2.1), the shed's gable (3.0), two small chimneys, the deep eave on the dooryard side of the wing.
INFERRED: two floors in the house; the deep eave is a porch on posts.
INVENTED: every wall, window, door and colour; the Federal door surround, porch posts, barn doors, steps, lamps, meters, downpipes.
SEAT: 0; the floor of the model is the ground at the house, which falls about 1 m to the barn's east side.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_route9_west_common import *

NAME='cloud_hadley_route9_west_farm';IDS=['ma-109699_900020'];A=4.0;SEAT={'ma-109699_900020':0.}
WHT='#d5d2c4';ELL='#c9c6b8';TR='#e8e5da';RED='#7d4a41';RTR='#cdc8b9';STN='#7c655a';CON='#8f8b83';SHU='#3d4a40';DRH='#4a3a34';DRB='#66423b'
RH='#6d6c68';RW='#5c5a57';RE='#424345';MS='#b6babb';MN='#7f817e';RS='#989995'
GL=('#2e3b41','#46545a','#303a3c','#29333a','#6d7168')
P1=.5;P2=3.35

def ribs(m,u0,u1,v0,v1,z,color,step=.9):
    """Raised seams of a metal roof, running down the slope z(v)."""
    for i in range(1,int((u1-u0)/step)+1):
        u=u0+i*step
        if u>u1-.1:break
        m.poly([(u-.025,v0,z(v0)+.02),(u+.025,v0,z(v0)+.02),(u+.025,v1,z(v1)+.02),(u-.025,v1,z(v1)+.02)],'metal',color)

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,0.)
    H=dict(slot='roof_asphalt',trim=TR,thick=.2)
    hip=Body((-27.25,-12.4,2.8,12.25),[(0,.28,5.29),(0,-.28,9.604),(.27,0,13.54),(-.27,0,2.81),(0,0,7.45)],color=RH,**H)
    ne=Body((-16.0,-7.3,7.55,12.15),[(0,.27,4.14),(0,-.27,9.46)],color=RH,**H)
    ww=Body((-20.8,-6.48,-2.8,4.1),[(0,-.275,4.97)],color=RW,**H)
    we=Body((-6.72,8.2,-2.2,4.1),[(0,-.155,5.08)],color=RE,slot='roof_membrane',trim=TR,thick=.2)
    M=dict(slot='metal_panel',trim=RTR,thick=.14)
    bs=Body((7.85,22.7,-9.3,-3.62),[(0,.68,10.63)],color=MS,**M)
    bn=Body((7.85,22.7,-3.62,2.45),[(0,-.70,5.63)],color=MN,**M)
    bl=Body((7.9,22.7,-14.4,-9.3),[(0,.45,8.52)],color=MS,**M)
    sh=Body((22.4,27.1,-11.7,-6.95),[(0,.50,7.675),(0,-.45,-1.21)],color=RS,**M)
    Z=[('house',(-26.9,-12.23,3.2,11.95),0,dict(bodies=[hip,ne])),('ne',(-12.23,-7.55,8.55,11.95),0,dict(bodies=[ne])),
       ('ww',(-20.62,-6.6,-1.5,3.93),0,dict(bodies=[ww])),
       ('we',[(-6.6,-1.55),(8.05,-1.55),(8.05,2.25),(7.48,2.25),(7.48,3.93),(-6.6,3.93)],0,dict(bodies=[we])),
       ('barn',(8.05,22.4,-14.07,2.25),0,dict(bodies=[bs,bn,bl])),
       ('shed',(22.4,26.58,-11.0,-7.15),0,dict(bodies=[sh]))]
    ZZ=tile(R,Z,('yard',0,dict(open=True,bodies=[])))

    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];o=[]
        gr=nb is None or nb['o'].get('open')
        def win(t,w,z0,z1,v=2,h=2,fr=TR,**kw):
            x=X(t)
            if x-w/2>.2 and x+w/2<L-.2:o.append(shop(x,w,z0,z1,v,h,fr,glass=GL[int(abs(t*3+z0))%5],depth=.13,**kw))
        def dr(t,z0,w=1.0,hh=2.12,leaf=DRB,glass=False,**kw):
            x=X(t)
            if x-w/2>.14 and x+w/2<L-.14:o.append(door(x,z0,w,hh,leaf,TR,glass,**kw))
        def sill(u,v):return g(u,v)+.04
        def big(t,w,z0,h,leaf):
            x=X(t)
            if x-w/2>.2 and x+w/2<L-.2:o.append(roll(x,w,z0,z0+h,leaf,case=RTR))
        W1=(P1+.75,P1+2.35);W2=(P2+.6,P2+2.1)
        red=n in('barn','shed')
        col=RED if red else WHT if n in('house','ne') else ELL
        slot='wood' if red else 'clapboard'
        base=(P1-.08,'stone',STN) if n in('house','ne') else (max(g(*p0),g(*p1))+.3,'stone' if not red else 'concrete',STN if not red else CON)
        if n=='house':
            if s=='W':
                for t in (4.2,5.9,9.35,11.0):win(t,.9,*W1);win(t,.9,*W2)
                win(7.6,.9,*W2)
                dr(7.6,P1,1.1,2.2,DRH);win(7.6,1.1,2.94,3.2,3,0,sill=False)
            elif s=='S':
                for t in (-25.2,-22.5):win(t,.9,*W1);win(t,.9,*W2)
                for t in (-19.0,-15.6):win(t,.75,4.55,5.55,1,1)
            elif s=='N':
                for t in (-25.0,-22.1,-18.6,-15.2):win(t,.9,*W1);win(t,.9,*W2)
            elif s=='E' and L>2:
                win(5.4,.8,4.5,5.6,1,1);win(7.2,.8,4.5,5.6,1,1)
        elif n=='ne':
            if s=='E':
                for t in (9.4,11.0):win(t,.85,*W1);win(t,.85,*W2)
            elif s=='N':win(-10.0,.9,*W1);win(-10.0,.9,*W2)
            elif s=='S':dr(-11.0,.22,.95,glass=True,leaf='#6b6f66');win(-9.0,.9,1.1,2.5);win(-9.9,.85,*W2)
        elif n=='ww':
            if s=='S':
                dr(-18.3,.14,.95,glass=True,nostep=True);dr(-9.6,.14,1.0,nostep=True,leaf=DRB)
                for t in (-16.0,-14.1,-12.2,-7.9):win(t,.9,1.0,2.35)
                for t in (-18.3,-15.0,-11.9,-8.8):win(t,.75,3.55,4.55,1,1)
            elif s=='N':
                for t in (-11.3,-9.0):win(t,.9,1.0,2.35);win(t,.7,2.75,3.35,1,0)
            elif s=='W' and L>2:win(.6,.8,1.0,2.35);win(.9,.7,3.6,4.6,1,1)
        elif n=='we':
            if s=='S':
                for t in (-2.2,1.7):big(t,2.7,sill(t,-1.55),2.75,'#72463d')
                dr(-5.0,sill(-5.0,-1.55),.95,leaf='#6e6f66',nostep=True)
                win(5.2,.95,1.05,2.3)
                for t in (-4.9,-.2,4.6):win(t,.75,3.65,4.6,1,1)
            elif s=='N':
                for t in (-4.5,-1.5,1.5,4.5):win(t,.9,1.0,2.3)
                dr(6.3,sill(6.3,3.93),.95,leaf='#6e6f66')
        elif n=='barn':
            if s=='W' and L>4:
                big(-5.7,3.5,sill(8.05,-5.7),3.7,'#72463d')
                win(-5.7,.8,4.6,5.4,1,1,RTR)
                dr(-12.0,sill(8.05,-12.0),.95,2.05,'#6a423a',nostep=True)
                win(-9.6,.8,1.0,1.8,1,1,RTR)
            elif s=='E':
                big(-2.6,3.0,sill(22.4,-2.6),3.1,'#72463d')
                win(-3.6,.8,4.9,5.8,1,1,RTR)
                for t in (.8,-5.4):win(t,.8,.75,1.55,1,1,RTR)
                win(-12.5,.7,.6,1.25,1,1,RTR)
            elif s=='N':
                for t in (10.3,13.3,16.3,19.3):win(t,.8,.9,1.7,1,1,RTR)
            elif s=='S':
                for t in (9.6,11.6,13.6,17.0,19.0,21.0):win(t,.75,max(sill(t,-14.07)+1.2,.7),max(sill(t,-14.07)+1.2,.7)+.65,1,1,RTR,sill=False)
                dr(15.3,sill(15.3,-14.07),1.1,2.05,'#6a423a',nostep=True)
        elif n=='shed':
            if s=='E':dr(-9.1,sill(26.58,-9.1),.95,2.05,'#6a423a',nostep=True)
            elif s=='S':win(24.5,.75,.2,.95,1,1,RTR)
        def dress(f,L,o):
            if L<.45 or lod:return
            has=lambda t,r=.5:r<X(t)<L-r
            for w in o:
                if not w.get('roll'):casing(f,w,RTR if red else TR,.09,.035)
            top=min(at(f.top,.06),at(f.top,L-.06,False))
            if gr:splash(f,o,base[2],base[1],.1,.014)
            low=base[0] if gr else at(f.low,L/2)
            corner_boards(f,low,top-.05,RTR if red else TR,.15,.035)
            x0,x1=None if f.seam[0] else .2,None if f.seam[1] else L-.2
            if red:
                joints(f,o,.42,max(low,base[0])+.02,top-.1,shade(col,.86),.022)
            else:
                if n=='house' and gr:band(f,o,P1-.08,P1+.08,TR,.045,'wood',x0=x0,x1=x1)
                if n in('house','ne') and top>5.6:band(f,o,top-.42,top-.14,TR,.04,'wood',x0=x0,x1=x1)
            for w in o:
                    if w.get('roll'):
                        a,c,zz=w['x0'],w['x1'],w['z1'];mid=(a+c)/2
                        bx(f,a-.5,c+.5,0,.09,zz+.17,zz+.27,'#4a4743','metal','b')                 # track of the sliding door
                        for p,q_ in ((a,mid),(mid,c)):
                            for za in (w['z0']+.15,zz-.3):bx(f,p+.1,q_-.1,-.15,-.12,za,za+.14,RTR,'wood','b')
                            f.poly([(p+.1,.112,w['z0']+.29),(p+.28,.112,w['z0']+.29),(q_-.1,.112,zz-.3),(q_-.28,.112,zz-.3)],'wood',RTR)
            if n=='house':
                sh_=[w for w in o if not w.get('door') and w['x1']-w['x0']>.85 and w['z1']-w['z0']>1.3]
                if s=='S' and gr:shutters(f,sh_,SHU)
                if s=='W' and has(7.6,1.0):
                    x=X(7.6)
                    for a in (x-.86,x+.66):bx(f,a,a+.2,0,.09,P1+.012,3.348,TR,'wood','b');bx(f,a-.03,a+.23,0,.12,P1,P1+.18,TR,'wood','b');bx(f,a-.03,a+.23,0,.12,3.2,3.36,TR,'wood','b')
                    pediment(f,x,2.0,3.37,.5,TR,.22)
                    lamp(f,x+1.15,2.15)
                    bx(f,x-.3,x-.22,-.19,-.17,P1+1.02,P1+1.06,'#b59a52','metal','b')
                if s=='W':
                    for x in (.24,L-.24):spout(f,x,top-.35,TR)
                if s=='N':
                    if has(-20.3):meter(f,X(-20.3),n=2)
                    if has(-16.9):gas(f,X(-16.9))
                    streaks(f,X(-22.1)-.4,X(-22.1)+.4,P1+.65,col,'clapboard',3,3)
                if s=='S' and has(-23.9):hood(f,X(-23.85),1.5)
            if n=='ne' and s=='E':spout(f,.22,top-.3,TR);streaks(f,X(9.4)-.4,X(9.4)+.4,P1+.65,col,'clapboard',4,2)
            if n=='ne' and s=='S' and has(-10.1,.2):lamp(f,X(-10.1),2.2)
            if n=='ww' and s=='S':
                for t,zz in ((-17.3,2.15),(-8.6,2.15)):
                    if has(t,.2):lamp(f,X(t),zz)
                if has(-13.1):bx(f,X(-13.1)-.7,X(-13.1)+.7,.05,.45,.12,.55,'#77583f','wood','b')        # bench
                for t in (-16.0,-7.9):
                    if has(t):streaks(f,X(t)-.4,X(t)+.4,.92,col,'clapboard',int(t+40),2)
            if n=='we' and s=='S':
                if has(3.8,.2):lamp(f,X(3.75),2.5)
                if has(-6.0,.2):spout(f,X(-6.2),top-.4,TR)
            if n=='we' and s=='N':
                for x in (.25,L-.25):spout(f,x,top-.3,TR)
                if has(3.0):meter(f,X(3.0))
            if n=='barn' and s=='W' and L>4:
                pack(f,X(-8.2),3.0)
                for t in (-7.75,-3.65):
                    if has(t,.2):bollard(f,X(t),.3)
            if n=='barn' and s=='E' and L>4:
                if has(-.6):pack(f,X(-.6),3.0)
                louvre(f,X(-3.6),.7,6.4,7.0)
            if n=='barn' and s=='W' and L>4:louvre(f,X(-3.6),.7,6.4,7.0)
            if n=='barn' and s=='N':
                for t in (10.3,16.3):streaks(f,X(t)-.4,X(t)+.4,.82,col,'wood',int(t),3)
            if n=='barn' and s=='S':
                for t in (9.6,13.6,19.0):streaks(f,X(t)-.4,X(t)+.4,.66,col,'wood',int(t),2)
        return dict(color=col,slot=slot,ops=o,base=base,extra=dress)
    B=stand(m,ZZ,lod,-1.45,look,cope=TR,g=g)

    stack(m,-18.5,7.5,7.0,8.5,.55,.55,lod,'#8b5243')
    stack(m,-16.3,1.0,4.4,6.82,.55,.5,lod,'#8b5243')
    # ---- the porch under the deep eave of the wing
    floor(m,(-20.7,-6.7,-2.62,-1.51),.12,-.5,'#837d70','wood','#6f6b62')
    for u in (-20.55,-17.1,-13.65,-10.2,-6.8):
        column(m,u,-2.55,.12,ww.z(u,-2.55)-.22,.08,TR,8,not lod)
    if lod:return
    m.box(-20.66,-6.7,-2.63,-2.47,ww.z(0,-2.63)-.43,ww.z(0,-2.47)-.22,'wood',TR,'')
    for u in (-18.3,-9.6):m.box(u-.6,u+.6,-3.15,-2.621,-.4,.06,'stone','#8a8078','d')
    # ---- barn roof seams and ridges
    ribs(m,7.85,22.7,-9.3,-3.66,lambda v:.68*v+10.63,shade(MS,.88))
    ribs(m,7.85,22.7,-3.58,2.45,lambda v:5.63-.7*v,shade(MN,.86))
    ribs(m,7.9,22.7,-14.4,-9.34,lambda v:.45*v+8.52,shade(MS,.88))
    ridgecap(m,7.83,22.72,-3.62,8.17,.69,shade(MS,.9),.2,'metal_panel')
    ridgecap(m,-15.0,-7.28,9.85,6.8,.27,shade(RH,.87))
    ridgecap(m,23.0,27.12,-9.35,3.0,.47,shade(RS,.9),.15,'metal_panel')
    # ---- eaves: gutters
    gutter(m,7.9,22.7,-14.4,2.04,-1,'#9a9d9a')
    gutter(m,-20.6,-6.7,-2.8,ww.z(0,-2.8)-.08,-1,TR)
    gutter(m,-27.2,-12.45,12.25,hip.z(-20,12.25)-.06,1,TR)
    vents(m,B,[(-24.0,9.8),(-14.0,6.0),(-3.0,.8),(3.5,1.6)],.35,.06)

draw.angle=A
build=turned(draw)
