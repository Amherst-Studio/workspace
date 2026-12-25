"""Lowe's on Russell Street (Route 9), Hadley (ma-112366_900936), opened in early 2010. Replaces its box in route9_boxes.py.
Every main feature with its source: records/facts/route9-lowes.json.

MEASURED  state laser scan of spring 2024 (USGS MA_Western_1_B24, tiles 18TYM700690 and 700692), heights above the front walk:
          one roof plane, 9.2 at the front falling to 6.5 at the back; front parapet 9.7, piers 10.3, entrance portal 11.3 with a gable
          15 m wide, ridge 14.55, its roof 4 m deep; side parapets in five steps 9.7, 9.3, 8.9, 8.5, 8.1; lean-to roofs over the walk 4.2
          to 5.5; block at the south-east with its own portal 11.2 and small gable 12.45; drive-through notch 5 m wide before it;
          two shade houses of the garden centre, ridges 7.5 and 7.4, eaves 4.4; yard racks along the west 5.6 to 6.6, fences 3.8 to 4.7.
SEEN      state aerial pictures 2014, 2019, 2021, 2023, 2025: blue-violet roofs of the gable and lean-tos, white tops of the piers, white
          roof, seventeen large and seven small roof units, 24 skylights, light panels on the shade houses, two truck docks at the
          north-west corner, compactor, fenced yard at the north-east, painted lanes that lead through the notch.
READ      the name (OpenStreetMap, src/map.json; newspaper), opening in early 2010, 139,648 square feet.
INFERRED  doors under the two gables; large door at the back of the notch, because the lane comes out of it; the name on the gable.
GUESSED   wall colours and material, windows, posts of the lean-tos, doors at the back, goods. No public picture of the front was found.
"""
import math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import *
from letters import sign
NAME='cloud_lowes';IDS=['ma-112366_900936'];A=8.56

W1='#c3bba9';W2='#a89f8c';BASE='#8b8374';WHT='#e6e3da';WHT2='#cdc9bd';BLU='#6b68a6';BLU2='#4b4a80';MEM='#dfded9'
GLS='#33413f';STL='#8b8f8e';DK='#3b3d3e';NET='#3c4340';PAN='#c9cecb';FOOT=-1.2
deck=lambda u,v:7.83-.0212*v
FB,FC=-57.6,-54.9                                                              # front walls west and east of the entrance
OUT=[(-52,-47.5),(-38.7,-47.5),(-38.7,FB),(2.5,FB),(2.5,FC),(39.1,FC),(39.1,-46.9),(44.4,-46.9),(44.4,-64.8),(70.2,-64.8),(70.2,45.5),(31.3,45.5),(31.3,63.5),
     (-39.7,63.5),(-39.7,45.4),(-72.2,45.4),(-72.2,3.9),(-59,3.9),(-59,-22.9),(-52,-22.9)]
STEP=[(-64.8,-18.4,9.7),(-18.4,-2,9.3),(-2,14,8.9),(14,34,8.5),(34,45.5,8.1)]

def glass(c,w,z0,z1,n=2,h=0,**k):return W(c,w,z0,z1,bars=(n-1,h),head=None,sill=False,frame=STL,glass=GLS,depth=k.pop('depth',.14),**k)
def edge(m,p0,p1,top,lod,ops=(),color=W1,extra=None,cope=WHT,base=True,foot=FOOT,gaps=()):
    def fn(f,L):
        O=list(ops);wall(f,L,foot,top,color,O,lod,'block')
        if lod:return
        t=0
        for a,b in [*sorted((o['x0'],o['x1']) for o in O if o['z0']<.8),*gaps,(L,L)]:
            if base and a-t>.05:bx(f,t,a,0,.045,foot,.9,BASE,'block','bd')
            t=max(t,b)
        if cope:bx(f,0,L,0,.06,top-.22,top,cope,'metal','b')
        if extra:extra(f,L)
    face(m,p0,p1,fn)
