"""Row housing north of Triangle Street (toa-10277): an L of small attached houses under low roofs, with upper rooms that stand up out of the
roof like boxes.

READ (record): attached housing, formerly of the town's housing authority; wooden. No page that describes the buildings was found.
MEASURED (2015 public laser scan): eaves 2.5 to 3.1 m, slopes of 27 degrees, ridges of 4.6 to 6.1 m; six upper boxes with their own small gable
 roofs of 7.3 to 8.3 m; the ground, level in the court and up to 1.9 m lower along the south and south-east.
MEASURED (record): the outline and one deck on the south side.
INFERRED: entries towards the court to the north and east, where the drive arrives; a cellar that shows on the low south side.
INVENTED: boards, colours, the number of homes and their doors, windows, door roofs, two back landings with steps, cellar windows, lamps, meters,
 heat pumps, vents and downspouts.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_3_common import *

NAME='cloud_downtown_3_rowhouses';IDS=['toa-10277'];A=-13.2
SEAT={'toa-10277':.30}   # the packer's own raise is 0.63 m; the scan shows the ground 0.33 m higher on the walls than that, so 0.63-0.33
WL='#a08f78';UP='#d8cfba';TR='#ebe6d9';RF='#58534e';BS='#a3a099';DK='#8f8371';DRS=('#5d2f2a','#2f4a55','#4c5a3a','#7a5a2c')
G0={0:[-.27,-.16,-.08],1:[-.08,-.01],2:[-.01,-.01],3:[-.01,.05,.19],4:[.19,.17],5:[.17,.21],6:[.21,.03],7:[.03,.02],8:[.02,-.14],9:[-.14,-.31,-.49,-.67,-.83],10:[-.83,-.37],11:[-.37,-.54,-1.21],12:[-1.21,-1.23,-1.49,-1.45,-1.69],13:[-1.69,-1.61],14:[-1.61,-1.98],15:[-1.98,-1.41,-.6],16:[-.6,-.23],17:[-.23,-.27]}
ENT=[('E',2.2),('E',6.2),('E',10.2),('N',2.6),('N',7.4),('N',13.2)]      # front doors: side, coordinate
BACK=[(2.6,0),(10.9,1)]                          # back doors on the south side with a landing

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,-.33)
    H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.2);K=.5
    ns=Body((-11.8,-.72,-.7,15.72),[W_(-11.4,2.88,K),E_(-1.09,3.08,K)],**H);n1=Body((-11.8,-5.05,15.2,22.2),[W_(-11.41,3.05,K),E_(-5.4,3.05,K)],**H)
    ns2=Body((-7.72,-.72,-4.5,-.4),[W_(-7.36,3.15,K),E_(-1.09,3.05,K)],**H);w1=Body((-7.65,-.4,-13.1,-.2),[S_(-12.74,3.0,K),N_(-.4,3.0,K)],**H)
    w2=Body((-.9,5.8,-13.1,-1.95),[S_(-12.74,3.0,K),N_(-2.29,2.9,K)],**H);w3=Body((5.5,10.6,-13.1,-1.95),[S_(-12.74,2.45,K),N_(-2.29,2.9,K)],**H)
    w4=Body((10.2,17.4,-13.1,.1),[S_(-12.74,2.45,K),N_(-.24,2.75,K)],**H);hs=[ns,n1,ns2,w1,w2,w3,w4]
    # upper boxes: outline of the walls, then a wall line and the eave height for the south and the north slope
    BX=dict(u1=((-7.65,-5.27,11.55,15.3),(11.6,7.75),(15.4,7.2)),u2=((-7.65,-5.5,-.3,3.52),(-.3,7.1),(3.4,6.3)),a=((-7.4,-3.3,-8.07,-5.02),(-8.0,7.5),(-5.1,7.2)),
        b=((-1.08,1.6,-9.12,-5.22),(-9.1,7.0),(-5.1,6.3)),c=((7.72,10.48,-8.72,-4.62),(-8.6,6.7),(-4.6,6.1)),d=((12.72,17.3,-7.42,-4.55),(-7.4,7.3),(-4.6,6.9)))
    U=[]
    for k,(r,s0,n0) in BX.items():
        bd=Body((r[0]-.12,min(r[1],17.11)+.12,r[2]-.12,r[3]+(.3 if k=='u1' else .12)),[S_(*s0,.45),N_(*n0,.45)],**dict(H,thick=.16));U.append((k,r,0,dict(bodies=[bd]+hs)))
    Z=tile(R,U+[('ns',(-12,-1.0,-.4,15.44),0,dict(bodies=[ns])),('n1',(-12,-5.0,15.44,23),0,dict(bodies=[n1]))],('main',0,dict(bodies=[ns2,w1,w2,w3,w4])))
    P=Plan(g,TR,dict(main=[(.95,2.2)],ns=[(.95,2.2)],n1=[(.95,2.2)],u1=[(5.65,6.85)],u2=[(5.5,6.6)]),
        at={('main','E'):[-1.8,-4.9,-7.3,-10.4],('ns','E'):[.5,4.2,8.2,11.7,13.3],('n1','E'):[17.0,20.4],('ns','N'):[-3.6],('n1','N'):[-10.0,-6.8],('ns','W'):[1.0,3.4,6.0,8.6,11.2,13.8],('n1','W'):[16.9,19.8],('ns','S'):[-9.4],('main','N'):[.9,4.15,5.65,9.1,11.5,15.3],('main','W'):[-2.4,-10.4],
            ('main','S'):[-6.6,-2.6,-.4,1.0,4.4,6.2,8.4,12.4,15.2],('u1','E'):[12.75,14.4],('u1','W'):[12.75,14.4],('u2','E'):[.6,2.1],('u2','W'):[.6,2.1]},
        doors=[('ns' if s=='E' else 'main',s,c,.95,2.05,DRS[i%4],dict(up=.12)) for i,(s,c) in enumerate(ENT)]+[('n1','E',18.7,.95,2.05,DRS[1],dict(up=.12)),('main','S',-5.0,1.7,2.05,'#d9d6cc',dict(z0=.12,nostep=True))]+[('main','S',c,.95,2.05,'#d9d6cc',dict(z0=.12,nostep=True)) for c,_ in BACK],
        more=[(k,s,c,z0,z0+1.15,1.0 if k in 'bc' else 1.15,(1,1)) for k,s,z0,cs in (('a','N',5.65,(-6.3,-4.4)),('a','S',5.8,(-6.3,-4.4)),('b','N',4.75,(-.42,.95)),('b','S',5.35,(-.42,.95)),('c','N',4.55,(8.4,9.8)),('c','S',4.98,(8.4,9.8)),('d','N',5.25,(13.8,16.1)),('d','S',5.55,(13.8,16.1))) for c in cs]
            +[('u2','S',-6.58,5.6,6.7,1.0,(1,1)),('u1','S',-6.46,6.0,7.15,1.0,(1,1)),('a','W',-6.55,6.15,7.15,1.0,(1,1)),('a','W',-6.55,.95,2.2,1.15,(1,1)),('d','E',-6.1,5.95,7.0,1.0,(1,1)),('b','W',-7.5,5.95,6.7,.7,(1,1)),('c','E',-7.0,5.8,6.5,.7,(1,1)),('d','W',-6.0,6.1,6.85,.7,(1,1)),('d','E',-6.2,.95,2.2,1.15,(1,1))],
        w=1.15,bars=(1,1),case=TR,depth=.09,edge=.4,low=dict(main=-.22,d=-.22,a=-.22))
    def look(z,nb,L,s,p0,p1):
        n=z['name'];nn=nb['name'] if nb else None
        if n in('main','n1') and nn or n=='ns' and nn in BX:return None
        o=P.ops(z,nb,L,s,p0,p1);X=P.X;G=P.G;on=P.on;up=n in BX
        if nb is None and up:o=[w for w in o if w['z1']<6.9 or n in 'ad']
        dx=list(P.dx)
        def dress(f,L,o):
            if lod:return
            if nb is not None:
                a,c=f.ends
                for t0,t1 in ((a+.002,a+.1),(c-.1,c-.002)):bx(f,t0,t1,0,.03,max(at(f.low,t0),at(f.low,t1))+.02,min(at(f.top,t0),at(f.top,t1))-.02,TR,'wood','bdu')
                return
            trimmed(f,L,o,TR,.1)
            for x,w,z0,h in dx:
                if w>1.5:continue
                back=s=='S'
                P0=(x-.95,x+.95);bx(f,*P0,0,1.05,z0+h+.16,z0+h+.24,TR,'wood','')
                f.poly([(P0[0],-1.12,z0+h+.245),(P0[1],-1.12,z0+h+.245),(P0[1],0,z0+h+.5),(P0[0],0,z0+h+.5)],'roof_asphalt',RF)
                for q in P0:bx(f,min(q,q-.07*(1 if q>x else -1)),max(q,q-.07*(1 if q>x else -1)),0,.07,z0+h-.55,z0+h+.16,TR,'wood','b')
                lamp(f,x+.72,z0+1.85)
            for k,c in (('E',5.02),('E',9.02),('N',4.9),('N',9.95),('S',5.3),('S',-1.5),('W',4.7),('W',12.5),('S',14.0)):
                if s==k and on(c,.2):spout(f,X(c),min(at(f.top,X(c)),9)-.42,TR)
            for k,c in (('E',-.35),('E',14.6),('N',14.1)):
                if s==k and on(c,.4):meter(f,X(c),n=2)
            for k,c in (('S',3.6),('S',9.7),('W',2.2),('W',9.9),('W',18.2),('S',-3.0)):
                if s==k and on(c,.6):condenser(f,X(c))
        return dict(color=UP if up and nb is not None else WL,slot='clapboard' if up and nb is not None else 'board_batten',ops=o,base=None if up and nb is not None else (.06,'block',BS),extra=dress)
    B=stand(m,Z,lod,-2.9,look,cope=TR,g=g);rl=None if lod else IRON
    # the deck of the record and two landings, all on posts, with steps
    def deck(u0,u1,v0,v1,z,sx):
        gz=g((u0+u1)/2,v0)-.35
        m.box(u0,u1,v0,v1,z-.2,z,'wood',DK,'');
        for u in (u0+.09,u1-.09,*(((u0+u1)/2,) if u1-u0>3 else ())):m.box(u-.07,u+.07,v0+.03,v0+.17,gz-.6,z-.2,'wood',DK,'du')
        flight(m,(sx-.5,v0),(sx+.5,v0),z-.004,g(sx,v0-1.6),rail=rl)
        if lod:return
        for p,q in (((u0+.06,v1-.05),(u0+.06,v0+.06)),((u0+.06,v0+.06),(sx-.55,v0+.06)),((sx+.55,v0+.06),(u1-.06,v0+.06)),((u1-.06,v0+.06),(u1-.06,v1-.05))):
            if math.dist(p,q)>.3:balustrade(m,p,q,z+.02,.92,DK,.15)
        for p in ((u0+.06,v0+.06),(u1-.06,v0+.06),(sx-.55,v0+.06),(sx+.55,v0+.06)):m.box(p[0]-.045,p[0]+.045,p[1]-.045,p[1]+.045,z,z+1.0,'wood',DK,'d')
    deck(-7.15,-3.5,-14.9,-12.8,.1,-4.4)
    for c,_ in BACK:deck(c-1.0,c+1.0,-14.2,-12.8,.1,c)
    if lod:return
    vents(m,B,((-4.2,8.4),(-4.0,4.6),(4.0,-6.0),(3.2,-9.0),(11.4,-4.0),(-7.6,18.6)))
draw.angle=A
build=turned(draw)
