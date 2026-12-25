"""Marcus Hall (Engineering Building East), UMass Amherst (record toa-3533).

KNOWN (record ring and laser roof): a 25 x 113 m bar; west part flat 10.8 m, south-east corner 9.3 m, a 2.9 m low wing
 along the rest of the east side; record top 12.2 m; a half-round stair on the west and a square one on the east.
READ (search summary of the UMass engineering history page): 1966; brick facade (photo caption); the 1992 Gunness
 Student Center, a glazed atrium on the south-west roof.
INFERRED: that the rise from 10.8 to 12.2 m is that atrium's glass roof; entrances at the two recorded stairs.
INVENTED: all window design, concrete floor bands and fins (a guess at 1960s practice), atrium shape, the four brick stair towers, doors, service
 side, roof plant, colours. No photograph was seen."""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from engineering_common import *

NAME='engineering_marcus'
IDS=['toa-3533']
A=23.98
BRICK='#94503f';BRICK2='#874737';PRE='#bbb5a8';PRE2='#aaa497';BRONZE='#4a453e'

MAIN=[(-11.61,-11.9),(-16.08,-11.9),(-16.07,-54.5),(-2.75,-54.5),(-2.82,-53.89),(5.2,-53.89),(5.2,-26.21),(5.21,58.65),(-11.61,58.65)]
SE=[(5.2,-53.89),(13.49,-53.89),(13.49,-26.22),(5.2,-26.21)]
LOW=[(5.2,-26.21),(13.49,-26.22),(13.49,58.65),(5.21,58.65)]
H=10.82;HS=9.32;HL=2.9
ROWS=((1.05,2.95),(4.5,6.65),(7.85,9.7))
ENTRY_V=-16.1

def grid(L,pitch=3.7,margin=.5):
    n=max(1,round((L-2*margin)/pitch));return n,bays(L,n,margin),(L-2*margin)/n

def facade(m,p0,p1,z0,top,lod,rows,fins=True,door=None,towers=()):
    """One face: windows in precast frames between floor bands, with concrete fins at the bay lines."""
    def fn(f,L):
        if L<3:wall(f,L,z0,top,BRICK,(),lod,'brick');return
        n,C,w=grid(L);o=[]
        spans=[(.5+w*a,.5+w*(b+1)) for a,b in towers]
        for x in C:
            if any(a<x<b for a,b in spans):continue
            for k,(a,b) in enumerate(rows):
                if a<max(z0,0)+.3 or b>top-.5:continue
                if door is not None and k==0 and abs(x-door)<3.0:continue
                if k==0:o.append(W(x,w-1.5,a,b,nv=1,nh=(.7,),d=.3,frame=BRONZE,sill=PRE,reveal=BRICK2))
                else:o.append(W(x,w-.75,a,b,nv=3,nh=(.68,),d=.32,frame=ALU,reveal=PRE2))
        if door is not None:
            o.append(W(door,4.4,.62,3.5,door=True,nv=3,nh=(.78,),d=.7,frame=BRONZE,reveal=PRE))
        wall(f,L,z0,top,BRICK,o,lod,'brick')
        for a,b in spans:tower(f,a,b,z0,lod)
        if lod:
            for a,b in ((3.45,4.0),(top-.75,top)):
                if z0<a<top and b<=top:q(f,0,L,a,b,.04,PRE,'concrete')
            return
        if fins and top>8:
            for j in range(n+1):
                x=min(L-.09,max(.09,.5+w*j))
                bx(f,x-.09,x+.09,0,.42,4.0,top-.7,PRE,'concrete')
        for a,b in rows[1:]:                          # projecting sill ledges under the upper rows
            if b<=top-.5 and a>z0+.3:bx(f,.5,L-.5,0,.14,a-.2,a-.06,PRE2,'concrete')
    face(m,p0,p1,fn)

def tower(f,x0,x1,z0,lod):
    """Brick stair tower standing above the parapet: two piers, a tall recessed strip of glass, concrete cap."""
    s0=(x0+x1)/2-1.0;s1=s0+2.0
    for a,b in ((x0,s0),(s1,x1)):bx(f,a,b,0,.45,z0,12.2,BRICK2,'brick','b')
    bx(f,s0,s1,0,.45,11.2,12.2,BRICK2,'brick','b')
    bx(f,x0,x1,-1.4,0,10.2,12.2,BRICK2,'brick','d')          # body behind, seen from the roof
    bx(f,x0-.1,x1+.1,-1.5,.53,12.2,12.4,PRE,'concrete','')
    q(f,s0,s1,max(z0,0)+1.1,11.2,.02,GLASS,'glass')
    if lod:return
    for i in (0,1,2):
        x=s0+2.0*i/2;bx(f,x-.035,x+.035,.02,.09,max(z0,0)+1.12,11.2,ALU,'metal')
    z=max(z0,0)+1.1
    while z<11.0:
        bx(f,s0,s1,.02,.1,z,z+.09,ALU,'metal');z+=1.45
    bx(f,s0,s1,0,.3,max(z0,0)+.9,max(z0,0)+1.1,PRE,'concrete')

