"""Pair of large two-storey office buildings off Route 9, Hadley, joined by a covered walkway in the air (ma-113893_902416).

READ (Daily Hampshire Gazette, text only): built in 2002 as offices; today a school's second campus with some offices, the neighbour
 across the overhead walkway is university offices. A sale listing says the outside is stone and stucco.
MEASURED (2015 public laser scan): east building 8.6 m along the middle falling to 8.2 m at the edges, one-storey south part 4.3 to
 4.55 m; a raised roof ridge running north to south through it, 10.45 m over the main roof and 6.3 m over the low part, ending in the
 entrance; west building 12.65 m falling to 12.3 m, on ground 4 m higher, with a gabled entrance 8.65 m high; the walkway roof
 7.6 m, open underneath; the larger roof units.
MEASURED (record): the outline, built 2002, two storeys.
INFERRED: floors at 0 and 4.1 m in the east building and 4.05 and 8.15 m in the west one, so the walkway joins the upper floor of one
 to the lower floor of the other; the raised ridge is a covered hall; the west building shows part of a basement on its low east side.
INVENTED: which walls are stone and which plaster, all colours, the window rhythm of about 6 m, doors, two delivery doors, walkway
 columns and its glass, small roof fans, lamps, meters, transformer, bollards. There is no sign or name on the model.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_route9_2_common import *

NAME='cloud_route9_2_offices';IDS=['ma-113893_902416'];A=-5.11
SEAT={'ma-113893_902416':-.85}   # the model keeps the heights of the scan; the game ground here is that much lower
STU='#cdc4b2';STN='#a0937f';BND='#ddd6c8';ROOF='#5d5e5e';MET='#5f6b6a';FR='#4f4b46';LF='#5a5752'
FE,FW=(.02,4.15),(4.05,8.2)

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,-.85)
    M=dict(slot='roof_membrane',color=ROOF,trim=FR,thick=.4);H=dict(slot='metal_panel',color=MET,trim=FR,thick=.28)
    ea=[Body((-1.76,79.38,-19.42,19.2),[S_(0,8.6,.0205),N_(0,8.6,.0205)],**M),Body((33.86,64.58,18.9,44.03),[(0,.0205,7.83)],**M)]
    sp=Body((35.7,41.3,-19.6,4.45),[W_(38.5,10.5,.72),E_(38.5,10.5,.72)],**H);lo=Body((20.68,79.38,-34.48,-19.28),[(0,.0195,4.925)],**M)
    ls=Body((36.05,41.7,-40.1,-23.0),[W_(38.87,6.35,.45),E_(38.87,6.35,.45)],**H)
    we=Body((-115.56,-55.33,-18.93,19.61),[S_(.4,12.66,.02),N_(.4,12.66,.02)],**M);en=Body((-99.4,-94.3,-23.35,-18.7),[W_(-96.85,8.7,.5),E_(-96.85,8.7,.5)],**H)
    Z=tile(R,[('spine',(35.95,41.05,-19.28,4.2),0,dict(bodies=[sp])),('hall',(36.39,41.36,-39.6,-23.25),0,dict(bodies=[ls])),
              ('walk',[(-55.48,1.3),(-26.01,1.3),(-26.01,4.19),(-1.61,4.19),(-1.61,6.7),(-31.4,6.7),(-31.4,3.83),(-55.48,3.83)],0,dict(open=True)),
              ('low',(20.83,79.3,-34.4,-19.28),0,dict(bodies=[lo])),('entry',(-99.1,-94.6,-23,-18.74),0,dict(bodies=[en])),
              ('west',(-116,-55.4,-19,20),0,dict(bodies=[we])),('east',(-1.7,79.3,-19.3,44),0,dict(bodies=ea))],('rest',0,dict(open=True)))
    def look(z,nb,L,s,p0,p1):
        n=z['name'];nn=nb['name'] if nb else None;X=along(s,p0);o=[];out=nn in(None,'rest','walk')
        if n=='spine':
            if s=='S':o=[shop(L/2+t,1.3,5.0,7.9,1,2,FR) for t in (-1.45,0,1.45)]+[shop(L/2,1.6,8.25,9.3,1,0,FR)]
            elif s=='N':o=[shop(L/2,1.3,8.75,9.6,1,0,FR)]
            return dict(color=MET,slot='metal_panel',ops=[v for v in o if v['x1']<L-.1])
        if n=='hall':
            if s=='S':o=[W(L/2,2.0,.02,2.55,door=True,frame=FR,leaf=LF,depth=.2,sill=False,head=None)]+[shop(L/2+t,1.1,.1,2.55,1,0,FR) for t in (-1.7,1.7)]+[shop(L/2+t,1.35,2.85,4.7,1,0,FR) for t in (-1.5,0,1.5)]
            elif out and L>3:o=[shop(x,1.6,.5,3.3,1,1,FR) for x in bays(L,2,.3)]
            return dict(color=STN if out else MET,slot='stone' if out else 'metal_panel',ops=o,extra=lambda f,L,o:None if lod or s!='S' else [lamp(f,x,2.3) for x in (.22,L-.22)])
        if n=='entry':
            if s=='S':o=[W(L/2,1.9,4.02,6.3,door=True,frame=FR,leaf=LF,depth=.2,sill=False,head=None)]+[shop(L/2+t,.8,4.1,6.3,0,0,FR) for t in (-1.5,1.5)]+[shop(L/2,1.6,6.6,7.7,1,0,FR)]
            elif L>3:o=[shop(L/2,2.0,4.5,6.8,1,1,FR)]
            return dict(color=STN,slot='stone',ops=o)
        F=FW if n=='west' else FE;base=F[0]
        k=max(1,round(L/6.1)) if L>3.4 else 0;B=bays(L,k,.35) if k else [];w=min(4.3,L/k-1.7) if k else 0
        join=[X(v) for v in ((5.42,) if n=='east' else (2.58,))] if (n,s) in(('east','W'),('west','E')) else []
        dk=n=='east' and s=='W' and abs(p0[0]-34.01)<.3 and out
        for i,x in enumerate(B):
            for j,f in enumerate(F[:1] if n=='low' else F):
                if any(abs(x-t)<w/2+1.6 for t in join) and f in(4.05,4.15):continue
                if j==0 and not out:continue
                if j==0 and dk and i in(1,2):o.append(roll(x,2.8,base,base+3.0,'#b7b8b2',5));continue
                if j==0 and out and ((dk and i==0) or (n=='low' and i==k-1 and s=='E') or (n=='west' and s in 'NW' and i==1) or (n=='east' and s in 'SNE' and L>12 and i==0)):o.append(door(x-(.1 if dk else 1.2),base,1.0,2.2,LF,FR,glass=s in 'SE'));o.append(shop(x+(1.6 if dk else .9),1.4 if dk else 2.0,f+.95,f+2.8,1,0,FR));continue
                o.append(shop(x,w,f+.95,f+2.8,3 if w>3 else 1,0,FR))
        if n=='west' and out and s in 'ENS':                              # basement windows where the ground is low
            gg=lambda x:g(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L)
            o+=[shop(x,w*.8,2.75,3.6,3,0,FR) for x in B if gg(x-w/2)<2.45 and gg(x+w/2)<2.45]
        o=[v for v in o if v['x0']>.15 and v['x1']<L-.15]
        def dress(f,L,o):
            if lod or L<1.2:return
            if out:
                e=[(B[i]+B[i+1])/2 for i in range(k-1)]
                piers(f,o,[.45,*e,L-.45],.7,base-3.5 if n=='west' else -1.0,base+3.55,STN,.11,'stone')
                band(f,o,base+3.55,base+3.8,BND,.15)
                for v in o:
                    if v.get('door') and v['x1']-v['x0']<1.5:
                        pack(f,(v['x0']+v['x1'])/2,2.55+base)
                        if nn:stoop(f,v)
            if n in('west','east'):band(f,o,F[1]+3.05,F[1]+3.2,BND,.06)
            for v in [v for v in o if not v.get('door') and v['z1']-v['z0']>1.5 and v['x1']-v['x0']>1.8 and v['z0']-base<6]:bx(f,v['x0']-.08,v['x1']+.08,0,.07,v['z0']-.13,v['z0']-.004,BND,'concrete','b')
            if dk:
                for v in o:
                    if v['x1']-v['x0']>2.5 and v['z1']-v['z0']>2.8:
                        for t in (v['x0']-.4,v['x1']+.4):bollard(f,t,.9)
                        awning(f,v['x0']-.3,v['x1']+.3,3.55,.9,.35,MET)
                meter(f,.95,n=2);gas(f,e[2]+.65);ladder(f,L-.5,2.6,8.2)
        return dict(color=STU,slot='stucco',ops=o,base=(base+.72,'stone',STN),extra=dress)
    B=stand(m,Z,lod,-1.8,look,cope=BND,g=g)
    # the walkway: a glazed box 4 m up, on columns
    W0=[(-55.48,1.36),(-26.01,1.36),(-26.01,4.19),(-1.61,4.19),(-1.61,6.66),(-31.29,6.66),(-31.29,3.8),(-55.48,3.8)];z0,z1=3.72,7.36
    for i,(p,q_) in enumerate(zip(W0,W0[1:]+W0[:1])):
        if i in(3,7):continue
        def side_(f,L):
            f.ends=(0,L);k=max(1,round(L/3.1));o=[shop(x,min(2.6,L/k-.35),4.95,6.85,2,0,FR) for x in bays(L,k,.05)] if L>2.6 else []
            f.top,f.low=[[(0,z1),(L,z1)]],[[(0,z0),(L,z0)]];upwall(f,f.low,f.top,STU,o,lod,'stucco')
            if not lod:bx(f,.004,L-.004,0,.07,z0+.004,z0+.36,BND,'stucco','b')
        face(m,p,q_,side_)
    flat(m,Polygon(W0),z0,'concrete','#a39e93',up=False)
    c=.14;T=[(-55.45,1.36-c),(-26.01+c,1.36-c),(-26.01+c,4.19-c),(-1.65,4.19-c),(-1.65,6.66+c),(-31.29-c,6.66+c),(-31.29-c,3.8+c),(-55.45,3.8+c)]
    flat(m,Polygon(T),7.64,'roof_membrane',ROOF);flat(m,Polygon(T).difference(Polygon(W0)),z1,'metal',FR,up=False)      # a low roof, a little wider than the walls
    for a_,b_ in zip(T,T[1:]+T[:1]):m.poly([(*a_,z1),(*b_,z1),(*b_,7.64),(*a_,7.64)],'metal',FR)
    for u,v in ((-47.5,2.58),(-39.5,2.58),(-28.65,2.9),(-28.65,5.4),(-21,5.42),(-13.5,5.42),(-6.5,5.42)):
        for t in ((-.85,.85) if u!=-28.65 else (0,)):
            z=g(u,1.36 if v<4 else 6.66);m.box(u-.24,u+.24,v+t-.24,v+t+.24,z-.8,z0,'stone',STN,'du')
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
