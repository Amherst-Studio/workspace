"""Communication Disorders building of the university, North Pleasant Street, Amherst (toa-10321): two brick blocks of 1965 joined by a stair tower.

READ (text only): the newer map gives the name and shows the same outline; the university's list of buildings of April 2026 still has it, so it
 stands. The department and its clinic for speech, language and hearing are in it. No page describes its outside.
MEASURED (2015 public laser scan): south block with its ridge at 10.72 m, slope .246, eaves 9.0 m; north block with its ridge at 7.85 m, slope .248, eaves 5.9 m;
 the flat tower between them, 12.0 m; the low roof east of the tower, 3.3 m, which runs on a metre past the outline; a small saddle behind
 the tower, 10.6 m; the landing in the west corner, .95 m; trees hid the north third of the north block, there the slopes measured further south were kept.
MEASURED (record): the outline, built 1965, three storeys.
INFERRED: three floors in the south block and two in the north block, 3.0 m each; main entrance under the low roof on the east, second one on the west
 landing at half a storey, which is where a stair tower has its door; bays of 3.7 m; corridors along the ridges, so doors in the end walls.
INVENTED: brick, concrete bands, the coloured panels under the windows, all window and door shapes, colours, blinds, lamps, louvres, steps and rails,
 downspouts, vents. No sign.
SEAT: the model keeps the heights of the scan; the game ground is .19 m lower.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_gateways import *

NAME='cloud_gateways_speech_clinic';IDS=['toa-10321'];A=20.5;SEAT={'toa-10321':-.19}
BRK='#a0674d';BK2='#85523d';BK3='#6f4536';CON='#c3bdae';PAN='#5e7783';PA2='#7f929a';FR='#8f9696';RF='#5c5b59';TR='#d9d6ca';LF='#4b5a5f'
GL=('#33434a','#8d938f','#3b4f57','#2d3d45','#a3a59c');F=(.15,3.15,6.15)

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,-.19);H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.24)
    so=Body((-9.95,13.3,-13.9,.42),[(0,.244,12.32),(0,-.248,9.09)],**H);no=Body((-10.38,5.15,3.4,17.05),[(.249,0,8.52),(-.247,0,7.18)],**H)
    sad=Body((-6.81,4.2,-6.3,-.6),[W_(-1.1,10.62,.12),E_(-1.1,10.62,.12)],**H)
    Z=tile(R,[('tower',(-6.81,3.1,-.6,4.7),11.62,dict(par=.4,copeslot='concrete')),('entry',(3.1,5.5,.17,4.7),3.08,dict(par=.22,copeslot='concrete')),
              ('south',(-9.62,13.0,-13.55,.17),0,dict(bodies=[so,sad])),('north',(-10.05,4.81,3.6,16.75),0,dict(bodies=[no]))],('eave',0,dict(open=True,bodies=[no,so])))
    US=[-9.62+22.62/6*(i+.5) for i in range(6)];VN_=[4.9+11.85/4*(i+.5) for i in range(4)]
    def unit_(x,f,i=0,w=2.5,h=1.55,pan=PAN):
        """Aluminium window with a coloured panel under it: the panel is drawn in dress()."""
        return shop(x,w,f+.85,f+.85+h,1 if w<2 else 2,0,FR,glass=GL[i%5],sill=False,depth=.16,pan=pan)
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];nn=nb['name'] if nb else None;o=[];out=nn in(None,'eave')
        dr=lambda x,f=F[0],w=1.0,glass=False,**k:door(x,f,w,2.15,LF,FR,glass,**k)
        if n=='south':
            if s=='S':o=[unit_(X(u),f,i*3+j) for i,u in enumerate(US) for j,f in enumerate(F)]
            elif s in 'EW' and L>9:
                o=[unit_(X(v),f,j+int(-v),2.2) for v in (-10.6,-2.9) for j,f in enumerate(F)]+[shop(X(-6.7),1.1,f+.3,f+2.4,0,1,FR,depth=.16,pan=None) for f in F[1:]]+[dr(X(-6.7))]
            elif s=='N' and nn!='tower':
                for i,u in enumerate((7.35,11.1) if p0[0]>5 else (-8.3,)):
                    if .2<X(u)<L-.2:o+=[unit_(X(u),f,i+j*2,2.4 if u>0 else 1.5) for j,f in enumerate(F)]
                if nn=='entry' or L>8:o+=[unit_(X(4.3),f,2+j,1.5) for j,f in enumerate(F) if j and .9<X(4.3)<L-.9]
        elif n=='north':
            if s=='W':o=[unit_(X(v),f,i+j,2.1) for i,v in enumerate(VN_) for j,f in enumerate(F[:2])]
            elif s=='E':o=[unit_(X(v),f,i+2*j,2.1) for i,v in enumerate(VN_) for j,f in enumerate(F[:2]) if 1.1<X(v)<L-1.1 and (v>6.4)]
            elif s=='N' and L>9:o=[unit_(X(u),f,i+j,2.2) for i,u in enumerate((-7.7,2.5)) for j,f in enumerate(F[:2])]+[shop(X(-2.6),1.1,F[1]+.3,F[1]+2.4,0,1,FR,pan=None),dr(X(-2.6))]
            elif s=='S' and L>1.5:o=[unit_(L/2,f,2*j,1.1) for j,f in enumerate(F[:2])]
        elif n=='tower':
            if s=='W' and out:o=[dr(X(1.9),.97,1.1,True,nostep=True),shop(X(1.9),1.3,3.9,8.6,0,4,FR,pan=None)]
            elif s=='W':o=[]
            elif s=='E' and L>2:o=[shop(X(2.4),1.4,3.9,8.6,1,4,FR,pan=None)]
            elif s=='N':o=[shop(X(u),1.2,9.3,10.6,0,0,FR,pan=None) for u in (-3.9,.2)]
        elif n=='entry':
            if s=='E':o=[W(X(2.4),1.9,F[0],F[0]+2.35,door=True,frame=FR,leaf=LF,depth=.2,sill=False,head=None)]+[shop(X(2.4)+t,.75,F[0]+.05,F[0]+2.35,0,1,FR,pan=None) for t in (-1.45,1.45)]
            elif s=='N':o=[]
        o=[w for w in o if w['x0']>.15 and w['x1']<L-.15]
        def dress(f,L,o):
            if lod:return
            for w in o:
                if w.get('pan'):
                    x0,x1,z0=w['x0'],w['x1'],w['z0'];bx(f,x0,x1,0,.03,z0-.72,z0-.03,w['pan'] if w['z0']<5.5 else PA2,'metal_panel','b')
                    bx(f,x0-.06,x1+.06,0,.09,z0-.03,z0+.04,CON,'concrete','b');bx(f,x0-.1,x0,0,.07,z0-.72,w['z1'],BK2,'brick','b');bx(f,x1,x1+.1,0,.07,z0-.72,w['z1'],BK2,'brick','b')
            top=min(at(f.top,.05),at(f.top,L-.05,False));lo=max(at(f.low,.05),at(f.low,L-.05,False))
            if n in('south','north'):
                for h in F[1:3]:
                    if lo<h-.4 and h<top-.8:band(f,o,h-.2,h,CON,.045,'concrete')
                if out and s in 'SWE' and L>7:
                    for x in ((X(US[1])+X(US[2]))/2,(X(US[4])+X(US[5]))/2) if s=='S' else (.5,L-.5) if n=='north' else ():
                        if .3<x<L-.3:spout(f,x,top-.35,TR)
                if s in 'EW' and n=='south' and L>9:louvre(f,X(-6.7),1.2,9.35,10.05);lamp(f,X(-6.7)+.95,F[0]+1.95)
                if s=='N' and L>9:louvre(f,X(-2.6),1.0,6.35,7.0);lamp(f,X(-2.6)+.95,F[0]+1.95)
                if s=='N' and n=='south' and p0[0]>9:meter(f,X(9.25),n=2);gas(f,X(9.25)-.75)
                if s=='S':[grille(f,(X(US[i])+X(US[i+1]))/2,.55) for i in (0,2,4)]
            elif n=='tower':
                for x in (.22,L-.22):
                    if L>3:bx(f,x-.2,x+.2,0,.07,max(at(f.low,x),-.6),11.75,BK2,'brick','bdu')
                if L>3:
                    band(f,o,8.95,9.15,CON,.04,'concrete')
                    if s in 'EW':louvre(f,L/2,1.2,9.7,10.9)
            elif n=='entry' and s=='E':pass
        return dict(color=BRK,slot='brick',ops=o,base=(F[0]-.02,'concrete','#a29d91'),extra=dress)
    B=stand(m,Z,lod,-1.6,look,cope=CON,g=g)
    m.box(5.52,6.75,.55,4.35,3.02,3.28,'concrete',CON,'')                     # canopy and its posts
    if lod:return
    for v in (.75,4.15):m.tube((6.55,v,-.4),(6.55,v,3.02),.07,n=8,slot='metal',color='#6c7272')
    m.box(5.5,6.9,.4,4.5,-.6,F[0]-.02,'concrete','#a9a498','dl')
    m.box(-9.62,-6.81,.17,3.6,-1.6,.95,'concrete','#a9a498','dr')              # landing in the west corner with its steps
    zg=g(-10.6,1.9);k=math.ceil((.95-zg)/.17)
    for i in range(k-1):m.box(-9.62-(i+1)*.3,-9.62-i*.3,.9,2.9,-1.6,.95-(i+1)*(.95-zg)/k,'concrete','#b1ac9f' if i%2 else '#a59f92','dr')
    D=9.62+(k-1)*.3
    for v in (1.0,2.8):
        m.tube((-9.62,v,1.87),(-D,v,zg+1.05),.03,n=5,slot='metal',color=IRON,caps=False)
        for u,z in ((-9.6,.95),(-D+.1,zg+.1)):m.tube((u,v,z-.1),(u,v,z+.94),.026,n=5,slot='metal',color=IRON,caps=False)
    balustrade(m,(-9.55,2.85),(-9.55,3.55),.95,.95,IRON,.14,'metal');balustrade(m,(-9.55,.25),(-9.55,.95),.95,.95,IRON,.14,'metal')
    face(m,(-6.81,3.6),(-6.81,.17),lambda f,L:lamp(f,.6,2.6))
    unit(m,-1.8,2.2,11.62,2.2,1.6,1.0);hatch(m,-5.4,1.2,11.62);fan(m,1.8,3.2,11.62);pipes(m,((1.6,.5),(2.2,1.0)),11.62)
    ridgecap(m,-9.93,13.28,-6.565,10.72,.246,shade(RF,.88))
    vents(m,B,((-7.2,-3.4),(4.8,-9.6),(9.8,-4.0),(-5.6,8.2),(.8,12.4)),.45)
draw.angle=A
build=turned(draw)
