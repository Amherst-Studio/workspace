"""The community health center on the east side of University Drive (toa-16851), 1966, Amherst: a long flat-roofed
one-storey medical office building, tall in its one floor, with brick walls, one row of windows of mixed widths under a
deep panel fascia, a narrow wing to the north, an entrance wing to the east, a slot court and a low annex on the south,
many units on a black roof.

MEASURED  Outline from records/buildings.json (turned about -4.8 degrees). Laser scan: roof 5.07 (west block), 5.28
          (middle), 5.5 (north and east wings); parapet about 6.0 round the main block, 6.5 on the north wing, 6.6 to
          7.1 on the east wing; south annex roof 3.05; ground about 1 m lower in the north west; places, sizes and
          heights of the roof units.
FOUND     The hospital group's location page "at Amherst Community Health Center" (primary care, express care,
          imaging, blood draw and other practices) gives this street address; OpenStreetMap draws a clinic on this
          very outline. Public aerial (Esri World Imagery): black roof membrane, white units, white lines on the roof,
          pale coping.
INFERRED  One storey, as the record says: the roof surface is only 5.07 to 5.5 m above the floor, too low for two
          floors of medical offices. (A suite number "201" in a plain search result would suggest a second floor;
          it is the weaker evidence.) University Drive is west.
MADE UP   Every wall: brick colour, fascia, pilasters, windows and blinds, doors, the recessed entrance at the east
          end, the side door with canopy on the north wing, the court door, the signs' places, lamps, downspouts,
          meters, louvres, pipe runs. No picture of any side was found.
"""
import os,sys,math,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common_east_parts import face,q,bx,rect,reveals,wall
from letters import sign,width

NAME='cloud_university_drive_health_center';IDS=['toa-16851']
BRICK=('#8a5a48','#86574a','#8f604c','#825345');TAN='#b9ad97';PRE='#c3bcac';CONC='#9b978d';COPE='#cfcfc8'
FRAME='#d4d6d2';DARK='#383c3e';GLASS='#34444e';ROOF='#3d4044';SEAM='#8d9092';UNIT='#c3c6c2';ALU='#aeb2b3';PAINT='#e4e2da'
NAVY='#1f3f5c';FOOT=-1.1;FASCIA=4.3;PANEL='#a8a294';JOINT='#8a8579'

# outline corners (record ring, plus A and B where the annex meets the tall block)
P={0:(-14.31,-12.51),1:(-13.54,-3.38),2:(-9.82,-3.69),3:(-10.58,-12.71),4:(1.45,-13.72),5:(1.0,-19.1),6:(13.53,-20.15),
   7:(13.66,-18.58),8:(23.19,-19.38),9:(24.21,-7.2),10:(37.15,-8.28),11:(37.8,-.41),12:(25.1,.65),13:(26.1,12.54),
   14:(-6.89,15.3),15:(-7.05,13.29),16:(-8.23,13.39),17:(-7.22,25.49),18:(-15.88,26.21),19:(-17.26,9.71),
   20:(-26.67,10.49),21:(-26.77,9.31),22:(-31.83,9.74),23:(-33.56,-10.89),'A':(11.3,-19.96),'B':(11.8,-14.59),
   'G':(-19.1,-12.11),'D':(-8.45,8.98)}

def up(Q):
    a=sum(Q[i][0]*Q[(i+1)%len(Q)][1]-Q[(i+1)%len(Q)][0]*Q[i][1] for i in range(len(Q)))
    return Q if a>0 else Q[::-1]
def flat(m,keys,z,color=ROOF,slot='roof_membrane'):
    m.poly([(x,y,z) for x,y in up([P[k] for k in keys])],slot,color)

