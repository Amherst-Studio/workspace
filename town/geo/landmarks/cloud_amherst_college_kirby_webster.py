"""Kirby Memorial Theater and Webster Hall, Amherst College (toa-16960): two joined buildings on one slope.

READ (college history pages and a newspaper article, text only): Webster is the former Biology and Geology building of 1909
 by McKim, Mead & White, with two porticoes added on the north in 1912 and new uses since 2000. Kirby was built in 1938-39
 by James Kellum Smith of the same office, a theatre of about 400 seats with a curved end.
MEASURED (2015 public laser scan): Webster's hip roofs, eaves 17.2 m, main ridge 21.6 m, both cross wings with cut-off south
 corners, five pairs of flat dormers of 20.4 m, one dormer on the west, a chimney of 20.2 m; porticoes of 12.4 m; the south
 block of 10.5 m with an upper storey of 15 m and a side porch of 6.8 m. Kirby's stage tower 15.1 m, the flat-topped hip roof of
 the auditorium 5.3 m with its round end and a ring-shaped housing, a hipped south wing 5.0 m, flat roofs of 6.4, 3.3, -0.5
 and -1.8 m. The ground falls 11 m from Webster's north side to Kirby's west end.
MEASURED (record): the outline, with the half-round court between the two; steps that show where some doors are.
INFERRED: three storeys for Webster, the lowest open to the south; Kirby's doors at the round end and at the recorded steps; no
 windows in the stage tower.
INVENTED: brick and stone colours, windows, blind panels, stone bands, columns' details, lamps, vents and roof boxes.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_amherst_college_common import *

NAME='cloud_amherst_college_kirby_webster';IDS=['toa-16960'];A=-.89
SEAT={'toa-16960':4.08}
KB='#a2664f';WB='#96594a';PAN='#83503f';LIM='#cfc8b6';FRM='#d8d4c6';LEAF='#3d4a45';BASE='#a29c8e';SL='#565b5f';CU='#6f8a7c'
G0={0:[10.44,10.43],1:[10.43,10.66],2:[10.66,10.85],3:[10.85,10.76,10.6,10.7,10.51],4:[10.51,10.52],5:[10.52,9.86,9.14],
 6:[9.14,7.39,7.08,6.58,5.65,4.94],7:[4.94,3.71,3.06],8:[3.06,3.81,3.84],9:[3.84,3.88],10:[3.88,4.34],
 11:[4.34,3.23,2.74,2.41,1.44,.19,-.54,-.62,-.58,-.53],12:[-.53,-.67],13:[-.67,-.79],14:[-.79,-.75],15:[-.75,-.67],16:[-.67,-.63],
 17:[-.63,-.57],18:[-.57,-.62],19:[-.62,-.62],20:[-.62,-.66],21:[-.66,-.78],22:[-.78,-.84],23:[-.84,-.89],24:[-.89,-.58,-.86,-1.35,-.94],
 25:[-.94,-.93],26:[-.93,-.82],27:[-.82,-1.09,-1.18],28:[-1.18,-1.18,-1.23],29:[-1.23,-1.05],30:[-1.05,-.92],31:[-.92,-1.34],32:[-1.34,-1.25],
 33:[-1.25,-.79],34:[-.79,.23],35:[.23,.64],36:[.64,1.66],37:[1.66,1.66],38:[1.66,2.03],39:[2.03,3.06],40:[3.06,3.66],41:[3.66,4.16],
 42:[4.16,4.15],43:[4.15,3.83],44:[3.83,4.38],45:[4.38,4.43],46:[4.43,5.46,5.87],47:[5.87,6.78],48:[6.78,6.89],49:[6.89,7.21,7.62],
 50:[7.62,7.65,7.62,7.58,7.58,7.58],51:[7.58,7.37],52:[7.37,7.22],53:[7.22,7.05],54:[7.05,7.15],55:[7.15,7.52,7.57,7.67,9.13],
 56:[9.13,9.8,10.44]}
O=.45
DORM=((26.0,28.05),(33.1,35.15),(36.55,38.4),(40.0,42.0),(46.7,49.0))
WING=[(11.52,18.18),(11.52,-3.35),(15.1,-7.05),(19.5,-7.05),(23.2,-3.35),(23.2,18.18)]
EAST=[(52.6,18.33),(52.6,-3.36),(55.92,-6.65),(60.59,-6.66),(63.66,-3.38),(63.68,18.33)]
ARC=[(-56.50,10.10),(-59.36,8.08),(-61.13,4.85),(-61.14,1.28),(-60.24,-1.13),(-58.39,-3.24),(-55.04,-4.82)]

def edge(p,q_,z,s):
    """Roof plane that rises inward from the wall p->q_ (outside on the right)."""
    L=math.dist(p,q_);a,b=-(q_[1]-p[1])/L,(q_[0]-p[0])/L;return (s*a,s*b,z-s*(a*p[0]+b*p[1]))

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,4.08)
    k=dict(slot='roof_slate',color=SL,trim=LIM,thick=.42);kk=dict(k,thick=.3)
    grow=lambda P,o:Polygon(P).buffer(o,join_style=2,mitre_limit=3)
    wing=Body(grow(WING,O),[W_(11.52,17.2,.7),E_(23.2,17.2,.65),N_(18.18,17.22,.67),S_(-7.05,17.22,.7),edge(WING[1],WING[2],17.2,.7),edge(WING[3],WING[4],17.2,.7)],**k)
    east=Body(grow(EAST,O),[W_(52.6,17.18,.7),E_(63.67,17.2,.69),N_(18.33,17.2,.67),S_(-6.65,17.2,.7),edge(EAST[1],EAST[2],17.2,.7),edge(EAST[3],EAST[4],17.2,.7)],**k)
    main=Body((17.2,58.1,-1.61-O,13.55+O),[N_(13.55,17.24,.575),S_(-1.61,17.24,.575)],**k)
    dn=[Body((a-.16,c+.16,7.5,12.05+.2),[N_(12.05,20.2,.06)],slot='metal',color='#6f7675',trim=LIM,thick=.22) for a,c in DORM]
    ds=[Body((a-.16,c+.16,-.35-.2,4.5),[S_(-.35,20.2,.06)],slot='metal',color='#6f7675',trim=LIM,thick=.22) for a,c in DORM]
    dw=Body((13.0-.2,16.8,9.2-.16,10.85+.16),[W_(13.0,20.02,.1)],slot='metal',color='#6f7675',trim=LIM,thick=.22)
    for x in (*dn,*ds,dw):x.cheek=('metal','#7f8583')
    up=Body((12.55-.3,22.05+.3,-20.6-.3,-11.0+.3),[W_(12.55,13.95,.75),E_(22.05,13.95,.75),S_(-20.6,13.95,.75),N_(-11.0,13.95,.75),(0,0,15.0)],slot='roof_seam',color='#6d7472',trim=LIM,thick=.35)
    aud=Body((-50.18-.3,-27.25,-7.04-.35,13.14+.35),[N_(13.13,2.4,.58),S_(-7.04,2.3,.57),(0,0,5.27)],**kk)
    ap=[(-50.0,13.14),(-53.8,13.14),(-53.8,10.67),*ARC,(-50.0,-4.82)]
    aps=Body(grow(ap,.35).intersection(box(-70,-20,-50.1,30)),[N_(13.13,2.42,.58),S_(-4.82,2.35,.62),(0,0,5.25)]+[edge(p,q_,2.35,.62) for p,q_ in zip(ARC,ARC[1:])],**kk)
    sw=Body((-27.02-.35,-16.22+.35,-25.71-.35,-6.95),[W_(-27.02,2.45,.58),E_(-16.22,2.22,.57),S_(-25.71,2.4,.58),(0,0,5.02)],**kk)
    lean=Body([(-16.4,7.4),(-.2,7.4),(-.2,6.4),(.41+.3,6.4),(.41+.3,13.12+.3),(-16.4,13.12+.3)],[N_(13.12,2.0,.55),E_(.41,1.96,.6)],**kk)
    F=lambda top,par,**q_:dict(par=par,copeslot='concrete',**q_);T=lambda n,s_,top,par=.2:(n,s_,top-par,F(top,par))
    Z=tile(R,[('port',(23.19,26,13.545,18.3),0,dict(open=True,bodies=[level((22.6,25.93,13.3,18.17),12.45,trim=LIM,thick=1.0)])),
        ('port',(49.2,52.6,13.535,17.8),0,dict(open=True,bodies=[level((49.3,53.0,13.3,17.67),12.47,trim=LIM,thick=1.0)]))]
      +[('dorm',(a,c,7.9,12.05),0,dict(bodies=[d_,main])) for (a,c),d_ in zip(DORM,dn)]+[('dorm',(a,c,-.35,4.0),0,dict(bodies=[d_,main])) for (a,c),d_ in zip(DORM,ds)]
      +[('dorm',(13.0,16.2,9.2,10.85),0,dict(bodies=[dw,wing])),
        ('web',[(11.4,18.3),(11.4,-3.35),(15.1,-7.05),(19.5,-7.05),(23.2,-3.35),(23.2,-1.612),(26.19,-1.612),(26.19,-1.8),(50,-1.8),(50,-7),(64,-7),(64,18.5)],0,dict(bodies=[wing,east,main])),
        ('upper',(12.55,22.05,-20.6,-11.0),0,dict(bodies=[up])),T('annex',(16.7,19.4,-11.0,-8.8),12.15,.15),T('side',(23.31,26.3,-16,-8.15),6.95),T('ledge',(11.5,26.3,-21.6,-1.6),10.62),
        T('porch',(-54,-44.8,13.142,18),-.35,.25),T('tower',(-27.3,-16.4,-6.95,13.3),15.2,.25),T('step',(-29.8,-27.03,-11.6,-7.045),-.45),
        ('aud',(-62,-27.3,-7.2,13.142),0,dict(bodies=[aud,aps])),('wing',(-27.3,-16.225,-26,-6.95),0,dict(bodies=[sw])),
        T('flat',(-16.4,-.2,-15.75,7.4),6.5),('lean',[(-16.4,7.4),(-.2,7.4),(-.2,6.4),(.6,6.4),(.6,13.3),(-16.4,13.3)],0,dict(bodies=[lean])),T('low',(-16.3,.01,-26.3,-16.95),-1.7)],
      ('link',3.12,F(3.32,.2)))
    w=dict(frame=FRM,depth=.17,sill=True);dr=dict(door=True,frame=FRM,leaf=LEAF,depth=.25)
    WEB=('web','ledge','side','annex','upper','dorm')
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];X=along(s,p0);out=nb is None or bool(nb['o'].get('open'));P=[];blind=[];bands=[];stone=False
        at_=lambda x,p0=p0,p1=p1:g(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L)
        def door(x,z0,w_=1.7,h=2.4,clear_=.45,**q_):return free(o,(x-w_/2-clear_,x+w_/2+clear_,z0-1.5,z0+h+.35))+[W(x,w_,z0,z0+h,**dict(dr,**q_))]
        ws=lambda f_,w_,**q_:rows(P,f_,w_,**w,**q_)
        cut=p0[1]<-3 and p1[1]<-3 and abs(p1[0]-p0[0])>.5 and abs(p1[1]-p0[1])>.5
        if n=='dorm':
            if L<2.6 and not(s in 'NS' and p0[0]<20 or s in 'EW' and p0[0]>20):o=[W(L/2,L-.62,18.62,19.85,bars=(1,1),**dict(w,sill=False,depth=.08))]
        elif n=='web' and L>1.2:
            port=nb is not None and nb['name']=='port'
            if port:
                if L<5 and s=='N':x=L/2;o=[W(x,1.7,7.02,9.6,**dr),W(x,1.7,9.8,11.0,bars=(2,1),**w)]
            else:
                k_=max(1,round(L/3.05));P=bays(L,k_,.45);w_=1.35
                o=ws(((3.2,2.1,.95),(7.4,3.0,.95),(12.3,3.2,.95)),w_,bars=(1,3))
                if nb is None and s=='S' and L>20:o=door(P[4],3.2)
                bands=[(7.05,7.35,.07),(12.0,12.22,.06),(16.3,16.66,.12)]
        elif n=='ledge' and out and L>1.5:
            P=bays(L,max(1,round(L/3.1)),.45);o=ws(((3.2,2.0,.95),(6.9,2.0,.9)),1.3,bars=(1,2));bands=[(6.45,6.7,.06),(10.0,10.25,.09)]
            if s=='W' and L>8:o+=ws(((.2,1.3,1.2),),1.3,bars=(1,1))
            if s=='E' and L>4 and p0[1]>-10:o=door(L/2,3.2) if nb is None else o
        elif n=='ledge' and s=='W' and L>3:P=bays(L,max(1,round(L/3.1)),.45);o=ws(((3.2,2.0,.95),(6.9,2.0,.9)),1.3,bars=(1,2));bands=[(6.45,6.7,.06),(10.0,10.25,.09)]
        elif n=='upper' and L>5:P=bays(L,max(1,round(L/3)),.4);o=ws(((10.5,1.9,.95),),1.35,bars=(1,2))
        elif n=='side' and out:
            if s=='E':P=bays(L,2,.4);o=ws(((3.2,2.4,.7),),1.7,bars=(2,2));o=door(P[1],3.25,1.8,2.5)
            elif L>2:o=[W(L/2,1.4,4.0,6.0,bars=(1,2),**w)]
            bands=[(6.35,6.6,.08)]
        elif n=='annex' and s in 'EW':o=[W(L/2,1.2,10.95,11.7,bars=(1,0),**w)]
        elif n=='tower':
            if s in 'NS' and out:
                P=bays(L,3,.6);blind=[(x-1.25,x+1.25,5.0,13.2) for x in P]
                if s=='N':x=X(-23.6);zz=max(at_(x-1.4),at_(x+1.4))+.08;o=[roll(x,2.6,zz,zz+3.2,leaf='#6d7a74'),W(X(-19.6),1.3,-1.2,1.1,bars=(1,2),**w)]
            elif L>6:P=bays(L,max(1,round(L/3.6)),.6);blind=[(x-1.25,x+1.25,7.6,13.2) for x in P]
            elif L>3.5:blind=[(L/2-1.2,L/2+1.2,7.6,13.2)]
            bands=[(14.0,14.35,.12)]
        elif n=='aud' and out:
            arc=p0[0]<-55 and p1[0]<-54.9
            if arc:
                x=L/2;o=[W(x,1.35,-2.5,.95,bars=(1,4),**w)] if L>2.2 else []
                if -62<p0[0]<-60.5 and L>3 and s=='W':o=[W(x,2.0,-4.55,-2.0,**dr),W(x,1.7,-1.0,.95,bars=(2,1),**w)]
                elif L>3.2 and p0[1]>5:o=[W(x,1.7,-4.55,-2.0,**dr),W(x,1.35,-1.0,.95,bars=(1,1),**w)]
            elif L>4:
                P=bays(L,max(1,round(L/3.35)),.5);o=ws(((-4.6,3.5,2.1),),1.35,bars=(1,4))
                if s=='S':
                    for u in (-34.0,-43.76):o=door(X(u),-4.6 if u>-40 else -4.55,1.6,2.4,.7)
            elif L>1.8:o=[W(L/2,1.0,-1.9,.6,bars=(1,3),**w)]
            bands=[(1.42,1.72,.08)]
        elif n=='porch':
            if s=='N':P=bays(L,3,.5);o=ws(((-4.7,1.9,.95),),1.5,bars=(1,2));o=door(P[1],-4.55,1.9,2.5)
            else:o=[W(L/2,1.4,-3.75,-1.85,bars=(1,2),**w)]
            bands=[(-1.05,-.8,.08)]
        elif n=='step' and L>2:o=[W(L/2,1.3,-3.7,-2.0,bars=(1,2),**w)];bands=[(-1.1,-.85,.08)]
        elif n=='wing' and L>5:
            P=bays(L,max(1,round(L/3.2)),.5);o=ws(((-5.0,1.8,1.05),(-1.2,1.9,.85)),1.3,bars=(1,2));bands=[(-1.45,-1.2,.06),(1.62,1.85,.07)]
            if s=='S':o=door(P[1],-5.1)
        elif n=='flat' and L>2:
            P=bays(L,max(1,round(L/3.2)),.5);o=ws(((3.0,1.75,.95),),1.3,bars=(1,2))+(ws(((-.2,1.8,1.0),),1.3,bars=(1,2)) if out else []);bands=[(5.85,6.1,.08)]
        elif n=='lean' and out and L>4 and s=='N':
            P=bays(L,max(1,round(L/3.3)),.5);o=ws(((-.8,1.55,1.0),),1.3,bars=(1,1))+ws(((-3.6,1.4,1.0),),1.3,bars=(1,1))
        elif n=='low' and L>2:
            P=bays(L,max(1,round(L/3)),.45);o=ws(((-5.3,1.7,1.15),),1.3,bars=(1,2));bands=[(-2.35,-2.1,.07)]
            if s=='E' and L<4.5:o=door(L/2,-5.05,1.5)
        elif n=='link' and L>8 and s=='S':P=bays(L,5,.4);o=ws(((-.9,1.9,1.0),),1.3,bars=(1,2));bands=[(2.6,2.84,.07)]
        elif n=='link' and out and L>1.5:
            P=bays(L,max(1,round(L/3)),.3);o=ws(((.1,1.6,.95),),min(1.3,L-.9),bars=(1,2));bands=[(2.6,2.84,.07)]
            if s=='N' and L>8:o=door(P[1],-.12,1.7)
            if p0[0]>3 and p1[0]<8 and 1.5<L<3 and s=='S' and abs(p0[1]-p1[1])<.2:o=door(L/2,.35,1.5)
        top=z['deck']+z['o']['par'] if z['o'].get('par') is not None else profile(z['b'],p0,p1,-.02)
        if n not in('dorm',):o=fit(o,top,.55 if n in('web','aud','wing') else .4)
        def dress(f,L,o):
            a,e=f.ends;lo=max(at(f.low,.02),at(f.low,L-.02));gz=max(at_(a),at_(e)) if nb is None else -99
            if L>.7 and not lod:
                for z0,z1,d in bands:
                    if z0>max(lo,gz)+.12 and z1<min(at(f.top,0),at(f.top,L,False))-.02:belt(f,o,a+.004,e-.004,z0,z1,d,LIM)
            for x0,x1,z0,z1 in blind:
                if z0>lo+.1 and lod:q(f,x0,x1,z0,z1,.03,PAN,'brick')
                elif z0>lo+.1:panel(f,x0,x1,z0,z1,PAN,d=.08);bx(f,x0-.1,x1+.1,0,.13,z0-.18,z0,LIM,'stone');bx(f,x0-.06,x1+.06,0,.1,z1,z1+.14,LIM,'stone')
            if lod or n=='dorm':return
            for d in o:
                c=(d['x0']+d['x1'])/2
                if d.get('roll'):bx(f,d['x0']-.2,d['x1']+.2,0,.1,d['z1'],d['z1']+.25,LIM,'stone')
                elif d.get('door'):
                    x0,x1,z0,z1=d['x0'],d['x1'],d['z0'],d['z1']
                    for t in (x0-.32,x1+.04):bx(f,t,t+.28,0,.12,z0,z1+.1,LIM,'stone','d')
                    bx(f,x0-.4,x1+.4,0,.2,z1+.1,z1+.24,LIM,'stone')
                    if x1+.9<L:lamp(f,x1+.62,z0+1.9)
                elif n in('web','ledge','link','porch','upper','flat') and d['z1']-d['z0']>1.2:bx(f,c-.11,c+.11,0,.07,d['z1']+.01,d['z1']+.31,LIM,'stone')
                elif n=='aud':bx(f,d['x0']-.1,d['x1']+.1,0,.08,d['z1']+.02,d['z1']+.24,LIM,'stone')
            if nb is None and P and L>9 and n in('web','ledge','aud','wing'):
                for x in between(L,len(P),.45,5)[:3]:
                    if not any(q_['x0']-.2<x<q_['x1']+.2 for q_ in o):spout(f,x,at(f.top,x)-.55,CU)
            if n=='flat' and s=='E':hood(f,.7,1.6,.4)
        br=WB if n in WEB else KB
        lo_=min(at_(0),at_(L/2),at_(L));hi_=max(at_(0),at_(L/2),at_(L))
        if n=='dorm':return dict(color='#7f8583',slot='metal',ops=o,extra=dress)
        return dict(color=br,slot='brick',ops=o,base=((hi_+.35 if hi_-lo_<1.2 else lo_+.4),'stone',BASE) if nb is None else None,extra=dress)
    B=stand(m,Z,lod,-7.0,look,cope=LIM,g=g)
    stack(m,22.4,-1.75,16.5,20.1,1.25,1.7,lod,color=WB,pots=3)
    m.box(-24.4,-21.55,.3,5.95,14.8,16.1,'metal_panel','#80878a','d')
    # ring housing over the round end
    n=8 if lod else 20;c=(-53.6,3.05)
    for r0,r1,z0,z1,ins in ((2.6,2.6,5.0,6.5,0),(2.25,2.25,5.0,6.5,1)):
        Q=[(c[0]+r0*math.cos(2*math.pi*i/n),c[1]+r0*math.sin(2*math.pi*i/n)) for i in range(n+1)]
        for a,d in zip(Q,Q[1:]):
            a,d=(d,a) if ins else (a,d);m.poly([(*a,z0),(*d,z0),(*d,z1),(*a,z1)],'metal_panel','#80878a')
    for i in range(n):
        t0,t1=2*math.pi*i/n,2*math.pi*(i+1)/n;pt=lambda r,t:(c[0]+r*math.cos(t),c[1]+r*math.sin(t),6.5)
        m.poly([pt(2.25,t0),pt(2.6,t0),pt(2.6,t1),pt(2.25,t1)],'metal','#6d7476')
    m.tube((*c,5.1),(*c,6.05),.75,n=8 if lod else 12,slot='metal',color='#8d9395')
    # the two porticoes
    for u0,u1,v1,z in ((23.2,25.9,18.15,6.9),(49.33,52.5,17.63,6.95)):
        floor(m,(u0+.02,u1,13.57,v1),z,5.2,color='#aaa69a',slot='stone',skirt=BASE)
        for u in (u0+.42,u1-.38):
            m.box(u-.36,u+.36,v1-.8,v1-.08,z,z+.3,'stone',LIM,'d');m.tube((u,v1-.44,z+.3),(u,v1-.44,11.15),.29,.25,n=8 if lod else 14,slot='stone',color=LIM,caps=False)
            m.box(u-.36,u+.36,v1-.8,v1-.08,11.15,11.46,'stone',LIM,'u')
        if not lod:zz=g((u0+u1)/2,v1+1.2);flight(m,(u1,v1),(u0,v1),z,zz,rail=None)
    # curved steps at the round end
    if lod:return
    cc=(-53.2,2.9)
    for i,(r,z) in enumerate(((10.6,-4.62),(10.2,-4.56))):
        Q=[(cc[0]+r*math.cos(math.radians(t)),cc[1]+r*math.sin(math.radians(t))) for t in range(138,222,7)]
        for a,d in zip(Q,Q[1:]):
            m.poly([(*a,z-1.2),(*d,z-1.2),(*d,z),(*a,z)],'stone',shade(BASE,1-.05*i));f_=.8;ia,id_=[(cc[0]+(p[0]-cc[0])*f_,cc[1]+(p[1]-cc[1])*f_) for p in (a,d)];m.poly([(*a,z),(*d,z),(*id_,z),(*ia,z)],'stone','#aaa598')
    for u,v,z,w_,d,h in ((-10,-3,6.3,1.8,1.6,1.1),(-5,-9,6.3,1.6,1.4,1.0),(15,-9.6,10.42,1.3,1.2,.9),(21,-9.5,10.42,1.2,1.2,.8),(-20,9,14.95,1.5,1.4,.9)):plant(m,u,v,z,w_,d,h)
    vents(m,B,((31,9),(44.5,9),(44.5,2.5),(-35,4),(-41,9),(-22,-15),(57,8),(17.5,3)))
draw.angle=A
build=turned(draw)
