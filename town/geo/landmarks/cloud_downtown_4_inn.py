"""The Amherst Inn, Main Street, Amherst (toa-9492): a Stick Style house with a steep slate roof, now a guest house.

READ (National Register form of the Dickinson Historic District, 1977, text only): two and a half storeys, Stick Style, built about 1860 (the inn's
 own page says 1870s); the first siding is covered by wood shingles; original slate roof, wooden cresting and ornament; the stick ornament is
 most notable in the gables and the entry porch.
MEASURED (2015 public laser scan): the hip roof with slopes of 45 degrees, eaves 8.6 m, level top 12.9 m; two gables to the street, ridges 11.3 and
 11.7 m; the east gable, 11.7 m; the many-sided west bay under the same slope, top 11.9 m; the lower south wing with a hipped end, 11.35 m, eaves
 7.6 m; the gabled entry porch, 6.35 m; the east porch, 4.5 to 5.5 m, and the west porch, 4.5 to 5.3 m; chimneys of 15.1 and 14.0 m; the ground,
 2 m lower at the south end.
MEASURED (record): the outline and the steps of the west porch.
INFERRED: walls under half a metre of overhang; two floors, one in the roof, and a high cellar on the south; the gabled porch is the entry.
INVENTED: olive shingles, cream trim, dark red accents, the pattern of the trusses and bargeboards, porch posts, window sizes and places, the cellar
 door and windows, spouts, meters, lamps, the wooden stair at the back. No sign.
SEAT: the model keeps the heights of the scan; the game ground (raised .49) is .15 m lower than that.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_4_common import *

NAME='cloud_downtown_4_inn';IDS=['toa-9492'];A=1.9;SEAT={'toa-9492':-.15}
WL='#7d8463';GB='#8f9373';TR='#e0d7ba';AC='#7b3d31';RF='#5b5f64';DR='#5a2f26';BS='#96897a';BRK='#8b4f3f';FL='#7d7a70';F=1.35;U=4.75

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,-.15);H=dict(slot='roof_slate',color=RF,trim=TR,thick=.2);L_=dict(H,thick=.15)
    main=Body((-6.95,7.45,-4.6,8.3),[(.95,0,14.87),(-.99,0,15.72),(0,.965,13.0),(0,-1.0,16.8),(0,0,12.9)],**H)
    bay=Body([(-9.22,3.33),(-7.45,1.32),(-3,1.32),(-3,8.3),(-7.27,8.3),(-9.22,6.24)],[(.8,0,16.0),(.77,.77,13.1),(.67,-.69,19.2),(0,-1.0,16.8),(0,1.0,7.15),(0,0,11.9)],**H)
    ne=Body([(2.2,8.95),(2.2,8.3),(-.5,8.3),(-.5,4),(7.45,4),(7.45,8.95)],[(.815,0,8.5),(-.99,0,15.6)],**H);nw=Body((-6.6,-1.7,4,8.3),[(1.0,0,15.4),(-1.0,0,7.14)],**H)
    ew=Body((2,7.5,-4.6,1.6),[(0,.965,13.0),(0,-.94,10.3)],**H);sw=Body((-4.9,4.45,-11.3,0),[(.961,0,12.3),(-.965,0,11.85),(0,.946,18.32),(0,0,11.35)],**H)
    pn=Body((-2.25,2.8,7.8,11.1),[(.655,0,6.3),(-.655,0,6.4)],**L_);pe=Body((6.9,9.85,.1,6.4),[(-.39,0,8.24)],**L_);pw=Body((-7.05,-4.3,-10.95,-3.95),[(.367,0,7.08)],**L_)
    allb=[main,bay,ne,nw,ew]
    Z=tile(R,[('bay',[(-8.77,3.5),(-7.25,1.8),(-6.45,1.8),(-6.45,7.8),(-7.05,7.8),(-8.77,6.05)],0,dict(bodies=[bay,main])),
              ('main',[(-6.45,-4.1),(6.95,-4.1),(6.95,8.45),(2.72,8.45),(2.72,7.8),(-6.45,7.8)],0,dict(bodies=allb)),('south',(-4.4,3.95,-10.8,-4.1),0,dict(bodies=[sw,main]))],
           ('porch',0,dict(open=True,bodies=[pn,pe,pw])))
    one=lambda x,a,c,w=.95,br=(1,1),**k:W(x,w,a,c,bars=br,frame=TR,depth=.12,sill=False,head=None,**k)
    dr=lambda x,z0,w=1.0,h=2.2,leaf=DR,glass=True,**k:door(x,z0,w,h,leaf,TR,glass,**dict(dict(sill=False,head=None,depth=.14),**k))
    G1=(F+.7,F+2.75);G2=(U+.65,U+2.6);CE=(-.3,.55)
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];nn=nb['name'] if nb else None;o=[];por=nn=='porch';ok=lambda t,q_=.75:q_<X(t)<L-q_
        def two(t,w=.95,low=True,up=True,g1=G1):
            if not ok(t):return []
            return ([one(X(t),*G2,w)] if up else [])+([one(X(t),*g1,w)] if low else [])
        if n=='bay':
            if L>1.2:o=[one(L/2,*G1,min(1.1,L-.6)),one(L/2,*G2,min(1.1,L-.6))]
        elif n=='main' and s=='N':
            if L>5:
                for t in (-5.3,-3.0):o+=two(t)
                if ok(-4.15):o.append(one(X(-4.15),8.9,10.0,.85))
                if ok(.25):o+=[dr(X(.25),F,1.6,2.35,nostep=True),one(X(.25),6.95,8.2,1.5,(3,1))]
            elif L>3:
                o=two(3.75,.95)+two(5.95,.95)+[one(X(4.1),8.9,10.15,.85)]
        elif n=='main' and s=='W':
            for t in (-2.7,.2):o+=two(t)
        elif n=='main' and s=='E':
            for t in (-3.0,-.2):o+=two(t)
            if ok(-1.46):o.append(one(X(-1.46),8.95,10.3,1.3,(3,1)))
            for t in (2.4,4.7,6.9):o+=two(t,low=t!=4.7)
            if ok(4.7):o.append(dr(X(4.7),F))
        elif n=='main' and s=='S':
            if ok(5.45,.5):o+=two(5.45)+[one(X(5.45),.1,.75,.8,(1,0))]
        elif n=='south':
            D=dict(W=(-9.4,-7.3,-5.2),E=(-9.3,-7.0),S=(-2.9,-.2,2.5)).get(s,())
            for i,t in enumerate(D):
                if s=='W' and i==1:o+=two(t,low=False)+[dr(X(t),F)];continue
                o+=[one(X(t),U+.45,U+2.25)]+([one(X(t),*G1)] if not(s=='E' and i==0) else [])
                if s in 'SE':o.append(one(X(t),*CE,.85,(1,0)))
            if s=='E':o=[w for w in o if not(w['z0']<1 and abs(w['x0']+w['x1']-2*X(-7.0))<.1)]+[dr(X(-5.0),F,.95,2.1,'#6c6a5c',False,nostep=True),dr(X(-7.0),g(4.6,-7)+.06,1.0,2.0,'#6c6a5c',False)]
        def dress(f,L,o):
            if lod:return
            a,c=f.ends;px,pz=peak(f);lo=at(f.low,L/2);a+=.012;c-=.012;W0=[w for w in o if w['z1']-w['z0']>.9]
            crowned(f,[w for w in W0 if w['z0']>F-.1],TR,'cap',.11,.045,.13);crowned(f,[w for w in o if w not in W0 and w['z0']<1],TR,'plain',.07,.03)
            if n in('main','bay','south') and L>1.2:
                belt(f,o,a,c,U-.18,U+.05,.05,TR,'wood')
                if lo<1:belt(f,o,a,c,1.1,1.28,.06,TR,'wood')
                belt(f,o,a,c,U+.08,U+.14,.075,AC,'wood')
            gab=n=='main' and (s=='E' or s=='N')
            if gab and L>3:
                zz=8.62;sh=wallshape(f,zz+.02,None,inset=.03);skin(f,o,sh,GB,'board_batten',.035,.16);belt(f,o,a,c,zz-.2,zz+.02,.07,TR,'wood')
                P=[(-4.13,2.45)] if L>5 and s=='N' else [(4.0,2.2)] if s=='N' else [(-1.46,2.7)]
                for t,h in P:
                    if not ok(t):continue
                    x=X(t);zp=at(f.top,x);T=[]
                    for i in (-1,1):T+=[((x+i*h*.9,zz),(x+i*.55,zp-.75)),((x+i*h*.52,zz),(x+i*h*.52,zp-h*.5))]
                    strips(f,o,T+[((x,zp-.95),(x,zp))],TR,.1,.06)
            if n=='main' and s in 'NE':
                for t in ((-4.13,) if s=='N' and L>5 else (4.0,) if s=='N' else (-1.46,)):
                    if not ok(t):continue
                    x=X(t);(hl,kl),(hr,kr)=((3.05,.965),(2.75,.94)) if s=='E' else ((2.35,1.0),(2.3,1.0)) if t<0 else ((3.4,.99),(1.72,.815));zp=at(f.top,x)
                    class V:pass
                    v_=V();v_.top=[[(x-hl,zp-hl*kl),(x,zp)],[(x,zp),(x+hr,zp-hr*kr)]];v_.ends=(x-hl,x+hr);v_.poly=f.poly;v_.tube=f.tube
                    verge(v_,.53,TR,.0,.2,'scallop',.32);truss(v_,.47,AC if s!='E' else TR,2.0 if s=='E' else 1.65,'arch' if s=='E' else 'king')
            if n=='south':eaves(f,TR,.3,.05,'block',.7,.4,rise=.95,x0=a,x1=c)
            elif n=='bay' and L>1.2 or n=='main' and s=='W':eaves(f,TR,.34,.05,'bracket',1.4,.4,pair=0,bh=.55,rise=.95,x0=a,x1=c)
            trimmed(f,L,o,TR,1.1,True)
            if n=='main' and s=='N' and ok(.25):[lamp(f,X(.25)+t,F+1.9) for t in (-1.35,1.35)]
            if n=='south' and s=='W':spout(f,L-.25,None,TR);lamp(f,X(-7.3)-.85,F+1.9)
            if n=='south' and s=='S':spout(f,.25,None,TR);meter(f,X(-1.55),n=3);condenser(f,X(1.2))
            if n=='south' and s=='E':lamp(f,X(-5.0)+.8,F+1.9);hood(f,X(-8.2),F+2.1);gas(f,X(-8.2))
            if n=='main' and s=='E' and L>5:spout(f,L-.3,None,TR)
        return dict(color=WL,slot='wall_shingle',ops=o,base=(1.1,'stone',BS),extra=dress)
    B=stand(m,Z,lod,-1.6,look,cope=TR,g=g);fz=F-.09
    # ---- entry porch to the street: gable with a sunburst, chamfered posts, railings
    deckfloor(m,(-1.95,2.5,7.78,10.8),fz,.2,FL,BS,edge=None if lod else TR)
    k=dict(kind='chamfer',r=.085,color=TR,rail='cross',brk='knee',bs=.55,h=.82)
    gallery(m,[(-1.8,7.95),(-1.8,10.65)],fz,4.98,lod,ends=(False,True),**k);gallery(m,[(2.35,10.65),(2.35,7.95)],fz,4.78,lod,ends=(True,False),**k)
    if not lod:
        def gab(f,L):
            P=[(0,4.665),(L,4.665),(L,at_(2.35)),(L-(2.35-.08),at_(.08)),(0,4.71)]
            f.poly([(x,0,z) for x,z in P],'board_batten',GB);f.poly([(x,.08,z) for x,z in P[::-1]],'board_batten',GB)
            c=L-(2.35-.08);z0=4.72;bx(f,-.12,L+.12,0,.05,4.62,4.86,TR,'wood','');bx(f,-.1,L+.1,-.1,-.0,4.62,4.72,TR,'wood','')
            for i in range(1,8):
                a=math.pi*i/8;l=min(1.02/max(.3,math.sin(a)+.66*abs(math.cos(a))),1.6);p,r=(c,z0+.14),(c+math.cos(a)*l,z0+.14+math.sin(a)*l*.98);n_=(-(r[1]-p[1])/l*.045,(r[0]-p[0])/l*.045)
                f.poly([(p[0]-n_[0],-.03-i*.002,p[1]-n_[1]),(r[0]-n_[0],-.03-i*.002,r[1]-n_[1]),(r[0]+n_[0],-.03-i*.002,r[1]+n_[1]),(p[0]+n_[0],-.03-i*.002,p[1]+n_[1])],'wood',AC if i%2 else TR)
        at_=lambda u:min(.655*u+6.3,-.655*u+6.4)-.17
        face(m,(2.35,10.65),(-1.8,10.65),gab)
        class V:pass
        def edge(f,L):
            v_=V();v_.top=[[(0,.655*-2.25*0+4.83),(2.72,6.35)],[(2.72,6.35),(5.05,4.83)]];v_.top=[[(0,-.655*2.8+6.4),(2.72,6.35)],[(2.72,6.35),(5.05,.655*-2.25+6.3)]];v_.ends=(0,L);v_.poly=f.poly;v_.tube=f.tube
            verge(v_,.02,TR,0,.18,'scallop',.3)
        face(m,(2.8,11.1),(-2.25,11.1),edge)
    for u in (-.55,1.1):post(m,u,10.65,fz,4.7,'chamfer',.085,TR,lod)
    flight(m,(1.0,10.8),(-.45,10.8),fz,g(.2,11.2),color='#8f8a7e',slot='wood',rail=None if lod else IRON)
    # ---- the two side porches
    k=dict(kind='turned',r=.075,color=TR,rail='turned',frieze='spindle',brk='fan',bs=.32,h=.8,step=2.0)
    deckfloor(m,(6.9,9.5,.42,6.1),fz,-.9,FL,BS,edge=None if lod else TR);gallery(m,[(7.1,.55),(9.36,.55),(9.36,5.98),(7.1,5.98)],fz,4.42,lod,ends=(False,False),gaps=((4.3,5.55),),**k)
    flight(m,(9.5,2.65),(9.5,3.85),fz,g(10,3.2),color='#8f8a7e',slot='wood',rail=None if lod else IRON)
    deckfloor(m,(-6.7,-4.35,-10.55,-4.05),fz,-1.7,FL,BS,edge=None if lod else TR);gallery(m,[(-6.56,-4.25),(-6.56,-10.4),(-4.5,-10.4)],fz,4.5,lod,ends=(True,False),gaps=((.05,1.2),),**k)
    flight(m,(-6.7,-4.25),(-6.7,-5.4),fz,g(-7.6,-4.8),color='#8f8a7e',slot='wood',rail=None if lod else IRON)
    if not lod:
        for a,c in (((9.5,.42),(9.5,2.6)),((9.5,3.9),(9.5,6.1)),((-6.7,-5.45),(-6.7,-10.55)),((-6.7,-10.55),(-4.4,-10.55))):lattice(m,[a,c],lambda u,v:g(u,v),fz-.2,TR,'#3a3833',.34)
        # ---- wooden stair to the kitchen door on the east side of the south wing
        def back(f,L):
            f.g=lambda x,d=.3:g(3.95+d,-10.8+x);woodstair(f,2.15,5.05,g(4.8,-8.6),fz,.03,1.05,'#8b8272',land=1.35)
        face(m,(3.95,-10.8),(3.95,-4.1),back)
        # ---- cresting round the level top, finials
        Q=[(-2.0,-.05),(2.8,-.05),(2.8,3.85),(-2.0,3.85)]
        for a,c in zip(Q,Q[1:]+Q[:1]):cresting(m,a,c,12.9,.42,TR,.4,'wood')
        for u,v in Q:finial(m,u,v,12.9,.75,TR)
        cresting(m,(-.95,-9.0),(-.95+.0,-2.4),11.35,.32,TR,.4,'wood')
        for u,v,zz in ((-4.13,8.2,11.25),(3.98,8.85,11.72),(7.4,-1.46,11.68),(.08,11.0,6.36)):finial(m,u,v,zz,.8,TR)
        vents(m,B,((5.4,3.0),(2.6,-6.5)),.5)
    chim(m,-.5,-1.25,10.6,15.05,.75,1.2,lod,BRK,'panel');chim(m,-8.1,5.0,9.0,13.95,.6,.75,lod,BRK,'corbel');chim(m,2.2,1.4,12.7,13.7,.6,.6,lod,BRK,'corbel')
draw.angle=A
build=turned(draw)