# ------------------------------------------------------------ openings
def W(x,w,z0,h,n=2):return dict(rect(x,w,z0,z0+h),kind='win',n=n)
def D(x,w,z0=.05,h=2.1):return dict(rect(x,w,z0,z0+h),kind='door')
def B(x,w=3.4):return W(x,w,.9,2.0,max(2,round(w/.85)))         # waiting areas
def O(x,w=1.7):return W(x,w,.95,1.85,2)                           # offices
def E(x,w=1.2):return W(x,w,2.0,.85,2)                            # exam rooms: high, the sill above eye height
def S(x,w=.6):return W(x,w,1.5,1.35,1)                            # narrow strips: imaging and services
def opening(f,o):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']
    if o['kind']=='win':
        reveals(f,o,.16,PRE,'concrete',GLASS)
        for a,b in ((x0,x0+.06),(x1-.06,x1)):bx(f,a,b,-.15,-.09,z0,z1,FRAME,'metal')
        for a,b in ((z0,z0+.07),(z1-.06,z1)):bx(f,x0+.06,x1-.06,-.15,-.09,a,b,FRAME,'metal','blr')
        for i in range(1,o['n']):
            x=x0+(x1-x0)*i/o['n'];bx(f,x-.03,x+.03,-.15,-.08,z0+.07,z1-.06,FRAME,'metal','bud')
        if o.get('blind'):q(f,x0+.06,x1-.06,z1-.06-(z1-z0)*o['blind'],z1-.07,-.154,'#b9b7ad','paint')
        bx(f,x0+.06,x1-.06,-.15,-.11,z0+(z1-z0)*.68,z0+(z1-z0)*.68+.04,FRAME,'metal','blr')
        bx(f,x0-.08,x1+.08,-.02,.09,z0-.09,z0,PRE,'concrete')
        bx(f,x0-.05,x1+.05,0,.025,z1,z1+.14,TAN,'concrete','bd')
    else:
        reveals(f,o,.18,FRAME,'metal','#26333b')
        double=x1-x0>1.5
        for a,b in ((x0,x0+.07),(x1-.07,x1)):bx(f,a,b,-.17,-.02,z0,z1,FRAME,'metal')
        bx(f,x0+.07,x1-.07,-.17,-.02,z1-.08,z1,FRAME,'metal','blr')
        bx(f,x0,x1,-.17,.1,z0-.05,z0+.02,ALU,'metal')
        for a,b in (((x0+.07,(x0+x1)/2),((x0+x1)/2,x1-.07)) if double else ((x0+.07,x1-.07),)):
            for u,v in ((a,a+.07),(b-.07,b)):bx(f,u,v,-.17,-.11,z0+.02,z1-.08,DARK,'metal')
            for u,v in ((z0+.02,z0+.28),(z0+1.0,z0+1.08),(z1-.16,z1-.08)):bx(f,a+.07,b-.07,-.17,-.12,u,v,DARK,'metal','blr')
            hx=b-.18 if (not double or a<x0+.2) else a+.12
            bx(f,hx,hx+.05,-.11,-.04,z0+.95,z0+1.3,ALU,'metal')
        bx(f,x0-.1,x1+.1,0,.04,z1,z1+.18,TAN,'concrete','bd')

def lamp(f,x,z):
    bx(f,x-.09,x+.09,0,.05,z-.05,z+.3,DARK,'metal');bx(f,x-.11,x+.11,.05,.2,z+.2,z+.27,DARK,'metal')
    bx(f,x-.07,x+.07,.05,.17,z,z+.2,'#e8ddb4','lit_glass','bu')
def spout(f,x,z1):
    f.tube((x,-.1,-.05),(x,-.1,z1),.055,n=6,slot='metal',color=ALU,caps=False)
    f.tube((x,-.1,-.05),(x,-.38,-.14),.055,n=6,slot='metal',color=ALU,caps=False)
    bx(f,x-.13,x+.13,0,.2,z1,z1+.22,ALU,'metal')
def meter(f,x,z=1.1):
    bx(f,x-.2,x+.2,0,.16,z,z+.55,'#8f9495','metal')
    f.tube((x,-.16,z+.33),(x,-.23,z+.33),.11,n=10,slot='glass',color='#9fb0b6')
    f.tube((x,-.07,z),(x,-.07,-.05),.035,n=5,slot='metal',color=ALU,caps=False)
