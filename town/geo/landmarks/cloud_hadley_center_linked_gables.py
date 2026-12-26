"""Old house of linked gabled parts on a side road at the edge of the fields, Hadley (ma-110315_899291): white clapboards, white chimneys, a low porch
on the south side of the second part, clipped bushes along the south wall. A home: outside only.

LOOKS UNPROVEN: no picture of any side from the ground was found (see out/research/ma-110315_899291.md).
SEEN (public aerials, MassGIS 2021 and 2025): plan in four parts, light grey roofs, a white west gable end with windows, white chimneys, the row of
 round bushes along the south wall, paved yard to the south, grass where the record outline runs on to the east.
MEASURED (public laser scan of spring 2024; the 2015 scan agrees where trees do not hide it): the four roofs (west house ridge 8.83, second part 7.75,
 link 5.45, east part 7.5), their slopes and eaves, the low roof on the south side of the second part (3.55 to 4.2), three chimneys, bush height.
INFERRED: a porch under the low south roof; the main door in the middle of the road front of the west house, under its middle chimney.
INVENTED: every door and window (but that the west gable end has them), shutters, door surround, porch posts, colours of doors, steps, lamps, meters,
 downpipes, stone foundation.
The east end of the record outline holds nothing: nothing stands there in the 2024 scan or on the aerials, so nothing is modelled there.
SEAT: 0; the ground falls about .6 m toward the north-east."""
import os,sys,math,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_center_common import *

NAME='cloud_hadley_center_linked_gables';IDS=['ma-110315_899291'];A=0.;SEAT={'ma-110315_899291':0.}
WHT='#dedcd3';TR='#efeee7';STN='#80746b';RA='#929593';RB_='#9a9c99';DOORC='#6d352f';DK='#35443a';SHU='#2f3b35';CHM='#d8d4c8';BUSH='#3d5232'
GL=('#2e3b41','#46545a','#303a3c','#29333a','#56646b')

