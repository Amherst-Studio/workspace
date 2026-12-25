"""Brett House, UMass Amherst, toa-10735: a residence hall of the Central group on a slope.

READ (text only, campus history pages): built 1962 to 1963, architect Louis Warren Ross; plainer than the older halls beside it, with quiet Art
 Deco details; brick; it leaves the symmetry of the group. An open map counts four storeys. Still standing under this name.
MEASURED (2015 public laser scan): the long slab at 11.4 m with its roof edge at 11.95 m standing .35 m out; the north end and the
 south-east wing at 8.75 m (edge 9.35 m); the chimney (13.7 to 14.35 m); two roof houses (12.35 and 12.62 m); the ground, 3.2 m lower on the west
 side, so a fifth storey shows there.
MEASURED (record): the outline, the shallow bays on both long sides, two flights of steps on the south-east wing.
INFERRED: storeys of 2.75 m; student rooms behind even rows of windows; doors at the recorded steps and in the middle of both bays; the
 height of the bays (9.6 and 10 m) from single points on their edges.
INVENTED: window sizes, the darker brick between them, stone bands, the ribbed stone round the doors and in the bays, canopies, lamps, rails,
 downspouts, vents, benches, bicycle racks, colours. No photograph was seen.
SEAT: the model keeps the heights of the scan; the ground file (raised 0) reads 2.02 m higher, so the seat is 2.02.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_2 import *

NAME='cloud_umass_2_brett';IDS=['toa-10735'];A=6.28;SEAT={'toa-10735':2.02}
G={0:[-0.28,1.03,1.73],1:[1.73,1.69,1.73,1.89,1.98],2:[1.98,1.76,0.4],3:[0.4,1.39,1.71],4:[1.71,1.86],5:[1.86,1.94,2.01],6:[2.01,1.88],7:[1.88,1.87,1.98,2.1],8:[2.1,1.96],9:[1.96,2.06],10:[2.06,1.51,-0.24],11:[-0.24,-0.78,-0.72,-0.75,-0.72],12:[-0.72,-0.9],13:[-0.9,-0.84],14:[-0.84,-0.95],15:[-0.95,-0.88,-0.85],16:[-0.85,-0.75],17:[-0.75,-0.78],18:[-0.78,-0.66],19:[-0.66,-0.96,-0.97,-1.22,-1.35],20:[-1.35,-0.72,-0.48],21:[-0.48,-0.55,-0.28]}
BRICK='#9a5a46';BRICK2='#7c463a';STN='#cfc8b7';STN2='#b9b2a1';FR='#c9cbc6';GL=('#2f3f47','#374a53','#2a3840');LEAF='#5a4632'
R=[(4.04,-33.43),(15.89,-33.43),(15.89,-10.88),(2.2,-10.88),(2.2,3.1),(3.16,3.1),(3.16,14.53),(2.2,14.53),(2.2,32.29),(1.46,32.29),(1.46,39.51),(-9.31,39.51),(-9.31,32.29),(-9.6,32.29),(-9.6,18.55),(-9.95,18.55),(-9.95,14.9),(-10.25,14.9),(-10.25,2.7),(-9.95,2.7),(-9.95,-1.1),(-9.6,-1.1),(-9.6,-22.39),(4.04,-22.39)]
MAIN=[(-9.6,-22.39),(4.04,-22.39),(4.04,-16.85),(2.2,-16.85),(2.2,32.29),(-9.6,32.29)]
F0,FH=.4,2.75

def ribs_(f,x,w,z0,z1,d=.14,step=.3):
    """Ribbed stone panel."""
    bx(f,x-w/2,x+w/2,0,d*.5,z0,z1,STN2,'stone','b')
    for t in bays(w,max(1,round(w/step))):bx(f,x-w/2+t-step*.3,x-w/2+t+step*.3,d*.5,d,z0,z1,STN,'stone','bdu')

def draw(m,b,lod,pieces):
    g=slope(uv(b['ring'],A),G,2.02)
    Z=tile(R,[('m',MAIN,11.4,dict(top=.5)),('n',(-9.31,1.46,32.29,39.51),8.72,dict(top=.58)),('e',(2.2,3.16,3.1,14.53),9.5,dict(top=.1)),('w',(-10.25,-9.6,-1.1,18.55),9.9,dict(top=.1))],('s',8.75,dict(top=.55)))
    win=lambda x,w,z0,z1,k=0,**o:W(x,w,z0,z1,bars=(2 if w>1.5 else 1,0),head=None,frame=FR,glass=GL[k%3],depth=.18,**o)
    def look(z,nb,L,s,p0,p1,low):
        n=z['name'];ga=along(g,p0,p1);base=nb['deck']+.35 if nb is not None else -9;o=[];strips=[];ex=[];top=z['deck'];nf=4 if top>9.4 else 3
        if L<1.3:return dict(color=BRICK2 if n in 'we' else BRICK)
        bay=n in 'we';X=bays(L,max(1,round(L/(3.45 if not bay else 2.85))),.35);ww=1.9 if L/len(X)>2.9 else 1.6
        if n=='n' and s in 'EW':ww=1.6
        doors=[]
        def door(x,z0,kind):doors.append((x,z0,kind))
        if n=='s' and s=='S':door(10.05-4.04,F0,'big')
        if n=='s' and s=='E':door(33.43-16.6,F0,'big')
        if n=='e' and s=='E':door(L/2,.42,'bay')
        if n=='w' and s=='W' and L>8:door(L/2,-2.75,'bay')
        if n=='n' and s=='N':door(L-1.9,max(ga(L-1.9)+.05,-2.3),'side')
        if doors and doors[0][2]=='big':x=doors[0][0];doors[0]=(min(X,key=lambda t:abs(t-x)),*doors[0][1:])      # centred in its bay
        for fl in range(-1,nf):
            z0=F0+FH*fl+.92;z1=z0+1.5
            if bay:z0-=.35;z1+=.1
            if z0<base:continue
            for k,x in enumerate(X):
                if any(abs(x-d[0])<ww/2+1.0 and z0<d[1]+2.7 and z1>d[1] for d in doors):continue
                hi=max(z0,ga(x)+.35) if nb is None else z0
                if z1-hi>.55 and x-ww/2>.1 and x+ww/2<L-.1:o.append(win(x,ww,hi,z1,k+fl+3))
        wins=list(o)
        for x,z0,kind in doors:o.append(W(x,1.9 if kind!='side' else 1.1,z0,z0+2.35,door=True,head=None,frame=FR,leaf=LEAF if kind!='side' else '#5b5f60',depth=.45))
        def e(f,L):
            if nb is None or n=='m':belt(f,L,[],top-.32,top-.05,.07,STN,'stone')
            for i,x in enumerate(X):                              # darker brick between the windows of one row above another
                col=sorted([w for w in wins if abs((w['x0']+w['x1'])/2-x)<.02],key=lambda w:w['z0'])
                for a,c in zip(col,col[1:]):
                    if c['z0']-a['z1']<1.8:q(f,a['x0'],a['x1'],a['z1']+.0,c['z0']-.13,.014,BRICK2 if not bay else STN2,'brick' if not bay else 'stone')
                if bay and i<len(X)-1 and nb is None:
                    t=(x+X[i+1])/2;zb=3.4 if doors and abs(t-L/2)<2.2 else max(ga(t)+.1,-3.2);ribs_(f,t,.6,zb,top-.4)
            if nb is None and not bay:
                belt(f,L,o,F0-.24,F0-.04,.05,STN,'stone')
                if L>9:
                    for t in ((X[0]+X[1])/2,(X[-1]+X[-2])/2):
                        if not any(abs(t-d[0])<1.7 for d in doors):spout(f,t,ga(t)+.1,top-.35,'#7c8784')
            for x,z0,kind in doors:
                zg=min(ga(x),z0-.04)
                if kind=='side':landing(f,x,1.7,z0-.02,zg,1.1,STN2);lamp(f,x+.85,z0+1.9);bx(f,x-.9,x+.9,0,1.0,z0+2.6,z0+2.72,STN,'concrete','b');continue
                h=z0+2.35
                for e_ in (-1,1):ribs_(f,x+e_*1.4,.8,z0,h+.45,.2,.26)
                bx(f,x-1.0,x+1.0,0,.1,h+.02,h+.45,STN2,'stone','b');bx(f,x-2.1,x+2.1,0,1.5,h+.45,h+.68,STN,'concrete','b');bx(f,x-2.1,x+2.1,1.5,1.53,h+.5,h+.63,'#6c7472','metal','b')
                landing(f,x,3.8 if kind=='bay' else 3.0,z0-.02,zg,1.75,STN2,kind=='big' and z0-zg>.35)
                for e_ in (-1,1):lamp(f,x+e_*1.98,z0+1.7)
                if kind=='bay':bench(f,x+3.3,.45,ga(x+3.3));bin_(f,x-2.7,.6,ga(x-2.7))
        return dict(color=BRICK2 if bay else BRICK,ops=o,extra=e if not lod else None)
    mass(m,Z,lod,-4.2,look,deckcol='#8d8c87',cope='#8b9290',copeslot='metal',back=BRICK2)
    # ---- roof edges standing out
    cornice(m,MAIN,11.62,11.86,.33,'#c6c2b4','concrete')
    N=[(-9.31,32.29),(1.46,32.29),(1.46,39.51),(-9.31,39.51)];cornice(m,N,9.0,9.24,.26,'#c6c2b4','concrete',skip=(0,))
    E=[(4.04,-33.43),(15.89,-33.43),(15.89,-10.88),(2.2,-10.88),(2.2,-16.85),(4.04,-16.85)];cornice(m,E,9.0,9.24,.26,'#c6c2b4','concrete',skip=(3,4,5))
    face(m,(4.04,-22.39),(4.04,-33.43),lambda f,L:bx(f,.4,L-.02,0,.27,9.01,9.23,'#c6c2b4','concrete','b'))
    # ---- on the roof
    m.box(-2.85,.25,-12.6,-11.1,11.4,13.6,'brick',BRICK2,'d');m.box(-2.95,.35,-12.7,-11.0,13.6,13.75,'stone',STN,'')
    m.box(-1.8,1.15,3.6,6.35,11.4,12.35,'brick',BRICK2,'d');m.box(-1.4,1.15,-15.7,-13.45,11.4,12.62,'brick',BRICK2,'d')
    if lod:return
    m.box(-1.88,1.23,3.52,6.43,12.35,12.43,'metal','#8b9290','');m.box(-1.48,1.23,-15.78,-13.37,12.62,12.7,'metal','#8b9290','')
    for u in (-2.2,-1.3,-.4):m.tube((u,-11.85,13.75),(u,-11.85,14.35),.2,n=8,slot='brick',color='#a8674f')
    face(m,(1.15,3.6),(1.15,6.35),lambda f,L:(q(f,.8,1.7,11.45,12.3,.02,'#6a6f6e','metal')))
    for v in (28,21,14.5,9,-2,-7,-19):
        for u in (-6.5,-3.6):m.tube((u,v,11.4),(u,v,11.95),.09,n=6,slot='metal',color=METAL)
    for u,v in ((8,-15),(11,-22),(8,-29),(-5,36)):m.tube((u,v,8.74),(u,v,9.5),.16,n=8,slot='metal',color=METAL);m.tube((u,v,9.5),(u,v,9.62),.26,n=8,slot='metal',color=METAL)
draw.angle=A
build=turned(draw)