def louvre(f,x,z,w=1.0,h=.7):
    bx(f,x-w/2-.06,x+w/2+.06,0,.04,z-.06,z+h+.06,ALU,'metal')
    q(f,x-w/2,x+w/2,z,z+h,.045,'#55595b','metal')
    for i in range(6):bx(f,x-w/2,x+w/2,.045,.08,z+.04+i*h/6,z+.075+i*h/6,ALU,'metal','blr')

# ------------------------------------------------------------ one wall with its parapet
def fascia(f,L,h,dz=0,lod=0):
    """The deep panel band that hides the roof edge; the low annex has none."""
    if h<FASCIA+.5:return
    if lod:q(f,0,L,FASCIA,h,.03,PANEL,'metal_panel');return
    f.box(-.065-dz,L+.065+dz,-.065-dz,0,FASCIA+dz,h-.03-dz,'metal_panel',PANEL,'b')
    f.box(-.1-dz,L+.1+dz,-.1-dz,0,FASCIA-.1+dz,FASCIA+.02+dz,'metal',COPE,'b')
    n=max(1,round(L/2.4))
    for i in range(1,n):bx(f,L*i/n-.015,L*i/n+.015,.065+dz,.072+dz,FASCIA+.03+dz,h-.1,JOINT,'metal','bud')

def side(m,a,b,h,lod,ops=(),extra=None,roof=5.28,z0=FOOT,piers=(),base=True,seed=1):
    p0,p1=P[a],P[b];L=math.dist(p0,p1);ops=list(ops);rnd=random.Random(seed*97+int(L*10))
    tones={}
    def tone(x,z):
        k=int(x/3.3)
        if k not in tones:tones[k]=rnd.choice(BRICK)
        return tones[k]
    def fn(f,L):
        wall(f,L,z0,h,(lambda x,z:BRICK[0]) if lod else tone,ops,lod,'brick',opening,block=None if lod else 3.3)
        if lod:
            fascia(f,L,h,lod=1)
            if roof:f.poly([(L,.4,roof),(0,.4,roof),(0,.4,h),(L,.4,h)],'brick',BRICK[0])
            f.poly([(0,0,h),(L,0,h),(L,.4,h),(0,.4,h)],'concrete',COPE)
            return
        dz=(seed%4)*.009                                   # copings cross at corners: never in one plane
        if roof:                                             # parapet: inner face, top and coping
            f.poly([(L,.4,roof),(0,.4,roof),(0,.4,h),(L,.4,h)],'roof_membrane','#55575a')
            f.box(-.02,L+.02,-.07-dz,.46+dz,h-.02-dz,h+.07+dz,'metal',COPE,'')
        else:f.box(-.02,L+.02,-.08,.1,h-.14-dz,h+.05+dz,'metal',COPE,'b')
        fascia(f,L,h,(seed%4)*.006)
        if base:
            gaps=sorted((o['x0']-.1,o['x1']+.1) for o in ops if o['z0']<.5);prev=0
            for u,v in gaps+[(L,L)]:
                if u>prev:
                    bx(f,prev,u,0,.05,z0,.4,CONC,'concrete','bd');bx(f,prev,u,0,.08,.4,.47,PRE,'concrete','b')
                prev=max(prev,v)
        for x in piers:bx(f,x-.2,x+.2,0,.09,.47 if base else z0,FASCIA-.1,'#7c4f41','brick','bud')
        if extra:extra(f,L)
    face(m,p0,p1,fn)

def lettering(f,text,x,z,h,d=.02,color=PAINT,lod=0):
    sign(f,text,x,-d,z,h,0,.014,'paint',color,lod=lod)

