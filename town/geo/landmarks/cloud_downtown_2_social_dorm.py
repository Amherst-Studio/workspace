"""One of the four social dormitories of Amherst College (toa-8981): three brick blocks with low hipped roofs in a row, joined by lower links.

THE REAL BUILDING IS GONE. The four social dormitories were torn down in 2016 and the Science Center, opened in 2018, covers this place
 (OpenStreetMap). The record and the 2015 laser scan still show the dormitory, and this is a model of that.
READ (the student newspaper and the college archive's blog, text only): dormitories of the early 1960s for small groups in suites around
 shared rooms, with wide window sills facing the quad and with basements. No text describes the outside, and none says which of the four this is.
MEASURED (2015 public laser scan): the long block, eaves 9.7 m and ridge 11.7 m; the south block 1.5 m higher, peak 13.0 m; the north-east
 block, eaves 8.7 m, peak 10.6 m; the link at 10.1 m and the one-storey link at 5.6 m with a higher part at its west end; all slopes about 18 degrees.
MEASURED (record): the outline, with the shallow bay on the east side.
INFERRED: three floors, half a storey apart from block to block (the eave heights step like that); a stair hall behind the shallow bay.
INVENTED: red brick, the grey roof, all windows and their panes, doors, canopies, belt course, vents, lamps, downspouts, meters and benches.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_2_common import *

NAME='cloud_downtown_2_social_dorm';IDS=['toa-8981'];A=1.07
SEAT={'toa-8981':.25}   # the model keeps the heights of the scan; the game ground here is that much higher
BR='#a8644f';BR2='#9b5946';RF='#5d6164';TR='#e9e6da';ST='#c9c3b4';DR='#3b4a57'
G0={0:[.55,.46],1:[.46,-.3],2:[-.3,-.71,-1.0,-1.35],3:[-1.35,-.61,-.5],4:[-.5,.47,.68],5:[.68,.49,.22],6:[.22,.21],7:[.21,.11],
 8:[.11,.55,1.03,1.13,1.1,1.3,1.94,2.02],9:[2.02,1.82],10:[1.82,1.84,1.82,1.92],11:[1.92,1.33,1.18],12:[1.18,1.1,1.02],13:[1.02,1.38],
 14:[1.38,1.4],15:[1.4,1.48],16:[1.48,1.46,1.12,.85,.76],17:[.76,.78],18:[.78,.73],19:[.73,.7],20:[.7,.49,.47],21:[.47,.74,.55]}

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,.25)
    H=dict(slot='roof_slate',color=RF,trim=TR,thick=.24)
    main=Body([(-11.2,-21.87),(-6.93,-21.87),(-6.93,-20.72),(2.0,-20.72),(2.0,18.74),(-11.2,18.74)],[W_(-10.77,9.74,.335),E_(1.10,9.74,.335),S_(-21.44,9.74,.31),N_(18.32,9.74,.31)],**H)
    south=Body((-7.31,5.30,-37.8,-23.4),[W_(-6.89,11.22,.31),E_(4.88,11.22,.31),S_(-37.38,11.22,.32),N_(-23.82,11.22,.32)],**H)
    ne=Body((6.34,18.92,19.66,35.9),[W_(6.76,8.74,.32),E_(18.5,8.74,.32),S_(20.08,8.74,.32),N_(35.48,8.74,.32)],**H)
    Z=tile(R,[('link',(-7,1.8,-23.82,-20.70),9.85,dict(par=.28)),('main',[(-11,-21.6),(1.7,-21.6),(1.7,17.66),(1.10,17.66),(1.10,18.32),(-11,18.32)],0,dict(bodies=[main])),
              ('south',(-7,5,-37.6,-23.82),0,dict(bodies=[south])),('ne',(6.70,18.7,20.08,35.7),0,dict(bodies=[ne])),
              ('west',(-6.1,-3.2,18.32,21.2),6.45,dict(par=.28))],('low',5.35,dict(par=.27)))
    FL=dict(main=(2.15,4.95,7.72),south=(3.62,6.42,9.2),ne=(1.05,3.88,6.72),link=(2.15,4.95,7.72),west=(1.95,4.55),low=(1.95,))
    def win(x,z,w=1.15,h=1.5,bars=(1,2)):return W(x,w,z,z+h,bars=bars,frame=TR,depth=.12,sill=True,head='flat')
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];X=along(s,p0);fl=FL[n]
        G=lambda x:max(g(p0[0]+(p1[0]-p0[0])*t/L,p0[1]+(p1[1]-p0[1])*t/L) for t in (x-1,x,x+1))
        D=lambda x,w=1.05,up=.08,**k:W(x,w,G(x)+up,G(x)+up+2.15,door=True,frame=TR,leaf=DR,bars=(0,0),depth=.22,head='flat',**k)
        def rows(xs,skip=(),only=None,**k):return [win(x,h,**k) for i,h in enumerate(fl) if only is None or i in only for x in xs if (i,x) not in skip]
        def pairs(c,d=.78):return [x+t for x in c for t in (-d,d)]
        def low(xs):return [W(x,1.0,G(x)+.32,G(x)+.80,bars=(1,0),frame=TR,depth=.12,sill=False,head=None) for x in xs if fl[0]-(G(x)+.80)>.45]
        doors=[]
        if n=='main' and nb is None:
            if s=='W':                                                   # north to south: rooms in pairs of windows, a door hall in the middle
                c=[X(v) for v in (15.6,11.4,7.2,3.0,-6.1,-10.3,-14.5,-18.7)];d=X(-1.55);doors=[d]
                o=rows(pairs(c))+[D(d,1.7,.2)]+[win(d,4.0,1.5,2.3,(2,3)),win(d,7.4,1.5,1.7,(2,2))]+low(c)
            elif s=='E' and L>15:                                        # two long stretches on either side of the stair bay, or one of them
                k=round((L-1)/4.3);c=[L*(i+.5)/k for i in range(k)];o=rows(pairs(c))+low(c)
                if L>20:
                    d=X(-8.8);o=[w for w in o if not w['x0']-1.3<d<w['x1']+1.3]+[D(d,1.7,.2),win(d,4.0,1.5,2.3,(2,3)),win(d,7.4,1.5,1.7,(2,2))];doors=[d]
            elif s=='E' and L>9:
                c=[L*.25,L*.75];o=rows(pairs(c))+low(c)
            elif s=='E' and L>2.5:d=L/2;doors=[d];o=[D(d,1.3,.12),win(d,3.75,1.5,2.4,(2,3)),win(d,7.3,1.5,1.8,(2,2))]
            elif s in 'NS' and L>3:o=rows([L*.32,L*.72] if L<6 else [L*.2,L*.5,L*.8])
        elif n=='main':
            if s=='N':o=[win(L*t,h,1.15,k) for t in ((.3,.7) if L>3 else (.5,)) for h,k in ((7.72,1.5),)+(((5.98,1.05),) if L>3 else ())] if L>2 else []
        elif n=='south':
            if nb is None:
                if s=='W':d=L*.5;doors=[d];o=rows(pairs([L*.22,L*.78]))+[D(d,1.3,.2),win(d,5.0,1.5,2.4,(2,3)),win(d,8.7,1.5,1.9,(2,2))]+low([L*.22,L*.78])
                elif s=='S':o=rows(pairs([L*.2,L*.5,L*.8],.74))+low([L*.2,L*.8]);d=L*.5;doors=[d];o=[w for w in o if not(w['x0']-.8<d<w['x1']+.8 and w['z0']<5)]+[D(d,1.05,.2),win(d,4.42,1.5,1.35,(2,1))]
                elif s=='E':o=rows(pairs([L*.18,L*.5,L*.82]))+low([L*.18,L*.5,L*.82])
                elif s=='N':o=rows([L*.5]) if L>2 else []
        elif n=='ne':
            if nb is None:
                if s=='N':o=rows(pairs([L*.18,L*.82]))+low([L*.18,L*.82]);d=L*.5;doors=[d];o+=[D(d,1.7,.15),win(d,3.4,1.5,2.3,(2,3)),win(d,6.5,1.5,1.7,(2,2))]
                elif s=='S':o=rows([L*.3,L*.75] if L>3.6 else [L*.5])
                else:o=rows(pairs([L*(i+.5)/4 for i in range(4)] if L>13 else [L*.2,L*.5,L*.8]))+low([L*.125,L*.375,L*.625,L*.875])
            elif s in 'SW':
                o=rows([L*t for t in ((.2,.5,.8) if L>5 else (.5,))],only=(2,)) if L>1.5 else []
        elif n=='link' and nb is None:o=rows([L*.5]) if L>1.8 else []
        elif n in('low','west'):
            if nb is None and s in 'NS' and L>3:
                k=max(2,round(L/2.6));xs=[L*(i+.5)/k for i in range(k)]
                d=xs[k//2] if n=='low' else None
                if d:doors=[d]
                o=[W(x,1.7,max(1.55,G(x)+.5),4.15,bars=(2,2),frame=TR,depth=.12,sill=True,head='flat') for x in xs if x!=d]+([D(d,1.7,.12)] if d else [])
            elif nb is None and L>1.5:o=[W(L/2,1.2,1.6,3.6,bars=(1,2),frame=TR,depth=.12,sill=True,head='flat')]
        def dress(f,L,o):
            if lod or nb is not None:return
            a,c=f.ends
            if n in('main','south','ne') and L>2:
                t=min(at(f.top,0),at(f.top,L,False));bx(f,a,c,0,.07,t-.42,t-.2,TR,'wood','')                 # frieze board
                zb=fl[0]-.42;cut=sorted((w['x0']-.14,w['x1']+.14) for w in o if w['z0']<zb+.1 and w['z1']>zb-.02);x=a
                for q0,q1 in cut+[(c,c)]:
                    if q0-x>.08:bx(f,x,q0,0,.045,zb-.12,zb,ST,'stone','')
                    x=max(x,q1)
            for d in doors:
                w=next((w for w in o if w.get('door') and w['x0']<d<w['x1']),None)
                if w:
                    r=(w['x1']-w['x0'])/2;bx(f,d-r-.45,d+r+.45,0,1.15,w['z1']+.16,w['z1']+.34,TR,'wood','')
                    lamp(f,d+r+.38,w['z1']-.35)
            if n in('main','south','ne'):
                for x in ([.28,L-.28] if L>8 else []):spout(f,x,color='#d9d6ca')
            if n=='main' and s=='W':meter(f,X(-3.6),n=2);hood(f,X(4.95),1.9);bench(f,X(.9),.55,f.g(X(.9),.7)) if L>30 else None
            if n=='south' and s=='E':condenser(f,L*.34);hood(f,L*.66,G(L*.66)+.9)
            if n=='ne' and s=='E':meter(f,L*.25);hood(f,L*.745,G(L*.745)+.95)
        return dict(color=BR if n!='link' else BR2,slot='brick',ops=o,base=(G(L/2)+.28,'concrete','#a39d90'),extra=dress)
    B=stand(m,Z,lod,-2.1,look,cope='#d5d1c4',g=g)
    if lod:return
    vents(m,B,((-6.6,12.0),(-3.2,6.5),(-6.8,-4.0),(-3.1,-11.5),(-6.4,-17.0),(-2.6,-28.8),(1.6,-32.6),(10.6,24.6),(14.8,30.2)))
    stack(m,-1.9,-30.9,11.6,13.75,.95,.7,color=BR2);stack(m,-4.85,1.6,11.2,12.75,1.05,.75,color=BR2)
    plant(m,-2.6,-22.2,9.87,1.5,1.1,.9,lod);plant(m,5.0,19.4,5.37,1.4,1.2,.9,lod)
draw.angle=A
build=turned(draw)