def draw(m,b,lod):
    nm=len(MAIN)
    for i in range(nm):
        a,c=MAIN[i],MAIN[(i+1)%nm]
        if i==5:                                      # inner face above the south-east block
            facade(m,a,c,HS-.5,H,lod,(),False);continue
        if i==6:                                      # above the low east wing: two window rows
            facade(m,a,c,HL-.45,H,lod,ROWS,towers=((6,6),(16,16)));continue
        door=a[1]-ENTRY_V if i==1 else None
        facade(m,a,c,-1.2,H,lod,ROWS,True,door,{8:((4,4),(14,14)),7:((1,2),)}.get(i,()))
    facade(m,SE[0],SE[1],-1.2,HS,lod,ROWS)
    facade(m,SE[1],SE[2],-1.2,HS,lod,ROWS)
    facade(m,SE[2],SE[3],HL-.45,HS,lod,ROWS)
    # low east wing: tall strip windows and doors
    def lowops(L,door=None,skipfrom=None):
        n,C,w=grid(L,3.7,.6);o=[]
        for x in C:
            if door is not None and abs(x-door)<3.2:continue
            o.append(W(x,w-1.2,.85,2.25,nv=2,d=.25,frame=BRONZE,sill=PRE,reveal=BRICK2))
        if door is not None:o.append(W(door,3.4,.15,2.45,door=True,nv=3,d=.4,frame=BRONZE,reveal=PRE))
        return o
    def east(f,L):
        d=13.6                                       # beside the recorded east stair, on the low wing
        o=lowops(L,d);wall(f,L,-1.2,HL,BRICK,o,lod,'brick')
        if lod:return
        for x in (4.0,31.0,52.0,74.0):downpipe(f,x,HL-.3)
        meterbank(f,41.5,-.04)
        bx(f,d-2.6,d+2.6,0,1.9,2.75,3.0,PRE,'concrete','')
        for x in (d-2.3,d+2.3):f.tube((x,-1.6,0),(x,-1.6,2.75),.08,n=8,slot='metal',color=BRONZE,caps=False)
    face(m,LOW[1],LOW[2],east)
    face(m,LOW[2],LOW[3],lambda f,L:wall(f,L,-1.2,HL,BRICK,lowops(L),lod,'brick'))
    for z,P,skip in ((H,MAIN,()),(HS,SE,(3,)),(HL,LOW,(3,))):
        drop=.55 if z>5 else .35
        deck(m,P,z-drop,z,lod,cope=PRE,inner=PRE2,skip=skip)
    band(m,MAIN,3.45,4.0,.12,PRE,'concrete',skip=(5,6))
    band(m,MAIN,H-.72,H-.02,.16,PRE,'concrete',skip=(5,))
    if not lod:
        band(m,MAIN,.35,.62,.07,PRE2,'concrete',skip=(5,6))
        band(m,SE,3.45,4.0,.12,PRE,'concrete',skip=(2,3))
    atrium(m,lod);entries(m,lod);roof(m,lod)

def atrium(m,lod):
    """Glass lantern on the south-west roof."""
    x0,x1,y0,y1=-13.6,1.6,-50.0,-33.0;base=H-.55;eave=11.35;ridge=12.45;cx=(x0+x1)/2
    m.box(x0,x1,y0,y1,base,eave,'glass',GLASS_B,'du')
    if lod:
        m.poly([(x0,y0,eave),(cx,y0+2,ridge),(cx,y1-2,ridge),(x0,y1,eave)],'glass',GLASS_C)
        m.poly([(x1,y1,eave),(cx,y1-2,ridge),(cx,y0+2,ridge),(x1,y0,eave)],'glass',GLASS_C)
        m.poly([(x0,y0,eave),(x1,y0,eave),(cx,y0+2,ridge)],'glass',GLASS_C)
        m.poly([(x1,y1,eave),(x0,y1,eave),(cx,y1-2,ridge)],'glass',GLASS_C);return
    a=(x0,y0,eave);b=(x1,y0,eave);c=(x1,y1,eave);d=(x0,y1,eave);e=(cx,y0+3,ridge);g=(cx,y1-3,ridge)
    for p in ((a,b,e),(b,c,g,e),(c,d,g),(d,a,e,g)):m.poly(list(p),'glass',GLASS_C)
    r=lambda p,s:m.tube(p,s,.06,n=4,slot='metal',color=ALU,caps=False)
    for p,s in ((a,e),(b,e),(c,g),(d,g),(e,g),(a,b),(b,c),(c,d),(d,a)):r(p,s)
    for k in range(1,6):
        y=y0+3+(y1-y0-6)*k/6
        r((x0,y,eave),(cx,y,ridge));r((x1,y,eave),(cx,y,ridge))
    for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1)):m.box(x-.09,x+.09,y-.09,y+.09,base,eave,'metal',ALU,'du')
    for k in range(1,8):
        y=y0+(y1-y0)*k/8
        for x in (x0-.035,x1+.035):m.box(x-.035,x+.035,y-.035,y+.035,base,eave,'metal',ALU,'du')
    for k in range(1,6):
        x=x0+(x1-x0)*k/6
        for y in (y0-.035,y1+.035):m.box(x-.035,x+.035,y-.035,y+.035,base,eave,'metal',ALU,'du')

