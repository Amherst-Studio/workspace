"""Long brick hall with a curved roof and truck bays, off South Pleasant Street, Amherst (toa-16244).

READ (public pages, text only): its place fits the town's public works building. That began as a trolley barn of 1916 (one page
 says 1917), was changed in the 1940s, is of brick with cracks in the masonry, and has a metal building joined to it with five
 double-wide bays for ten trucks. Still in use in 2026 while a new one is planned. The record has no name, year or use.
MEASURED (2015 public laser scan): curved roof over the middle, 9.95 m at the top and 6.0 to 5.8 m at its edges; lower roof along the
 whole south side, 5.7 to 3.8 m; lower roof on the north side, 55 m long, 6.0 to 3.9 m; the ground.
MEASURED (record): the outline.
INFERRED: that this is the public works building (from the place only); the north strip is the metal building with the five double bays, because its length fits
 five of them; bowed timber or steel trusses under the curved roof.
INVENTED: all windows, doors and their places, colours, lamps, bollards, meters, the chimney, roof fans, pipes and roof unit. No signs or names.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_stadium_common import *

NAME='cloud_stadium_works';IDS=['toa-16244'];A=13.71
SEAT={'toa-16244':0.}
BR='#87503f';BR2='#6f4236';MP='#9aa09c';TR='#5b605f';RF='#6a6864';RM='#8a8f8f';DR='#c4c5bd';FR='#4d5654';ST='#a49d8f'
F=.12
def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,0.);u0,u1=min(p[0] for p in R),max(p[0] for p in R);v0,v1=min(p[1] for p in R),max(p[1] for p in R)
    vn=sorted({round(p[1],2) for p in R})[-2] if len(R)>4 else 11.9;un=min(p[0] for p in R if p[1]>vn+1);e=.35
    nave=Body((u0,u1,-11.75,12.1),bend([(-11.6,5.78),(-9,7.02),(-6,8.3),(-3,9.2),(.3,9.95),(3,9.44),(6,8.68),(9,7.55),(12,6.02)]),slot='roof_membrane',color=RF,trim=TR,thick=.25)
    north=Body((un,u1,11.9,v1),[(0,-.333,6.04+.333*12)],slot='roof_seam',color=RM,trim=TR,thick=.16);south=Body((u0,u1,v0,-11.5),[(0,.337,5.74+.337*11.6)],slot='roof_membrane',color=RF,trim=TR,thick=.2)
    a,c=u0+e,u1-e
    Z=tile(R,[('nave',(a,c,-11.6,11.75),0,dict(bodies=[nave])),('north',(un+e,c,11.75,v1-e),0,dict(bodies=[north])),('south',(a,c,v0+e,-11.6),0,dict(bodies=[south]))],('eave',0,dict(open=True,bodies=[nave,north,south])))
    pairs=row(un+e+.3,c-.3,11);bays=[(p-2.45,p+2.45) for p in pairs]
    def steel(x,w,z0,h,n=3,k=3,**q_):return shop(x,w,z0,z0+h,n,k,FR,**{**dict(sill=True),**q_})
    def look(z,nb,L,s,p0,p1):
        n=z['name'];nn=nb['name'] if nb else None;X=along(s,p0);o=[];big=nn in(None,'eave')
        if n=='north':
            if s=='N':
                o=[roll(X(u),4.1,F,F+3.35,DR,6,2) for p in bays for u in p]
            elif L>3:o=[door(L/2,F,1.0,2.15,'#5a6a68',TR)]
            def dress(f,L,o):
                if lod:return
                joints(f,o,2.4,.7,3.6 if s=='N' else 3.3,shade(MP,.8),.03)
                if s=='N':
                    for p in bays:
                        for u in (p[0]-2.35,p[1]+2.35,(p[0]+p[1])/2):bollard(f,X(u),.55)
                        pack(f,X((p[0]+p[1])/2),3.05)
                    for u in (un+e+.35,c-.35):spout(f,X(u),color='#8a8f8f')
            return dict(color=MP,slot='metal_panel',ops=o,base=(.55,'concrete',ST),extra=dress)
        if n=='nave':
            if s=='N' and L>6 and big:o=[steel(x,2.3,1.5,2.7) for x in row(.6,L-.6,4)]
            elif s in 'WE' and L>10:
                o=[roll(X(v),4.0,g(a if s=='W' else c,v)+.05,4.2,'#8f9a92' if s=='W' else DR,7,2) for v in ((-6.6,0.,6.6) if s=='W' else (-6.6,6.6))]+[steel(X(v),2.6,5.6,1.5,4,2) for v in (-6.6,0.,6.6)]
                o+=[steel(X(v),1.3,1.4,2.3,2,3) for v in ((-10.2,-3.3,3.3,10.2) if s=='W' else (-10.2,10.2))]+([door(X(0.),F,1.9,2.3,'#4f625e',FR,True),steel(X(-2.8),1.7,1.4,2.3),steel(X(2.8),1.7,1.4,2.3)] if s=='E' else [])+[steel(X(.3),1.6,8.0,.9,3,1)]
        else:
            if s=='S':
                U=row(a+.4,c-.4,3.72);D={3:'d',8:'r',11:'d'}
                for i,u in enumerate(U):o.append(door(X(u),F,1.0,2.15,'#4f625e',FR) if D.get(i)=='d' else roll(X(u),2.8,g(u,v0)+.05,g(u,v0)+2.95,DR,5) if D.get(i)=='r' else steel(X(u),2.1,1.15,1.75,3,2))
            elif L>3:o=[steel(X(-14.4),2.2,1.15,1.75,3,2)]
        def dress(f,L,o):
            if lod or not big:return
            if n=='nave' and s in 'WE' and L>10:
                piers(f,o,[X(v) for v in (-11.2,-8.95,-4.4,4.4,8.95,11.2)],.5,-1,5.25,shade(BR,.93),.11);band(f,o,5.27,5.45,ST,.09,'concrete');band(f,o,7.45,7.6,shade(BR,.85),.06,'brick',X(5.5 if s=='W' else -5.5),X(-5.5 if s=='W' else 5.5))
                for v in ((-3.3,3.3) if s=='W' else (-6.6,6.6)):pack(f,X(v),4.6)
                for v in ((-8.75,-4.5,4.5,8.75,-2.15,2.15) if s=='W' else (-8.75,-4.5,4.5,8.75)):bollard(f,X(v),.6)
            if n=='nave' and s=='N':piers(f,o,[.6+(L-1.2)*i/round((L-1.2)/4) for i in range(1,round((L-1.2)/4))],.5,-1,5.3,shade(BR,.93),.11)
            if n=='south' and s=='S':
                k=round((c-a-.8)/3.72);piers(f,o,[X(a+.4+(c-a-.8)*i/k) for i in range(1,k)],.45,-1,3.15,shade(BR,.93),.09)
                for i in (3,11):pack(f,X(U_(i)),2.6)
                meter(f,X(U_(4))-1.4,n=2);gas(f,X(U_(9))+1.75);condenser(f,X(U_(6))-1.55);condenser(f,X(U_(7))-1.55)
                for i in (1,8,13,17):spout(f,X(a+.4+(c-a-.8)*i/k)+.4,color='#7c8080')
        return dict(color=BR,slot='brick',ops=o,base=(.3,'concrete',ST),extra=dress)
    US=row(a+.4,c-.4,3.72);U_=lambda i:US[i]
    B=stand(m,Z,lod,-1.4,look,cope=TR,g=g)
    if lod:return
    for u in (-26.,-13.,0.,13.,26.):fan(m,u,.3,9.85,.85,.5)
    for u,v in ((-20.,-7.),(-6.,-7.5),(9.,-7.2),(21.,7.)):z_=height(B,u,v);pipes(m,[(u,v)],z_-.1,.8,.09)
    stack(m,-29.5,-9.3,6.3,10.6,.95,.95,0,color=BR2)
    unit(m,14.,-13.8,5.02,2.4,1.5,1.3)
draw.angle=A
build=turned(draw)