def back(f,x,z,dock=False):
    if dock:
        q(f,x-1.3,x+1.3,z+1.2,z+3.9,.03,'#b9bab3','metal_panel')
        for s in (-1,1):bx(f,x+s*1.5-.2,x+s*1.5+.2,0,.35,z+.9,z+3.9,'#2a2c2b','metal','bd')
        bx(f,x-1.7,x+1.7,0,.35,z+3.9,z+4.35,'#2a2c2b','metal','b')
    else:bx(f,x-.6,x+.6,0,.055,z,z+2.22,'#6f7371','metal','bd');q(f,x-.5,x+.5,z+.04,z+2.12,.06,'#9b9d97','metal');bx(f,x-.25,x+.25,0,.2,z+2.65,z+2.87,DK,'metal','b')
def shutter(f,x,w,h):
    """Large roll-up door."""
    q(f,x-w/2,x+w/2,.02,h,.02,'#9da09b','metal_panel')
    for k in range(1,int(h/.6)+1):
        if k*.6<h-.1:bx(f,x-w/2,x+w/2,.02,.045,k*.6,k*.6+.04,'#7f837f','metal','b')
    for s in (-1,1):bx(f,x+s*(w/2+.12)-.12,x+s*(w/2+.12)+.12,0,.1,0,h+.2,'#6f7371','metal','bd')
    bx(f,x-w/2,x+w/2,0,.1,h,h+.2,'#6f7371','metal','b')
def fence(m,p0,p1,h,lod,step=3.2,color=NET,z0=.0,ends=(1,1),chain=False):
    L=math.dist(p0,p1);ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L
    for za,zb in (((h-.12,h-.05),(h*.5,h*.5+.06),(.12,.18)) if chain else ((z0,h-.1),)):   # a chain-link fence is only rails and posts here
        for a,b in ((p0,p1),(p1,p0)):m.poly([(*a,za),(*b,za),(*b,zb),(*a,zb)],'metal',color)
    if lod:return
    n=max(1,round(L/step))
    for i in range(1-ends[0],n+ends[1]):
        x,y=p0[0]+ux*L*i/n,p0[1]+uy*L*i/n;m.box(x-.06,x+.06,y-.06,y+.06,-.3,h,'metal','#2c312f','d')
def goods(m,u,v,z,w,d,h,color,tint=None):
    m.box(u-w/2,u+w/2,v-d/2,v+d/2,z,z+.13,'wood','#9a7c56','du');m.box(u-w/2+.02,u+w/2-.02,v-d/2+.02,v+d/2-.02,z+.13,z+h,'paint',color,'d')
    if tint:m.box(u-w/2-.005,u+w/2+.005,v-d/2-.005,v+d/2+.005,z+h*.45,z+h*.62,'paint',tint,'du')

def gable_(m,c,h,z0,zr,v0,v1,lod,seams=True):
    """Blue gable roof with its ridge at right angles to the front, on a portal that ends at height z0."""
    s=(zr-z0)/h
    for a,b in (((c-h,z0),(c,zr)),((c,zr),(c+h,z0))):m.poly([(a[0],v0,a[1]),(b[0],v0,b[1]),(b[0],v1,b[1]),(a[0],v1,a[1])],'roof_seam',BLU)
    m.poly([(c-h,v0+.1,z0),(c+h,v0+.1,z0),(c,v0+.1,zr-.02)],'stucco',WHT);m.poly([(c+h,v1,z0),(c-h,v1,z0),(c,v1,zr)],'block',W2)
    if lod:return
    for d in (-1,1):
        P=[(c,v0-.04,zr-.42),(c+d*h,v0-.04,z0-.02),(c+d*h,v0-.04,z0+.02),(c,v0-.04,zr)];m.poly(P if d>0 else P[::-1],'metal',BLU2)
        if seams:
            v=v0+.5
            while v<v1-.2:
                P=[(c+d*.05,v-.025,zr-.05*s+.045),(c+d*h,v-.025,z0+.045),(c+d*h,v+.025,z0+.045),(c+d*.05,v+.025,zr-.05*s+.045)];m.poly(P if d>0 else P[::-1],'metal',shade(BLU,1.12));v+=.6
    m.box(c-.12,c+.12,v0,v1,zr-.05,zr+.07,'metal',BLU2,'d')

