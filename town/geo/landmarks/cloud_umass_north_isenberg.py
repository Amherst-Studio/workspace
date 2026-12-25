"""Isenberg School of Management, UMass Amherst, toa-10618: the 1964 building with its six-sided pavilion. Alfond Hall joins it on the south.

READ (text only): the school moved here in 1964; a rectilinear three-storey building of concrete and red brick; the Alfond addition is
 of about 2000; the copper-clad Business Innovation Hub of 2019 is later than the scan and is not modelled.
MEASURED (2015 public laser scan): main roof 12.1 m, the raised part 13.3 m, two penthouses 15.95 m, a row of small vents, the stair
 tower at 12.1 m, the link at 4.3 m, and the folded roof of the pavilion: six gables, 5.75 m high in the middle of each side, 4.45 m at the
 corners, 6.9 m at the centre. MEASURED (record): the outline and that of Alfond Hall,
 which covers the south wall except for its two ends.
INFERRED: three storeys of 4 m; windows between concrete piers; glass under the pavilion's gables.
INVENTED: bay width, window pattern, brick panels, doors, canopies, louvres, colours, lamps, benches, the downspouts.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_north import *

VS=-45.72;ALF=(-4.17,10.97)                              # the south wall stops just short of Alfond Hall, which covers it between these two
NAME='cloud_umass_north_isenberg';IDS=['toa-10618'];A=18
G={0:[-0.11,-0.55,-0.34,-0.54,-0.65,-0.4,-0.22,-0.5,-0.69,-0.44,-0.32,-0.56,-0.59],1:[-0.59,-0.47],2:[-0.47,-0.01],3:[-0.01,-0.08],4:[-0.08,0.01,-0.01,-0.09],5:[-0.09,-0.01,-0.06,-0.07],
   6:[-0.07,-0.31,-0.95,-1.35],7:[-1.35,-0.22,0.06],8:[0.06,0.05],9:[0.05,0.06],10:[0.06,0.02],11:[0.02,0.08],12:[0.08,0.09],13:[0.09,0.09],14:[0.09,0.14],15:[0.14,-0.05],16:[-0.05,-0.02],
   17:[-0.02,-0.04],18:[-0.04,-0.02],19:[-0.02,0.53,-0.39],20:[-0.39,-0.8,-0.54,-0.45,-0.59,-0.64,-0.47,-0.51],21:[-0.51,-0.29],22:[-0.29,-0.47],23:[-0.47,-0.69],24:[-0.69,-0.55,-0.47,-0.49],
   25:[-0.49,-0.23,0.25,-0.11]}
BRICK='#9a5a48';BRICK2='#84493c';CONC='#cbc6ba';CONC2='#b9b4a8';FR='#454b4e';PANEL='#8d9294';GL=('#30444d','#3a525c','#2b3e46');MOD=3.05
FLO=(0,4.0,8.0)
HEX=[(-25.42,28.25),(-34.1,23.45),(-34.17,13.55),(-25.54,8.54),(-17.04,13.47),(-16.97,23.31)];HC=(-25.55,18.4)

def draw(m,b,lod,pieces):
    ring=square(uv(b['ring'],A));g=slope(ring,G);ring[0]=(ring[0][0],VS);ring[25]=(ring[25][0],VS)
    r=ring;hexa=[r[i] for i in (18,9,10,13,14,15,16,17)]
    Z=tidy(tile(ring,[('hex',hexa,4.3,dict(top=0,roof=False)),('bump',[r[13],r[10],r[11],r[12]],3.2,dict(top=.15)),('link',(-17.2,-5.45,14,22),4.2,dict(top=.14)),
        ('pa',(8,12.4,-7.1,4.6),15.92,dict(top=.1)),('pb',(8,12.4,-23.2,-12.1),15.92,dict(top=.1)),('up',(.45,8.5,-23.3,16.2),13.27,dict(top=.1)),
        ('tower',[r[1],r[2],r[3],r[4]],12.12,dict(top=.14)),('west',(-9,-5.72,-28.7,-22.5),12.1,dict(top=.14))],('main',12.1,dict(top=.14))))
    w3=lambda x,w,z0,z1,k,n=2,r=1,**o:W(x,w,z0,z1,head=None,frame=FR,glass=GL[k%3],bars=(n,r),**o)
    def look(z,nb,L,s,p0,p1,low):
        n=z['name'];o=[];ex=[];at=lambda x:g(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L);gm=at(L/2)
        fin=lambda col=BRICK,slot='brick':dict(color=col,slot=slot,ops=clear(o,p0,p1,g,.12) if nb is None else o,extra=(lambda f,L:[e(f,L) for e in ex]) if not lod else None)
        if n in('pa','pb','up'):                                # roof storeys: ribbed metal with louvres
            k_=max(1,round(L/2.6))
            def e(f,L):
                a,c=f.ends
                for i in range(int(L/.65)+1):
                    x=min(max(a+.03,i*.65),c-.03);bx(f,x-.03,x+.03,0,.045,low+.06,z['top']-.21,'#7d8385','metal','bd')
                if z['top']-low>2:[louvre(f,x,1.5,z['top']-1.7,z['top']-.6) for i,x in enumerate(bays(L,k_)) if i%2==0]
            ex.append(e);return fin(PANEL,'metal_panel')
        if n=='hex':return None
        if n=='bump':
            if nb is not None and nb['name']!='hex':return None
            if L>4:doorway(o,ex,L/2,2.0,at(L/2)+.05,2.4,lod=lod,frame=FR,cover=0);o+=[w3(x,.8,.2,2.5,1,0,1) for x in (.75,L-.75)]
            ex.append(lambda f,L:fascia(f,L,2.7,3.12,.2,CONC))
            return fin(BRICK2)
        if n=='link':
            k_=max(1,round(L/2.35));X=bays(L,k_);o+=[w3(x,2.05,.25,3.35,k,1,2) for k,x in enumerate(X)]
            if L>6:doorway(o,ex,X[1],1.9,at(X[1])+.05,2.4,lod=lod,frame=FR,cover=1.2)
            def e(f,L):
                fascia(f,L,3.5,4.12,.25,CONC);ribs(f,L,[L*i/k_ for i in range(k_+1)],.24,-1.5,3.5,.14,CONC2,'concrete')
            ex.append(e);return fin(BRICK2)
        k_=max(1,round(L/MOD));X=bays(L,k_);out=nb is None;base=low if not out else -9
        if n=='tower':                                          # stair tower: a tall slot of glass between brick
            if L>4:
                o+=[W(L/2,2.3,z0,z1,head=None,frame=FR,glass=GL[i%3],bars=(2,2)) for i,(z0,z1) in enumerate(((3.55,6.05),(6.35,8.85),(9.15,11.3)))]
                doorway(o,ex,L/2,2.1,at(L/2)+.06,2.45,lod=lod,frame=FR,cover=1.42,hoodcolor=CONC)
                def e(f,L):
                    for x in (.75,L-.75):
                        for z0 in (.6,4.0,7.4):frame_panel(f,x,1.0,z0,z0+2.9,BRICK2)
                    ribs(f,L,(L/2-1.4,L/2+1.4),.3,-1,11.7,.18,CONC,'concrete')
                ex.append(e)
            else:o+=[w3(L/2,.9,fz+1.1,fz+3.1,1,0,1) for fz in FLO] if L>1.6 else []
            ex.append(lambda f,L:fascia(f,L,11.7,12.04,.22,CONC));return fin()
        solid=lambda k:(s in 'EW' and L>30 and k%7==5) or (L<20 and L>12 and k==k_//2)
        for fi,fz in enumerate(FLO):
            if fz+1.05<max(low,-2)+.3 and not out:continue
            for k,x in enumerate(X):
                if L<2.4:continue
                if L<4:o.append(w3(L/2,min(1.5,L-1),fz+1.05,fz+3.2,fi,1,1))
                elif solid(k):o.append(w3(x,.85,fz+1.05,fz+3.2,fi+k,0,1))
                else:o.append(w3(x,2.3,fz+1.05,fz+3.2,(fi+k*2),1,1 if fi else 0))
        if out and L>30:
            for j,q_ in enumerate(((2,11,18) if s=='E' else (3,k_-3))):
                if q_<k_:doorway(o,ex,X[q_],2.0 if j%2==0 else 1.2,at(X[q_])+.06,2.45,lod=lod,frame=FR,cover=1.5,hoodcolor=CONC)
        elif out and L>16 and s=='N':doorway(o,ex,X[1],2.0,at(X[1])+.06,2.45,lod=lod,frame=FR,cover=1.5,hoodcolor=CONC)
        elif out and L>13 and s=='W':                           # loading bay by the pavilion
            x=X[-2];zg=at(x)+.05;o[:]=[w for w in o if abs((w['x0']+w['x1'])/2-x)>1 or w['z0']>zg+3]
            ex.append(lambda f,L:(rollup(f,x,2.4,zg,zg+2.7),hood(f,x,3.0,zg+2.95,1.3,CONC)))
        if out and at(0)<-1 or out and at(L)<-1:o+=[w3(x,1.6,-1.0,-.35,k,1,0) for k,x in enumerate(X) if at(x)<-1.2]
        if out and s=='S' and L>16:                             # Alfond Hall stands against this wall: brick, with trim only at the free ends
            x0,x1=ALF[0]-p0[0],ALF[1]-p0[0]
            def free(f,L):
                for a,c in ((.02,x0-.35),(x1+.05,L-.02)):
                    bx(f,a,c,0,.2,11.55,12.0,CONC,'concrete','b')
                    for fz in FLO:bx(f,a,c,0,.06,fz-.28,fz+.02,CONC2,'concrete','b')
                bx(f,x1-.35,x1-.05,0,.38,-2.2,12.0,BRICK2,'brick','bd')              # closes the narrow gap at the east end
            return dict(color=BRICK,slot='brick',ops=clear([w3(x1+(L-x1)/2,1.3,fz+1.05,fz+3.2,i,1,1) for i,fz in enumerate(FLO)],p0,p1,g,.12),extra=free if not lod else None)
        def e(f,L):
            z0_=-2.2 if out else low+.05
            ribs(f,L,[L*i/k_ for i in range(k_+1)],.4,z0_,11.55,.2,CONC,'concrete')
            fascia(f,L,11.55,12.04,.34,CONC)
            for fz in FLO:
                if fz-.3>z0_:band(f,L,o,fz-.28,fz+.02,.06,CONC2,inset=.2)
            for k,x in enumerate(X):
                if L>4 and solid(k):
                    for fz in FLO:
                        for y in (x-.88,x+.88):
                            if fz+.6>low:frame_panel(f,y,.6,fz+.35,fz+3.4,BRICK2)
                elif L>4:
                    for fz in FLO:
                        if fz+.2>low and not any(w['z0']<fz+.8 and w['z1']>fz+.2 and w['x0']<x+1 and w['x1']>x-1 for w in o):(q(f,x-1.1,x+1.1,fz+.2,fz+.86,.02,BRICK2) if fz else frame_panel(f,x,2.2,fz+.2,fz+.86,BRICK2))
            if out and L>12:[spout(f,L*i/k_+.36,max(at(L*i/k_)-.1,-1.6),11.55) for i in range(4,k_,6)]
        ex.append(e);return fin()
    mass(m,Z,lod,-2.9,look,deckcol='#8e908e',cope=CONC,back=BRICK2)
    # ---- six-sided pavilion: glass under six gables, folded roof
    n=len(HEX)
    for i in range(n):
        p0,p1=HEX[i],HEX[(i+1)%n];L=math.dist(p0,p1);M=((p0[0]+p1[0])/2,(p0[1]+p1[1])/2);nx,ny=(p1[1]-p0[1])/L,-(p1[0]-p0[0])/L
        ov=.45;ZE,ZM,ZC=4.42,5.8,6.95;cor=lambda p:(HC[0]+(p[0]-HC[0])*1.045,HC[1]+(p[1]-HC[1])*1.045);a,c=cor(p0),cor(p1);t=(M[0]+nx*ov,M[1]+ny*ov)
        m.poly([(*a,ZE),(*t,ZM),(*HC,ZC)],'roof_seam','#6f7a78');m.poly([(*t,ZM),(*c,ZE),(*HC,ZC)],'roof_seam','#6a7573')
        link=i==4
        def fn(f,L):
            h=L/2;top=lambda x:ZE+(ZM-ZE)*(1-abs(x-h)/h)-.05
            z0=4.3 if link else -.6
            f.poly([(0,0,z0),(L,0,z0),(L,0,ZE-.05),(h,0,ZM-.05),(0,0,ZE-.05)] if lod or link else [(0,0,z0),(L,0,z0),(L,0,.55),(0,0,.55)],'brick',BRICK2)
            if lod or link:
                if link and not lod:louvre(f,h,2.2,4.55,5.3)
                return
            K=6;xs=[L*k/K for k in range(K+1)]
            for k,(u,v) in enumerate(zip(xs,xs[1:])):
                door=k==2 and i in (1,3)
                for z,(za,zb) in enumerate(((.55,2.75),(2.75,None))):
                    f.poly([(u,0,za),(v,0,za),(v,0,zb or top(v)),(u,0,zb or top(u))],'glass',GL[(k+z+i)%3])
                bx(f,u+.06,v-.06,0,.07,2.7,2.82,FR,'metal','b')
                if door:
                    q(f,u+.1,v-.1,-.0,2.6,.05,'#3c4a4f','metal');q(f,u+.25,v-.25,.35,2.45,.07,'#2b3f47','glass');bx(f,v-.32,v-.27,.07,.14,.9,1.5,'#b9bcbd','metal');lamp(f,v+.2,2.0)
                    bx(f,u-.4,v+.4,0,1.5,-.5,.02,CONC2,'concrete','bd')
            for k,x in enumerate(xs):
                w=.16 if k in(0,K) else .07;x0,x1=max(0,x-w),min(L,x+w);bx(f,x0,x1,0,.16 if k in(0,K) else .1,-.4,min(top(x0),top(x1)),CONC if k in(0,K) else FR,'concrete' if k in(0,K) else 'metal','bdu')
            bx(f,.16,L-.16,0,.12,.45,.57,CONC,'concrete','b')
        face(m,p0,p1,fn)
        if lod:continue
        for (u,zu),(v,zv) in (((a,ZE),(t,ZM)),((t,ZM),(c,ZE))):  # fascia and soffit
            m.poly([(*u,zu-.3),(*v,zv-.3),(*v,zv),(*u,zu)],'metal_panel','#dcdad2')
        m.poly([(*p0,ZE-.3),(*M,ZM-.3),(*t,ZM-.3),(*a,ZE-.3)],'metal_panel','#c9c7bf');m.poly([(*M,ZM-.3),(*p1,ZE-.3),(*c,ZE-.3),(*t,ZM-.3)],'metal_panel','#c9c7bf')
    if not lod:m.tube((*HC,6.75),(*HC,7.35),.5,n=12,slot='metal',color=METAL);m.tube((*HC,7.35),(*HC,7.45),.7,n=12,slot='metal',color=METAL)
    # ---- roof: vents in a row, curbs, skylights
    for v in (4,2,.5,-1.5,-4,-6,-7,-9.5,-11.5,-14,-15.5,-17.5,-19.5,-22):
        m.tube((5.6,v,13.27),(5.6,v,14.2),.24,n=6,slot='metal',color=METAL)
        if not lod:m.tube((5.6,v,14.2),(5.6,v,14.32),.36,n=6,slot='metal',color=METAL)
    for v in (4,-12):m.tube((6.2,v,13.27),(6.2,v,16.1),.28,n=8,slot='metal',color=METAL)
    m.box(8.55,10.6,4.75,7.4,12.1,12.68,'metal_panel','#9aa0a0','d')
    if not lod:
        for u,v in ((-2.5,-38),(-2.5,-12),(-2.5,4),(-2.5,30),(8,30),(9,-36),(11.5,12)):m.box(u-.6,u+.6,v-.6,v+.6,12.1,12.35,'metal_panel','#8f9595','d');m.box(u-.5,u+.5,v-.5,v+.5,12.35,12.5,'glass','#7d949b','d')
        face(m,(14.5,-8),(14.5,0),lambda f,L:bikes(f,1,6,1.8,g(14.5,-4)))
        for v in (-30,-22):face(m,(14.5,v),(14.5,v+2),lambda f,L:bench(f,1,1.2,g(14.5,v)))
draw.angle=A
build=turned(draw)
