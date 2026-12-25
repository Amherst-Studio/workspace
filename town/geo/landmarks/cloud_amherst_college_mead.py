"""Mead Art Building, Amherst College (toa-8947): brick galleries round a court, with a low lecture hall at the south end.

READ (college history pages and student paper, text only): built by James Kellum Smith of McKim, Mead & White, finished in
 1949, of brick; renovated in 2000-01. The Stearns steeple, all that is left of an older church, stands free in the court; it
 is not part of this record and is not modelled.
MEASURED (2015 public laser scan): flat roofs, 8.2 m over most of the building, 11.3 m over the gallery block on the east,
 10.3 m over a small block facing the court, 4.75 m over the lecture hall and 3.8 m over a terrace on the south-west; three
 small housings. The court lies at about 3.4 m, the east and north sides at -0.5 m.
MEASURED (record): the outline with its bent south end, and four flights of steps that give the places of four doors.
INFERRED: two storeys to the east and north, one to the court; the main door in the small block towards the court; galleries
 without windows in the high block.
INVENTED: windows, blind brick panels, stone bands and door frames, rails, lamps. Large trees hide the middle of the court.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_amherst_college_common import *

NAME='cloud_amherst_college_mead';IDS=['toa-8947'];A=1.05
SEAT={'toa-8947':.36}
BRK='#9c5f4c';BRK2='#8d5444';LIM='#cdc6b4';FRM='#d3cfc2';LEAF='#3d4a45';BASE='#a19b8d'
G0={0:[.91,.03],1:[.03,1.7],2:[1.7,3.29,3.41],3:[3.41,2.84],4:[2.84,3.5],5:[3.5,3.39,3.11],6:[3.11,3.45,3.55],7:[3.55,3.71],8:[3.71,3.75],
 9:[3.75,3.61],10:[3.61,3.43,3.25],11:[3.25,3.62,3.66],12:[3.66,3.26],13:[3.26,3.47],14:[3.47,2.69,1.15,.51],15:[.51,.46],16:[.46,.29],
 17:[.29,.04],18:[.04,-.73],19:[-.73,-1.01,-1.35],20:[-1.35,-.52],21:[-.52,-.53],22:[-.53,.22,-.08],23:[-.08,-.1],24:[-.1,-.13],
 25:[-.13,-.35],26:[-.35,-.13,.03,.1,.26,.4,.32,.37,.25,.03,-.1],27:[-.1,.06,.47,.45,.91]}

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,.36)
    P_=lambda n,s_,top,par=.3:(n,s_,top-par,dict(par=par,copeslot='concrete'))
    Z=tile(R,[P_('gallery',(3.0,13.4,-6.12,21.6),11.45,.2),P_('front',(-2.1,3.0,4.6,11.3),10.4,.2),
        P_('hall',[(-8.4,-18.68),(-8.4,-33.0),(-9.03,-33.02),(-9.46,-34.44),(-6.14,-35.19),(3.6,-35.28),(6.43,-34.67),(6.6,-34),(6.6,-18.68)],4.95,.22),
        P_('back',(-6.3,4.2,-37,-35.19),4.05,.2),P_('side',(6.42,8.1,-22.7,-18.67),4.35,.2),('terrace',(-15.7,-8.4,-33.1,-25.0),3.8,dict(par=.0,copeslot='concrete',decks=('concrete','#a5a095')))],
        ('main',8.15,dict(par=.32,copeslot='concrete')))
    w=dict(frame=FRM,depth=.16,sill=True);dr=dict(door=True,frame=FRM,leaf=LEAF,depth=.25)
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];X=along(s,p0);out=nb is None;P=[];gx=lambda x:g(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L);blind=[]
        top=z['deck']+(z['o'].get('par') or 0);flat_=min(gx(0),gx(L/2),gx(L))
        if n in('main','gallery') and L>2.2:
            P=bays(L,max(1,round(L/3.3)),.5)
            if n=='gallery':
                if out:o=rows(P,(-.35,),1.25,1.7,.95,bars=(2,3),**w);blind=[(x-1.15,x+1.15,4.7,9.9) for x in P]
                elif s in 'SW':blind=[(x-1.1,x+1.1,8.75,10.75) for x in P] if s!='W' or L>5 else []
            elif out:o=rows(P,(3.5,),1.3,2.35,1.0,bars=(2,5),**w)+rows(P,(-.35,),1.25,1.7,.95,bars=(2,3),**w)
            elif nb['name']=='hall':o=rows(P,(4.6,),1.3,1.35,1.1,bars=(2,2),**w)
            elif nb['name']=='terrace':o=rows(P,(3.5,),1.3,2.35,1.0,bars=(2,5),**w)
            def put(v,z0,w_=1.7,h=2.35,**kw):
                x=X(v);return free(o,(x-w_/2-.45,x+w_/2+.45,z0-1,z0+3.1))+[W(x,w_,z0,z0+h,**dict(dr,**kw))]
            if n=='main' and s=='E' and L>10 and p0[1]<-10:o=put(-10.5,.3)
            if n=='main' and s=='W' and abs(p0[0]+12.45)<.3 and p0[1]<0:o=put(-11.8,3.62,1.0)
            if n=='main' and s=='W' and abs(p0[0]+12.33)<.3 and p0[1]>20:o=put(26.4,3.3)
            if n=='main' and s=='N' and L>15:o=put(4.5,gx(X(4.5))+.12)
        elif n=='front' and out:
            x=L/2
            if s=='W':o=[W(x,2.0,3.42,5.95,**dr),W(x,2.0,6.2,8.2,bars=(3,3),**w)]+[W(x+t*2.05,.9,4.4,7.2,bars=(1,5),**w) for t in (-1,1)]
        elif n in('hall','side') and L>2.4:
            P=bays(L,max(1,round(L/3.4)),.5)
            if out and s in 'EW':o=rows(P,(1.0,),1.3,1.7,.9,bars=(2,2),**w)
            if out and s=='E' and n=='hall':x=X(-27.4);o=free(o,(x-1.5,x+1.5,-1,4))+[W(x,1.7,.35,2.7,**dr)]
            if s=='S' and out and L>2.5:o=[W(x,1.3,1.9,3.6,bars=(2,2),**w) for x in P]
        elif n=='back' and s=='S':P=bays(L,3,.5);blind=[(x-1.2,x+1.2,.6,3.2) for x in P]
        elif n=='terrace' and out and L>3:
            P=bays(L,max(1,round(L/3)),.4);o=[W(x,1.9,.55,2.7,bars=(2,1),**w) for x in P]
        o=fit(o,top-.25)
        def dress(f,L,o):
            a,e=f.ends;lo=at(f.low,L/2)
            if out and L>.8:
                if n in('main','gallery'):belt(f,o,a+.004,e-.004,3.3,3.55,.06,LIM) if gx(0)<1.5 and gx(L)<1.5 else None
            if L>.8 and top-.62>lo+.25:belt(f,o,a+.004,e-.004,top-.62,top-.36,.09,LIM)
            for x0,x1,z0,z1 in blind:
                if z0>max(lo,gx(L/2) if out else -9)+.15:panel(f,x0,x1,z0,z1,'#7f4a3c',d=.08,keep=LIM if n=='gallery' and out else None);bx(f,x0-.1,x1+.1,0,.13,z0-.16,z0,LIM,'stone');bx(f,x0-.06,x1+.06,0,.1,z1,z1+.12,LIM,'stone') if not out or n=='back' else None
            if lod or not out:return
            for d in o:
                if d.get('door'):
                    x0,x1,z0,z1=d['x0'],d['x1'],d['z0'],d['z1'];big=n=='front'
                    for t in (x0-.32,x1+.04):bx(f,t,t+.28,0,.12,z0,z1+.1,LIM,'stone','d')          # stone door frame
                    bx(f,x0-.4,x1+.4,0,.2,z1+.1,z1+.24,LIM,'stone');lamp(f,x1+.62,z0+1.9)
                    if big:lamp(f,x0-.62,z0+1.9)
                elif n in('main','front'):bx(f,(d['x0']+d['x1'])/2-.11,(d['x0']+d['x1'])/2+.11,0,.06,d['z1']+.01,d['z1']+.33,LIM,'stone')
            if n in('main','gallery') and L>12:
                for x in between(L,len(P),.5,4)[:2]:
                    if not any(q_['x0']-.2<x<q_['x1']+.2 for q_ in o) and s!='W':spout(f,x,top-.7,'#6d7a70')
            if n=='main' and s=='S' and L>8:louvre(f,P[0],1.3,6.2,7.0) if not o else None
            if n=='hall' and s=='W' and L>3:hood(f,.8,2.4,.4)
        return dict(color=BRK,slot='brick',ops=o,base=(max(g(*p0),g(*p1))+.3 if abs(g(*p0)-g(*p1))<1 else flat_+.4,'stone',BASE),extra=dress)
    B=stand(m,Z,lod,-2.2,look,cope=LIM,g=g)
    m.box(6.0,10.6,21.62,23.3,8.0,10.75,'metal_panel','#7f8582','d');m.box(2.7,3.75,21.62,25.6,8.0,9.25,'metal_panel','#8a8f8b','d')
    if lod:return
    # terrace rail
    for a,c in (((-15.45,-25.2),(-15.45,-32.9)),((-15.45,-32.9),(-9.15,-32.9))):balustrade(m,a,c,3.8,1.0,IRON,.2,'metal')
    for u,v,w_,d,h in ((5,-11.9,1.3,1.3,1.0),(-8.4,-13.4,1.0,1.0,.7),(-9,33,1.4,1.2,.8),(8,30,1.6,1.4,.9)):plant(m,u,v,7.83,w_,d,h)
    for u,v,z in ((8,2,11.25),(8,13,11.25)):m.box(u-1.7,u+1.7,v-3.2,v+3.2,z-.05,z+.3,'glass','#93a5a8','d');m.box(u-1.78,u+1.78,v-3.28,v+3.28,z-.05,z+.14,'metal','#8a8f8b','d')
    for u,v,z in ((11,33-6,7.83),(-13,38,7.83),(-3,-15,7.83),(10,-15,7.83),(-14,-20,7.83),(0,-25,4.73),(3,-31,4.73)):m.tube((u,v,z-.05),(u,v,z+.45),.08,n=7,slot='metal',color=METAL)
draw.angle=A
build=turned(draw)
