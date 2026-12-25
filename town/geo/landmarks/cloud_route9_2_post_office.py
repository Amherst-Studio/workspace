"""Post office on University Drive, Amherst (toa-16943): a broad flat-roofed 1960s mail hall with a roof edge that runs round the whole building.

READ (postal and news pages, text only): the town's post office on University Drive, in use in 2026. No page describes the building.
MEASURED (2015 public laser scan): the mail hall 7.45 m high, sloping to drains in the middle; the lower south-west block 6.1 m; the
 low roof 4.2 m round all sides with a sloping part up to 6.0 m along the north, east and west of the hall; the entrance block
 on the east; the three-sided canopy on the south; two roof units.
MEASURED (record): the outline of the roof edge, built 1966. The ground falls 1.1 m from the east front to the west side.
INFERRED: the walls stand 0.95 to 1.6 m inside the roof edge, where the high walls stand in the scan; lobby on the street side
 (east); trucks load on the west side, where the ground lies about a metre below the floor.
INVENTED: brick and concrete and all colours, every window and door, loading doors, piers, lamps, meters, letter boxes, bollards.
 The sign panel is blank.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_route9_2_common import *

NAME='cloud_route9_2_post_office';IDS=['toa-16943'];A=-5.2
SEAT={'toa-16943':-.22}   # the model keeps the heights of the scan; the game ground here is that much lower
BRK='#a98a6b';BR2='#8e7257';CON='#cdc7b8';SEAM='#6b6f6b';FL=.3
FR='#5d5a54';LF='#55606a'

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,-.22)
    hall=[(-15.7,-18.6),(27.2,-18.6),(27.2,-15.8),(21.8,-15.8),(21.8,-6.2),(30.0,-6.2),(30.0,.6),(21.8,.6),(21.8,11.2),(-15.7,11.2)]
    high=Polygon(hall).union(box(-28.2,-18.6,-15.7,5.6)).union(box(-19.9,-15.8,26.2,15.2))
    lev=split(Polygon(R).difference(high),[(0,0,4.2)],'roof_membrane','#77756f',CON,.42)
    sk=split(box(-19.9,-15.8,26.2,15.2).difference(Polygon(hall)).difference(box(-28.2,-18.6,-15.7,5.6)),[W_(-19.9,4.19,.45),E_(26.2,4.19,.44),N_(15.2,4.19,.45)],'roof_seam',SEAM,CON,0)
    Z=tile(R,[('hall',hall,7.33,dict(par=.16,decks=('roof_membrane','#8a8882'))),('sw',(-28.2,-15.7,-18.6,5.6),6.02,dict(par=.16,decks=('roof_membrane','#8a8882'))),
              ('sk',(-19.9,26.2,-15.8,15.2),0,dict(bodies=sk)),('low',(-28.2,27.2,-18.6,18.9),0,dict(bodies=lev))],('eave',0,dict(open=True,bodies=lev)))
    def look(z,nb,L,s,p0,p1):
        n=z['name'];nn=nb['name'] if nb else None;X=along(s,p0);o=[];out=nn in(None,'eave');P=[]
        big=lambda x,w=2.5,z0=1.05,z1=3.35,v=2:shop(x,w,z0,z1,v,1,FR)
        hi=lambda x,w=2.5,z0=5.0,z1=6.5,v=2:shop(x,w,z0,z1,v,0,FR)
        dr=lambda x,w=1.0,**k:door(x,FL,w,2.2,LF,FR,**k)
        if n=='sk':return None
        if not out:                                                       # high walls above the lower roofs
            if n=='hall' and L>5:
                N_b=max(1,round(L/3.9));o=[shop(x,2.4,6.35,7.05,2,0,FR) for x in bays(L,N_b,.3)] if nn=='sk' else []
            if n=='sw' and L>5:o=[shop(x,1.5,5.0,5.6,1,0,FR) for x in (L*.3,L*.75)]
            return dict(color=BRK,ops=o)
        if n=='hall':
            if s=='S':
                P=[X(-15.7+4.29*i) for i in range(11)];C=[(a+c)/2 for a,c in zip(P,P[1:])]
                for i,c in enumerate(C):
                    o.append(hi(c))
                    if i==2:o+=[dr(c-.75),shop(c+.75,1.1,1.05,2.5,0,0,FR)]
                    elif i==6:o.append(dr(c,1.9))
                    else:o.append(big(c))
            elif s=='E' and L>5:                                          # lobby front
                o=[shop(L/2+t,1.9,FL+.02,3.5,1,1,FR) for t in (-2.25,2.25)]+[W(L/2,2.1,FL,3.5,door=True,frame=FR,leaf=FR,depth=.35,sill=False,head=None)]
            elif s=='E':o=[big(L/2,1.6,1.05,3.35,1),hi(L/2,1.6,5.0,6.5,1)]
            elif L>7:o=[shop(X(23.6),2.2,FL+.1,3.5,1,1,FR),shop(X(26.0),2.2,FL+.1,3.5,1,1,FR),shop(X(28.4),2.2,FL+.1,3.5,1,1,FR)]
            elif L>2.4:o=[shop(L/2,min(2.2,L-.5),FL+.1,3.5,1,1,FR)]
        elif n=='sw':
            if s=='S':
                P=[X(-28.2+4.17*i) for i in range(4)];C=[(a+c)/2 for a,c in zip(P,P[1:])]
                o=[big(C[0]),hi(C[0],2.5,4.55,5.5),hi(C[1],2.5,4.55,5.5),dr(X(-17.66),1.8),hi(C[2],2.5,4.55,5.5),big(C[1],2.2)]
            elif s=='W':
                o=[roll(X(v),2.7,FL,FL+2.95,'#c9c8c0',rows=6,light=1) for v in (1.9,-3.1,-8.1,-13.1)]+[dr(X(-16.6))]+[hi(X(v),2.7,4.6,5.45) for v in (1.9,-3.1,-8.1,-13.1,-16.9)]
            else:o=[]
        elif n=='low':
            if s=='N':
                P=[X(-28.2+4.26*i) for i in range(14)];C=[(a+c)/2 for a,c in zip(P,P[1:])]
                o=[big(c,2.7) if i not in(4,10) else dr(c,1.0) for i,c in enumerate(C)];o+=[shop(C[i]+t,.9,1.05,2.5,0,0,FR) for i in (4,10) for t in (-1.25,1.25)]
            elif s=='E' and L>12:P=[L*i/4 for i in range(5)];o=[big((a+c)/2,2.7) for a,c in zip(P,P[1:])]
            elif s=='E':P=[L*i/2 for i in range(3)];o=[big((a+c)/2,2.7) for a,c in zip(P,P[1:])]
            elif s=='W' and L>5:P=[L*i/3 for i in range(4)];o=[big((P[0]+P[1])/2,2.6),dr((P[1]+P[2])/2,1.8),big((P[2]+P[3])/2,2.6)]
        o=[v for v in o if v['x0']>.1 and v['x1']<L-.1]
        def dress(f,L,o):
            if lod:return
            top=at(f.top,L/2)
            for v in o:
                if v.get('door') and not v.get('roll'):stoop(f,v)
            piers(f,o,P,.42,-1.0,(4.2-.44) if n=='low' else top-.24,BR2,.11)
            if n in('hall','sw'):band(f,o,3.86 if s!='W' else 3.9,4.18,CON,.03,'concrete')
            band(f,o,-.9,FL-.03,CON,.05,'concrete')
            for v in o:
                if v['z0']>.9 and v['z1']<3.6:bx(f,v['x0']-.05,v['x1']+.05,0,.07,v['z0']-.12,v['z0'],CON,'concrete','b')
            if n=='sw' and s=='W':
                for v in o:
                    if v.get('roll'):dock(f,v)
                for v in (4.4,-.6,-5.6,-10.6):bollard(f,X(v),1.35)
                pack(f,X(-16.6)+.95,2.5);pack(f,X(-.6),3.45);pack(f,X(-10.6),3.45);ladder(f,X(4.9),2.6,6.1)
            if n=='low' and s=='W' and L>5:meter(f,L*.5+1.55,n=2);pack(f,L*.5-1.4,2.6);gas(f,L-.5)
            if n=='low' and s=='N':
                for i in (4,10):pack(f,X(-28.2+4.26*(i+.5)),2.72)
                bench(f,X(4),.15,f.g(X(4)))
            if n=='hall' and s=='S':
                for i in (2,6):pack(f,X(-15.7+4.29*(i+.5))+(0 if i==6 else -.75),2.72)
                louvre(f,X(-15.7+4.29*9.98)-1.0,1.0,.75,2.0);hood(f,X(-15.7+4.29*3),2.5)
            if n=='sw' and s=='S':pack(f,X(-17.66),2.85)
            if n=='hall' and s=='E' and L>5:
                sign(f,L/2,4.75,4.6,1.3);lamp(f,L/2-1.2,2.2);lamp(f,L/2+1.2,2.2)
                for t in (-2.9,2.9):bin_(f,L/2+t,.5,f.g(L/2+t,.5))
                bx(f,L/2-2.75,L/2-2.05,.5,1.0,f.g(L/2-2.4)+.35,f.g(L/2-2.4)+1.35,'#3f5678','metal','');
                for t in (-2.65,-2.15):bx(f,L/2+t-.04,L/2+t+.04,.6,.9,f.g(L/2-2.4)-.1,f.g(L/2-2.4)+.35,IRON,'metal','ud')
        return dict(color=BRK,ops=o,base=(FL-.02,'concrete',CON),extra=dress)
    B=stand(m,Z,lod,-1.4,look,cope=CON,g=g)
    for u,v,w,d,h in ((4.0,-1.6,1.9,3.3,2.0),(10.2,-9.0,1.9,3.2,1.75)):unit(m,u,v,7.3,w,d,h,lod)
    if lod:return
    for u,v in ((-8.2,-4),(16.5,3.4),(-24.5,-1.0),(19.4,-13.5)):fan(m,u,v,7.33 if u>-16 else 6.02)
    pipes(m,((-12,6),(-3,-13),(7.5,7.8),(17.6,-4.6)),7.33);hatch(m,-13.2,-15.2,7.33);pipes(m,((-26.2,13.0),(-22,14.6),(-24,8.6),(12,17.6),(-8,17.8)),4.2,.4)
    for u,v in ((31.2,-7.8),(31.2,1.7)):m.box(u-.16,u+.16,v-.16,v+.16,-.6,3.8,'concrete',CON,'du')
    m.box(-17.78,-17.54,-22.6,-22.36,-1.0,3.8,'concrete',CON,'du')
draw.angle=A
build=turned(draw)