# ------------------------------------------------------------ the front to University Drive (west)
def west(m,lod):
    L=math.dist(P[22],P[23])
    ops=[B(3.8,4.2),B(8.9,4.2),E(13.6),E(15.5),E(17.6,1.0)]
    for o,v in zip(ops,(0,.3,0,.55,0)):o['blind']=v
    def extra(f,L):
        t='AMHERST COMMUNITY HEALTH CENTER';h=.4;w=width(t,h)
        bx(f,L/2-w/2-.4,L/2+w/2+.4,0,.12,5.0,5.72,'#ece9df','paint')
        lettering(f,t,L/2,5.14,h,.125,NAVY)
        for x in (L/2-w/3,L/2+w/3):
            f.tube((x,-.1,5.75),(x,-.45,5.93),.02,n=4,slot='metal',color=DARK,caps=False)
            bx(f,x-.12,x+.12,.4,.56,5.88,5.96,DARK,'metal','')
        lamp(f,12.1,1.9);spout(f,.55,4.0);spout(f,L-.55,4.0)
    side(m,22,23,6.0,lod,ops,extra,roof=5.07,piers=[.23,11.4,L-.23],seed=2)
    if lod:
        def far(f,L):q(f,L/2-4.6,L/2+4.6,5.13,5.58,.05,'#ece9df','paint')
        face(m,P[22],P[23],far)

# ------------------------------------------------------------ the entrance at the end of the east wing
def entrance(m,lod):
    p0,p1=P[10],P[11];L=math.dist(p0,p1);R=1.7
    def fn(f,L):
        ops=[]
        x0,x1=.55,L-.55
        # upper wall and the two end piers
        wall(f,L,3.0,7.1,lambda x,z:BRICK[1],ops,lod,'brick',opening)
        for a,b in ((0,x0),(x1,L)):q(f,a,b,FOOT,3.0,0,BRICK[1],'brick')
        fascia(f,L,7.1,.015,lod)
        # recess: sides, soffit, glazed back wall
        f.poly([(x0,0,0),(x0,R,0),(x0,R,3.0),(x0,0,3.0)],'brick',BRICK[2])
        f.poly([(x1,R,0),(x1,0,0),(x1,0,3.0),(x1,R,3.0)],'brick',BRICK[2])
        f.poly([(x0,0,3.0),(x0,R,3.0),(x1,R,3.0),(x1,0,3.0)],'paint','#d9d8d1')
        f.poly([(x0,R,0),(x1,R,0),(x1,R,3.0),(x0,R,3.0)],'glass','#3a4c56')
        f.box(x0,x1,0,R,FOOT,.04,'concrete',CONC,'lrb')
        f.box(x0-.3,x1+.3,-1.25,0,3.02,3.34,'metal',COPE,'b')
        if lod:return
        c=L/2
        for x in (x0+.06,c-1.75,c-1.0,c,c+1.0,c+1.75,x1-.06):bx(f,x-.04,x+.04,-R,-R+.09,.11,2.93,FRAME,'metal')
        for z in (.04,2.3,2.93):bx(f,x0,x1,-R,-R+.07,z,z+.07,FRAME,'metal')
        for s in (-1,1):                                     # sliding leaves with a band and pulls
            bx(f,c+s*.5-.46,c+s*.5+.46,-R+.01,-R+.05,1.05,1.12,'#e8e8e2','paint')
            bx(f,c+s*.14-.025,c+s*.14+.025,-R+.02,-R+.13,.9,1.35,ALU,'metal')
        bx(f,c-1.1,c+1.1,-R+.02,-R+.14,2.38,2.56,DARK,'metal')
        bx(f,c-.9,c+.9,-1.6,-.5,.04,.055,'#3a3d3c','metal')
        for x in (x0+.5,x1-.5):
            f.tube((x,.35,.04),(x,.35,.72),.16,.2,n=10,slot='concrete',color=PRE)
            f.lathe([(.15,.72),(.2,.86),(.15,1.0),(.02,1.08)],n=8,center=(x,.35),slot='paint',color='#47603c')
        t='COMMUNITY HEALTH CENTER';h=.21
        lettering(f,t,c,3.075,h,1.262,NAVY)
        for x in (x0+.9,x1-.9):bx(f,x-.1,x+.1,-.7,-.5,2.96,3.0,'#f0e6c0','lit_glass','u')
        bx(f,x0+.12,x0+.34,-1.0,-.96,1.0,1.25,'#2e5f8a','paint')   # push plate for the automatic door
        lamp(f,.28,1.9);lamp(f,L-.28,1.9)
        for x in (-.0+.28,L-.28):                            # bollards
            f.tube((x,-.85,-.05),(x,-.85,.9),.09,n=8,slot='paint',color='#c9a53a')
        bx(f,0,x0,0,.05,FOOT,.4,CONC,'concrete','bd');bx(f,x1,L,0,.05,FOOT,.4,CONC,'concrete','bd')
        f.poly([(L,.4,5.5),(0,.4,5.5),(0,.4,7.1),(L,.4,7.1)],'roof_membrane','#55575a')
        f.box(0,L,-.07,.46,7.08,7.17,'metal',COPE,'')
    face(m,p0,p1,fn)