WEST=[(-16.03,-13.49),(-19.45,-13.47),(-19.47,-11.76),(-22.03,-12.29),(-23.17,-13.24),(-23.91,-14.55),
      (-24.06,-16.08),(-23.4,-18.0),(-22.33,-19.11),(-20.42,-19.84),(-19.39,-19.85),(-19.4,-18.59),(-16.03,-18.6)]

def entries(m,lod):
    if lod:
        m.box(-18.3,-16.0,-19.2,-13.0,3.55,3.9,'concrete',PRE,'r');return
    C=(-16.05,-16.0)
    for k,(s,z) in enumerate(((1.0,.2),(.9,.4),(.8,.6))):   # half-round steps, three risers
        P=[(C[0]+(x-C[0])*s,C[1]+(y-C[1])*s) for x,y in WEST]
        A2=sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P)))
        if A2<0:P.reverse()
        m.poly([(x,y,z) for x,y in P],'concrete','#b3ada0')
        for i in range(len(P)):
            a,b=P[i],P[(i+1)%len(P)]
            if abs(a[0]-C[0])<.2*s and abs(b[0]-C[0])<.2*s:continue
            m.poly([(*a,z-.2 if k else -.3),(*b,z-.2 if k else -.3),(*b,z),(*a,z)],'concrete',PRE2)
    m.box(-18.6,-16.0,-19.4,-12.8,3.55,3.92,'concrete',PRE,'r')          # slab canopy
    for y in (-18.9,-13.3):m.tube((-18.2,y,.55),(-18.2,y,3.6),.11,n=10,slot='metal',color=BRONZE,caps=False)
    for y in (-19.0,-13.2):m.box(-16.2,-16.0,y-.14,y+.14,2.4,2.8,'lit_glass','#e8dcae','r')
    # square stair on the east, over the low wing's door
    m.box(13.5,17.2,-19.4,-12.4,-.4,.15,'concrete','#b0aa9d','l')
    for i,(x,z) in enumerate(((17.2,.1),(17.55,0))):
        m.box(x,x+.35,-19.0,-12.8,-.4,z,'concrete',PRE2,'ld')

def roof(m,lod):
    z=H-.55
    for x,y,w,d in ((-4,-22,6,3.4),(-4,-4,4.4,3),(-3,16,7,3.6),(-4,34,4.4,3),(-3,50,5,3.2)):unit(m,x,y,z,w,d,2.0 if w>5 else 1.6,lod)
    for x,y in ((-7,6),(-6.4,8.2),(-7,26),(-6.4,28.2),(0,42)):stack(m,x,y,z,z+2.1,.28,lod)
    m.box(-9.5,-1,-32,-27,z-.02,z+1.9,'brick',BRICK,'d')                  # stair head
    m.box(-9.65,-.85,-32.15,-26.85,z+1.9,z+2.05,'concrete',PRE,'d')
    if lod:return
    m.box(-1.6,-.8,-20,48,z+.35,z+.85,'metal_panel','#a2a6a6','')        # duct run
    for y in range(-18,48,8):m.box(-1.5,-.9,y-.08,y+.08,z-.02,z+.35,'metal',DARK,'du')
    for y in (-18,-6,6,18,30,42):
        m.box(7.6,10.8,y,y+2.4,HL-.37,HL+.02,'concrete',PRE2,'d')
        m.box(7.75,10.65,y+.15,y+2.25,HL+.02,HL+.3,'glass',GLASS_C,'d')

build=turned(draw,A)