def piers(m,P,v,top,lod,d=.55):
    for a,b in P:
        a-=.04;b+=.04;m.box(a,b,v-d,v,FOOT,top,'block',W1,'db')
        if not lod:
            m.box(a-.05,b+.05,v-d-.05,v,FOOT,.95,'block',BASE,'db');m.box(a-.08,b+.08,v-d-.08,v+.3,top-.3,top+.02,'stucco',WHT,'d')

def body(m,lod):
    X=lambda p:lambda u:u-p
    n=len(OUT)
    for i in range(n):
        p0,p1=OUT[i],OUT[(i+1)%n];L=math.dist(p0,p1);ops=[];ext=None;top=9.7;gaps=[]
        if i==0:top=9.9
        elif i==2:
            x=X(-38.7);ops=[W(x(-18.05),9.2,.02,3.7,bars=(5,0),head=None,sill=False,frame=STL,glass=GLS,depth=1.2)]
            ops+=[glass(x(u),3.6,1.0,3.4,3) for u in (-33.2,-2.6)]
            def ext(f,L):
                for s in (-1,1):
                    for t in (-1.25,1.25):bx(f,x(-18.05)+s*2.3+t-.06,x(-18.05)+s*2.3+t+.06,-1.15,-1.06,0,2.5,DK,'metal','bd')
                    bx(f,x(-18.05)+s*2.3-1.25,x(-18.05)+s*2.3+1.25,-1.15,-1.06,2.4,2.55,DK,'metal','b')
        elif i==4:
            x=X(2.5);ops=[glass(x(u),3.2,1.0,3.2,2) for u in (7,12.5,18,23.5)]
            ext=lambda f,L:shutter(f,x(34.5),3.6,4.0);gaps=[(30,34.1)]
        elif i==6:ext=lambda f,L:shutter(f,L/2,3.9,4.6);gaps=[(.45,4.85)]
        elif i==8:
            x=X(44.4);ops=[W(x(58.1),5.4,.02,3.4,bars=(3,0),head=None,sill=False,frame=STL,glass=GLS,depth=.9),glass(x(49.6),3.0,1.0,3.2,2),glass(x(65),3.0,1.0,3.2,2)]
        elif i==9:top=None
        elif i in(10,):top=7.75
        elif i==11:top=7.7
        elif i==12:top=6.58;ext=lambda f,L:[back(f,t,-.2) for t in (9,26,47,63)]+[bx(f,t-.3,t+.3,0,.25,5.0,5.25,DK,'metal','b') for t in (18,37,56)]
        elif i==13:top=7.7;ext=lambda f,L:[back(f,t,-.6,True) for t in (8.15,12.25)]
        elif i==14:top=7.0;ext=lambda f,L:[back(f,t,-.5) for t in (6,22)]
        elif i==15:top=7.75;ext=lambda f,L:shutter(f,30,3.6,4.0);gaps=[(27.95,32.05)]
        elif i==16:top=7.78
        elif i==17:top=8.4
        elif i==18:top=8.45
        elif i==19:top=9.75
        if top is None:                                                        # east wall, parapet in five steps
            for a,b,t in STEP:edge(m,(70.2,a),(70.2,b),t,lod,extra=lambda f,L,a=a:(back(f,L/2,0),bx(f,L-1,L-.4,0,.25,5.2,5.45,DK,'metal','b')) if a in(-18.4,14) else None)
            continue
        edge(m,p0,p1,top,lod,ops,extra=ext,gaps=gaps)
    m.poly([(u,v,deck(u,v)) for u,v in OUT],'roof_membrane',MEM)
    # inner faces of the parapets where they stand high over the roof
    def inner(p0,p1,t):                                                        # seen from the roof: p0->p1 runs with the outline
        (a,b),(c,d)=p0,p1;L=math.dist(p0,p1);nx,ny=(b-d)/L*.3,(c-a)/L*.3
        m.poly([(c+nx,d+ny,deck(c,d)),(a+nx,b+ny,deck(a,b)),(a+nx,b+ny,t),(c+nx,d+ny,t)],'roof_membrane',shade(MEM,.94));m.poly([(a,b,t),(c,d,t),(c+nx,d+ny,t),(a+nx,b+ny,t)],'metal',WHT)
    for k,t in ((0,9.9),(2,9.7),(4,9.7),(5,9.7),(6,9.7),(7,9.7),(8,9.7),(10,7.75),(11,7.7),(13,7.7),(15,7.75),(17,8.4),(1,9.7),(3,9.7),(19,9.75)):inner(OUT[k],OUT[(k+1)%n],t)
    for a,b,t in STEP:inner((70.2,a),(70.2,b),t)
    m.poly([(70.2,45.5,7.75),(69.9,45.5,7.75),(69.9,45.5,8.1),(70.2,45.5,8.1)],'block',W1)
    for (a,b,t),(_,_,t2) in zip(STEP,STEP[1:]):m.poly([(70.2,b,t2),(69.9,b,t2),(69.9,b,t),(70.2,b,t)],'block',W1)

