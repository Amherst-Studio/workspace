"""Old house with crossing gables south of Route 9 in Hadley center, with its rear additions (ma-110198_899734).

FOUND: nothing that shows this building from the ground. The record says single family, "Conventional", 1910, two storeys, 425 m2.
 Only the public aerial pictures (MassGIS 2025) were used: roof shapes and tones, the porch roof, the fenced yard.
MEASURED (public laser scan): tall part with a steep hip roof (slope .93, eaves about 7.3 m) crossed by gables to the south, north and east
 (ridges 9.6 to 9.8 m, peak 11.05 m); east porch roof 4 to 4.5 m; middle gable (ridge 7.55 m) with a shallower catslide to the south; two low rear roofs
 4.0 to 4.45 m; flat roof 3.0 m; a narrow lean-to 2.1 to 2.6 m at the west; a long wing at the south-west, gable ridge 6.33 m, slope .375.
INFERRED: floor heights, two full storeys and an attic in the tall part, the wing as a barn or workshop with its big doors on the west.
INVENTED: every wall, window, door and colour; porch posts, rails and steps; shutters, lamps, meters, vents, downpipes. No chimney (the scan shows none).
SEAT: 0, the ground beside the house end is within .2 m of the model's floor; it falls about 1 m to the west.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_route9_west_common import *

NAME='cloud_hadley_route9_west_house_1910';IDS=['ma-110198_899734'];A=11.0;SEAT={'ma-110198_899734':0.}
CRM='#d6d2c0';TR='#e9e7de';BCK='#aeab9d';BRN='#a29d90';RF='#7d7d79';FLT='#4a4b4c';SHU='#3f5347';STN='#7d756b';CON='#908c84';DECK='#8a857a'
GL=('#2e3b41','#46545a','#303a3c','#29333a','#6d7168')
P1=.55;P2=3.5                                   # floors of the house

def unit(f,x):
    """Heat pump on a concrete pad."""
    z=f.g(x,.8);bx(f,x-.5,x+.5,.2,1.05,z-.4,z+.07,'#9d9a92','concrete','b');bx(f,x-.4,x+.4,.3,.95,z+.071,z+.85,'#a9aca8','metal_panel','d')
    f.tube((x,-.625,z+.85),(x,-.625,z+.91),.27,n=10,slot='metal',color='#5f6362')

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,0.)
    H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.2);F=dict(slot='roof_membrane',color=FLT,trim='#b9b7ae',thick=.18)
    hp=Body((6.7,16.9,-.45,8.6),[(.93,0,.75),(-.9,0,22.0),(0,.96,7.81),(0,-.93,15.4),(0,0,11.05)],**H)
    sg=Body((6.75,12.35,-1.95,3.6),[(.93,0,.9),(-.93,0,18.3)],**H)
    ng=Body((6.9,11.95,4.4,8.62),[(.93,0,.91),(-.93,0,18.39)],**H)
    eg=Body((11.4,17.0,-.65,4.85),[(0,.96,7.78),(0,-.96,11.82)],**H)
    mid=Body((2.7,9.0,-1.95,8.6),[(0,.775,3.93),(0,-.78,11.24)],**H)
    cat=Body((2.7,7.0,-2.65,3.0),[(0,.52,4.5)],**H)
    por=Body((16.6,18.75,-.15,8.55),[(-.2,0,7.8)],**H)
    a2=Body((.44,2.75,.96,8.55),[(0,.33,2.93),(0,-.33,5.97)],**H)
    a1=Body((-3.7,.56,3.36,8.55),[(0,.25,2.9),(0,-.3,5.9)],**H)
    sw=Body((-14.2,3.6,-10.25,-2.9),[(.377,0,8.15),(-.374,0,4.55)],**H)
    lean=Body((-15.1,-10.66,-3.2,5.0),[(.134,0,4.1)],**H)
    flt=Body((-10.74,3.36,-3.0,5.0),[(0,.013,2.92)],**F)
    Z=[('tall',(7.0,16.6,.11,8.29),0,dict(bodies=[hp,sg,ng,eg,mid])),('ell',(7.0,12.04,-1.61,.11),0,dict(bodies=[sg,hp])),
       ('mid',(2.75,7.0,-1.61,8.29),0,dict(bodies=[mid,cat])),('porch',(16.6,18.4,.11,8.29),0,dict(open=True,bodies=[por])),
       ('a2',(.5,2.75,1.0,8.29),0,dict(bodies=[a2])),('a1',(-3.45,.5,3.4,8.29),0,dict(bodies=[a1])),
       ('sw',(-13.89,3.35,-10.03,-3.0),0,dict(bodies=[sw])),('lean',(-14.8,-10.7,-3.0,4.83),0,dict(bodies=[lean]))]
    ZZ=tile(R,Z,('flat',0,dict(bodies=[flt])))
    HOUSE=('tall','ell','mid')

    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];o=[]
        def win(t,w,z0,z1,v=1,h=1,**kw):
            x=X(t)
            if x-w/2>.22 and x+w/2<L-.22:o.append(shop(x,w,z0,z1,v,h,TR,glass=GL[int(abs(t*3+z0))%5],depth=.13,**kw))
        def dr(t,z0,w=1.0,glass=False,leaf='#5d3a32',**kw):
            x=X(t)
            if x-w/2>.14 and x+w/2<L-.14:o.append(door(x,z0,w,2.12,leaf,TR,glass,**kw))
        def sill(t,w,u=None):
            """Highest ground under a door of a west wall, so that its foot is not buried."""
            return max(g(u,t-w/2),g(u,t),g(u,t+w/2))+.03
        def sill_s(t):return max(g(t-.7,-10.03),g(t,-10.03),g(t+.7,-10.03))+.03
        def big(t,w,z0,h):
            x=X(t)
            if x-w/2>.2 and x+w/2<L-.2:o.append(roll(x,w,z0,z0+h,'#c9c6bb',case=TR))
        W1=(P1+.72,P1+2.3);W2=(P2+.72,P2+2.2)
        col=CRM if n in HOUSE else BRN if n=='sw' else BCK
        base=(P1-.06,'stone',STN) if n in HOUSE else (g(*p0)+.45 if n=='sw' else .2,'concrete',CON)
        if n=='tall':
            if s=='E':
                dr(2.15,P1,1.05,nostep=True)
                for t in (4.55,6.8):win(t,1.0,*W1)
                for t in (1.9,4.4,6.8):win(t,.95,4.72,6.2)
                win(1.7,.6,7.55,8.55,0,1);win(2.5,.6,7.55,8.55,0,1)
            elif s=='N':
                for t in (8.6,11.1,13.6,15.4):win(t,.95,*W1);win(t,.95,*W2)
                win(9.4,.8,7.4,8.4,0,1)
            elif s=='S':
                for t in (13.3,15.3):win(t,.95,*W1);win(t,.95,*W2)
        elif n=='ell':
            if s=='S':
                for t in (8.35,10.7):win(t,.95,*W1);win(t,.95,*W2)
                win(9.45,.75,7.4,8.45,0,1)
            elif s=='E':win(-.75,.7,*W1);win(-.75,.7,*W2)
        elif n=='mid':
            if s=='S':dr(4.45,P1-.2,.95,True,'#6b6f66',nostep=True);win(6.0,1.0,*W1)
            elif s=='N':
                win(3.9,.9,*W1);win(5.8,.9,*W1);win(4.85,.8,3.45,4.35,1,0)
            elif s=='W' and L>2:win(3.9,.8,5.0,6.1,0,1);win(5.5,.8,5.0,6.1,0,1)
        elif n=='a1':
            if s=='N':dr(-2.3,.05,.95,True,'#6b6f66');win(-.75,.85,1.0,2.25)
            elif s=='W' and L>2:win(6.4,.9,1.0,2.25)
        elif n=='a2':
            if s=='N':win(1.65,.9,1.0,2.25)
        elif n=='flat':
            if s=='N':
                dr(-4.9,.02,.95,True,'#6b6f66')
                for t in (-9.2,-7.2):win(t,1.0,.95,2.2,1,0)
        elif n=='lean':
            if s=='W':
                dr(-1.55,sill(-1.55,1.0,-14.8),.95,leaf='#6e6f66')
                win(1.2,1.1,.35,1.45,1,0);win(3.3,1.1,.35,1.45,1,0)
            elif s=='N':win(-12.8,1.0,.55,1.6,1,0)
        elif n=='sw':
            if s=='W':
                big(-7.9,3.0,sill(-7.9,3.0,-13.89),2.6)
                dr(-4.6,sill(-4.6,1.0,-13.89),.95,True,'#6e6f66')
            elif s=='S':
                for t in (-11.2,-8.2,-1.4,1.3):win(t,1.0,.55,1.95)
                dr(-5.5,sill_s(-5.5),1.3,leaf='#5b4a3c');win(-5.55,.85,3.6,4.8);win(-3.9,.85,3.6,4.8)
            elif s=='E' and L>2:
                dr(-4.4,sill(-4.4,1.0,3.35),.95,True,'#6b6f66')
                for t in (-8.4,-6.4):win(t,1.0,.85,2.3)
            elif s=='N':win(-4.75,.8,3.95,5.0,0,1)
        def dress(f,L,o):
            if L<.45 or lod:return
            has=lambda t,r=.55:r<X(t)<L-r                 # a wall can be drawn in several runs
            for w in o:
                if w.get('roll'):continue
                casing(f,w,TR,.09,.035)
            top=min(at(f.top,.06),at(f.top,L-.06,False))
            gr=nb is None or nb['o'].get('open')
            x0,x1=None if f.seam[0] else .2,None if f.seam[1] else L-.2
            if gr and nb is None:splash(f,o,base[2],base[1],.12,.014)
            corner_boards(f,(base[0] if gr else at(f.low,L/2)),top-.05,TR,.15,.035)
            if n in HOUSE:
                if gr:band(f,o,P1-.06,P1+.1,TR,.045,'wood',x0=x0,x1=x1)
                if n!='mid' and top>7.0:
                    band(f,o,6.92,7.14,TR,.035,'wood',x0=x0,x1=x1)          # frieze under the hip eaves
                if n in('tall','ell') and s in 'SE':shutters(f,[w for w in o if not w.get('door') and w['z0']<7 and w['x1']-w['x0']>.8],SHU)
            if n=='tall' and s=='E':
                if has(2.6):
                    lamp(f,X(2.15)+.85,P1+1.85)
                    bx(f,X(2.15)+.78,X(2.15)+1.08,0,.07,P1+.95,P1+1.3,'#3c3f42','metal','b')            # letter box
            if n=='tall' and s=='N':
                for x in (.25,L-.25):spout(f,x,6.8,TR)
                for t in (9.9,14.6):streaks(f,X(t)-.4,X(t)+.4,P1+.6,col,'clapboard',int(t),2)
                if has(12.35):meter(f,X(12.35),n=2)
                if has(7.5):gas(f,X(7.5))
            if n=='tall' and s=='S' and has(14.3):spout(f,L-.25,6.8,TR);unit(f,X(14.3))
            if n=='ell' and s=='S':spout(f,.25,6.8,TR)
            if n=='mid' and s=='N':
                if has(6.3,.2):hood(f,X(6.7),2.0)
                if has(3.0,.2):spout(f,X(3.0),4.4,TR)
            if n=='mid' and s=='S' and has(3.75,.2):lamp(f,X(3.75),2.35)
            if n=='a1' and s=='N':lamp(f,X(-2.3)+.8,2.2);streaks(f,X(-.75)-.4,X(-.75)+.4,.92,col,'clapboard',5,2)
            if n=='flat' and s=='N':
                if has(-5.2):lamp(f,X(-4.9)-.85,2.3)
                if has(-6.4):meter(f,X(-6.0),n=3)
                if has(-10.0):unit(f,X(-10.0))
                if has(-3.8,.2):spout(f,X(-3.8),2.75,TR)
                streaks(f,X(-9.2)-.4,X(-9.2)+.4,.87,col,'clapboard',8,2)
            if n=='lean' and s=='W':
                pack(f,X(-.35),1.55)
                for x in (.2,L-.2):spout(f,x,1.85,TR)
            if n=='sw':
                if s=='W':
                    pack(f,X(-7.9),g(-13.89,-7.9)+3.05);spout(f,L-.25,2.6,TR)
                    for t in (-9.65,-6.15):bollard(f,X(t),.35)
                if s=='S':
                    spout(f,.25,2.7,TR);spout(f,L-.25,3.0,TR);louvre(f,X(-4.75),.6,5.25,5.75)
                    band(f,o,2.98,3.14,TR,.04,'wood',x0=.2,x1=L-.2)
                    if has(-5.5,.2):lamp(f,X(-5.5)+1.0,sill_s(-5.5)+2.25)
                    for t in (-11.2,1.3):streaks(f,X(t)-.45,X(t)+.45,.47,col,'clapboard',int(t+30),3)
                if s=='E' and L>2:lamp(f,X(-4.4)+.8,g(3.35,-4.4)+2.3)
        return dict(color=col,slot='clapboard',ops=o,base=base,extra=dress)
    B=stand(m,ZZ,lod,-1.3,look,cope=TR,g=g)

    # ---- east porch (the front): deck, posts, rails and steps down to the side street
    floor(m,(16.61,18.4,.13,8.27),P1-.03,-.6,DECK,'wood',STN if lod else '#77736a')
    pv=(.33,3.2,5.6,8.07)
    for v in pv:column(m,18.22,v,P1-.03,por.z(18.22,v)-.2,.09,TR,8,not lod)
    if not lod:
        m.box(18.13,18.31,.2,8.2,3.72,3.98,'wood',TR,'')                       # beam
        for u0 in (.13,8.0):m.box(16.61,18.13,u0+.08,u0+.2,3.72,3.98,'wood',TR,'')
        rail(m,(18.25,3.3),(18.25,5.5),P1-.03,.9,TR,.2,2.6,(0,0));rail(m,(18.25,5.7),(18.25,7.97),P1-.03,.9,TR,.2,2.6,(0,0))
        rail(m,(18.15,8.17),(16.66,8.17),P1-.03,.9,TR,.2,2.0,(0,0));rail(m,(16.66,.23),(18.15,.23),P1-.03,.9,TR,.2,2.0,(0,0))
        flight(m,(18.4,1.05),(18.4,2.95),P1-.03,g(18.9,2.0)-.02,color='#a39d90',slot='wood')
        for v in [.5+i*.45 for i in range(17)]:                                # lattice boards of the skirt
            if not .95<v<3.05:m.box(18.401,18.425,v-.04,v+.04,.0,P1-.1,'wood','#c9c6ba','d')
        m.box(16.65,17.15,1.6,2.7,P1-.029,P1-.008,'paint','#4a473f','d')
    # ---- south porch under the catslide, towards the yard
    floor(m,(3.36,7.0,-2.6,-1.62),.33,-.7,DECK,'wood','#77736a')
    for u in (3.55,5.3,6.85):column(m,u,-2.48,.33,cat.z(u,-2.48)-.19,.07,TR,8,not lod)
    if not lod:
        m.box(3.47,6.93,-2.57,-2.39,2.78,2.97,'wood',TR,'')
        rail(m,(5.38,-2.48),(6.78,-2.48),.33,.9,TR,.2,2.0,(0,0))
        flight(m,(3.75,-2.6),(5.0,-2.6),.33,g(4.4,-3.0)-.02,color='#a39d90',slot='wood',rail=None)
    # ---- the concrete apron before the big door
    if not lod:
        z=g(-13.89,-7.9);m.box(-15.2,-13.9,-9.6,-6.2,z-.5,z+.02,'concrete','#a09b90','d')
    if lod:return
    # ---- roofs: ridge caps, gutters, vents
    cap=shade(RF,.88)
    m.box(-4.84,-4.66,-10.27,-2.93,6.31,6.385,'roof_asphalt',cap,'d')
    m.box(2.7,6.72,4.6,4.8,7.53,7.605,'roof_asphalt',cap,'d')
    m.box(9.26,9.44,-1.95,.6,9.57,9.645,'roof_asphalt',cap,'d');m.box(14.0,17.0,2.01,2.19,9.77,9.845,'roof_asphalt',cap,'d')
    for u,v0,v1,z in ((-14.23,-10.2,-2.95,2.78),(3.63,-10.2,-2.95,3.18),(-15.13,-3.15,4.95,2.0),(18.79,-.1,8.5,3.97)):
        m.box(u-.05,u+.05,v0,v1,z-.1,z+.02,'metal',TR,'')
    vents(m,B,[(-8.0,1.2),(-6.5,1.2),(-1.5,-.6)],.4,.08,'#c8c8c2')
    vents(m,B,[(-2.0,-6.5),(4.4,5.6)],.4,.06)
    m.box(-5.7,-4.7,.3,1.2,2.8,3.3,'metal_panel','#a9aca8','d')

draw.angle=A
build=turned(draw)