# ------------------------------------------------------------ all other walls
def walls(m,lod):
    west(m,lod);entrance(m,lod)
    ln=lambda a,b:math.dist(P[a],P[b])
    def run(a,b,h,ops=(),extra=None,roof=5.28,seed=1,piers=None,**kw):
        L=ln(a,b);rnd=random.Random(seed)
        for o in ops:
            if o['kind']=='win' and o['z0']<1.6 and rnd.random()<.35:o['blind']=rnd.choice((.25,.4,.6))
        if piers is None:piers=[.23,L-.23]
        side(m,a,b,h,lod,ops,extra,roof=roof,piers=piers,seed=seed,**kw)
    # south front of the west block and the court
    run(23,0,6.0,[E(2.0),E(3.9),E(5.8),O(11.2),O(13.4),B(16.9,2.9)],lambda f,L:spout(f,L-.55,4.0),roof=5.07,seed=3)
    run(0,1,6.0,[S(2.2),S(3.6),O(6.8)],roof=5.07,piers=[],seed=4)
    L=ln(1,2)
    def court(f,L):
        lamp(f,.45,1.9)
        bx(f,L/2-1.0,L/2+1.0,0,.9,2.42,2.55,COPE,'metal','')
        f.box(L/2-1.1,L/2+1.1,-.9,0,FOOT,.04,'concrete',CONC,'d')
    run(1,2,6.0,[D(L/2,1.6)],court,piers=[],seed=5)
    def rail(f,L):
        for x in (1.2,3.6,6.0):f.tube((x,-1.0,-.1),(x,-1.0,.92),.03,n=5,slot='metal',color=DARK)
        f.tube((1.2,-1.0,.92),(6.0,-1.0,.92),.035,n=5,slot='metal',color=DARK)
        meter(f,L-.9);meter(f,L-1.45)
    run(2,3,6.0,[O(2.6,1.3),S(6.0)],rail,piers=[.23],seed=6)
    run(3,4,6.0,[B(3.5,4.2),O(8.6),S(10.9)],seed=7)
    # above the annex, facing south and west: blank
    run(4,'B',6.0,z0=3.0,base=False,piers=[],seed=8)
    run('B','A',6.0,extra=lambda f,L:louvre(f,L/2,3.35),z0=3.0,base=False,piers=[],seed=9)
    run('A',6,6.0,[S(1.1)],piers=[.23],seed=10)
    run(6,7,6.0,piers=[],seed=11)
    run(7,8,6.0,[E(2.2),E(4.2),S(7.6)],seed=12)
    # annex: service rooms, roof at 3.05
    L=ln(4,5)
    side(m,4,5,3.17,lod,[D(L/2,1.0)],lambda f,L:lamp(f,L/2+.95,1.8),roof=None,seed=13)
    L=ln(5,'A')
    def service(f,L):
        louvre(f,2.2,1.5,1.4,.9);meter(f,4.3);meter(f,4.9);meter(f,5.5);lamp(f,8.55,2.2);spout(f,L-.3,2.7)
        bx(f,4.2,5.7,0,.14,1.85,2.0,ALU,'metal')
    side(m,5,'A',3.17,lod,[D(7.5,1.5),W(9.6,.9,1.3,1.0,1)],service,roof=None,seed=14)
    # east side and the entrance wing
    run(8,9,6.0,[E(2.0),E(4.0),O(8.0),O(10.3)],lambda f,L:spout(f,.45,4.0),seed=15)
    run(9,10,6.6,[B(3.4,3.6),B(8.2,3.6),S(11.4)],lambda f,L:spout(f,.4,4.0),seed=16)
    run(11,12,7.1,[S(1.4),B(4.9,3.4),B(9.3,3.6)],lambda f,L:spout(f,L-.4,4.0),seed=17)
    run(12,13,6.0,[O(2.5),E(6.4),E(8.4)],seed=18)
    # north
    dx=19.6
    def north(f,L):
        lamp(f,dx+1.0,1.9);spout(f,.4,4.0);spout(f,14.4,4.0);spout(f,L-.4,4.0)
        f.box(dx-.9,dx+.9,-1.0,0,FOOT,.04,'concrete',CONC,'d')
    run(13,14,6.0,[E(2.2),E(4.2),E(6.2),O(9.7),O(12.2),S(15.8),S(17.0),D(dx,1.1),B(23.4,3.2),E(29.2),E(31.2)],north,
        piers=[.23,ln(13,14)-.23],seed=19)
    run(14,15,6.0,piers=[],seed=20)
    run(15,16,6.0,piers=[],seed=21)
    run(16,17,6.5,[O(2.6),S(5.7),S(6.9),O(9.6)],lambda f,L:spout(f,L-.4,4.0),roof=5.5,seed=22)
    run(17,18,6.5,[B(ln(17,18)/2,3.2)],roof=5.5,seed=23)
    # west side of the north wing: the side door under a canopy
    dx2=4.9
    def express(f,L):
        f.box(dx2-1.6,dx2+1.6,-1.3,0,2.62,2.94,'metal',COPE,'b')
        lettering(f,'EXPRESS CARE',dx2,2.66,.24,1.315,NAVY)
        for x in (dx2-1.45,dx2+1.45):f.tube((x,-1.18,-.1),(x,-1.18,2.62),.06,n=8,slot='paint',color=DARK,caps=False)
        f.box(dx2-1.7,dx2+1.7,-1.5,0,FOOT,.03,'concrete',CONC,'d')
        lamp(f,dx2+1.25,1.75);spout(f,.45,4.0)
        bx(f,dx2-1.55,dx2-1.15,0,.03,1.4,1.75,'#e9e7de','paint')
    run(18,19,6.5,[O(1.8,1.4),D(dx2,1.8,.05,2.25),B(9.4,3.2),E(13.0),E(14.8)],express,roof=5.5,seed=24)
    run(19,20,6.0,[O(2.2),S(5.0),S(6.2)],roof=5.07,seed=25)
    run(20,21,6.0,roof=5.07,piers=[],seed=26)
    run(21,22,6.0,[E(2.6,1.6)],roof=5.07,piers=[.23,4.85],seed=27)