def front(m,lod):
    # entrance portal and gable
    m.box(-28.7,-7.4,FB-.35,FB+.45,4.0,11.3,'stucco',WHT,'');c=-18.05
    for a,b in ((-28.7,-24.6),(-11.5,-7.4)):m.box(a,b,FB-.35,FB,FOOT,4.0,'stucco',WHT,'udb')
    m.box(-25.6,-10.5,FB+.45,-53.7,deck(0,FB)-.1,11.28,'block',W2,'dfu');gable_(m,c,7.75,11.28,14.62,FB-.4,-53.7,lod)
    sign(m,"LOWE'S",c,FB-.35,6.6,2.3,0,.2,'paint','#2f4a86',lod=lod)
    if not lod:
        m.box(-28.8,-7.3,FB-.45,FB+.5,11.1,11.32,'metal',WHT2,'d');m.box(-24.6,-11.5,FB-1.2,FB-.35,3.85,4.15,'metal',BLU2,'b')
        for a,b in ((-28.7,-24.6),(-11.5,-7.4)):m.box(a-.05,b+.05,FB-.41,FB,FOOT,.95,'block',BASE,'db')
    piers(m,[(-38.7,-36.1),(-30.6,-28.75),(-7.35,-5.4),(0,2.5)],FB,10.3,lod)
    # block at the south-east
    v=-64.8;m.box(52,54.6,v-.3,v+.5,FOOT,11.2,'stucco',WHT,'d');m.box(61.6,62.8,v-.3,v+.5,FOOT,11.2,'stucco',WHT,'d');m.box(54.6,61.6,v-.3,v+.5,3.8,11.2,'stucco',WHT,'lr')
    gable_(m,58.1,3.75,11.2,12.46,v-.35,v+.5,lod,False);piers(m,[(44.4,46.9),(67.6,70.2)],v,10.3,lod)
    if not lod:
        m.box(51.9,62.9,v-.38,v+.55,11.02,11.22,'metal',WHT2,'d')
        for a,b in ((52,54.6),(61.6,62.8)):m.box(a-.04,b+.04,v-.35,v,FOOT,.95,'block',BASE,'db')
    # lean-tos over the walk
    a,b,h,f0=2.5,29.3,26.4,-57.85;z0,z1=4.12,5.5
    m.poly([(a,f0,z0),(b,f0,z0),(h,FC,z1),(a,FC,z1)],'roof_seam',BLU);m.poly([(b,f0,z0),(b,FC,z0),(h,FC,z1)],'roof_seam',shade(BLU,.93))
    m.box(a,b,f0,FC,z0-.38,z0,'metal',WHT2,'bul')
    e0,e1,g0,g1=-42.3,-38.7,-57.9,-48.4;y0,y1=3.75,5.55
    m.poly([(e0,g0,y0),(e1,g0,y1),(e1,g1,y1),(e0,g1,y0)],'roof_seam',BLU);m.poly([(e0,g0,y0-.38),(e1,g0,y0-.38),(e1,g0,y1),(e0,g0,y0)],'stucco',WHT);m.poly([(e1,g1,y0-.38),(e0,g1,y0-.38),(e0,g1,y0),(e1,g1,y1)],'stucco',WHT)
    m.box(e0,e1,g0,g1,y0-.38,y0,'metal',WHT2,'furb')
    for u in (3.0,9.4,15.9,22.4,28.9):m.box(u-.2,u+.2,f0+.12,f0+.52,FOOT,z0-.38,'block',W1,'du')
    for v_ in (-57.4,-53.1,-48.9):m.box(e0+.12,e0+.52,v_-.2,v_+.2,FOOT,y0-.38,'block',W1,'du')
    if not lod:
        for i in range(1,43):
            u=a+i*.62
            if u<h:m.poly([(u-.025,f0+.03,z0+.045),(u+.025,f0+.03,z0+.045),(u+.025,FC,z1+.045),(u-.025,FC,z1+.045)],'metal',shade(BLU,1.12))
        for i in range(1,15):
            v_=g0+i*.63;m.poly([(e0+.03,v_+.025,y0+.045),(e0+.03,v_-.025,y0+.045),(e1,v_-.025,y1+.045),(e1,v_+.025,y1+.045)],'metal',shade(BLU,1.12))

