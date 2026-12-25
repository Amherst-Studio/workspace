"""Mercy House, a church on North Pleasant Street (toa-10350): a nave under a steep roof, a long cross wing behind it, a chancel with low
flat rooms on both sides, and a square tower with a belfry and a small spire at the street corner.

READ (record): a church of 1967, one storey, 19.5 m high.
READ (the congregation's own history page, https://www.mercyhouse365.org/history): the building was the Methodist church of the town before.
MEASURED (2015 public laser scan): nave, eaves 5.6 m and ridge 9.1 m; wing, 5.7 and 9.1 m; chancel, 5.4 and 7.6 m; flat roofs of 3.75 m with
 4.2 m parapets and one of 5.1 m; the tower, 10.9 m, its belfry, 14.5 m, and the spire above it to at least 18.9 m; a dormer of 7.5 m over the
 south door of the wing; a chimney of 10.4 m on the east gable.
MEASURED (record): the outline, the landing and the steps on the west side of the tower.
INFERRED: the main door is in the tower, where the steps are; the spire ends at the height in the record.
INVENTED: brick, white trim and their colours, all windows and panes, louvres, doors and their frames, cornices, the cross, lamps, meters, vents,
 downspouts and equipment. No photograph was used.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_3_common import *

NAME='cloud_downtown_3_mercy';IDS=['toa-10350'];A=23.5
SEAT={'toa-10350':-.45}   # the model keeps the heights of the scan; the game ground here is that much lower
WL='#9a5a47';TR='#efece2';RF='#55524f';DR='#6b2f2a';BS='#a5a29a';FL='#a8a59b';MEM='#6c6b68';LV='#d9d6cb'
G0={0:[-1.19,-.96,-.95],1:[-.95,-.9],2:[-.9,-.67,-.32],3:[-.32,-.35],4:[-.35,-.14],5:[-.14,-.11,.15],6:[.15,.05],7:[.05,.15],8:[.15,.16],9:[.16,-.07],10:[-.07,-.16,-.08,-.25],11:[-.25,.08],12:[.08,.11,.07],13:[.07,-.47,-.62,-.92,-1.19]}
F0=.75;CU,CV=-7.7,3.8      # floor; middle of the belfry

def slats(f,x,w,z0,z1):
    """Louvres in a white frame."""
    bx(f,x-w/2-.12,x+w/2+.12,0,.05,z0-.12,z1+.12,TR,'wood','')
    bx(f,x-w/2,x+w/2,.05,.06,z0,z1,'#3b3d3c','wood','')
    n=int((z1-z0)/.2)
    for i in range(n):
        z=z0+(z1-z0)*(i+.5)/n;f.poly([(x-w/2,-.13,z-.07),(x+w/2,-.13,z-.07),(x+w/2,-.065,z+.06),(x-w/2,-.065,z+.06)],'wood',LV)
    for t in (-1,1):bx(f,min(x+t*w/2,x+t*(w/2+.12)),max(x+t*w/2,x+t*(w/2+.12)),.05,.15,z0-.12,z1+.12,TR,'wood')
    bx(f,x-w/2-.2,x+w/2+.2,.05,.2,z0-.22,z0-.12,TR,'wood','');bx(f,x-w/2-.2,x+w/2+.2,.05,.2,z1+.12,z1+.24,TR,'wood','')

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,-.45)
    H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.2)
    nave=Body((-6.65,5.97,-12.1,10.2),[W_(-6.35,5.6,.592),E_(5.67,5.55,.592)],**H);wing=Body([(-10.05,6.34),(-4.9,6.34),(-4.9,4.45),(12.18,4.45),(12.18,15.7),(-10.05,15.7)],[S_(4.76,5.65,.64),N_(15.36,5.85,.64)],**H)
    ch=Body((-4.62,3.7,-19.55,-11.4),[W_(-4.35,5.45,.57),E_(3.42,5.35,.57)],**H);dz,dm=dormer('S',8.2,2.3,4.7,7.6,7.0,7.55,H)
    fl=lambda p:dict(par=p,decks=('roof_membrane',MEM));cs=[nave,wing]
    Z=tile(R,[('belfry',(-9.15,-6.25,2.35,5.25),14.4,fl(.04)),('tower',(-10,-4.8,1.59,6.3),10.85,fl(.04)),('dorm',dz,0,dict(bodies=[dm]+cs)),('wing',(-11,13,4.7,16),0,dict(bodies=cs)),
              ('chancel',(-4.35,3.42,-20,-11.63),0,dict(bodies=[ch])),('west',(-9,-4.35,-20,-11.63),3.75,fl(.45)),('hall',(3.42,6.145,-20,-15.35),4.98,fl(.14)),
              ('porch',(6.145,8,-14,-12),3.0,fl(.14)),('east',(3.42,6.145,-15.35,-11.72),3.75,fl(.45))],('nave',0,dict(bodies=cs)))
    P=Plan(g,TR,dict(nave=[(1.45,4.6,1.45,(2,5))],wing=[(1.15,2.6),(3.5,4.85)],west=[(1.35,2.75)],hall=[(1.35,3.6,1.1,(1,3))],east=[(1.35,2.75,.8)]),
        at={('nave','W'):[-9.9,-6.7,-3.5,-.3],('nave','E'):[-9.6,-6.5,-3.4,-.3,2.8],('nave','S'):[],('wing','W'):[7.7,10.22,12.8],('wing','E'):[6.4,11.0,13.5],('wing','S'):[6.55,10.4],
            ('wing','N'):[-8.3,-5.7,-3.1,-.5,2.1,4.7,7.3,9.9],('west','W'):[-13.2,-15.5,-17.8],('west','S'):[-5.3],('hall','E'):[-16.4,-18.1],('hall','S'):[4.8],('east','E'):[-14.65]},
        doors=[('tower','W',3.72,1.8,2.45,DR,dict(z0=F0,nostep=True)),('dorm','S',8.2,1.25,2.2,DR,dict(z0=F0)),('west','S',-6.9,1.0,2.1,DR,dict(z0=F0)),('porch','E',-13.0,1.0,2.05,DR,dict(z0=F0)),('wing','N',11.05,.95,2.1,DR,dict(z0=F0))],
        more=[('chancel','S',-.45,1.7,5.6,1.7,(2,6)),('chancel','S',-3.0,1.7,4.1,.8,(1,4)),('chancel','S',2.1,1.7,4.1,.8,(1,4)),('dorm','S',8.2,3.55,4.85,1.2,(1,1)),('dorm','S',8.2,5.5,6.7,1.2,(1,1)),
              ('tower','W',3.72,5.0,7.4,1.3,(2,4)),('tower','S',-8.1,1.5,3.7,1.1,(1,3)),('tower','S',-8.1,5.0,7.4,1.3,(2,4)),('wing','W',10.22,6.35,7.75,1.1,(1,2)),('wing','E',11.0,6.35,7.6,1.0,(1,2))],
        w=1.15,bars=(1,1),depth=.16,sill=TR,head=TR,edge=.5,low=dict(wing=.35,tower=.3))
    def look(z,nb,L,s,p0,p1):
        n=z['name'];nn=nb['name'] if nb else None
        if nn=='dorm' or n=='wing' and nn=='nave':return None
        o=P.ops(z,nb,L,s,p0,p1);X=P.X;on=P.on;dx=list(P.dx)
        if n in('nave','chancel') and nb is None or n=='tower':
            for w in o:
                if not w.get('door') and w['z1']-w['z0']>2:w.update(arch=True,head=None)
        def dress(f,L,o):
            if lod:return
            a,c=f.ends;tl,tr,tm=at(f.top,.02),at(f.top,L-.02,False),at(f.top,L/2);flat_=abs(tl-tr)<.05 and tm-tl<.1
            if n in('tower','belfry'):
                t=dict(tower=10.89,belfry=14.44)[n];bx(f,a,c,0,.1,t-.75,t-.3,TR,'wood','');bx(f,a,c,0,.2,t-.3,t-.12,TR,'wood','');bx(f,a,c,0,.3,t-.12,t+.004,TR,'wood','')
                k=.32
                for x0,x1,q in ((a+.002,a+k,0),(c-k,c-.002,1)):f.seam[q] or bx(f,x0,x1,0,.06,max(at(f.low,x0),at(f.low,x1),.7),t-.75,TR,'wood','bdu')
                if n=='belfry':slats(f,L/2,1.25,11.5,13.35)
                else:
                    if nb is None:bx(f,a,c,0,.09,4.2,4.42,TR,'wood','')
                    q=dict(W=3.72,S=-8.1,N=-7.3,E=3.1)[s]
                    if on(q,.75):slats(f,X(q),1.2,8.15,9.7)
            elif L>.5 and flat_ and nb is None and n in('nave','wing','chancel'):entab(f,o,tl-.2,TR,.46,0)
            elif nb is None and n=='dorm':bx(f,a,c,0,.05,5.1,5.3,TR,'wood','')
            if nb is None and n in('wing','chancel') and s in'WES' and not flat_ and L>4:
                for x0,x1 in ((a,a+.55),(c-.55,c))[:1 if n=='wing' and s=='W' else 2]:bx(f,x0,x1,0,.12,(5.3 if n=='wing' else 5.05),(5.62 if n=='wing' else 5.36),TR,'wood','')
            if nb is not None:return
            for x,w,z0,h in dx:
                surround(f,x,w,z0,h,TR,'pediment' if n in('tower','dorm') else 'flat')
                if n=='tower':
                    for t in (-1,1):lamp(f,x+t*1.75,z0+2.0)
                elif n!='porch':lamp(f,x+w/2+.75,z0+1.9)
            for q,k,c_ in (('nave','W',-8.3),('nave','W',-1.9),('nave','E',-8.05),('nave','E',1.25),('wing','N',-9.4),('wing','N',.8),('wing','S',11.55)):
                if n==q and s==k and on(c_,.1):spout(f,X(c_),tl-.68,TR)
            if n=='wing' and s=='E' and on(5.2,.2):meter(f,X(5.2))
            if n=='wing' and s=='N' and on(-4.4,.5):condenser(f,X(-4.4));condenser(f,X(-1.8))
            if n=='wing' and s=='N' and on(6.0):hood(f,X(6.0),1.6)
        return dict(color=WL,slot='brick',ops=o,base=(.66,'concrete',BS),extra=dress)
    B=stand(m,Z,lod,-1.9,look,cope=TR,g=g)
    # landing and steps of the record, spire, chimney
    floor(m,(-10.9,-9.8,2.15,5.3),F0-.03,-1.6,FL,'concrete',BS);flight(m,(-10.905,5.28),(-10.905,2.17),F0-.03,g(-12.8,3.7),rail=None if lod else IRON)
    if not lod:
        for v in (2.2,5.25):
            for u0,u1 in ((-10.85,-9.95),):m.tube((u0,v,F0+.9),(u1,v,F0+.9),.025,n=5,slot='metal',color=IRON);[m.tube((u,v,F0-.05),(u,v,F0+.9),.022,n=5,slot='metal',color=IRON,caps=False) for u in (u0,u1)]
    Q=[(1.32,14.43),(1.02,14.72),(.06,19.35)];n=4 if lod else 8
    ring=lambda r,z:[(CU+r*math.cos(math.pi*2*(i+.5)/n),CV+r*math.sin(math.pi*2*(i+.5)/n),z) for i in range(n)]
    for (r0,z0),(r1,z1) in zip(Q,Q[1:]):
        a_,b_=ring(r0,z0),ring(r1,z1)
        for i in range(n):j=(i+1)%n;m.poly([a_[i],a_[j],b_[j],b_[i]],'roof_seam' if z1>15 else 'wood','#8f9a94' if z1>15 else TR)
    stack(m,11.62,8.8,-1.6,10.4,.85,.95,lod,shade(WL,.95),2)
    if lod:return
    m.tube((CU,CV,19.3),(CU,CV,20.1),.035,n=6,slot='metal',color='#b9a25a');m.box(CU-.03,CU+.03,CV-.22,CV+.22,19.78,19.85,'metal','#b9a25a','')
    vents(m,B,((3.0,12.3),(-4.0,12.6)))
    for u,v in ((-6.4,-14.6),(4.7,-13.4)):m.box(u-.55,u+.55,v-.5,v+.5,3.7,4.75,'metal_panel','#a9aca8','d');m.tube((u,v,4.75),(u,v,4.8),.36,n=10,slot='metal',color='#4c4f50')
draw.angle=A
build=turned(draw)
