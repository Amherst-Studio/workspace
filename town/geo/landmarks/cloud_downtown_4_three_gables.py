"""The house with three gables on Lincoln Avenue, Amherst (toa-9339), 1905.

READ (record and a public listing, text only): two storeys, built 1905, vinyl siding, asphalt shingles, gabled roof.
MEASURED (2015 public laser scan): a hipped roof that rises to a point of 11.4 m, eaves 7.8 m; steep gables to the west (street), north and south that
 stand in the wall planes, each 10.6 m; the east wing, hipped, ridge 9.6 m, eaves 7.0 m; the long south porch, 4.3 to 4.6 m; the west entry porch, 4.3 to
 4.5 m; the flat link on the north, 4.4 m; the low garage at the back, eaves 2.9 m, ridge 4.4 m; chimneys of 12.7 and 11.8 m; the raised deck at the south-east.
MEASURED (record): the outline, the deck and all four stairs.
INFERRED: walls .45 m inside the eaves; the east end of the south porch closed in as a sun room; garage doors towards the street.
INVENTED: blue-grey siding with shingled gables and white trim, porch columns with solid shingled rail, window sizes (1/1), a round window, red door,
 meters, vents, spouts, lamps, solar panels are not added.
SEAT: the model keeps the heights of the scan; the game ground is .20 m lower than that.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_4_common import *

NAME='cloud_downtown_4_three_gables';IDS=['toa-9339'];A=10.2;SEAT={'toa-9339':-.20}
WL='#8896a1';TR='#ecece6';SG='#b9c0c2';RF='#55575b';DR='#8a3a2c';BS='#96928a';BRK='#90564a';FL='#7f8488';F=1.05;U=4.15

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,-.20)
    H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.22);L_=dict(H,thick=.15)
    ma=Body((-9.15,1.2,-6.1,5.7),[(.774,0,14.79),(-.64,0,8.72),(0,.76,12.2),(0,-.8,12.3)],**H)
    def gb(s,c,h,front,back,top,k):
        e=top-h*k;lo,hi=min(front,back),max(front,back);a,bb=c-h,c+h
        return Body((a,bb,lo,hi) if s in 'NS' else (lo,hi,a,bb),[W_(a,e,k),E_(bb,e,k)] if s in 'NS' else [S_(a,e,k),N_(bb,e,k)],**L_)
    GG=[('S',-4.25,2.05,10.62,.84,-6.1,-2.0),('N',-4.1,2.0,10.62,.84,5.7,1.6),('W',-.2,1.95,10.62,.9,-9.15,-5.4)];G=[gb(s,c,h,f0,b0,t,k) for s,c,h,t,k,f0,b0 in GG]
    ea=Body((.2,6.05,-5.15,1.65),[(0,.833,11.13),(0,-.83,8.35),(-.833,0,12.03)],**H)
    lk=Body((.75,5.5,1.0,3.0),[(0,-.16,4.78)],**L_);ga=Body((4.6,12.33,2.55,10.65),[(0,.41,1.63),(0,-.41,7.15)],**L_)
    sp=Body((-8.9,5.35,-8.95,-4.5),[(0,.101,5.17)],**L_);wp=Body((-11.3,-8.5,-2.5,2.25),[(.108,0,5.5)],**L_)
    for q_ in [ma,ea]+G:q_.cheek=('wall_shingle',SG)
    Z=tile(R,[('main',(-8.65,.75,-5.65,5.25),0,dict(bodies=[ma,ea]+G)),('wing',(.75,5.6,-4.7,1.2),0,dict(bodies=[ea,ma])),('sun',(1.6,5.0,-8.6,-4.7),0,dict(bodies=[sp])),
              ('garage',(4.95,12.0,2.9,10.3),0,dict(bodies=[ga])),('link',(.75,5.4,1.2,2.95),0,dict(bodies=[lk]))],('porch',0,dict(open=True,bodies=[sp,wp])))
    one=lambda x,a,c,w=.95,br=(0,1),**k:W(x,w,a,c,bars=br,frame=TR,depth=.1,sill=False,head=None,**k)
    dr=lambda x,z0,w=1.0,h=2.15,leaf=DR,glass=True,**k:door(x,z0,w,h,leaf,TR,glass,**dict(dict(sill=False,head=None,depth=.12),**k))
    LO=(F+.65,F+2.35);UP=(U+.55,U+2.15)
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];nn=nb['name'] if nb else None;o=[];ok=lambda t,q_=.7:q_<X(t)<L-q_
        pl=lambda t,a,c,w=.95,**k:[one(X(t),a,c,w,**k)] if ok(t,w/2+.2) else []
        if n=='main':
            if s=='W':
                o=pl(-.66,8.35,9.55,.68,gab=1)+pl(.26,8.35,9.55,.68,gab=1)+pl(-.2,*UP,1.25,br=(1,1))+pl(-4.0,*UP)+pl(3.6,*UP)+pl(3.6,*LO,1.5,br=(1,1))+pl(-4.25,*LO,1.5,br=(1,1))
                if ok(.55) and nn=='porch':o+=[dr(X(.55),F,1.05,2.2)]+pl(-1.15,*LO)
            if s=='S':
                o=pl(-4.25,8.3,9.7,1.0,gab=1)+[w for t in (-7.4,-5.2,-3.3,-.6) for w in pl(t,*UP)]
                o+=[w for t in (-7.4,-1.2) for w in pl(t,*LO,1.5,br=(1,1))]+([dr(X(-4.3),F,1.0,2.15)] if ok(-4.3) and nn=='porch' else [])
            if s=='N':
                o=pl(-4.1,8.3,9.7,1.0,gab=1)+[w for t in (-7.5,-1.0) for w in pl(t,*UP)]+pl(-4.9,U-1.0,U+.85,.8,stair=1)+pl(-3.3,U+.65,U+1.65,.7)+[w for t in (-7.5,-.9) for w in pl(t,*LO)]+pl(-2.6,F+1.0,F+2.1,.7)+[one(X(t),.42,.85,.8,(1,0),low=1) for t in (-6.2,-1.8) if ok(t)]
                if ok(-4.9):o=[w for w in o]
            if s=='E':o=pl(3.1,*UP)+pl(4.2,*LO)
        elif n=='wing':
            if s=='E':o=[w for t in (-3.6,.1) for w in pl(t,U+.3,U+1.9)]+pl(-1.75,U+.75,U+1.75,.7)+pl(-3.3,*LO,1.5,br=(1,1))+pl(.2,*LO)
            if s=='S':o=pl(1.8,U+.8,U+2.15)+pl(4.3,U+.8,U+2.15)+([] if nn=='sun' else pl(1.2,*LO,.7))
            if s=='N':o=pl(2.0,U+.55,U+1.95)+pl(4.4,U+.55,U+1.95)
        elif n=='sun':
            if s=='S':o=[one(X(t),F+.7,F+2.4,.62,(0,1),row=1) for t in (2.09,2.9,3.71,4.52)]
            if s=='W':o=[one(X(t),F+.7,F+2.4,.8,(0,1),row=1) for t in (-8.0,-7.0)]
            if s=='E':o=[one(X(t),F+.7,F+2.4,.75,(0,1),row=1) for t in (-7.95,-7.05)]+[dr(X(-5.8),F,.95,2.1,leaf=TR,nostep=True)]
        elif n=='link':
            if s=='N':o=[dr(X(2.0),F-.1,.95,2.1,leaf=TR)]+pl(3.6,F+.9,F+2.0,.8)
            if s=='E':o=[]
        elif n=='garage':
            if s=='W':o=[W(X(t),2.5,.0,2.12,door=True,frame=TR,leaf='#d9dad4',solid=True,depth=.1,sill=False,head=None,nostep=True,gar=1) for t in (4.6,8.2) if ok(t,1.35)]
            if s=='N':o=[one(X(t),.95,2.15,.85) for t in (7.0,10.0)]
            if s=='S':o=[one(X(t),.95,2.15,.85) for t in (8.2,10.4)]
            if s=='E':o=[dr(X(4.4),.28,.9,2.0,leaf='#6c7a83',nostep=True)]+[one(X(t),1.0,2.1,1.3,(1,1)) for t in (7.9,)]
        def dress(f,L,o):
            if lod:return
            a,c=f.ends;a+=.012;c-=.012;tall=n in('main','wing');K=[w for w in o if not w.get('gar')]
            crowned(f,[w for w in K if w.get('row') or w.get('low') or w.get('stair')],TR,'plain',.05,.03);crowned(f,[w for w in K if not w.get('row') and not w.get('low') and not w.get('stair')],TR,'cap' if tall else 'plain',.1,.04,.1)
            if tall:
                belt(f,o,a,c,U-.12,U+.03,.03,TR,'wood')
                for ss,t,h,top,k,f0,b0 in GG:
                    if n=='main' and s==ss and ok(t,1.0):
                        x=X(t);h_=h-.06;v_=Flat(f,[[(x-h_,top-h_*k),(x,top)],[(x,top),(x+h_,top-h_*k)]])
                        S_=Polygon([(x-h_+.0,7.95),(x+h_-.0,7.95),(x+h_-.0,top-h_*k-.24),(x,top-.24),(x-h_+.0,top-h_*k-.24)]);skin(f,o,S_,SG,'wall_shingle',.035,.115)
                        verge(v_,.43,TR,0,.2,'plain',up=.0);bx(f,x-h_-.04,x+h_+.04,0,.1,7.72,7.94,TR,'wood','')
                        for e in (-1,1):bx(f,min(x+e*h_,x+e*(h_-.13)),max(x+e*h_,x+e*(h_-.13)),0,.05,7.945,top-h_*k-.2,TR,'wood','bdu')
                E_s=[(X(t),h+.02) for ss,t,h,*_ in GG if ss==s and n=='main' and ok(t,1.0)];zz=7.5 if n=='main' else 6.72
                for p,r in ([(a,E_s[0][0]-E_s[0][1]),(E_s[0][0]+E_s[0][1],c)] if E_s else [(a,c)]):
                    if r-p>.3 and at(f.low,(p+r)/2)<zz-.6:bx(f,p,r,0,.05,zz-.34,zz-.0,TR,'wood','bu')
                if s=='W' and n=='main' and ok(3.6):hood(f,X(4.8),F+1.6)
            if n=='garage' and s in 'EW':p_=peak(f);louvre(f,p_[0],.6,p_[1]-.95,p_[1]-.5)
            for w in o:
                if w.get('gar'):
                    bx(f,w['x0']-.1,w['x0'],0,.04,w['z0'],w['z1'],TR,'wood','bdu');bx(f,w['x1'],w['x1']+.1,0,.04,w['z0'],w['z1'],TR,'wood','bdu');bx(f,w['x0']-.1,w['x1']+.1,0,.045,w['z1'],w['z1']+.12,TR,'wood','b')
                    for i in range(4):
                        for j in range(4):
                            u_=w['x0']+.12+i*(w['x1']-w['x0']-.24)/4;zz=w['z0']+.1+j*.5
                            if zz+.4<w['z1']+.02:q(f,u_+.04,u_+(w['x1']-w['x0']-.24)/4-.04,zz,zz+.38,-.096,'#26313a' if j==3 else '#c4c6c0','glass' if j==3 else 'wood')
                    lamp(f,(w['x0']+w['x1'])/2+1.62,1.9)
            trimmed(f,L,o,TR,F-.22 if n!='garage' else .12,True)
            if n=='main' and s=='W':
                if ok(.55) and nn=='porch':lamp(f,X(1.35),F+1.8)
                if ok(-4.0):spout(f,X(-5.4),None,TR)
            if n=='main' and s=='N':meter(f,X(-6.9),n=1);spout(f,.25,None,TR);gas(f,X(-.2))
            if n=='main' and s=='S' and ok(-4.3):lamp(f,X(-3.4),F+1.8)
            if n=='wing' and s=='E':condenser(f,X(.3));spout(f,L-.25,None,TR)
            if n=='link' and s=='N' and ok(2.0):lamp(f,X(2.75),F+1.7)
            if n=='garage' and s=='E':lamp(f,X(5.1),2.0)
            if n=='sun':eaves(f,TR,.2,.05)
        low=n in('garage',)
        return dict(color=WL,slot='clapboard',ops=o,base=((F-.25) if not low else .1,'stone' if not low else 'concrete',BS),extra=dress)
    B=stand(m,Z,lod,-1.2,look,cope=TR,g=g);fz=F-.09;ed=None if lod else TR;rl=None if lod else IRON
    # ---- porches: round columns on a solid shingled rail (south), square posts by the front door (west)
    deckfloor(m,(-8.65,1.58,-8.65,-5.67),fz,-.9,FL,BS,edge=ed)
    gallery(m,[(-8.5,-5.75),(-8.5,-8.5),(1.55,-8.5)],fz,4.05,lod,kind='column',r=.12,step=2.55,color=TR,rail='solid',rc=WL,frieze=None,brk=None,beam_=.3,h=.75,ends=(False,False))
    deckfloor(m,(-11.05,-8.67,-2.25,1.98),fz,-.5,FL,BS,edge=ed)
    gallery(m,[(-8.75,-2.1),(-10.9,-2.1),(-10.9,1.83),(-8.75,1.83)],fz,4.05,lod,kind='column',r=.13,step=2.2,color=TR,gaps=((2.7,4.55),),rail='square',frieze=None,brk=None,beam_=.32,h=.78)
    flight(m,(-11.05,.62),(-11.05,-1.0),fz,g(-11.9,-.2),color='#a19d93',slot='concrete',rail=rl)
    # ---- raised deck with its stair, the back steps of the garage
    WD='#9a8a72';deckfloor(m,(5.05,7.85,-9.0,-5.75),F-.05,F-.3,WD,WD);deckfloor(m,(5.65,7.05,-5.74,-1.65),F-.05,F-.3,WD,WD)
    if not lod:
        for p in ((7.75,-8.9),(7.75,-5.85),(5.2,-8.9),(6.95,-1.75),(6.95,-3.8)):post(m,*p,-1.2,F+.85,'square',.06,WD)
        for p,q_ in (((5.2,-8.9),(7.75,-8.9)),((7.75,-8.9),(7.75,-5.85)),((6.95,-1.75),(6.95,-2.8)),((5.75,-1.75),(6.95,-1.75))):railing_(m,p,q_,F-.05,.88,WD,'square')
        face(m,(7.06,-5.7),(7.06,-2.75),lambda f,L:(setattr(f,'g',lambda x,d=.3:g(7.6,-4.2)),woodstair(f,L-.05,.2,g(7.6,-2.6),F-.05,.02,.75,WD,land=.12,post_=False))[0])
    flight(m,(12.02,3.9),(12.02,4.9),.24,g(12.8,4.4),color='#a19d93',slot='concrete',rail=None)
    chim(m,-4.1,1.75,10.2,12.75,.75,.75,lod,BRK,'corbel');chim(m,-4.35,-4.6,10.0,11.95,.6,.6,lod,BRK,'plain')
    if not lod:vents(m,B,((-1.4,2.2),(3.6,.2),(8.2,8.0)),.45)
draw.angle=A
build=turned(draw)