def garden(m,lod):
    """Two shade houses with light panels, the racks round the yard, tables of plants."""
    f0=-52.9
    for r,e0,e1,k,z0,zr in ((-58.25,-65.3,-52,-22.95,4.42,7.52),(-71.95,-79.0,-65.3,-40.2,4.35,7.45)):
        for a,b in (((e0,z0),(r,zr)),((r,zr),(e1,z0))):
            m.poly([(a[0],f0,a[1]),(b[0],f0,b[1]),(b[0],k,b[1]),(a[0],k,a[1])],'metal_panel',PAN);m.poly([(b[0],f0,b[1]-.08),(a[0],f0,a[1]-.08),(a[0],k,a[1]-.08),(b[0],k,b[1]-.08)],'metal_panel','#dfe3df')
        for v,s in ((f0,1),(k,-1)):
            P=[(e0,v,z0-.1),(e1,v,z0-.1),(r,v,zr)];m.poly(P[::s],'metal_panel','#d5dad6');m.poly([(x,v+s*.06,z) for x,y,z in P][::-s],'metal_panel','#d5dad6')
        if lod:continue
        m.box(r-.12,r+.12,f0,k,zr-.03,zr+.07,'metal',STL,'d')
        N=round((k-f0)/6)
        for i in range(N+1):
            v=f0+.15+(k-f0-.3)*i/N
            for u in (e0+.12,e1-.12):m.box(u-.09,u+.09,v-.09,v+.09,-.2,z0-.1,'metal',STL,'du')
            if 0<i<N:m.box(e0+.2,e1-.2,v-.06,v+.06,z0-.28,z0-.1,'metal',STL,'lr')
        for i in range(1,2*N):                                                 # ribs between the panels
            v=f0+(k-f0)*i/(2*N)
            for a,b in (((e0,z0),(r-.12,zr-.05)),((r+.12,zr-.05),(e1,z0))):m.poly([(a[0],v-.03,a[1]+.03),(b[0],v-.03,b[1]+.03),(b[0],v+.03,b[1]+.03),(a[0],v+.03,a[1]+.03)],'metal','#aab0ac')
    fence(m,(-79.1,f0+.1),(-73.8,f0+.1),3.0,lod);fence(m,(-69.6,f0+.1),(-60.2,f0+.1),3.0,lod);fence(m,(-56,f0+.1),(-52,f0+.1),3.0,lod,ends=(1,0))
    w=-79.7;n=40.6
    fence(m,(w,-40),(w,1),5.9,lod,5.1);fence(m,(w,8),(w,n),5.8,lod,5.2);fence(m,(w,1),(w,8),2.8,lod,3.5,ends=(0,0));fence(m,(w,n),(-72.2,n),5.0,lod,4,ends=(0,0));fence(m,(w,f0+.1),(w,-40),3.0,lod,ends=(1,0));
    C=('#7c5a43','#a4473a','#dcd8cc','#6d7f6a','#c9a24a','#8c908c','#dcd8cc')
    if lod:m.box(w+.2,w+1.5,-39,0,.0,3.6,'wood','#8a7a62','d');m.box(w+.2,w+1.5,9,n-1,0,3.6,'wood','#8a7a62','d');return
    for a,b in ((-39.4,.6),(8.6,n-.6)):                                        # pallet racks behind the fence
        k=round((b-a)/2.7)
        for z in (2.0,4.0):m.box(w+.33,w+1.47,a+.06,b-.06,z-.12,z,'metal','#4a5a86','')
        for i in range(k+1):
            y=a+(b-a)*i/k;m.box(w+.3,w+.42,y-.05,y+.05,0,5.2,'metal','#4a5a86','d');m.box(w+1.38,w+1.5,y-.05,y+.05,0,5.2,'metal','#4a5a86','d')
            if i<k:
                for z in (0,2.0,4.0):
                    if (i*5+int(z))%7:goods(m,w+.95,y+(b-a)/k/2,z,1.1,2.2,1.15+.12*((i+int(z))%4),C[(i*3+int(z))%7])
    G=('#5b7a45','#6f8a4e','#4d6a3e','#7d8a55')
    for r,u in enumerate((-70.6,-66.8,-62.6)):                                 # tables of plants in the open yard
        for a,b in ((-19,-9),(-6.5,3)) if r else ((-36,-24),(-19,-9),(-6.5,3)):
            m.box(u-.65,u+.65,a,b,0,.5,'wood','#8a7a62','d');k=a+.15
            while k<b-1.2:m.box(u-.55,u+.55,k,k+1.2,.5,.85+.25*((int(k*3)+r)%3),'wood',G[(int(k)+r)%4],'d');k+=1.45
    for i in range(7):goods(m,-73.05,8.4+i*5,0,1.1,2.4,1.2+.4*(i%3),C[i%7])

