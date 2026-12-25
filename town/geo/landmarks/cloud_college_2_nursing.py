"""Nursing home on University Drive, Amherst (toa-16925): a two-storey block, low wings and three round rooms about a court.

READ (town record; public registers and map, text only): built in 1967, a home for extended care and rehabilitation, still open in 2026.
MEASURED (2015 public laser scan): the north block is flat at 8.1 m, the wings at 4.4 to 4.7 m; a round room of 16 m across on the west with a
 pointed roof from 5.4 to 7.4 m and a small vent on top; an eight-sided room on the curved passage in the east, 5.5 to 8.2 m; a round raised
 roof 9 m across where the wings meet; a steep gabled part of 8.9 m on the west front; the units on the roofs.
MEASURED (record): the outline with its two courts.
INFERRED: day rooms with large windows in the round parts, bedrooms in the wings with one window each, a glazed passage between them.
INVENTED: brick and panel colours, every window, door, canopy, lamp, bench and pipe. No name is shown.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_college_2_common import *

NAME='cloud_college_2_nursing';IDS=['toa-16925'];A=-5.40
SEAT={'toa-16925':-.16}
BR='#a5836b';BR2='#8e6e58';TRM='#dcd8cc';RF='#7a746a';MEM='#96958d';LEAF='#4c4a45';PAN='#6d7a78';CON='#a6a29a'
G0={0:[.74,.83,.72],1:[.72,.56],2:[.56,.6],3:[.6,.39],4:[.39,.29],5:[.29,.42],6:[.42,.39],7:[.39,.39],8:[.39,.11,-.25],9:[-.25,-.26],
 10:[-.26,-.45],11:[-.45,-.62],12:[-.62,-.56],13:[-.56,-.59,-.64,-.67],14:[-.67,-.89,-1.08],15:[-1.08,-1.11],16:[-1.11,-1.16],17:[-1.16,-1.27],
 18:[-1.27,-1.33],19:[-1.33,-1.38,-1.35,-1.28,-1.28],20:[-1.28,-1.32],21:[-1.32,-1.29],22:[-1.29,-1.28],23:[-1.28,-1.28],
 24:[-1.28,-1.25,-1.09,-.73],25:[-.73,-.67],26:[-.67,-.24,.08,.34],27:[.34,.4,.59],28:[.59,.82],29:[.82,.67],30:[.67,.77,.76],31:[.76,.89],
 32:[.89,.74],33:[.74,.74],34:[.74,.59,.61,.65],35:[.65,.72],36:[.72,.79],37:[.79,.68],38:[.68,.55],39:[.55,.42],40:[.42,.38],41:[.38,.59],
 42:[.59,.63],43:[.63,.77],44:[.77,.59],45:[.59,.48],46:[.48,.47],47:[.47,.52,.49,-.16],48:[-.16,-.53],49:[-.53,-.53],50:[-.53,-.47],
 51:[-.47,-.52],52:[-.52,-.52],53:[-.52,-.64,-.6,-.54],54:[-.54,-.53],55:[-.53,-.47],56:[-.47,-.22],57:[-.22,-.32],
 58:[-.32,.65,.65,.66,.65,.64],59:[.64,.7],60:[.7,.65],61:[.65,.67,.72],62:[.72,.74]}
COURT=[(15.28,-14.04),(15.28,-15.52),(8.70,-15.52),(8.52,10.87),(16.34,10.87),(16.34,4.34),(19.81,4.34),(19.81,6.52),(28.97,6.52),(31.53,5.31),(33.72,3.26),(33.75,-.34),
 (36.39,-3.02),(40.17,-3.02),(42.06,-5.49),(43.44,-8.75),(43.44,-14.04)]
YARD=[(-28.23,28.06),(-28.23,33.62),(-16.56,33.62),(-16.56,28.06)]
OCT=[(33.72,3.26),(33.75,-.34),(36.39,-3.02),(40.17,-3.02),(43.12,-.46),(43.11,3.61),(40.56,6.42),(36.12,6.42)]
C1=(-18.85,-23.15);TWELVE=[(-11.2,-21.1),(-13.26,-17.56),(-16.82,-15.54),(-20.94,-15.54),(-24.43,-17.59),(-26.47,-21.12),(-26.47,-25.35),(-24.34,-28.71),(-20.88,-30.77),
 (-16.78,-30.77),(-13.26,-28.73),(-11.2,-25.2)]

def cone(P,c,ze,peak,**k):
    """Pointed roof with one plane for every side of the polygon P round c."""
    Q=[]
    for (a,b),(d,e) in zip(P,P[1:]+P[:1]):
        L=math.dist((a,b),(d,e));nx,ny=(e-b)/L,-(d-a)/L;h=(a-c[0])*nx+(b-c[1])*ny
        if h<0:nx,ny,h=-nx,-ny,-h
        s=(peak-ze)/h;Q.append((-s*nx,-s*ny,peak+s*(nx*c[0]+ny*c[1])))
    return Body(Polygon(P).buffer(.35,join_style=2),Q,**k)

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g0=slope(R,G0,-.16);hc,hy=Polygon(COURT).buffer(.35),Polygon(YARD).buffer(.35)
    g=lambda u,v:.86 if hc.contains(Point(u,v)) else -.8 if hy.contains(Point(u,v)) else g0(u,v)
    k_=dict(slot='roof_asphalt',color=RF,trim=TRM,thick=.24)
    tent=cone(TWELVE,C1,5.42,7.38,**k_);oct_=cone(OCT,(38.35,1.55),5.5,8.25,**k_)
    gb=Body((-44.08-.4,-34.7+.25,4.7,13.4),[S_(4.75,4.72,.99),N_(13.35,4.72,.96)],**k_)
    fl=lambda **k:dict(dict(par=.16,decks=('roof_membrane',MEM)),**k)
    drum=[(-.2+4.55*math.cos(math.radians(a)),-23.05+4.55*math.sin(math.radians(a))) for a in range(0,360,24 if not lod else 45)]
    Z=tile(R,[('court',COURT,0,dict(void=True)),('yard',YARD,0,dict(void=True)),
        ('oct',OCT,0,dict(bodies=[oct_])),('round',TWELVE,0,dict(bodies=[tent])),('drum',drum,5.08,fl()),
        ('gable',(-44.2,-34.7,4.75,13.35),0,dict(bodies=[gb])),('pent',(-4.9,-1.6,8.4,10.87),8.5,fl()),
        ('north',[(-40.65,15.1),(-29.3,15.1),(-29.3,10.87),(16.34,10.87),(16.34,4.34),(19.81,4.34),(19.81,9.45),(29,9.45),(29,45),(-43,45),(-43,32),(-40.65,32)],7.98,fl()),
        ('west',(-44.2,-28,0,16.3),4.54,fl()),('mid',(-17.5,8.8,.6,10.87),4.54,fl()),
        ('hall',[(19.81,-14.04),(43.44,-14.04),(43.44,-18.8),(48,-18.8),(48,9.8),(19.81,9.8)],4.54,fl()),],('wing',4.28,fl()))
    w=dict(frame=TRM,depth=.16);dr=dict(door=True,frame=TRM,leaf=LEAF,depth=.18)
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];sw=n=='wing' and (p0[1]+p1[1])/2<-34.6 and p0[0]<9;n='south' if sw else n;X=along(s,p0);out=nb is None or nb['o'].get('void');gx=lambda x:g(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L)
        def dz(x,w_=1.0,h=2.15,**k):t=round(max(gx(x-w_/2),gx(x+w_/2))+.12,2);return W(x,w_,t,t+h,**dict(dr,**k))
        low=min(gx(0),gx(L/2),gx(L));high=max(gx(L*i/6) for i in range(7));skew=s not in('N','E','S','W')
        P=bays(L,max(1,round(L/3.7)),.5) if L>1.7 else [];doors=[]
        if out:
            if n in('south','wing','mid','west') and P:
                zs=max(1.7,round(high+.75,2));o=[W(x,min(1.9,L-.9),zs,3.45,bars=(1,0),**w) for x in P]
                if n=='south' and s=='S' and 3<L<5:t=round(high+.75,2);o=[W(L/2,1.9,t,3.1,**dr)]+[W(L/2+q_*1.45,.7,t+.1,3.1,**w) for q_ in (-1,1)]
                elif n=='south' and s in 'EW' and L>8:doors=[len(P)//2]
                elif n=='wing' and s=='S' and L>20:doors=[1,6]
                elif n=='wing' and s=='N' and L>10 or n=='mid' and s=='E':doors=[1]
                elif n=='wing' and s=='W' and L>12:doors=[3]
                elif n=='west' and s=='S':doors=[2]
                o=[dz(P[i],1.0 if n!='wing' or s!='S' else 1.9,solid=n=='south') if i in doors else q_ for i,q_ in enumerate(o)]
            elif n=='north' and P:
                o=[W(x,min(1.9,L-.9),a,c,bars=(1,0),**w) for x in P for a,c in ((1.7,3.25),(5.35,6.9)) if a>high+.2]
                if low<-.55 and high<-.3:o+=[W(x,1.3,round(high+.35,2),round(high+.95,2),bars=(1,0),**w) for x in P]
                if s=='N' and L>15:i=len(P)//2;x=P[i];o=free(o,(x-1.2,x+1.2,-2,3.4))+[dz(x,1.9,2.2)]+[W(x,1.9,2.0,3.25,bars=(1,0),**w)]
                if s=='W' and L>12:x=P[2];o=free(o,(x-1.2,x+1.2,-2,3.4))+[dz(x,1.0,solid=True),W(x,1.0,2.1,3.25,**w)]
                if s=='E' and L>12:x=P[1];o=free(o,(x-1.2,x+1.2,-2,3.4))+[dz(x,1.0,solid=True)]
            elif n=='hall' and L>1.2:
                zs=round(max(1.25,high+.35),2);o=[W(L/2,L-.7,zs,3.7,bars=(max(1,round(L/1.2))-1,1) if not lod else (0,0),**w)]
                if n=='hall' and s=='S' and L>8:o=[W(L/2-2.4,L-5.6,zs,3.7,bars=(2,1),**w),dz(L-1.8,1.9,2.4),W(L-3.6,1.1,zs,3.7,**w)] if False else [W((L-3)/2,L-3.7,zs,3.7,bars=(3,1),**w),dz(L-1.4,1.8,2.4)]
            elif n=='round':o=[W(L/2,min(2.9,L-1.1),round(max(1.2,high+.3),2),4.4,bars=(2,1),**w)]
            elif n=='oct' and L>1.5:o=[W(L/2,L-1.0,round(max(1.25,high+.3),2),4.5,bars=(2,1),**w)]
            elif n=='gable' and s=='W':
                c=L/2;o=[dz(c-.95,1.8,2.35),dz(c+.95,1.8,2.35)] if gx(c-1.9)>-9 else [];t=max(d['z0'] for d in o);o=[dict(d,z0=t,z1=t+2.35) for d in o]
                o+=[W(c+q_*2.9,1.9,round(high+.45,2),2.95,bars=(1,0),**w) for q_ in (-1,1)]+[W(c,3.6,3.55,5.2,bars=(3,0),**w),W(c,2.2,5.6,6.9,bars=(1,0),**w)]
        else:
            if n=='north' and L>6 and s in'SEW':o=[W(x,1.9,5.6,6.95,bars=(1,0),**w) for x in P if nb['name'] not in('pent','gable')]
            elif n=='gable' and s=='E':c=L/2;o=[W(c,2.2,5.5,6.8,bars=(1,0),**w)]
            elif n=='pent' and s=='S':o=[W(L/2,1.0,4.75,6.85,**dict(dr,solid=True))]
            elif n=='drum' and L>1:o=[]
        def dress(f,L,o):
            if lod or not out:return
            a,e=f.ends
            if z['o'].get('par') is not None and L>.6:
                t=z['deck'];bx(f,a+.001,e-.001,0,.05,t-.42,t-.04,PAN,'metal_panel','b')
            if n in('south','wing','mid','west','north'):
                for d in o:
                    if not d.get('door') and d['z1']-d['z0']>1:bx(f,d['x0']-.12,d['x1']+.12,0,.05,d['z0']-.62,d['z0']-.12,PAN,'metal_panel','b') if d['z0']-.62>high+.12 else None
                    if d.get('door') and n!='north':lamp(f,d['x1']+.35,d['z0']+1.9) if d['x1']+.6<L else None
                Q=[(x+y)/2 for x,y in zip(P,P[1:])]
                if L>12:
                    for i in range(1,len(Q),5):spout(f,Q[i],z['deck']-.5,TRM)
                if n=='north' and s=='N' and L>15:
                    x=P[len(P)//2];bx(f,x-1.6,x+1.6,.02,1.5,high+2.55,high+2.72,PAN,'metal','')
                    for q_ in (2,5):
                        if q_<len(Q):condenser(f,Q[q_])
                if n=='wing' and s=='S' and L>20:
                    for i in (1,6):bx(f,P[i]-1.5,P[i]+1.5,.02,1.5,3.3,3.45,PAN,'metal','')
                    bench(f,Q[4],.6,round(gx(Q[4]),2));meter(f,L-.8)
            if n=='round':bx(f,a+.02,e-.02,0,.07,4.65,4.85,TRM,'stone','b')
            if n=='gable' and s=='W':
                c=L/2;t=o[0]['z0'];bx(f,c-3.0,c+3.0,.02,3.2,3.12,3.38,TRM,'metal','')
                for q_ in (-2.8,2.8):f.tube((c+q_,3.0,-1.0),(c+q_,3.0,3.13),.1,n=10,slot='metal',color=TRM)
        base=(round(high+.3,2),'concrete',CON) if out else None
        if n=='gable':return dict(color=BR2,slot='brick',ops=o,base=base,extra=dress)
        if n in('drum','pent'):return dict(color=PAN,slot='metal_panel',ops=o,extra=dress)
        return dict(color=BR,slot='brick',ops=o,base=base,extra=dress)
    B=stand(m,Z,lod,-2.4,look,cope=TRM,g=g)
    if lod:return
    m.box(-19.6,-18.4,-23.7,-22.6,7.0,8.3,'metal_panel',PAN,'d')
    m.tube((-.2,-23.05,5.0),(-.2,-23.05,5.75),1.1,.2,12,'glass',GLASS)
    for u,v,z,a,h in ((-33.2,28.4,7.98,1.0,1.5),(-33.4,23.5,7.98,1.0,1.2),(-34.3,19.6,7.98,1.0,.9),(-25.3,19.8,7.98,1.2,1.5),(-15.2,26.3,7.98,1.0,1.6),(-16.4,36.1,7.98,1.1,1.4),(-14.2,33.6,7.98,1.0,1.6),(-8.7,28.5,7.98,1.0,1.5),
        (-6.8,18.7,7.98,1.0,1.5),(-.8,18.2,7.98,1.0,1.5),(12.2,20.2,7.98,1.0,1.4),(20.8,22.3,7.98,1.1,1.6),(20.8,18,7.98,1.2,1.4),(20.6,15.4,7.98,1.0,1.5),(-32.2,13.3,4.54,1.4,1.7),(-10.3,4.5,4.54,.8,1.4),(0,4.6,4.54,1.1,1.6),(1.2,9.2,4.54,.9,1.6),
        (6.6,-26.8,4.28,1.3,1.5),(-10.2,-24.0,4.28,1.1,1.6),(4.6,-6.7,4.28,.8,1.0),(-5.4,-3,4.28,.8,.9),(-5.8,-10.6,4.28,.8,.9),(18,-23.2,4.28,.8,1.1),(23.3,-17.8,4.28,.9,1.1),(27.2,-23.2,4.28,.8,.9),(23.4,-30.3,4.28,.8,1.0),(41.5,-30.2,4.28,.9,1.0),
        (-.2,-41.3,4.26,.8,1.0),(5.6,-41.3,4.26,.8,1.0),(-5,-44.6,4.26,.9,.8)):
        m.box(u-a,u+a,v-a*.75,v+a*.75,z-.03,z+h,'metal_panel','#8f948f','d')
draw.angle=A
build=turned(draw)
