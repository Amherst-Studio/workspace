"""Beneski building, the earth sciences building and natural history museum of Amherst College (toa-9021).

READ (student paper, encyclopedia and award pages, text only): opened in 2006, architects Payette; four storeys, about 5,200 m2;
 brick and glass with terra cotta; the red brick answers Fayerweather next door.
MEASURED (2015 public laser scan): the main block 51 by 19 m with eaves at 13.5 m that stand out half a metre, a ridge at
 19.4 m along its length and very steep ends; a housing of 20.8 m on the ridge; a south wing with a flat roof of 9.0 m; a low
 entrance block of 5.4 m on the north. The ground falls 4 m from the west end to the east end.
MEASURED (record): the outline.
INFERRED: storeys of 4.3 m, the lowest open to the east and south-east only; the main door in the north block at its high end;
 the great glass wall above it and at the museum (south wing).
INVENTED: window sizes and rhythm, terra cotta panels between them, stone bands, dark standing seam roof, doors and lamps.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_amherst_college_common import *

NAME='cloud_amherst_college_beneski';IDS=['toa-9021'];A=.64
SEAT={'toa-9021':2.53}
BRK='#94503d';TER='#a9694c';BAND='#b9b2a2';TRM='#5a605f';RF='#5a605f';FRM='#4b5354';LEAF='#3f4a4b'
G0={0:[-1.03,-1.05],1:[-1.05,-1.27],2:[-1.27,-1.3],3:[-1.3,-1.35,-1.29],4:[-1.29,-.96,-.27,.64],5:[.64,.55],6:[.55,1.62,2.58],7:[2.58,2.65],
 8:[2.65,2.72,2.58,2.73],9:[2.73,2.74,2.77,2.8],10:[2.8,2.66,2.72,2.77,2.59],11:[2.59,2.01],12:[2.01,1.79,1.37,.64,-.12,-.64],13:[-.64,-1.03]}
FL=(-3.55,.75,5.0,9.25)

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,2.53)
    k=dict(slot='roof_seam',color=RF,trim=TRM)
    eave=level((-27.45-.5,23.78+.45,-7.42-.5,11.5+.5),13.5,slot='metal',color='#6c7271',trim=TRM,thick=.3)
    main=Body((-27.0,23.2,-6.85,10.95),[W_(-27.0,14.2,2.3),E_(23.2,13.9,2.2),S_(-6.85,13.95,.61),N_(10.95,13.97,.61)],thick=.6,**k)
    Z=tile(R,[('entry',(-9,3.9,11.505,14),4.85,dict(par=.55,copeslot='metal')),('south',(-4.6,23,-15,-7.43),8.95,dict(par=.36,copeslot='metal'))],('main',0,dict(bodies=[eave,main])))
    w=dict(frame=FRM,depth=.17);dr=dict(door=True,frame=FRM,leaf=LEAF,depth=.2)
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];X=along(s,p0);out=nb is None;P=[];gx=lambda x:g(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L);w_=2.3
        if n=='main' and L>4:
            P=bays(L,max(1,round(L/3.65)),.55);o=rows(P,FL[:3],w_,2.55,.85,bars=(2,1),**w)+rows(P,(FL[3],),w_,2.3,.95,bars=(2,1),**w)
            if s=='W':o=[W(x,1.5,z0,z1,bars=(1,1),**w) for x in P[1:] for z0,z1 in ((1.6,4.15),(5.85,8.4),(10.2,12.5))]+[W(P[0],1.1,.32,2.6,**dr)]+[W(P[0],1.5,z0,z1,bars=(1,1),**w) for z0,z1 in ((5.85,8.4),(10.2,12.5))]
            if s=='E':
                o=free(o,(0,L,4.4,14))+[W(x,3.0,5.3,12.7,bars=(2,5),glass=GLASS2,**w) for x in P]
                if L>9:x=P[-1];o=free(o,(x-2,x+2,-5,.6))+[W(x,1.9,-3.72,-1.3,**dr)]
            if s=='N':
                for x in [x for x in P if -9.5<p0[0]-x<4.4]:o=free(o,(x-1.3,x+1.3,-5,14))+[W(x,3.0,5.85,12.7,bars=(2,5),glass=GLASS2,**w)]
        elif n=='south' and out:
            P=bays(L,max(1,round(L/3.9)),.5);o=rows(P,(.75,),3.1,6.6,.6,bars=(2,3),glass=GLASS2,**w)+rows(P,(FL[0],),2.3,2.3,.95,bars=(2,1),**w)
            if s=='S':o+=[W(x,2.3,-.75,.12,bars=(2,0),**w) for x in P if gx(x+1.2)>-2.8]
            if s=='W':x=P[0];o=free(o,(x-1.7,x+1.7,-4,9))+[W(x,1.9,.28,2.7,**dr),W(x,3.1,3.3,7.95,bars=(2,2),glass=GLASS2,**w)]
        elif n=='entry' and out:
            if s=='N':
                P=bays(L,4,.3);x=P[-1];o=[W(t,2.5,1.0,4.3,bars=(2,2),glass=GLASS2,**w) for t in P[:-1]]+[W(x,1.9,.12,2.5,**dr),W(x,2.5,2.95,4.3,bars=(2,0),**w)]
        if n=='main':o=fit(o,13.1)
        def dress(f,L,o):
            a,e=f.ends;lo=at(f.low,L/2)
            for z0,z1,d in ((.32,.62,.05),(4.62,4.84,.05),(8.9,9.12,.05),(12.78,13.05,.08)):
                if (n=='main' or n=='south' and z1<8) and z0>max(lo,max(gx(a),gx(e)))+.02 and L>2:belt(f,o,a+.004,e-.004,z0,z1,d,BAND)
            if lod or not out:return
            if n=='main' and s in 'NS' and L>4:                       # terra cotta panels between the windows
                for x in P:
                    if s=='N' and -9.5<p0[0]-x<4.4:continue
                    for z0,z1 in ((4.95,5.83),(9.22,10.18)):
                        if z0>lo+.3:bx(f,x-w_/2,x+w_/2,0,.03,z0,z1-.1,TER,'concrete')
            for d in o:
                if d.get('door'):
                    lamp(f,d['x1']+.4,d['z0']+1.9)
                    if n!='entry':bx(f,d['x0']-.3,d['x1']+.3,0,1.1,d['z1']+.12,d['z1']+.24,TRM,'metal','b')
            if n=='entry' and s=='N':x=P[-1];bx(f,x-1.6,x+1.6,0,1.9,2.6,2.78,TRM,'metal','b')
            if n=='main' and s=='N' and L>5:spout(f,between(L,len(P),.55,1)[0],12.7,FRM)
            if n=='main' and s=='S' and L>10 and p0[0]<-5:spout(f,between(L,len(P),.55,1)[2],12.7,FRM);louvre(f,P[-1],1.4,1.0,1.55)
        return dict(color=BRK,slot='brick',ops=o,base=(max(g(*p0),g(*p1))+.12 if L<9 else min(g(*p0),g(*p1))+.45,'stone','#8f8a80'),extra=dress)
    B=stand(m,Z,lod,-5.2,look,cope=TRM,g=g)
    m.box(-13.1,-9.75,.25,3.65,16.5,20.8,'metal_panel','#7c8382','d')
    if lod:return
    m.box(-13.2,-9.65,.15,3.75,20.72,20.86,'metal',TRM,'d')
    for v,s_ in ((.24,-1),(3.66,1)):
        for i in range(6):m.box(-12.8,-10.05,min(v,v+s_*.05),max(v,v+s_*.05),19.0+i*.26,19.12+i*.26,'metal','#5e6564','')
    vents(m,B,((-20,6),(-4,6.5),(8,6),(17,-3),(-18,-3)))
    for u,v,w_,d,h in ((9,-11,2.0,1.6,.9),(17,-11.5,1.4,1.3,.7)):plant(m,u,v,8.95,w_,d,h)
    for u in (1.5,4.5):m.box(u-.9,u+.9,-11.9,-10.1,8.94,9.22,'glass','#8fa3a8','d')
draw.angle=A
build=turned(draw)