BIG=[(u,v) for v in (32,-4.5,-33.5) for u in (-40.3,-17.2,11,30.2,53)]+[(-29.8,52.3),(10.9,52.3)]
SMALL=[(-33.7,-48),(-10.4,-49.3),(-6.6,-51.2),(-2.9,-48.6),(1.0,-51.3),(20.8,-47.6),(27.0,-50.9)]
SKY=[(u,v) for u in (-67.5,-61,-54.3) for v in (41,35.3,27.6,21.8,14.3,7.5)]+[(u,v) for u in (-48,-44) for v in (-33,-38.5,-43.7)]
def roofs(m,lod):
    for u,v in BIG:
        z=deck(u,v)
        if not lod:m.box(u-2.1,u+2.1,v-2.5,v+2.3,z-.1,z+.05,'roof_membrane','#c9c6bb','d')
        m.box(u-1.1,u+1.1,v-1.7,v+1.7,z+.05,z+1.5,'metal_panel','#b3b6b1','d')
        if lod:continue
        m.box(u-1.0,u+1.0,v-2.3,v-1.7,z+.45,z+1.3,'metal','#8b908d','b');m.box(u+1.1,u+1.13,v-1.3,v+1.3,z+.35,z+1.1,'metal','#777c79','l')
        for a in (-.5,.5):
            for b in (.2,1.1):m.tube((u+a,v+b,z+1.5),(u+a,v+b,z+1.62),.36,n=8,slot='metal',color='#4f5452')
    for u,v in SMALL:
        z=deck(u,v);m.box(u-.75,u+.75,v-.55,v+.55,z+.05,z+1.15,'metal_panel','#b3b6b1','d')
        if not lod:m.box(u-1.9,u+1.9,v-1.5,v+1.5,z-.1,z+.05,'roof_membrane','#c9c6bb','d');m.tube((u-.25,v,z+1.15),(u-.25,v,z+1.27),.36,n=8,slot='metal',color='#4f5452')
    if lod:return
    for u,v in SKY:z=deck(u,v);m.box(u-.62,u+.62,v-.62,v+.62,z-.1,z+.22,'metal',WHT2,'du');m.poly([(u-.62,v-.62,z+.22),(u+.62,v-.62,z+.22),(u+.62,v+.62,z+.22),(u-.62,v+.62,z+.22)],'glass','#b9c0bd')
    for u,v in ((-32,21),(32,21),(-32,-19.6),(30.4,-19.8),(-.8,-4.8)):z=deck(u,v);m.tube((u,v,z),(u,v,z+.7),.42,n=10,slot='metal',color='#9a9e9b',caps=False);m.tube((u,v,z+.7),(u,v,z+1.0),.68,.25,n=10,slot='metal',color='#8b908d')