# ------------------------------------------------------------ roofs and what stands on them
def roofs(m,lod):
    flat(m,[19,20,21,22,23,'G'],5.07)
    flat(m,['G',0,1,2,3,4,'B','A',6,7,8,9,12,13,14,15,16,'D',19],5.28)
    flat(m,['D',16,17,18,19],5.5)
    flat(m,[9,10,11,12],5.5)
    flat(m,[4,5,'A','B'],3.05,'#4a4d50')
    for a,b,z0,z1,c in ((19,'D',5.28,5.5,COPE),(9,12,5.28,5.5,COPE),('G',19,5.07,5.28,'#55575a')):   # risers between roof levels
        p,r=P[a],P[b]
        for s,t in ((p,r),(r,p)):m.poly([(s[0],s[1],z0),(t[0],t[1],z0),(t[0],t[1],z1),(s[0],s[1],z1)],'metal',c)

# x0, x1, y0, y1, height above the roof; from the scan
UNITS=[(-27.7,-25.7,-2.9,2.4,1.0),(-23.8,-22.7,-2.8,-1.0,.62),(-19.8,-17.4,-3.0,-.2,1.0),(-19.7,-17.2,1.4,3.4,1.4),
 (-11.5,-8.5,8.6,12.4,.9),(-9.3,-7.6,1.5,4.6,1.6),(-4.7,-2.2,.2,2.0,1.45),(-1.4,.2,-9.0,-6.2,1.4),(1.2,3.0,-6.6,-3.8,1.45),
 (3.4,5.3,-6.6,-3.8,1.45),(6.7,8.9,-12.7,-11.8,.82),(.4,2.9,6.0,8.6,1.6),(6.7,8.6,.0,2.0,1.65),
 (8.8,10.7,2.4,4.6,1.65),(12.1,14.7,-6.9,-5.0,1.45),
 (12.4,14.0,-10.8,-8.3,1.6),(14.9,18.0,-14.0,-12.0,1.45),(15.4,18.7,-15.6,-14.3,1.65),(15.4,17.0,6.3,8.8,1.65),
 (17.8,20.3,-11.1,-9.5,1.45),(18.7,20.9,5.7,8.5,1.65),(23.2,27.1,-3.6,.4,1.2)]

