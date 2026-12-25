"""Farmhouse and big barn joined together, used for more than a home, off Bay Road, Hadley (ma-112090_900655).

READ: nothing found that names or describes it, and nothing that says it is gone.
MEASURED (2015 public laser scan): barn ridge 12.35 m, slope one in two, the ridge running out in a point past both ends; roof lantern
 14.1 m at its eaves and 14.9 m at the point; gabled bays three on the south side and two on the north, and one flat-roofed bay; low
 parts along both sides, 6.3 to 4.4 m and 6.0 to 3.1 m; a row of low boxes on the north low roof and two larger ones below it; house
 ridge 9.95 m and 9.7 m with eaves at 6.8 m; west wing 6.7 m; porches on both sides of the house, 4.5 m where they meet it; chimney.
MEASURED (record): the outline, use "single family multi use". No year. The barn stands almost a metre past the outline on the east; the
 walls stop at the outline.
INFERRED: white farmhouse and hay barn of the usual kind of this valley, with a farm shop or workshop in the low south part, which
 faces the road; the boxes on the north roof are roof windows (the row) and cooling units (the two).
INVENTED: boards, clapboards, colours, all windows and doors, porch posts and rails, meters, lamps, vents.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_route9_2_common import *

NAME='cloud_route9_2_barn';IDS=['ma-112090_900655'];A=9.59
SEAT={'ma-112090_900655':-.38}   # the model keeps the heights of the scan; the game ground here is that much lower
RED='#7c4238';HSE='#d9d5c8';TR='#e4e0d4';RB='#5d5a57';RH='#55524f';RL='#7d8283';FND='#8b857a';SH='#3f4d47';DR='#4a5a52'
FB,FH=.16,.62

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,-.38)
    K=dict(slot='roof_asphalt',color=RB,trim=TR,thick=.22);J=dict(slot='roof_seam',color=RL,trim=TR,thick=.16);H=dict(slot='roof_asphalt',color=RH,trim=TR,thick=.2)
    barn=Body([(-3.4,-11.05),(20.25,-11.05),(20.25,-6.2),(22.0,-4.6),(20.25,-3.0),(20.25,2.15),(-3.4,2.15),(-3.4,-3.1),(-4.75,-4.6),(-3.4,-6.1)],[S_(-4.6,12.36,.5),N_(-4.6,12.36,.5)],**K)
    BS,BN=(0.,8.7,17.0),(8.65,17.1)
    bs=[Body((u-2.35,u+2.35,-12.3,-9.6),[W_(u,8.98,.5),E_(u,8.98,.5)],**K) for u in BS];bn=[Body((u-2.4,u+2.4,.5,3.5),[W_(u,9.02,.5),E_(u,9.02,.5)],**K) for u in BN]
    sd=Body((1.1,5.75,.4,3.45),[(0,-.3,9.7)],**K)
    ls=Body([(-3.4,-19.2),(20.25,-19.2),(20.25,-11.07),(19.51,-11.07),(19.51,-10.6),(-2.85,-10.6),(-2.85,-11.07),(-3.4,-11.07)],[(0,.222,8.68)],**J);ln=Body([(-2.6,1.6),(19.51,1.6),(19.51,2.17),(20.1,2.17),(20.1,13.4),(-2.6,13.4)],[(0,-.258,6.43)],**J);cup=pyramid(8.7,-4.55,1.55,0,14.1,.52,thick=.18,**{k:v for k,v in H.items() if k!='thick'})
    hw=Body((-21.95,-10.45,-.6,13.12),[S_(6.1,9.96,.503),N_(6.1,9.96,.503)],**H);he=Body((-10.62,-2.5,.25,13.12),[S_(6.55,9.73,.482),N_(6.1,9.94,.503)],**H)
    wing=Body((-27.35,-21.6,2.25,14.1),[S_(8.2,6.72,.475),N_(8.2,6.72,.485)],**H)
    npo=Body((-21.95,-10.55,12.7,15.5),[(0,-.28,8.27)],**H);spo=Body((-21.95,-10.45,-2.25,-.1),[(0,.42,4.75)],**H)
    Z=tile(R,[('cup',(7.4,10.0,-5.85,-3.25),0,dict(bodies=[cup])),('barn',(-2.85,19.51,-10.6,1.6),0,dict(bodies=[barn]))]
             +[('bay',(u-1.95,u+1.95,-11.95,-10.6),0,dict(bodies=[w])) for u,w in zip(BS,bs)]+[('bay',(u-2.0,u+2.0,1.6,3.15),0,dict(bodies=[w])) for u,w in zip(BN,bn)]+[('bay',(1.4,5.5,1.6,3.1),0,dict(bodies=[sd])),
              ('shop',(-2.85,19.51,-18.8,-10.6),0,dict(bodies=[ls])),('back',(-2.6,19.51,1.6,13.03),0,dict(bodies=[ln])),
              ('house',(-21.6,-10.6,-.1,12.75),0,dict(bodies=[hw])),('ell',(-10.6,-2.6,.8,12.75),0,dict(bodies=[he])),('wing',(-27.0,-21.6,2.6,13.75),0,dict(bodies=[wing]))],('eave',0,dict(open=True,bodies=[npo,spo])))
    def look(z,nb,L,s,p0,p1):
        n=z['name'];nn=nb['name'] if nb else None;X=along(s,p0);o=[];out=nn in(None,'eave')
        sash=lambda x,f,w=.95,h=1.55,up=.75:shop(x,w,f+up,f+up+h,1,1,TR)
        pane=lambda x,z0,w=.9,h=.9:shop(x,w,z0,z0+h,1,1,TR)
        wd=lambda x,z0,w=.95,leaf=DR,glass=True,**k:door(x,z0,w,2.1,leaf,TR,glass,**k)
        if n=='cup':return dict(color=TR,slot='board_batten',ops=[shop(L/2,1.2,12.95 if s in 'EW' else 12.75,13.75,1,2,TR)])
        if n in('barn','bay','shop','back'):
            if n=='bay':
                if s in 'NS' and L>3:o=[pane(L/2,7.0 if s=='S' else 6.55,1.5,1.1)]
            elif n=='barn' and s=='W' and L>5:
                o=[wd(X(-2.6),FB,leaf='#6d3a31',glass=False),pane(X(-9.4),1.4),pane(X(-.4),1.4)]+[pane(X(v),4.7) for v in (-9.0,-6.7,-2.5,-.2)]+[pane(X(v),8.0,.8,.8) for v in (-6.9,-2.3)]
            elif n=='barn' and s=='E' and L>5:
                o=[pane(X(v),1.4) for v in (-9.2,-6.2,-.4)]+[wd(X(-3.2),FB,leaf='#6d3a31',glass=False)]+[pane(X(v),6.0) for v in (-9.0,-6.1,-3.1,-.2)]+[pane(X(-4.6),9.3,1.0,1.0)]
            elif n=='shop' and s=='S':
                o=[shop(X(u),2.4,FB+.7,FB+2.45,3,1,TR) for u in (-.6,2.7,11.0,14.3,17.6)]+[W(X(7.0),1.9,FB,FB+2.2,door=True,frame=TR,leaf=DR,depth=.18,sill=False,head=None)]+[shop(X(7.0)+t,.8,FB+.7,FB+2.2,0,1,TR) for t in (-1.6,1.6)]
            elif n=='shop' and L>4:o=[pane(X(v),1.2,1.2,1.2) for v in (-17.0,-12.4)]+([] if s=='W' else [pane(X(-14.7),1.2,1.2,1.2)])
            elif n=='back' and s=='N':o=[roll(X(u),2.7,FB,FB+2.45,'#a9a79d',4) for u in (15.8,11.6)]+[wd(X(8.4),FB,glass=False)]+[pane(X(u),1.15,1.2,1.1) for u in (6.0,3.4,.8,18.6)]
            elif n=='back' and L>4:o=[pane(X(v),1.2,1.0,1.0) for v in (4.0,6.6,9.2,11.4)]
        else:
            u2=3.55
            if n in('house','ell'):
                if s=='S' and n=='house':o=[wd(X(-16.1),FH,1.0,nostep=True)]+[sash(X(u),FH,h=1.65) for u in (-20.3,-18.2,-14.0,-11.9)]+[sash(X(u),u2,h=1.5,up=.85) for u in (-20.3,-18.2,-16.1,-14.0,-11.9)]
                elif s=='S':o=[wd(X(-9.4),FH)]+[sash(X(u),FH) for u in (-7.6,-4.6)]+[sash(X(u),u2,h=1.4,up=.8) for u in (-9.4,-7.6,-4.6)]
                elif s=='N':o=[wd(X(-14.0),FH,.95,nostep=True),wd(X(-4.6),FH)]+[sash(X(u),FH) for u in (-20.0,-17.0,-11.9,-9.6,-7.4)]+[sash(X(u),u2,h=1.45,up=.8) for u in (-20.0,-17.0,-14.0,-11.9,-9.6,-7.0,-4.4)]
                elif s=='W':o=[sash(X(v),u2+.4,h=1.4,up=.8) for v in (1.0,11.4)]+[sash(X(v),7.0,.8,1.2,0) for v in (5.2,7.0)]+([sash(L/2,FH)] if 1.6<L<4 else [])
                elif s=='E' and n=='ell' and L>3:o=[sash(X(v),6.2,.9,1.3,.1) for v in (4.4,8.7)]+[sash(X(6.55),7.75,.7,1.0,.1)]
            elif n=='wing':
                if s=='S':o=[sash(L/2-1.2,FH,h=1.5),sash(L/2+1.2,FH,h=1.5)]
                elif s=='N':o=[sash(X(-25.6),FH,h=1.5),wd(X(-23.2),FH)]
                elif s=='W':o=[sash(X(v),FH) for v in (4.2,6.8,9.6,12.2)]+[sash(X(8.2),4.0,.8,1.2,0)]
        o=[v for v in o if v['x0']>.12 and v['x1']<L-.12]
        farm=n in('barn','bay','shop','back')
        def dress(f,L,o):
            if lod:return
            if s=='N' and n in('house','ell'):f.seam=(n=='house',n=='ell')      # one wall, two roofs
            if L>1.5 and (n,s)!=('house','E'):trimmed(f,L,o,TR,z0=.45 if farm else FH-.05)
            for v in o:
                if not farm or v['x1']-v['x0']<1.3 or not v.get('door'):bx(f,v['x0']-.1,v['x0']-.004,0,.035,v['z0'],v['z1'],TR,'wood','bdu');bx(f,v['x1']+.004,v['x1']+.1,0,.035,v['z0'],v['z1'],TR,'wood','bdu');bx(f,v['x0']-.12,v['x1']+.12,0,.05,v['z1']+.004,v['z1']+.13,TR,'wood','b')
                if v.get('door') and nn=='eave' and not v.get('nostep'):stoop(f,v)
                if v.get('door') and out and v['z0']<2 and v['x1']-v['x0']<1.3:pack(f,v['x1']+.4,v['z1']-.1)
            if n=='barn' and s=='W' and L>5:
                barn_door(f,X(-6.6),3.4,FB,3.3,'#6d3a31',TR,1.2);barn_door(f,X(-4.6),1.5,7.6,1.9,'#6d3a31',TR);bx(f,X(-6.6)-1.8,X(-6.6)+1.8,0,1.1,-.6,FB-.01,PAD,'concrete','bd')
            if n=='shop' and s=='W' and L>5:barn_door(f,X(-14.7),2.4,FB,2.6,'#6d3a31',TR,.35);bx(f,X(-14.7)-1.3,X(-14.7)+1.3,0,1.0,-.6,FB-.01,PAD,'concrete','bd')
            if n=='house' and s=='S' and L>9:shutters(f,[v for v in o if v['z0']>4],SH)
            if n=='shop' and s=='S':
                bx(f,X(7.0)-3.3,X(7.0)+3.3,0,.12,2.95,3.65,'#d8d0bb','wood','b');lamp(f,X(7.0)-2.4,2.15);lamp(f,X(7.0)+2.4,2.15)
            if n=='back' and s=='N':meter(f,X(8.4)-1.35,n=2);gas(f,X(4.7))
            if n=='ell' and s=='N':meter(f,X(-6.1))
        return dict(color=RED if farm else HSE,slot='board_batten' if farm else 'clapboard',ops=o,base=(.12 if farm else FH-.18,'stone' if not farm else 'concrete',FND),extra=dress)
    B=stand(m,Z,lod,-1.2,look,cope=TR,g=g)
    stack(m,-21.3,8.15,8.2,10.65,.6,1.3,lod)
    m.box(-21.95,-10.7,12.76,15.12,FH-.2,FH-.03,'wood','#8f8a80','');m.box(-21.55,-10.75,-2.05,-.11,FH-.2,FH-.03,'wood','#8f8a80','')
    if lod:return
    for V,U,zt in ((14.95,(-21.7,-18.6,-15.4,-12.6,-10.95),3.95),(-1.9,(-21.35,-18.4,-17.0,-15.2,-13.6,-10.95),3.8)):
        posts(m,[(u,V) for u in U],FH-.03,zt,.075,TR)
        for u in U:z=g(u,V);m.box(u-.14,u+.14,V-.14,V+.14,z-.5,FH-.2,'stone',FND,'du')
        for a_,c in zip(U,U[1:]):
            if (a_,c) not in((-15.4,-12.6),(-17.0,-15.2)):balustrade(m,(a_+.08,V),(c-.08,V),FH-.03,color=TR)
    flight(m,(-12.75,15.12),(-15.25,15.12),FH-.03,g(-14,15.5),rail=None);flight(m,(-16.95,-2.05),(-15.25,-2.05),FH-.03,g(-16.1,-2.4),rail=None)
    for u,w in ((0.,3.0),(6.2,3.4),(15.1,6.6)):
        m.box(u-w/2,u+w/2,6.05,7.15,4.4,5.92,'metal_panel','#c9c8c0','d')
        k=round(w/1.1)
        for i in range(k):x=u-w/2+w*(i+.5)/k;P=[(x+.42,7.162,5.0),(x-.42,7.162,5.0),(x-.42,7.162,5.75),(x+.42,7.162,5.75)];m.poly(P,'glass','#2b3940');m.poly([(2*x-a_,13.2-v_-.0,z_) for a_,v_,z_ in P],'glass','#2b3940')
    unit(m,3.0,10.35,3.72,3.2,1.3,1.6);unit(m,9.3,10.35,3.72,2.3,1.3,1.6)
    m.tube((8.7,-4.55,14.8),(8.7,-4.55,16.1),.035,n=5,slot='metal',color='#4f5452');
    m.box(8.05,9.3,-4.565,-4.535,15.62,15.67,'metal','#4f5452','');m.box(8.05,8.4,-4.56,-4.54,15.5,15.8,'metal','#4f5452','')
    for t in (1,-1):P=[(9.3,-4.55-.012*t,15.5),(9.6,-4.55-.012*t,15.645),(9.3,-4.55-.012*t,15.79)];m.poly(P if t>0 else P[::-1],'metal','#4f5452')
    vents(m,B,((-18.5,4.0),(-6.5,9.4),(12.5,-14.0),(1.0,-15.5)))
draw.angle=A
build=turned(draw)