def draw(m,b,lod,pieces):
    g=ground(IDS[0],square(uv(b['ring'],A)),0.)
    H=dict(slot='roof_asphalt',trim=TR,thick=.2)
    ra=Body((-24.45,-14.25,-5.5,3.0),[(0,.665,9.8),(0,-.67,8.13)],color=RA,**H)
    rb=Body((-14.4,-5.2,-3.35,2.8),[(0,.63,7.95),(0,-.63,7.8)],color=RB_,**H)
    rc=Body((-5.45,.0,-3.6,3.5),[(0,.63,5.507),(0,-.63,5.633)],color=RA,**H)
    rd=Body((-.2,9.9,-4.45,5.6),[(0,.76,7.16),(0,-.72,8.05)],color=RB_,**H)
    rp=Body((-14.4,-5.35,-4.75,-3.1),[(0,.45,5.77)],color='#a3a5a1',slot='roof_asphalt',trim=TR,thick=.16)
    foot=[(-24.25,-5.2),(-14.4,-5.2),(-14.4,-4.75),(-5.35,-4.75),(-5.35,-3.35),(0,-3.35),(0,-4.2),(9.65,-4.2),(9.65,5.2),(0,5.2),(0,3.25),(-5.35,3.25),
          (-5.35,2.55),(-14.4,2.55),(-14.4,2.7),(-24.25,2.7)]
    Z=[('a',(-24.25,-14.4,-5.2,2.7),0,dict(bodies=[ra])),('b',(-14.4,-5.35,-3.1,2.55),0,dict(bodies=[rb])),('c',(-5.35,0,-3.35,3.25),0,dict(bodies=[rc])),
       ('d',(0,9.65,-4.2,5.2),0,dict(bodies=[rd])),('porch',(-14.4,-5.35,-4.75,-3.1),0,dict(open=True,bodies=[rp]))]
    ZZ=tile(foot,Z,('rest',0,dict(open=True,bodies=[])))
    BAYS=(-22.8,-21.05,-19.35,-17.6,-15.85)

    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];o=[];gr=nb is None or nb['o'].get('open')
        def win(t,w,z0,z1,v=2,h=2,**kw):                                     # small panes, as befits an old house
            x=X(t)
            if x-w/2>.2 and x+w/2<L-.2:o.append(shop(x,w,z0,z1,v,h,TR,glass=GL[int(abs(t*3+z0*2))%5],depth=.12,**kw))
        def dr(t,w=.95,leaf=DK,glass=False,z0=.3,hh=2.1,**kw):
            x=X(t)
            if x-w/2>.12 and x+w/2<L-.12:o.append(door(x,z0,w,hh,leaf,TR,glass,**kw))
        W1=(1.15,2.6);W2=(3.75,5.1)
        if n=='a':
            if s=='N':
                for t in BAYS:
                    if t!=-19.35:win(t,.92,*W1)
                    win(t,.92,*W2)
                dr(-19.35,1.05,leaf=DOORC,z0=.38)
            elif s=='S':
                for t in BAYS:win(t,.92,*W1);win(t,.92,*W2)
            elif s=='W' and L>6:
                for t in (-3.6,-1.25,1.1):win(t,.9,*W1);win(t,.9,*W2)
                win(-1.25,.7,6.55,7.45,2,1)
        elif n=='b':
            if s=='N':
                for t in (-12.6,-10.0,-7.2):win(t,.9,*W1);win(t,.9,*W2)
            elif s=='S':
                dr(-11.3,.95,leaf=DK,glass=True,z0=.33,nostep=True)
                for t in (-13.0,-9.0,-6.9):win(t,.9,1.2,2.6)
                for t in (-12.4,-9.9,-7.3):win(t,.85,4.45,5.45,2,1)
        elif n=='c':
            if s=='N':
                for t in (-3.8,-1.6):win(t,.85,1.05,2.35)
            elif s=='S':
                dr(-3.6,.9,leaf=DK,glass=True,z0=.12,nostep=False)
                win(-1.5,.85,1.05,2.35)
        elif n=='d':
            if s=='N':
                for t in (2.0,4.9,7.8):win(t,.95,1.1,2.65)
            elif s=='S':
                dr(1.5,.95,leaf=DK,glass=True,z0=.15)
                for t in (4.4,7.6):win(t,.95,1.1,2.65)
            elif s=='E' and L>6:
                for t in (-1.8,2.4):win(t,.95,1.1,2.65);win(t,.95,3.85,5.15)
                win(.4,.7,5.8,6.6,2,1)
            elif s=='W' and L>2:
                t=(p0[1]+p1[1])/2
                if L>7:win(.6,.7,5.9,6.7,2,1)
        def dress(f,L,o):
            if L<.45 or lod:return
            has=lambda t,r=.5:r<X(t)<L-r
            for w in o:casing(f,w,TR,.09,.035)
            top=min(at(f.top,.06),at(f.top,L-.06,False));base=.3
            if gr:splash(f,o,STN,'stone',.07,.014)
            low=base if gr else at(f.low,L/2)
            corner_boards(f,low,top-.05,TR,.16,.035)
            x0,x1=None if f.seam[0] else .18,None if f.seam[1] else L-.18
            if gr:band(f,o,base-.02,base+.12,TR,.045,'wood',x0=x0,x1=x1)
            if n in('a','b','d') and s in'NS' and top>3.2:band(f,o,top-.24,top-.03,TR,.045,'wood',x0=x0,x1=x1)
            if n=='a':
                if s=='N':
                    d_=next((w for w in o if w.get('door')),None)
                    if d_:
                        c=(d_['x0']+d_['x1'])/2;zt=d_['z1']
                        for x in (c-.83,c+.67):bx(f,x,x+.16,0,.08,.3,zt+.42,TR,'wood','b')     # flat pilasters
                        q(f,c-.55,c+.55,zt+.17,zt+.42,.04,'#2e3b41','glass')                   # transom light
                        for k in range(1,4):q(f,c-.55+k*.275-.012,c-.55+k*.275+.012,zt+.17,zt+.42,.05,TR,'wood')
                        bx(f,c-.95,c+.95,0,.16,zt+.42,zt+.62,TR,'wood','')
                        pediment(f,c,1.9,zt+.62,.42,TR,.18)
                        lamp(f,c+1.02,1.9)
                    for w in o:
                        if not w.get('door'):
                            for x in (w['x0']-.39,w['x1']+.12):bx(f,x,x+.27,0,.05,w['z0'],w['z1'],SHU,'wood')
                    spout(f,.25,top-.25,TR);spout(f,L-.25,top-.25,TR)
                if s=='S':
                    spout(f,L-.25,top-.25,TR)
                    for t in (-21.05,-17.6):has(t,.6) and streaks(f,X(t)-.4,X(t)+.4,1.07,WHT,'clapboard',int(-t),2)
                if s=='W' and L>6:
                    for t in (-3.6,1.1):has(t,.6) and streaks(f,X(t)-.4,X(t)+.4,1.07,WHT,'clapboard',int(t*7)+40,2)
            elif n=='b':
                if s=='S':
                    if has(-10.4,.2):lamp(f,X(-10.4),2.2)
                if s=='N':
                    if has(-11.3):meter(f,X(-11.3),n=3)
                    if has(-8.6):gas(f,X(-8.6))
                    spout(f,L-.25,top-.25,TR)
            elif n=='c':
                if s=='N':
                    if has(-2.7):hood(f,X(-2.7),1.55)
                    spout(f,.25,top-.2,TR)
                if s=='S' and has(-2.7,.15):lamp(f,X(-2.7),2.0)
            elif n=='d':
                if s=='N':
                    spout(f,.25,top-.25,TR);spout(f,L-.25,top-.25,TR)
                    for t in (4.9,7.8):has(t,.6) and streaks(f,X(t)-.4,X(t)+.4,1.02,WHT,'clapboard',int(t*3),2)
                if s=='S':
                    if has(2.4,.15):lamp(f,X(2.4),2.05)
                    if has(5.9):meter(f,X(5.9))
                    spout(f,.25,top-.25,TR)
                if s=='E' and L>6 and has(-3.2):condenser(f,X(-3.2))
        return dict(color=WHT,slot='clapboard',ops=o,base=(.3,'stone',STN),extra=dress)
    B=stand(m,ZZ,lod,-1.0,look,cope=TR,g=g)

    # ---- chimneys (white on the aerials), with a dark cap
    for u,v,w,d,z0,z1 in ((-19.75,-1.4,.66,.85,8.2,9.95),(-10.05,-.05,.66,.95,7.1,8.86),(.3,3.75,.55,.6,4.6,7.45)):
        m.box(u-w/2,u+w/2,v-d/2,v+d/2,z0,z1-.12,'brick',CHM,'d')
        m.box(u-w/2-.05,u+w/2+.05,v-d/2-.05,v+d/2+.05,z1-.12,z1,'concrete','#5d5b57','')
        if not lod:m.box(u-.13,u+.13,v-.16,v+.16,z1,z1+.14,'brick','#8a5546','d')
    # ---- porch of the second part
    PZ=.33
    floor(m,(-14.38,-5.37,-4.6,-3.11),PZ,-.6,'#8b857a','wood','#d9d7ce')
    for u in (-14.15,-12.2,-10.4,-7.95,-5.6):
        top=rp.z(u,-4.45)-.16
        m.box(u-.07,u+.07,-4.52,-4.38,PZ,top-.18,'wood',TR,'d')
    m.box(-14.38,-5.37,-4.55,-4.35,rp.z(0,-4.55)-.38,rp.z(0,-4.55)-.165,'wood',TR,'')
    if lod:
        for i in range(6):m.box(-24.2+1.85*i,-23.0+1.85*i,-6.7,-5.55,-.3,1.3,'paint',BUSH,'d')
        return
    for a,c in (((-14.08,-4.45),(-12.27,-4.45)),((-10.33,-4.45),(-8.02,-4.45)),((-7.88,-4.45),(-5.67,-4.45))):balustrade(m,a,c,PZ,.82,TR,.17)
    m.box(-12.15,-10.45,-5.0,-4.6,-.5,.16,'concrete','#a5a197','d')
    # ---- clipped bushes along the south wall
    for i in range(6):
        u=-23.6+1.85*i;v=-6.12;h=1.32+.08*math.sin(i*2.3);r=.62+.05*math.cos(i*1.7);c=shade(BUSH,.92+.14*((i*7)%3)/2);z=g(u,v)
        rr=random.Random(i*7+3);n=11                                      # clipped, but not turned on a lathe: rings with uneven radii
        R=[[(u+r*k*(.9+.2*rr.random())*math.cos(j*2*math.pi/n),v+r*k*.9*(.9+.2*rr.random())*math.sin(j*2*math.pi/n),z+h*t+(rr.random()-.5)*.07) for j in range(n)]
           for t,k in ((-.15,.78),(.22,1.),(.52,1.02),(.78,.86),(.95,.55))]
        for lo,hi in zip(R,R[1:]):
            for j in range(n):
                e=(j+1)%n;col=shade(c,.84+.32*rr.random());m.poly([lo[j],lo[e],hi[e]],'paint',col);m.poly([lo[j],hi[e],hi[j]],'paint',shade(col,1.07))
        top=(u,v,z+h+.04)
        for j in range(n):m.poly([R[-1][j],R[-1][(j+1)%n],top],'paint',shade(c,1.05+.15*rr.random()))
    # ---- ridges, gutters, vents
    for u0,u1,v,zz,k,c in ((-24.42,-20.13,-1.25,8.97,.665,RA),(-19.37,-14.28,-1.25,8.97,.665,RA),(-14.37,-10.43,-.12,7.87,.63,RB_),(-9.67,-5.22,-.12,7.87,.63,RB_),
                           (-5.42,-.05,.1,5.57,.63,RA),(-.17,9.87,.6,7.62,.72,RB_)):
        ridgecap(m,u0,u1,v,zz,k,shade(c,.86),.2)
    for u0,u1,v,out,bd in ((-24.4,-14.3,-5.5,-1,ra),(-24.4,-14.3,3.0,1,ra),(-14.3,-5.25,2.8,1,rb),(-5.3,-.25,3.5,1,rc),(-.15,9.85,-4.45,-1,rd),(-.15,9.85,5.6,1,rd),
                           (-14.3,-5.4,-4.75,-1,rp)):
        gutter(m,u0,u1,v,bd.z((u0+u1)/2,v)-.05,out,'#d4d3cb',.1,.11)
    vents(m,B,[(-16.8,-3.0),(-7.6,1.2),(6.5,-1.6)],.35,.055)

draw.angle=A
build=turned(draw)
