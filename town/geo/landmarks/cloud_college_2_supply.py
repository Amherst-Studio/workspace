"""Amherst Farmers Supply, near South Pleasant Street, Amherst (toa-16776): a gabled house part with a double dormer, a long low store
and one long canopy over a loading dock. Each feature with its source: records/facts/amherst-farmers-supply.json.

READ      (town record; the shop's own pages) built in 1986 according to the town, the shop calls it a former railroad building; hardware,
          feed, garden and building materials.
MEASURED  (laser scan) store with a gable roof, ridge 7.6 m, eaves 4.45 south and 6.1 north; house part with a steep gable of 10.15 m; dormer
          with two equal small gables (9.0 m) and a shed roof between them; stair head; lean-to in the west; the canopy is the low south strip
          of the roof, hipped at the west end; ground; in the yard a small shed 3.2 m high and a box trailer.
SEEN      (photograph on the shop's front page; its camera was worked out from the measured corners, which gives the places) red ribbed metal
          roofs with snow guards, grey clapboard, white trim, three double windows in the dormer, white eave and soffit, dark brown posts with
          braces and beam, concrete dock 0.85 m high with a dark red edge, steps with a black rail, glazed door, four white windows, then a dark
          stone wall with small high windows, white downpipe, hanging lamps, bins with long-handled tools, bags on pallets, a hand truck;
          grey shed with an X-braced door and the sign BARGAIN BARN, white box trailer.
INFERRED  the shed and the trailer are the ones in the scan; dock, stone wall and canopy go on to the east end; posts of the far part.
INVENTED  north and east sides, loading doors and doors in the far part, the west lean-to's openings.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_college_2_common import *
from letters import sign

NAME='cloud_college_2_supply';IDS=['toa-16776'];A=-6.62
SEAT={'toa-16776':-.44}
SID='#959896';TRM='#e0dfda';RF='#8c3338';RED='#a32a2b';CON='#aaa59a';ROL='#cfcdc3';STO='#5f554c';WD='#3d2a22';EDGE='#5a2a27';SOF='#cfcdc6'
G0={0:[-.5,-.36,-.46,-.37,-.32,-.3,-.25,-.13,.02,.1],1:[.1,.1],2:[.1,.14],3:[.14,.09,-.14],4:[-.14,-.11],5:[-.11,-.32],
 6:[-.32,-.39,-.4,-.48,-.66,-.72,-.74,-.77,-.81,-.87,-.93],7:[-.93,-.8,-.45,-.5]}
ST=-11.85;WV=-5.5;FL=.85;SO=4.14;PV=-8.8

# ------------------------------------------------------------ small things
def hsh(*a):
    x=math.sin(sum(k*c for k,c in zip(a,(12.9898,78.233,37.719))))*43758.5453;return x-math.floor(x)
def bags(m,u,v,z,w,d,n,cols,pallet=True):
    """A stack of filled bags, n layers, on a pallet."""
    if pallet:
        for k in (-1,0,1):m.box(u-w/2,u+w/2,v+k*(d/2-.06)-.05,v+k*(d/2-.06)+.05,z,z+.09,'wood','#8f7a5c','d')
        m.box(u-w/2,u+w/2,v-d/2,v+d/2,z+.09,z+.12,'wood','#9b8666','');z+=.12
    for i in range(n):
        e=.05*hsh(u*3.1+i,v,1.7);s=.05*hsh(i,u,v);c=w*(.5+(.12 if i%2 else -.1)+.08*hsh(v,i,u))
        for a,b,k in ((0,c,0),(c,w,1)):
            m.box(u-w/2+a+s+.012,u-w/2+b-e*.6-.012,v-d/2+e+s*.5,v+d/2-e,z+i*.13,z+i*.13+.12,'paint',cols[int(hsh(i,k*3+u,v)*len(cols)*.999)],'d' if i else '')
def beam(m,a,b,w,z0,z1):
    """Squared timber between two points of the plan."""
    if abs(a[1]-b[1])<.01:m.box(min(a[0],b[0]),max(a[0],b[0]),a[1]-w/2,a[1]+w/2,z0,z1,'wood',WD)
    else:m.box(a[0]-w/2,a[0]+w/2,min(a[1],b[1]),max(a[1],b[1]),z0,z1,'wood',WD)
def brace(m,u,v,du,dv,z,l=.8):
    m.tube((u,v,z-l),(u+du*l,v+dv*l,z),.075,n=4,slot='wood',color=WD,caps=False)

def canopy(m,lod):
    E=25.4
    m.poly([(u,v,SO) for u,v in ((-27.25,WV),(E,WV),(E,-9.83),(-27.25,-9.83))],'paint',SOF)                       # flat soffit, seen from below
    m.poly([(u,v,SO) for u,v in ((-27.25,-5.12),(-23.6,-5.12),(-23.6,WV),(-27.25,WV))],'paint',SOF)
    m.poly([(E,-9.83,SO),(E,WV,SO),(E,WV,5.3),(E,-9.83,4.3)],'wood',TRM)
    m.poly([(-23.6,-5.12,SO),(-27.25,-5.12,SO),(-27.25,-5.12,4.35),(-23.6,-5.12,5.3)],'wood',TRM);m.poly([(-27.255,-5.1,SO),(-27.255,-9.86,SO),(-27.255,-9.86,4.3),(-27.255,-5.1,4.3)],'wood',TRM)
    front=[-26.5,-24.2,-21.25,-17.0,-12.55]
    far=[-3.5,5.5,14.5,23.6]
    for u in front+far:m.box(u-.12,u+.12,PV-.12,PV+.12,FL-.02,SO,'wood',WD,'du')
    for u in (-26.5,-24.2):m.box(u-.12,u+.12,-6.12,-5.88,FL-.02,SO,'wood',WD,'du')
    if lod:return
    for a,b in (((-26.38,PV),(-24.32,PV)),((-24.08,PV),(-21.37,PV)),((-21.13,PV),(-17.12,PV)),((-16.88,PV),(-12.67,PV)),((-26.5,PV+.12),(-26.5,-6.12)),((-24.2,PV+.12),(-24.2,-6.12))):beam(m,a,b,.2,3.84,SO-.004)
    for i,u in enumerate(front):
        for s in (-1,1):
            if (i or s>0) and (i<4 or s<0):brace(m,u,PV,s,0,3.86)
    for u in (-26.5,-24.2):brace(m,u,PV,0,1,3.86);brace(m,u,-6,0,-1,3.86)
    for u in far:
        for s in (-1,1):brace(m,u,PV,s,0,SO,.9)
    for u in (-20.2,-15.8,-11.5,-22.6):                                                                             # hanging lamps
        m.tube((u,-6.9,3.55),(u,-6.9,SO),.012,n=3,slot='metal',color=IRON,caps=False);m.tube((u,-6.9,3.42),(u,-6.9,3.58),.2,.05,n=8,slot='metal',color='#dcd9cf')
    m.box(-27.25,25.7,-9.91,-9.87,4.33,4.41,'metal',RF);m.box(-27.31,-27.27,-9.91,-5.08,4.36,4.45,'metal',RF)
    P=[(-25.6,-9.86,4.2),(-25.75,-9.72,3.95),(-26.3,-9.4,3.3),(-26.3,-9.4,FL)]
    for a,b in zip(P,P[1:]):m.tube(a,b,.055,n=6,slot='metal',color=TRM,caps=False)

def dock(m,lod,g):
    F=-9.57;K=-8.98
    top=[(-27.0,F),(-14.2,F),(-13.6,K),(25.2,K),(25.2,WV),(-27.0,WV)]
    m.poly([(u,v,FL) for u,v in top],'concrete','#8f8b83');m.poly([(u,v,FL) for u,v in ((-27.0,WV),(-23.6,WV),(-23.6,-5.17),(-27.0,-5.17))],'concrete','#8f8b83')
    for a,b in (((-27.0,-5.17),(-27.0,F)),((-27.0,F),(-14.2,F)),((-14.2,F),(-13.6,K)),((-13.6,K),(25.2,K)),((25.2,K),(25.2,WV)),((-23.6,-5.17),(-27.0,-5.17))):
        def fn(f,L,a=a):
            q(f,0,L,-1.9,FL,0,CON,'concrete')
            if lod or L<1:return
            if a[0]>-27.1 and a[1]<-8:
                x0=4.6 if a[1]==F else 0;bx(f,x0,L,0,.05,FL-.17,FL+.006,EDGE,'wood','b')
                for i in range(1,int(L/2.4)):q(f,i*2.4-.012,i*2.4+.012,-.6,FL-.18,.004,'#87827a','concrete')      # joints
        face(m,a,b,fn)
    flight(m,(-24.1,F),(-22.6,F),FL,g(-23.3,-10.8),color=CON,rail=None)
    if lod:return
    def pipe(P,r=.022):
        for a,b in zip(P,P[1:]):m.tube(a,b,r,n=5,slot='metal',color=IRON,caps=False)
    zg=g(-22.6,-10.9)
    pipe([(-22.55,-9.0,FL+.95),(-22.55,F,FL+.95),(-22.55,-10.75,zg+.95),(-22.55,-10.75,zg-.2)]);pipe([(-22.55,F,FL),(-22.55,F,FL+.95)]);pipe([(-22.55,-9.0,FL),(-22.55,-9.0,FL+.95)]);pipe([(-22.55,F,FL+.45),(-22.55,-10.75,zg+.45)])
    for z in (.5,.95):pipe([(-26.38,PV-.3,FL+z),(-24.32,PV-.3,FL+z)])
    for u in (-26.35,-24.35):pipe([(u,PV-.3,FL),(u,PV-.3,FL+.95)])

def goods(m,g):
    for i in range(6):                                                                                              # clay bins with long-handled tools
        u=-26.05+i*.3;m.box(u-.12,u+.12,-8.75,-8.5,FL,FL+.55,'stucco','#a4634a','d')
        for k in range(4):
            a=hsh(i,k,2.2)-.5;b=hsh(k,i,4.4)-.5;h=1.35+.45*hsh(i,k,7.7);c=('#b38d5c','#a07a4b','#2f4a3a','#8d9194')[(i+k)%4]
            m.tube((u+a*.12,-8.62+b*.12,FL+.3),(u+a*.5,-8.62+b*.35,FL+h),.017,n=4,slot='wood',color=c,caps=False)
            if k<2:m.box(u+a*.5-.1,u+a*.5+.1,-8.64+b*.35,-8.61+b*.35,FL+h-.02,FL+h+.24,'metal',('#3b3f42','#2f5542','#6d7276')[(i+2*k)%3])
    GW=('#c9ccc4','#56705f','#aab5a9');RW=('#cfc6c1','#a87378','#c2a5a4');YW=('#b3975f','#cbc2aa','#beab80')
    for u,v,w,d,n,c in ((-27.3,-11.3,1.3,1.1,8,GW),(-25.5,-11.2,1.3,1.0,5,RW),(-21.6,-10.5,1.1,1.0,4,YW),(-20.3,-10.4,1.1,1.0,6,YW),(-19.0,-10.4,1.1,1.0,4,RW),
                        (-10.9,-10.1,1.2,1.1,12,('#ced1d4','#c4c8cd','#b58b8d')),(-9.1,-10.1,1.2,1.1,3,('#d3d8de','#b9c3cf')),(-7.9,-10.0,1.1,1.0,9,('#6d5646','#7b6250'))):bags(m,u,v,g(u,v)+.01,w,d,n,c)
    for u,n,c in ((-15.9,6,('#a08b57','#93804f')),(-15.0,3,('#6e8560','#7d9270')),(-13.6,5,('#48666c','#587880')),(-10.4,7,('#d5d4cf','#c3c3bf')),(-9.3,8,('#dadad6',)),(-7.6,6,('#d5d4cf','#c9c5ba')),(-5.6,7,('#d6d5d1',)),(-1.0,5,('#8f8a80','#a39d91'))):bags(m,u,-6.35 if u<-14 else -6.6,FL,.75,.5,n,c,False)
    u,v=-19.6,-7.2                                                                                                  # hand truck with a load
    m.box(u-.75,u+.75,v-.35,v+.35,FL+.24,FL+.3,'wood','#7a4b39')
    for a in (-.55,.55):
        for b in (-.28,.28):m.tube((u+a,v+b-.02,FL+.11),(u+a,v+b+.02,FL+.11),.11,n=8,slot='metal',color='#26282a')
    for b in (-.3,.3):m.tube((u-.72,v+b,FL+.3),(u-.8,v+b,FL+1.0),.02,n=4,slot='metal',color=IRON,caps=False)
    m.tube((u-.8,v-.3,FL+1.0),(u-.8,v+.3,FL+1.0),.02,n=4,slot='metal',color=IRON);bags(m,u+.1,v,FL+.3,.9,.55,2,('#6a3a3c','#54613f'),False)

def barn(m,lod,g):
    """The small shed west of the canopy, its door to the yard (south)."""
    u0,u1,v0,v1=-32.4,-30.5,-8.5,-5.6;c=(u0+u1)/2;z=.33;e=2.35;r=3.2;s=(r-e)/(c-u0);S='#8e908e'
    Q=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
    for i,(a,b) in enumerate(zip(Q,Q[1:]+Q[:1])):
        def fn(f,L,i=i):
            f.poly([(0,0,-.3),(L,0,-.3),(L,0,e),*([(L/2,0,r)] if i in(0,2) else []),(0,0,e)],'board_batten',S)
            if lod or i:return
            q(f,.1,.62,z+.05,z+1.95,.01,'#1c1d1e','paint')                                                           # the open half
            bx(f,.62,1.62,0,.06,z+.05,z+1.95,'#c5c6c2','board_batten','b')
            for x in (.62,1.52):bx(f,x,x+.1,.06,.085,z+.05,z+1.95,TRM,'wood','b')
            for h in (z+.05,z+.95,z+1.85):bx(f,.72,1.52,.06,.085,h,h+.1,TRM,'wood','blr')
            for h0,h1 in ((z+.15,z+.95),(z+1.05,z+1.85)):
                f.tube((.75,-.075,h0),(1.49,-.075,h1),.035,n=4,slot='wood',color=TRM,caps=False)
                f.tube((1.49,-.085,h0),(.75,-.085,h1),.035,n=4,slot='wood',color=TRM,caps=False)
            bx(f,.3,1.72,.09,.11,z+1.62,z+2.24,'#e4e4e0','paint','b')
        face(m,a,b,fn)
    for s0 in (-1,1):
        P=[(c+s0*(c-u0+.15),v0-.12,e-.15*s),(c,v0-.12,r),(c,v1+.12,r),(c+s0*(c-u0+.15),v1+.12,e-.15*s)]
        P=[(a,b,h+.05) for a,b,h in P];m.poly(P if s0<0 else P[::-1],'roof_seam',RF)
        if not lod:
            for v in (v0-.12,v1+.12):
                T=[(c+s0*(c-u0+.15),v,e-.15*s-.08),(c,v,r-.08),(c,v,r+.05),(c+s0*(c-u0+.15),v,e-.15*s+.05)];k=(s0<0)==(v<-7);m.poly(T if k else T[::-1],'wood',TRM)
            m.poly([(P[3][0],P[3][1],P[3][2]),(P[0][0],P[0][1],P[0][2]),(P[0][0],P[0][1],P[0][2]-.13),(P[3][0],P[3][1],P[3][2]-.13)][::1 if s0<0 else -1],'wood',TRM)
    if not lod:
        for t,h in (('BARGAIN',z+1.95),('BARN',z+1.68)):sign(m,t,u0+1.01,v0-.11,h,.19,0,.01,'paint','#b3252c','serif',lod)
def trailer(m,lod,g):
    u0,u1,v0,v1=-6.2,-.7,-13.2,-11.0;z=g(-3.4,-12)
    m.box(u0,u1,v0,v1,z+.55,z+3.3,'metal_panel','#dcdcd8')
    if lod:return
    m.box(u0-.012,u1+.012,v0-.02,v1+.02,z+.5,z+.62,'metal','#8d9092');m.box(u0-.03,u0,v0+.08,v1-.08,z+.65,z+3.2,'metal','#cfd0cd','r');m.box(u0-.05,u0-.03,(v0+v1)/2-.02,(v0+v1)/2+.02,z+.7,z+3.1,'metal','#77797a','r')
    for s,v in ((-1,v0),(1,v1)):
        for u in (-4.1,-3.25):m.tube((u,v+s*.02,z+.36),(u,v+s*.2,z+.36),.36,n=12,slot='metal',color='#232526');m.tube((u,v+s*.2,z+.36),(u,v+s*.21,z+.36),.17,n=8,slot='metal',color='#b9bbbb')
        m.box(-4.6,-2.75,min(v+s*.01,v+s*.25),max(v+s*.01,v+s*.25),z+.78,z+.84,'metal','#c9cac7')
    for v in (v0+.3,v1-.3):m.tube((u1,v,z+.5),(u1+1.2,-12.1,z+.45),.05,n=4,slot='metal',color='#2b2d2e')
    m.tube((u1+1.0,-12.1,z),(u1+1.0,-12.1,z+.9),.04,n=6,slot='metal',color='#77797a')

# ------------------------------------------------------------ the building
def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,-.44);k_=dict(slot='roof_seam',color=RF,trim=TRM,thick=.24)
    main=Body((ST+.05,25.42+.3,-9.57-.3,9.73+.25),[S_(-9.57,4.45,.2475),N_(9.73,6.1,.245)],**k_)
    low=Body([(-27.27,-9.87),(ST+.05,-9.87),(ST+.05,3),(-22.68,3),(-22.68,-5.1),(-27.27,-5.1)],[S_(-9.57,4.45,.2475),W_(-27.12,4.5,.26)],**k_)
    tall=Body((-22.68-.3,ST+.25,-6.0,9.73+.35),[S_(1.95,10.15,.68),N_(9.73,5.02,.66)],**k_)
    dL=Body((-21.37,-17.4,WV-.3,1.6),[W_(-21.05,7.9,.7),E_(-17.85,7.9,.7)],**dict(k_,thick=.18))
    dR=Body((-17.4,-13.43,WV-.3,1.6),[W_(-16.95,7.9,.7),E_(-13.75,7.9,.7)],**dict(k_,thick=.18))
    dM=Body((-19.3,-15.5,WV-.3,1.6),[S_(-5.6,8.19,.19)],**dict(k_,thick=.18))
    head=Body((ST-.4,-10.05+.12,-1.45-.1,2.9+.1),[E_(-10.05,7.72,.22)],**dict(k_,thick=.16))
    lean=Body((-25.03-.25,-22.68,-5.09,9.29+.25),[W_(-25.03,4.35,.261)],**k_)
    Z=tile(R,[('dormer',(-21.05,-13.75,WV,.2),0,dict(bodies=[dL,dR,dM,tall])),('head',(ST,-10.05,-1.45,2.9),0,dict(bodies=[head,main])),('lean',(-26,-22.68,-5.15,10),0,dict(bodies=[lean])),
        ('canopy',[(-28,-10.5),(27,-10.5),(27,WV),(-23.6,WV),(-23.6,-5.15),(-28,-5.15)],0,dict(bodies=[low,main],open=True)),
        ('shop',(-23.6,ST,WV,10),0,dict(bodies=[tall,low])),('end',(ST,-9.2,WV,-1.45),0,dict(bodies=[main]))],('store',0,dict(bodies=[main])))
    w=dict(frame=TRM,depth=.1,case=TRM);dr=dict(door=True,frame=TRM,depth=.18,case=TRM,nostep=True)
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];X=along(s,p0);out=nb is None;dk=nb is not None and nb['name']=='canopy';slot,col='clapboard',SID
        if n=='shop' and dk and s=='S':o=[W(X(-21.75),1.05,FL+.03,3.05,leaf='#3b4244',**dr)] if L>2 else []
        elif n=='end' and dk:o=[W(X(-10.9),.92,1.68,3.2,bars=(0,1),**w)]
        elif n=='store' and dk:
            slot,col='stone',STO
            o=[W(X(u),.95,2.95,3.4,bars=(0,0),frame='#4a3c33',depth=.12,sill=False,head=None) for u in (-4.6,-1.7,1.8)]+[W(X(-8.3),1.3,FL+.03,3.1,leaf='#4b3a30',solid=True,**dict(dr,case=None,frame=WD))]
            o+=[roll(X(u),3.0,FL+.03,3.7,leaf=ROL,light=1,case=TRM) for u in (6.5,15.5)]+[W(X(u),.95,2.95,3.4,bars=(0,0),frame='#4a3c33',depth=.12,sill=False,head=None) for u in (10.5,19.5,22.3)]
        elif n=='store' and out:
            if s=='N':
                P=bays(L,8,.6);o=[roll(P[i],3.4,.12,3.7,leaf=ROL,light=1,case=TRM) for i in (1,2,5)]+[W(P[i],1.0,.25,2.35,leaf='#4b5557',**dict(dr,solid=True,nostep=False)) for i in (4,)]+[W(x,1.9,3.0,3.9,bars=(1,0),**w) for i,x in enumerate(P) if i in(0,3,6,7)]
            elif s=='E':c=L/2;o=[roll(c+1.5,4.2,.1,4.0,leaf=ROL,light=1,case=TRM),W(c-4.2,1.0,.15,2.25,leaf='#4b5557',**dict(dr,solid=True,nostep=False))]+[W(c+t+1.5,1.2,4.75,5.75,bars=(1,0),**w) for t in (-1.3,1.3)]
        elif n=='shop':
            if s=='N':o=[W(x,.95,1.0,2.6,bars=(0,1),**w) for x in bays(L,4,.8)]
            elif s=='W' and nb is not None:o=[W(X(u),.95,5.9,7.4,bars=(0,1),**w) for u in (0,3.9)]
        elif n=='dormer' and s in 'S':o=[W(X(u),1.72,5.78,7.38,bars=(1,1),**w) for u in (-19.62,-17.4,-15.18)]+[W(X(u),.92,1.68,3.2,bars=(0,1),**w) for u in (-19.3,-16.95,-14.6)]
        elif n=='lean':
            if s=='W':o=[W(x,.95,1.0,2.6,bars=(0,1),**w) for x in bays(L,4,.6)];x=X(-3.0);o=free(o,(x-1.2,x+1.2,0,4))+[W(x,1.0,.55,2.65,leaf='#4b5557',**dict(dr,solid=True,nostep=False))]
            elif s=='N':o=[W(L/2,1.0,1.0,2.4,bars=(0,1),**w)]
            elif s=='S':o=[W(L/2,.75,FL+.75,3.2,bars=(0,1),**w)]
        gx=lambda x:g(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L)
        for i,d in enumerate(o):                                              # loading doors at the level of the yard
            if d.get('roll') and out:o[i]=dict(d,z0=round(max(gx(d['x0']),gx(d['x1']))+.05,2),nostep=True)
        hb=.78 if n in('lean','shop') else .42
        def dress(f,L,o):
            if lod:return
            if n=='dormer' and s=='S':
                trimmed(f,L,[d for d in o if d['z0']>5],TRM,5.62,True);f.tube((X(-15.35),-.02,8.35),(X(-15.35),-.35,8.3),.03,n=4,slot='metal',color=IRON);f.tube((X(-15.35),-.35,8.22),(X(-15.35),-.35,8.4),.12,.05,n=8,slot='metal',color=IRON);return
            if slot=='stone':return
            trimmed(f,L,o,TRM,FL+.12 if dk else hb,not dk)
            if dk:
                if n=='shop' and s=='S' and L>2:bx(f,0,.13,0,.03,FL,SO,TRM,'wood','b')
                return
            if not out:return
            for d in o:
                if d.get('door'):
                    x=(d['x0']+d['x1'])/2
                    if d.get('roll'):bx(f,x-.2,x+.2,.05,.35,d['z1']+.3,d['z1']+.5,IRON,'metal','b')
                    else:lamp(f,d['x1']+.45,d['z0']+1.8)
                    if d.get('roll') and s=='N':
                        for t in (d['x0']-.3,d['x1']+.3):f.tube((t,-.35,-.6),(t,-.35,1.0),.1,n=8,slot='metal',color='#c9a93e')
            if n=='store' and s=='N':
                for x in (.4,L*.5):spout(f,x,5.6,TRM)
                P=bays(L,8,.6)
                for k in range(3):bx(f,P[3]-1.0,P[3]+.6,.5,1.6,-.2+k*.42,.18+k*.42,'#9b8159','wood','')
            if n=='store' and s=='E':meter(f,1.0,n=2)
        return dict(color=col,slot=slot,ops=o,base=(hb,'concrete',CON) if out else None,extra=dress)
    B=stand(m,Z,lod,-1.9,look,cope=TRM,g=g)
    canopy(m,lod);dock(m,lod,g);barn(m,lod,g);trailer(m,lod,g)
    if lod:return
    goods(m,g)
    for u in (-4,6,16):m.tube((u,3.5,7.4),(u,3.5,8.0),.32,n=10,slot='metal',color=METAL);m.tube((u,3.5,8.0),(u,3.5,8.15),.45,.12,n=10,slot='metal',color=METAL)
    m.box(-5.9,-5.2,3.9,4.6,7.2,8.0,'metal_panel','#8b918d','d')
    for r_,v in ((0,-4.9),(1,-3.2),(2,-1.5)):                                                                       # snow guards on the steep roof
        for u in [-22.5+.42*i+.2*(r_%2) for i in range(3)]+[-13.2+.42*i+.2*(r_%2) for i in range(3)]:
            z=10.15+.68*(v-1.95);m.box(u-.05,u+.05,v-.03,v+.03,z-.02,z+.09,'metal','#6d272b','d')
draw.angle=A
build=turned(draw)