def yards(m,lod):
    fence(m,(69.6,45.9),(69.6,62.4),3.9,lod,2.4,'#8a908c',chain=True);fence(m,(69.6,62.4),(37.0,62.4),3.9,lod,2.5,'#8a908c',ends=(0,1),chain=True);fence(m,(37,62.4),(31.6,56.5),3.9,1,3.6,'#8a908c',chain=True)
    m.box(-50.5,-40.0,59.3,61.6,-.5,2.05,'metal','#3f6350','d')                   # compactor
    if lod:return
    m.box(-43.2,-42.9,59.2,61.7,-.5,2.1,'metal','#2c473a','d')
    for i in range(5):goods(m,42+i*2.6,60.8,0,2.2,1.2,1.1+.4*(i%3),('#c9ad79','#a9aba5','#dcd8cc')[i%3])
    for i in range(4):m.box(62.0,63.2,48+i*3.6,51+i*3.6,0,.9+.4*(i%3),'wood',('#c9ad79','#a9aba5')[i%2],'d')
    C=('#b23a2e','#d9b62c','#2f6b46','#b23a2e')
    for i in range(10):                                                        # mowers and grills along the walk, seen in every aerial
        u=-35+i*1.35 if i<4 else -8.4+(i-4)*1.5;v=-60.2;m.box(u-.33,u+.33,v-.55,v+.1,.12,.5,'paint',C[i%4],'d');m.box(u-.2,u+.2,v-.3,v+.05,.5,.85,'paint','#2b2b2b','d')
    for i in range(6):goods(m,5.5+i*2.1,-59.2,0,1.4,1.1,1.0+.25*(i%3),('#dcd8cc','#7c5a43','#a4473a')[i%3])
    for u in (-22.6,-20.3,-15.8,-13.5,55.2,61.0):v=-60 if u<0 else -66.0;m.tube((u,v,-.1),(u,v,1.05),.09,n=8,slot='metal',color='#d8b02a')
    for u,v in ((39.6,-56.6),(43.9,-56.6),(43.9,-65.6)):m.tube((u,v,-.1),(u,v,1.1),.11,n=8,slot='metal',color='#d8b02a')

def draw(m,b,lod,pieces):body(m,lod);front(m,lod);garden(m,lod);roofs(m,lod);yards(m,lod)
draw.angle=A
build=turned(draw)
