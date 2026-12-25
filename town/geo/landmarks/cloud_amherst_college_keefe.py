"""Keefe Campus Center, Amherst College (toa-8974): a wide block with a high gabled hall through its middle.

READ (college history pages, text only): opened in 1987, architects Perry, Dean, Rogers; it took the yellow of the Octagon
 and square-headed arcades that answer the arches of its neighbour Fayerweather.
MEASURED (2015 public laser scan): flat roofs 12.1 m behind a parapet of 12.5; the central gable 17.0 m high and 10.4 m wide,
 with a lower continuation (15.8) to the north; a pyramid roof of 15.2 m on the west side and two of 14.1 m at the south
 corners, a roof of 7.3 m between these; a wide flight of steps on the south; a terrace 2.7 m high along the east side,
 almost four metres above the ground there, with a roof of 6.6 m over its middle. The ground falls 4 m from west to east.
MEASURED (record): the outline, the outline of the terrace and of the steps.
INFERRED: a main floor level with the west yard, one floor above it and one below that opens to the east; high windows along
 the hall; the south entrance as an open porch behind the steps; the terrace stands on piers.
INVENTED: the shade of yellow, light bands and piers, all windows, doors, lamps, rails and roof boxes.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_amherst_college_common import *

NAME='cloud_amherst_college_keefe';IDS=['toa-8974'];A=.35
SEAT={'toa-8974':.57}
YEL='#c9c48e';YEL2='#bcb684';TRM='#dcd6c4';RF='#6b706f';FRM='#4d5552';LEAF='#3f4c49';BASE='#9b978d'
G0={0:[-1.14,-1.35],1:[-1.35,-1.06],2:[-1.06,-1.08],3:[-1.08,.36],4:[.36,.41],5:[.41,1.22],6:[1.22,1.73],7:[1.73,3.09],
 8:[3.09,3.29,3.34,3.42,3.42,3.31],9:[3.31,2.66],10:[2.66,2.36],11:[2.36,1.43,.95,.71,-.22],12:[-.22,-.37],13:[-.37,-.63],
 14:[-.63,-.67,-.7,-.68,-.64,-1.09],15:[-1.09,-1.14]}
TER=[(10.12,-17.2),(20.3,-17.2),(20.3,13.6),(16.52,13.6),(16.52,-13.5),(10.12,-13.5)]     # the terrace, outside the outline

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,.57)
    k=dict(slot='roof_seam',color=RF,trim=TRM,thick=.3)
    hall=Body((-5.2-.35,5.2+.35,-13.6-.35,13.5+.3),[W_(-5.2,14.34,.53),E_(5.2,14.34,.53)],**k)
    nose=Body((-4.12-.3,4.1+.3,13.3,20.02+.35),[W_(-4.12,13.68,.53),E_(4.1,13.68,.53)],**k)
    pyr=lambda u0,u1,v0,v1,e,s_:Body((u0-.3,u1+.3,v0-.3,v1+.3),[W_(u0,e,s_),E_(u1,e,s_),S_(v0,e,s_*(u1-u0)/(v1-v0)),N_(v1,e,s_*(u1-u0)/(v1-v0))],**k)
    F=dict(par=.42,copeslot='metal')
    Z=tile(R,[('hall',(-5.2,5.2,-13.6,13.5),0,dict(bodies=[hall])),('nose',(-4.12,4.1,13.5,21),0,dict(bodies=[nose])),
        ('tower',(-17,-11.7,-3.2,2.6),0,dict(bodies=[pyr(-16.47,-11.7,-3.2,2.6,14.02,.5)])),
        ('sw',(-10.2,-4.4,-20,-13.62),0,dict(bodies=[pyr(-10,-4.4,-19.02,-13.6,12.75,.5)])),('se',(4.4,11,-20,-13.55),0,dict(bodies=[pyr(4.4,10.06,-19.02,-13.55,12.75,.5)])),
        ('porch',(-4.4,4.4,-20,-13.6),0,dict(open=True,bodies=[level((-4.4,4.4,-19.02,-13.6),7.25,trim=TRM,thick=.75)]))],('wing',12.08,F))
    w=dict(frame=FRM,depth=.16,sill=True);dr=dict(door=True,frame=FRM,leaf=LEAF,depth=.22)
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];X=along(s,p0);out=nb is None or bool(nb['o'].get('open'));P=[]
        if n in('hall','nose') and not out:
            if s in 'WE' and L>4:o=[W(x,1.7,12.75,13.75 if n=='hall' else 13.2,bars=(2,0),**dict(w,sill=False)) for x in bays(L,max(1,round(L/2.7)),.3)]
        elif n=='hall':                                              # the front above the porch roof, and the doors in the porch
            o=[W(L/2+t*2.45,1.7,8.3,12.2+(1.4 if t==0 else 0),bars=(1,4),**w) for t in (-1,0,1)]+[W(L/2+t*2.5,1.9,2.9,5.3,**dr) for t in (-1,0,1)]
            if s!='S' or L<6:o=[]
        elif n=='nose':
            k_=3 if s=='N' else max(1,round(L/3));P=bays(L,k_,.45);o=rows(P,(2.95,7.35),1.5,2.5,.75,bars=(1,2),**w)+rows(P,(-1.4,),1.5,1.7,1.1,bars=(1,2),**w)
            if s=='N':x=P[1];o=free(o,(x-1,x+1,-3,2))+[W(x,1.9,-1.55,.85,**dr),W(x,1.5,11.55,13.2,bars=(1,1),**w)]
        elif n=='tower' and out:
            if s=='W':o=[W(L/2,2.0,2.95,5.35,**dr),W(L/2,2.0,5.6,6.7,bars=(1,0),**w)]+[W(L/2+t*1.55,.8,3.5,6.7,bars=(0,3),**w) for t in (-1,1)]+[W(L/2+t*1.5,1.2,8.1,11.6,bars=(1,3),**w) for t in (-1,0,1)]
        elif n=='tower':o=[W(L/2,1.6,12.6,13.6,bars=(2,0),**dict(w,sill=False))] if s=='E' else []
        elif L>2:
            k_=max(1,round(L/3.35));P=bays(L,k_,.45);o=rows(P,(2.95,7.35),1.65,2.6,.75,bars=(1,2),**w)+rows(P,(-1.2,),1.65,1.75,1.1,bars=(1,2),**w)
            if n in('sw','se') and nb is not None:P=[];o=[W(L/2,1.4,3.6,6.0,bars=(1,2),**w)]
            if s=='E' and L>20:                                       # to the terrace, and below it
                for i in (2,5):x=P[i];o=free(o,(x-1,x+1,2,6.4))+[W(x,1.9,2.78,5.5,nostep=True,**dr)]
                x=P[3];o=free(o,(x-1,x+1,-3,2))+[W(x,1.9,-1.1,1.25,**dr)]
            if s=='N' and n=='wing' and L>6 and p0[0]<0:x=P[0];o=free(o,(x-1,x+1,2,6.4))
        o=fit(o,z['deck']+z['o']['par'] if z['o'].get('par') else profile(z['b'],p0,p1,-.02))
        def dress(f,L,o):
            a,e=f.ends;lo=at(f.low,L/2)
            if out and L>2:
                for z0,z1,d in ((6.55,6.95,.07),(11.45,11.75,.09)):
                    if n in('wing','nose','sw','se') and not(n!='wing' and nb is not None) and z0>lo:bx(f,a+.004,e-.004,0,d,z0,z1,TRM,'stucco')
                if len(P)>1:                                          # flat piers between the bays, the square-headed arcade
                    h=(L-.9)/len(P)
                    for i in range(len(P)+1):
                        x=min(max(.45+i*h,a+.3),e-.3);bx(f,x-.24,x+.24,0,.13,min(g(*p0),g(*p1))-.6,6.55,YEL2,'stucco','bd');bx(f,x-.24,x+.24,0,.13,6.95,11.45,YEL2,'stucco','bdu')
            if lod or not out:return
            for d in o:
                if d.get('door') and n in('tower','nose'):bx(f,d['x0']-.5,d['x1']+.5,0,1.3,d['z1']+.02 if n=='tower' else d['z1']+.12,d['z1']+.2 if n=='tower' else d['z1']+.3,TRM,'metal','b');lamp(f,d['x1']+.35,d['z0']+1.9)
                elif d.get('door') and n!='hall':lamp(f,d['x1']+.35,d['z0']+1.9)
            if n=='nose' and s=='N':louvre(f,P[2],1.5,1.3,2.4)
            if n=='wing' and s in 'NW' and L>6:spout(f,(L-.9)/len(P)+.45+.4,11.3,FRM)
            if n=='wing' and s=='N' and p0[0]<0 and L>6:louvre(f,P[0],1.7,3.2,4.6);meter(f,L-.7,n=2)
        return dict(color=YEL,slot='stucco',ops=o,base=(max(g(*p0),g(*p1))+.35 if L<20 or s!='E' else .1,'stone',BASE),extra=dress)
    B=stand(m,Z,lod,-2.9,look,cope=TRM,g=g)
    m.box(-.55,.55,-3.2,3.2,16.7,17.5,'metal_panel','#9ba09c','d')          # ridge vent
    # terrace on piers along the east side
    t=Polygon(TER);t=shp.geometry.polygon.orient(t);flat(m,t,2.72,'concrete','#aaa69c');flat(m,t,2.3,'concrete','#938f86',up=False)
    C=list(t.exterior.coords)
    for a,c in list(zip(C,C[1:]))[:3]:m.poly([(*a,2.3),(*c,2.3),(*c,2.72),(*a,2.72)],'stucco',TRM)
    V=[-16.9+i*(30.2/8) for i in range(9)];N_P=[(20.0,v) for v in V]+[(u,-16.9) for u in (10.6,13.7,16.85)]
    for u,v in N_P:m.box(u-.28,u+.28,v-.28,v+.28,-3.0,2.31,'stucco',YEL2,'du')
    m.box(16.4,20.35,-4.5,4.5,6.25,6.62,'stucco',TRM,'')
    for v in (-4.2,-1.4,1.4,4.2):m.box(19.75,20.2,v-.22,v+.22,2.7,6.27,'stucco',YEL2,'du')
    # porch floor and the wide steps
    zg=min(g(-4,-19.5),g(4,-19.5));floor(m,(-4.39,4.39,-19.0,-13.62),2.87,-1.5,color='#aaa69c',slot='concrete',skirt=BASE)
    n=5 if lod else 14
    for i in range(n):m.box(-4.3,4.55,-19.0-(i+1)*4.3/n,-19.0-i*4.3/n,-1.8,2.85-i*2.4/n-.02,'stone','#a9a59a' if i%2 else '#a19d92','dn')
    for u in (-4.05,-1.4,1.4,4.05):m.box(u-.3,u+.3,-18.95,-18.35,2.86,6.52,'stucco',YEL2,'du')
    if lod:return
    for u in (-4.5,4.75):m.box(u-.2,u+.2,-23.2,-19.05,-1.8,1.2,'stone',BASE,'d')
    for u in (-1.4,1.4):
        m.tube((u,-19.1,3.75),(u,-23.2,1.45),.025,n=5,slot='metal',color=IRON,caps=False)
        for v,z in ((-19.1,2.8),(-21.2,1.65),(-23.2,.5)):m.tube((u,v,z-.2),(u,v,z+.93),.022,n=5,slot='metal',color=IRON,caps=False)
    for a,c in (((10.2,-17.1),(20.2,-17.1)),((20.2,-17.1),(20.2,13.5)),((20.2,13.5),(16.6,13.5))):balustrade(m,a,c,2.72,1.0,IRON,.22,'metal')
    for u,v,w_,d,h in ((10.9,-2.2,2.6,2.4,1.45),(-9.5,8.5,1.6,1.5,1.0),(9.5,8,1.6,1.4,.9),(-8,-8,1.4,1.4,.8)):plant(m,u,v,12.08,w_,d,h)
    for v in (9.7,-10.0):m.tube((0,v,16.9),(0,v,19.7),.42,n=12,slot='metal',color='#9ba09c');m.tube((0,v,19.7),(0,v,19.82),.55,n=12,slot='metal',color='#838985')
    for u,v in ((-13,10),(13,-9),(7,17),(-7,17)):m.tube((u,v,12.0),(u,v,12.6),.08,n=7,slot='metal',color=METAL)
draw.angle=A
build=turned(draw)