def units(m,lod):
    for k,(x0,x1,y0,y1,h) in enumerate(UNITS):
        cx,cy=(x0+x1)/2,(y0+y1)/2
        z=5.07 if cx<-17.5 else 5.5 if cx>24.5 else 5.28
        w,d=(x1-x0)*.94,(y1-y0)*.94
        def fn(f,L):
            a,b,c,e=-w/2,w/2,-d/2,d/2
            f.box(a,b,c,e,z+(0 if lod else .18),z+h,'metal_panel',UNIT if k%3 else '#b5b9b6','d')
            if lod:return
            f.box(a+.1,b-.1,c+.1,e-.1,z,z+.18,'metal',DARK,'du')
            r=min(w,d)*.3
            f.tube((0,d*.12 if d>w else 0,z+h),(0,d*.12 if d>w else 0,z+h+.06),r,n=10,slot='metal',color='#55595b')
            for i in range(3):
                u=z+.35+i*(h-.45)/3;f.box(a+.15,b-.15,c-.012,c,u,u+.05,'metal','#6d7275','b')
            f.box(-.03,.03,c-.015,c,z+.2,z+h-.04,'metal','#83888a','b')
        g=type(m)();fn(g,0);m.add(g,at=(cx,cy,0),yaw=math.radians(-4.8))
    if lod:return
    def rot(x,y):return (x,y)
    def duct(pts,z=5.45,s=.34):
        for a,b in zip(pts,pts[1:]):
            L=math.dist(a,b);g=type(m)();g.box(-s/2,L+s/2,-s/2,s/2,z,z+s,'metal','#aeb2b0','d')
            m.add(g,at=(a[0],a[1],0),yaw=math.atan2(b[1]-a[1],b[0]-a[0]))
    duct([(-3.6,-8.0),(-3.9,-11.6),(4.2,-12.3),(4.4,-10.2)],5.55,.55)
    duct([(2.2,-6.6),(2.0,-9.0),(-.6,-8.8)])
    for a,b in (((-29.5,-6.5),(-29,6.5)),((-29,6.5),(-14,5.6)),((-14,5.6),(12,3.8)),((12,3.8),(22.5,3.0)),((1.0,4.5),(.2,-12.6)),
                ((12,3.8),(10.8,-13.5)),((22.5,3.0),(22.8,11.0))):     # white pipe and seam lines
        z=5.1 if max(a[0],b[0])<-13 else 5.31
        m.tube((*a,z),(*b,z),.045,n=4,slot='metal',color=SEAM)
    for x,y in ((-24,5.5),(-15,-6),(-5,7),(5,10),(14,0),(20,-4),(-12,18),(-11.8,23),(30,-4)):
        z=5.07 if x<-17.5 else 5.5 if (x>24.5 or y>12) else 5.28
        m.tube((x,y,z),(x,y,z+.3),.12,n=8,slot='metal',color=ALU);m.tube((x,y,z+.3),(x,y,z+.38),.2,n=8,slot='metal',color=DARK)
    for x,y,z in ((-6.0,-10.0,5.28),(19.0,1.0,5.28)):          # roof hatches
        m.box(x-.5,x+.5,y-.45,y+.45,z,z+.32,'metal',COPE,'d')

def build(b,lod,m,pieces):
    walls(m,lod);roofs(m,lod);units(m,lod)
