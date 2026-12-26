"""Pair of large two-storey office buildings off Route 9, Hadley, joined by a covered walkway in the air (ma-113893_902416).

READ (newspaper article): built in 2002 as offices; today a school's second campus with some offices, the neighbour
 across the overhead walkway is university offices.
MEASURED (2015 public laser scan): east building 8.6 m along the middle falling to 8.2 m at the edges, one-storey south part 4.3 to
 4.55 m; a raised roof ridge running north to south through it, 10.45 m over the main roof and 6.3 m over the low part, ending in the
 entrance; west building 12.65 m falling to 12.3 m, on ground 4 m higher, with a gabled entrance 8.65 m high; the walkway roof
 7.6 m, open underneath; the larger roof units.
MEASURED (record): the outline, built 2002, two storeys.
SEEN (one newspaper picture of the east building from the south-west, looked at, not copied): cream plaster with weather streaks and
 thin upright joints; a base of dark red-brown brick; tinted window bands with peach-tan flat panels between and below them; thin red
 edge on every flat roof; the open entrance porch with a red ribbed metal roof and square posts, brick below and plaster above; the
 raised gable with its small dark window. State aerials 2021 to 2025: pale flat roofs, red metal ridge, red entrance roof on the west
 building, dark red-brown roof of the walkway.
INFERRED: floors at 0 and 4.1 m in the east building and 4.05 and 8.15 m in the west one, so the walkway joins the upper floor of one
 to the lower floor of the other; the raised ridge is a covered hall; the west building shows part of a basement on its low east side;
 walls of the west building, the walkway and the sides the picture does not show follow the side that it does show.
INVENTED: doors except the main one, two delivery doors, walkway columns and its glass, small roof fans, lamps, meters, transformer,
 bollards. There is no sign or name on the model. Every main feature with its source: records/facts/route9-offices.json.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_route9_2_common import *

NAME='cloud_route9_2_offices';IDS=['ma-113893_902416'];A=-5.11
SEAT={'ma-113893_902416':-.85}   # the model keeps the heights of the scan; the game ground here is that much lower
STU='#cac3b5';PCH='#c4a78c';BRK='#5f3b37';CAP='#8f8478';ROOF='#c8c7c1';RED='#873a34';EDG='#743230';FR='#2b2c2e';LF='#35373a';GLS='#20272b'
BH,H1,U0,U1=.83,2.35,.55,2.25                             # brick base, head of the lower windows, upper windows above their floor
FE,FW=(.02,4.15),(4.05,8.2)

def ribbon(a,b,z0,z1,away=()):
    """Window band from a to b, cut where the walkway meets the wall."""
    P=[(a,b)]
    for t in away:P=[q_ for p,r in P for q_ in ((p,min(r,t-1.75)),(max(p,t+1.75),r)) if q_[1]-q_[0]>1.0]
    return [shop((p+r)/2,r-p,z0,z1,max(1,round((r-p)/1.45))-1,0,FR,glass=GLS) for p,r in P]
def streaks(f,o,z,seed,step=1.1):
    """Rain marks below a roof edge."""
    import random
    r=random.Random(seed);x=f.ends[0]+r.random()
    while x<f.ends[1]-.3:
        w=.05+r.random()*.16;h=.35+r.random()**2*1.5
        if at(f.top,x)>z-.05 and not any(v['x0']<x+w and v['x1']>x and v['z1']>z-h for v in o):q(f,x,x+w,z-h,z,.012,shade(STU,.92+r.random()*.05),'stucco')
        x+=w+step*(.2+r.random()*1.3)

def portico(m,g,lod,U,V,um,zr,k,zf,out,beam=1.15,hb=2.55):
    """Open porch: square posts, brick below and plaster above, under a plastered beam and gable. The roof belongs to the walls behind."""
    (a,b),(c,d)=U,V;zt=lambda u:zr-k*abs(u-um)-.2;h=.44;top=zt(a)-beam
    for u in (a,b):
        for v in (c,d):
            m.box(u-h,u+h,v-h,v+h,min(g(u,v),zf)-.8,zf+hb,'brick',BRK,'du');m.box(u-h-.03,u+h+.03,v-h-.03,v+h+.03,zf+hb,zf+hb+.09,'concrete',CAP,'')
            m.box(u-h+.04,u+h-.04,v-h+.04,v+h-.04,zf+hb+.09,top,'stucco',STU,'du')
    for u,s in ((a,-1),(b,1)):                                             # side beams
        p,r=u-h+.04,u+h-.04;m.box(p,r,c+h-.04,d+h,top,zt(u+s*h),'stucco',STU,'uf')
    P=[(a-h+.04,top),(b+h-.04,top),(b+h-.04,zt(b+h-.04)),(um,zt(um)),(a-h+.04,zt(a-h+.04))]
    for v,s in ((c-h+.04,1),(c+h-.04,-1)):m.poly([(x,v,z) for x,z in P[::s]],'stucco',STU)
    m.poly([(a-h+.04,c+h-.04,top),(b+h-.04,c+h-.04,top),(b+h-.04,c-h+.04,top),(a-h+.04,c-h+.04,top)],'stucco',shade(STU,.9))
    for u,s in ((a-h+.04,-1),(b+h-.04,1)):E=[(u,c-h+.04,top),(u,c+h-.04,top),(u,c+h-.04,zt(u)),(u,c-h+.04,zt(u))];m.poly(E if s>0 else E[::-1],'stucco',STU)
    if lod:return
    face(m,(um-1,c-h+.04),(um+1,c-h+.04),lambda f,L:(bx(f,.66,1.34,0,.05,zt(um)-1.42,zt(um)-.72,shade(STU,.85),'stucco','b'),q(f,.72,1.28,zt(um)-1.36,zt(um)-.78,.056,GLS,'glass'),pack(f,1.0,zt(um)-1.95)))
    x=(a+b)/2;m.box(a-h-.12,b+h+.12,c-h-.12-out,d+.3,min(g(x,c),zf)-.7,zf-.02,'concrete',PAD,'d')

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,-.85)
    M=dict(slot='roof_membrane',color=ROOF,trim=EDG,thick=.17);H=dict(slot='roof_seam',color=RED,trim=EDG,thick=.2)
    ea=[Body((-1.76,79.38,-19.42,19.2),[S_(0,8.6,.0205),N_(0,8.6,.0205)],**M),Body((33.86,64.58,18.9,44.03),[(0,.0205,7.83)],**M)]
    sp=Body((35.7,41.3,-19.6,4.45),[W_(38.5,10.5,.72),E_(38.5,10.5,.72)],**H);lo=Body((20.68,79.38,-34.48,-19.28),[(0,.0195,4.925)],**M)
    ls=Body((36.05,41.7,-40.1,-23.0),[W_(38.87,6.35,.45),E_(38.87,6.35,.45)],**H)
    we=Body((-115.56,-55.33,-18.93,19.61),[S_(.4,12.66,.02),N_(.4,12.66,.02)],**M);en=Body((-99.4,-94.3,-23.35,-18.7),[W_(-96.85,8.7,.5),E_(-96.85,8.7,.5)],**H)
    Z=tile(R,[('spine',(35.95,41.05,-19.28,4.2),0,dict(bodies=[sp])),('porch',(36.39,41.36,-39.6,-34.4),0,dict(open=True,bodies=[ls])),('hall',(36.39,41.36,-34.4,-23.25),0,dict(bodies=[ls])),
              ('walk',[(-55.48,1.3),(-26.01,1.3),(-26.01,4.19),(-1.61,4.19),(-1.61,6.7),(-31.4,6.7),(-31.4,3.83),(-55.48,3.83)],0,dict(open=True)),
              ('low',(20.83,79.3,-34.4,-19.28),0,dict(bodies=[lo])),('entry',(-99.1,-94.6,-23,-18.74),0,dict(open=True,bodies=[en])),
              ('west',(-116,-55.4,-19,20),0,dict(bodies=[we])),('east',(-1.7,79.3,-19.3,44),0,dict(bodies=ea))],('rest',0,dict(open=True)))
    def look(z,nb,L,s,p0,p1):
        n=z['name'];nn=nb['name'] if nb else None;X=along(s,p0);o=[];out=nn in(None,'rest','walk')
        if n=='spine':
            if s=='S':o=[shop(L/2,.62,8.95,9.6,0,0,FR,glass=GLS),*ribbon(.35,L-.35,FE[1]+.95,FE[1]+U1)]
            elif s=='N':o=[shop(L/2,.62,8.95,9.6,0,0,FR,glass=GLS)]
            return dict(color=STU,slot='stucco',ops=o)
        if n=='hall':
            if s=='S':o=[W(L/2,2.0,.02,2.5,door=True,frame=FR,leaf=LF,depth=.2,sill=False,head=None)]+[shop(L/2+t,1.0,.1,2.5,0,1,FR,glass=GLS) for t in (-1.6,1.6)]
            return dict(color=STU,slot='stucco',ops=o,base=(BH,'brick',BRK),extra=lambda f,L,o:None if lod or s!='S' else pack(f,L/2,2.75))
        F=FW if n=='west' else FE;base=F[0];two=n!='low'
        if nn=='entry':
            o=[W(L/2,1.9,4.02,6.3,door=True,frame=FR,leaf=LF,depth=.2,sill=False,head=None)]+[shop(L/2+t,.8,4.1,6.3,0,0,FR,glass=GLS) for t in (-1.45,1.45)]
            return dict(color=STU,slot='stucco',ops=o+ribbon(.4,L-.4,F[1]+U0,F[1]+U1),base=(base+BH,'brick',BRK))
        k=max(1,round((L-.5)/7.7)) if L>3.4 else 0;pt=(L-.6)/k if k else 0;B=bays(L,k,.3) if k else [];w=pt-1.7 if L>5 else L-1.3
        join=[X(v) for v in ((5.42,) if n=='east' else (2.58,))] if (n,s) in(('east','W'),('west','E')) else []
        dk=n=='east' and s=='W' and abs(p0[0]-34.01)<.3 and out
        for i,x in enumerate(B):
            a_,b_=x-w/2,x+w/2
            if two:o+=ribbon(a_,b_,F[1]+U0,F[1]+U1,join if n=='east' else ())
            if not out:continue
            if dk and i in(1,2):o.append(roll(x,2.8,base,base+3.0,'#b7b8b2',5));continue
            if (dk and i==0) or (n=='low' and i==k-1 and s=='E') or (n=='west' and s in 'NW' and i==1) or (n=='east' and s in 'SNE' and L>12 and i==0):o.append(door(x-.6,base,1.0,2.2,LF,FR,glass=s in 'SE'))
            if n=='low' and i%2 and w>4 and s=='S':o+=ribbon(a_,b_,base+BH+.02,base+H1);continue    # one long window, then two short ones with a panel between
            jn=join if n=='west' else ()
            if w>3.6:o+=ribbon(a_,a_+1.45,base+BH+.02,base+H1,jn)+ribbon(b_-1.35,b_,base+BH+.02,base+H1,jn)
            else:o+=ribbon(a_,b_,base+BH+.02,base+H1,jn)
        if n=='west' and out and s in 'ENS':                              # basement windows where the ground is low
            gg=lambda x:g(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L)
            o+=[shop(x,min(w*.8,3.4),2.75,3.6,2,0,FR,glass=GLS) for x in B if gg(x-w/2)<2.45 and gg(x+w/2)<2.45]
        o=[v for v in o if v['x0']>.15 and v['x1']<L-.15]
        def dress(f,L,o):
            if lod or L<1.2:return
            top=min(at(f.top,.1),at(f.top,L/2),at(f.top,L-.1,False));lo_=max(at(f.low,.1),at(f.low,L/2),at(f.low,L-.1,False))
            if k:
                for x in B:                                              # flat panels round the windows
                    P=[]
                    if out:P=[(base+BH+.1,base+H1)]
                    if two:P.append((max(base+H1,lo_+.05),F[1]+U0))
                    for z0,z1 in P:
                        if z1-z0<.3:continue
                        for p,r in free(f,o,max(x-w/2,f.ends[0]+.05),min(x+w/2,f.ends[1]-.05),z0,z1,0):
                            if r-p>.15:q(f,p,r,z0,z1,.012,PCH,'stucco')
                for x in [0,*[(B[i]+B[i+1])/2 for i in range(k-1)],L]:   # joints beside the plain uprights
                    for t in (-.85,.85):
                        if f.ends[0]+.2<x+t<f.ends[1]-.2:
                            z=max(lo_+.05,(F[1]+U1 if two else base+H1)+.02)
                            if top-z>.2:q(f,x+t-.014,x+t+.014,z,top-.03,.006,shade(STU,.8),'stucco')
            if out:band(f,o,base+BH,base+BH+.09,CAP,.05,'concrete')
            if top-lo_>.8:streaks(f,o,top-.02,round(L*31+p0[0]*7+p0[1]*3))
            if out:
                for v in o:
                    if v.get('door') and v['x1']-v['x0']<1.5:
                        pack(f,(v['x0']+v['x1'])/2,2.55+base)
                        if nn:stoop(f,v)
                if n!='west' and L>20:
                    for x in (f.ends[0]+.35,f.ends[1]-.35):f.tube((x,-.09,.05),(x,-.09,top-.05),.055,n=6,slot='metal',color=EDG,caps=False)
            if dk:
                for v in o:
                    if v['x1']-v['x0']>2.5 and v['z1']-v['z0']>2.8:
                        for t in (v['x0']-.4,v['x1']+.4):bollard(f,t,.9)
                        awning(f,v['x0']-.3,v['x1']+.3,3.55,.9,.35,RED)
                meter(f,.5,n=2);gas(f,(B[0]+B[1])/2+.2);ladder(f,L-.6,2.6,8.2)
        return dict(color=STU,slot='stucco',ops=o,base=(base+BH,'brick',BRK),extra=dress)
    B=stand(m,Z,lod,-1.8,look,cope=EDG,g=g)
    portico(m,g,lod,(36.62,41.12),(-39.35,-35.0),38.87,6.35,.45,.02,1.1);portico(m,g,lod,(-98.95,-94.75),(-22.9,-19.3),-96.85,8.7,.5,4.02,.0,.5,1.75)
    # the walkway: a glazed box 4 m up, on columns
    W0=[(-55.48,1.36),(-26.01,1.36),(-26.01,4.19),(-1.61,4.19),(-1.61,6.66),(-31.29,6.66),(-31.29,3.8),(-55.48,3.8)];z0,z1=3.72,7.36
    for i,(p,q_) in enumerate(zip(W0,W0[1:]+W0[:1])):
        if i in(3,7):continue
        def side_(f,L):
            f.ends=(0,L);k=max(1,round(L/3.1));o=[shop(x,min(2.6,L/k-.35),4.95,6.85,1,0,FR,glass=GLS) for x in bays(L,k,.05)] if L>2.6 else []
            f.top,f.low=[[(0,z1),(L,z1)]],[[(0,z0),(L,z0)]];upwall(f,f.low,f.top,STU,o,lod,'stucco')
            if lod:return
            bx(f,.004,L-.004,0,.07,z0+.004,z0+.3,EDG,'metal','b')
            if L>2.6:
                for x in bays(L,k,.05):q(f,x-min(2.6,L/k-.35)/2,x+min(2.6,L/k-.35)/2,4.1,4.94,.012,PCH,'stucco')
        face(m,p,q_,side_)
    flat(m,Polygon(W0),z0,'concrete','#a39e93',up=False)
    c=.14;T=[(-55.45,1.36-c),(-26.01+c,1.36-c),(-26.01+c,4.19-c),(-1.65,4.19-c),(-1.65,6.66+c),(-31.29-c,6.66+c),(-31.29-c,3.8+c),(-55.45,3.8+c)]
    flat(m,Polygon(T),7.64,'roof_membrane','#6a4440');flat(m,Polygon(T).difference(Polygon(W0)),z1,'metal',EDG,up=False)      # a low roof, a little wider than the walls
    for a_,b_ in zip(T,T[1:]+T[:1]):m.poly([(*a_,z1),(*b_,z1),(*b_,7.64),(*a_,7.64)],'metal',EDG)
    for u,v in ((-47.5,2.58),(-39.5,2.58),(-28.65,2.9),(-28.65,5.4),(-21,5.42),(-13.5,5.42),(-6.5,5.42)):
        for t in ((-.85,.85) if u!=-28.65 else (0,)):
            z=g(u,1.36 if v<4 else 6.66);m.box(u-.3,u+.3,v+t-.3,v+t+.3,z-.8,z+1.6,'brick',BRK,'d');m.box(u-.24,u+.24,v+t-.24,v+t+.24,z+1.6,z0,'stucco',STU,'du')
        if not lod and u!=-28.65:m.box(u-.2,u+.2,v-1.15,v+1.15,z0-.3,z0-.004,'metal',FR,'u')
    if lod:
        for u,v,z,w,d,h in ((25,5,8.5,5,2.6,1.9),(60,5,8.5,5,2.6,1.9),(-93,4,12.59,4.4,2.6,1.7),(-93,-9,12.47,4.4,2.6,1.7)):unit(m,u,v,z,w,d,h,1)
        return
    zr=lambda u,v:height(B,u,v)-.03
    for u,v,w,d,h in ((25,5,5,2.6,1.95),(60,5,5,2.6,1.95),(20,-13.7,2.2,1.8,1.05),(19.5,-3,2.4,1.8,1.2),(46.9,30.5,2.2,2.6,1.6),(50,22.2,2.6,2.2,1.4),(-93,4,4.4,2.6,1.7),(-93,-9,4.4,2.6,1.7),(-88,-4,2.4,1.8,1.2),(-73,-5,4.0,2.4,1.6),(28,-27,2.4,1.8,1.2),(55,-27,3.2,2.2,1.3),(68,-26,2.2,1.6,1.1)):unit(m,u,v,zr(u,v),w,d,h)
    for u,v in ((8,-8),(12,10),(70,-9),(66,12),(52,-10),(58,36),(40,38),(-108,8),(-108,-10),(-80,9),(-65,8),(-62,-9),(34,-24)):fan(m,u,v,zr(u,v),.75,.36)
    for u,v in ((4,3),(30,-9),(48,8),(74,4),(60,25),(-103,0),(-84,-11),(-68,1),(46,-29),(74,-23)):pipes(m,((u,v),),zr(u,v))
    for u,v in ((15,-12),(-75,12)):hatch(m,u,v,zr(u,v))
    transformer(m,31.0,22.5,g(34,22.5))
draw.angle=A
build=turned(draw)
