"""Old house with a wide low shop built on to it, Route 9, Hadley (ma-112876_901022).

READ (text only): the record says store and shop. By its position it is probably the garden shop that has traded on this road since
 1963 and still does; nothing in the record says so, and nothing on the model does either.
MEASURED (2015 public laser scan): house with crossed gables, both ridges 8.8 m, steep roofs; a low wing behind it, ridge 6.1 m; the
 sales floor under a long shallow roof from 3.3 m at the front to 5.2 m; a raised gabled hall along the middle, 7.45 m; shallow roof
 to the north, 4.9 to 4.1 m; north-east wing 5.15 m; east porch 4.45 m. Trees hid about a seventh of the plan, mostly the
 north-west; there the lowest laser returns were used.
MEASURED (record): the outline, use "store/shop multi use". No year.
INFERRED: the road side is the shop front; the raised hall has high windows; deliveries at the north-east wing.
INVENTED: clapboards, boards, colours, all windows and doors, awning, the empty sign, bollards, bench, meters, cooling units, lamps.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_route9_2_common import *

NAME='cloud_route9_2_shop';IDS=['ma-112876_901022'];A=34.14
SEAT={'ma-112876_901022':-.3}   # the model keeps the heights of the scan; the game ground here is that much lower
HSE='#a9b0ab';SHP='#cfc7b2';HAL='#8c9a86';TR='#e3dfd3';RH='#57534f';RS='#7b807d';FND='#8d877c';LF='#5a4538';AWN='#51695a'
FH,FS=.72,.3

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,-.3)
    H=dict(slot='roof_asphalt',color=RH,trim=TR,thick=.2);J=dict(slot='roof_seam',color=RS,trim=TR,thick=.2)
    ns=Body((-13.15,-6.85,-13.2,-1.65),[W_(-10,8.85,1.13),E_(-10,8.85,1.13)],**H);ew=Body((-15.6,-5.75,-12.95,-4.95),[S_(-8.95,8.82,1.07),N_(-8.95,8.82,1.07)],**H)
    re=Body((-15.6,-.15,-2.1,7.5),[S_(3.05,6.1,.74),N_(3.05,6.1,.74)],**H);ms=Body((-7.35,14.9,-11.38,1.9),[(0,.158,5.09)],**J)
    mg=Body((-.45,15.15,.0,6.1),[S_(3.1,7.45,.77),N_(3.1,7.45,.77)],**H);no=Body((-4.95,9.4,4.9,12.8),[(0,-.105,5.44)],**J)
    wi=Body((8.95,15.8,5.7,16.5),[W_(12.3,5.2,.56),E_(12.3,5.2,.56)],**H);bu=Body((12.4,17.95,3.4,8.25),[S_(5.9,4.5,.62),N_(5.9,4.5,.62)],**H)
    Z=tile(R,[('house',[(-12.7,-12.8),(-7.3,-12.8),(-7.3,-12.45),(-6.12,-12.45),(-6.12,-5.4),(-7.3,-5.4),(-7.3,-2.0),(-12.7,-2.0),(-12.7,-5.4),(-15.2,-5.4),(-15.2,-12.45),(-12.7,-12.45)],0,dict(bodies=[ns,ew])),
              ('hall',(-.2,14.3,.25,5.85),0,dict(bodies=[mg])),('wing',(9.35,15.4,5.85,16.0),0,dict(bodies=[wi,bu])),('bump',(14.3,17.6,3.8,7.9),0,dict(bodies=[bu,wi])),
              ('shop',(-7.3,14.3,-11.0,1.6),0,dict(bodies=[ms])),('north',(-4.6,9.35,5.0,12.41),0,dict(bodies=[no])),
              ('rear',[(-15.2,-.65),(-12.7,-.65),(-12.7,-2.0),(-7.3,-2.0),(-7.3,1.6),(-.2,1.6),(-.2,5.85),(-4.6,5.85),(-4.6,7.1),(-15.2,7.1)],0,dict(bodies=[re]))],('yard',0,dict(open=True)))
    def look(z,nb,L,s,p0,p1):
        n=z['name'];nn=nb['name'] if nb else None;X=along(s,p0);o=[];out=nn in(None,'yard')
        sash=lambda x,z0,w=.95,h=1.5:shop(x,w,z0,z0+h,1,1,TR)
        big=lambda x,w=2.6,z0=FS+.55,z1=2.75:shop(x,w,z0,z1,2,0,TR)
        dr=lambda x,f=FS,w=.95,glass=True,**k:door(x,f,w,2.1,LF,TR,glass,**k)
        if n=='house':
            if s=='S' and L>4:o=[sash(X(u),FH+.75) for u in (-11.6,-8.4)]+[dr(X(-10),FH,1.0)]+[sash(X(u),4.15,.9,1.4) for u in (-11.1,-8.9)]+[sash(X(-10),6.4,.75,1.0)]
            elif s=='S' and out and L>1:o=[sash(X(-13.95) if p0[0]<-13 else X(-6.7),FH+.75,.8)] if L>1.4 else []
            elif s=='W' and L>5:o=[sash(X(v),FH+.75) for v in (-11.2,-8.95,-6.7)]+[sash(X(v),4.15,.9,1.4) for v in (-10.0,-7.9)]+[sash(X(-8.95),6.4,.75,1.0)]
            elif s=='E' and L>5:o=[sash(X(v),4.55,.9,1.4) for v in (-10.0,-7.9)]+[sash(X(-8.95),6.5,.75,1.0)]
            elif s=='N' and L>4:o=[sash(X(u),5.3,.85,1.2) for u in (-10.9,-9.1)]
            elif s=='N' and out and L>1.5:o=[sash(L/2,FH+.75)]
            elif s=='W' and out and L>2:o=[sash(L/2,FH+.75)]
            elif s=='E' and out and L>.9:o=[]
        elif n=='shop':
            if s=='S':o=[big(X(u)) for u in (-3.9,-.6,6.9,10.2)]+[big(X(12.75),1.5)]+[W(X(3.1),1.9,FS,FS+2.15,door=True,frame=TR,leaf=LF,depth=.18,sill=False,head=None)]+[shop(X(3.1)+t,.7,FS+.4,FS+2.15,0,0,TR) for t in (-1.5,1.5)]
            elif s=='E' and L>5:o=[big(X(v),2.2) for v in (-9.2,-6.0)]+[dr(X(-3.3),glass=False),big(X(-.6),1.8,1.5)]
            elif s=='W' and out and L>.9:o=[]
        elif n=='hall':
            if s in 'EW':o=[shop(X(3.05)+t,1.0,5.35 if s=='W' else 4.85,6.35 if s=='W' else 6.0,1,1,TR) for t in ((0,) if s=='W' else (-.85,.85))]+([dr(X(1.7),.42)] if s=='E' and L>3 else [])
        elif n=='rear' and out:
            if s=='W':o=[sash(X(v),FS+.85) for v in (.7,5.2)]+[dr(X(3.0),FS,glass=False),sash(X(3.05),4.0,.8,1.1)]
            elif s=='N':o=[sash(X(u),FS+.85,1.0,1.4) for u in (-14.2,-11.8,-7.1)]+[dr(X(-9.4))]
            elif s=='S':o=[sash(L/2,FS+.85)] if L>1.6 else []
        elif n=='north' and out:
            if s=='N':o=[big(X(u),2.2,1.45,2.75) for u in (-2.8,.2,7.6)]+[dr(X(2.4),glass=False)]+[roll(X(4.9),2.4,FS,2.75,'#b3b1a6',5)]
            elif L>3:o=[big(L/2,1.8,1.45)]
        elif n=='wing' and out:
            if s=='N':o=[roll(X(11.6),2.6,FS+.05,2.95,'#b3b1a6',5),dr(X(14.1),FS+.05,.95,False),sash(X(12.3),3.6,.9,.95)]
            elif L>2:o=[big(x,1.6,1.45,2.7) for x in bays(L,max(1,round(L/2.8)),.2)]
        elif n=='bump' and out:
            if s=='E':o=[W(L/2,1.8,FS,FS+2.15,door=True,frame=TR,leaf=LF,depth=.18,sill=False,head=None)]+[shop(L/2+t,.75,FS+.4,FS+2.15,0,0,TR) for t in (-1.45,1.45)]
            elif L>1.5:o=[big(L/2,min(1.8,L-.8),FS+.5,2.5)]
        o=[v for v in o if v['x0']>.12 and v['x1']<L-.12]
        def dress(f,L,o):
            if lod:return
            boards(f,L,o,TR,(FH if n=='house' else FS)-.03)
            for v in o:
                if v['x1']-v['x0']<2.3 or not v.get('door'):bx(f,v['x0']-.1,v['x0']-.004,0,.035,v['z0'],v['z1'],TR,'wood','bdu');bx(f,v['x1']+.004,v['x1']+.1,0,.035,v['z0'],v['z1'],TR,'wood','bdu');bx(f,v['x0']-.12,v['x1']+.12,0,.05,v['z1']+.004,v['z1']+.12,TR,'wood','b')
                if v.get('door') and nn=='yard':stoop(f,v)
                if v.get('door') and v['x1']-v['x0']<1.3:pack(f,v['x1']+.4,v['z1']-.1)
            if n=='shop' and s=='S':
                awning(f,X(-5.3),X(.8),3.08,.95,.32,AWN,'metal_panel');awning(f,X(5.5),X(13.6),3.08,.95,.32,AWN,'metal_panel')
                for t in (-2.2,2.2):lamp(f,X(3.1)+t,2.0)
                for u in (1.4,4.8,6.4,12.9):bollard(f,X(u),1.9)
            if n=='north' and s=='N' and L>5:
                meter(f,X(3.3),n=2);gas(f,X(-1.3))
                for t in (-1.5,1.5):bollard(f,X(4.9)+t,.9)
                condenser(f,X(-4.0),.35)
            if n=='wing' and s=='N':
                for t in (-1.6,1.6):bollard(f,X(11.6)+t,.9)
            if n=='rear' and s=='N' and out:condenser(f,X(-5.6),.35)
        k={'house':(HSE,'clapboard'),'hall':(HAL,'board_batten'),'wing':(HAL,'board_batten'),'rear':(HSE,'clapboard')}.get(n,(SHP,'clapboard'))
        return dict(color=k[0],slot=k[1],ops=o,base=((FH-.17 if n=='house' else FS-.17),'stone' if n=='house' else 'concrete',FND),extra=dress)
    B=stand(m,Z,lod,-1.2,look,cope=TR,g=g)
    stack(m,-10.0,-6.4,8.2,9.75,.75,.6,lod)
    # empty sign on two posts, standing on the front roof edge
    m.box(.4,5.8,-10.55,-10.4,3.72,4.75,'wood','#d6cdb6','');m.box(.3,.4,-10.58,-10.37,3.3,4.85,'wood',LF,'d');m.box(5.8,5.9,-10.58,-10.37,3.3,4.85,'wood',LF,'d')
    if lod:return
    m.box(.4,5.8,-10.58,-10.37,4.752,4.85,'wood',LF,'')
    for u,v,w,d,h in ((-2.0,-3.0,2.2,1.6,1.15),(9.6,-3.6,2.6,1.7,1.25),(2.0,9.2,2.0,1.4,1.05)):unit(m,u,v,height(B,u,v)-.12,w,d,h)
    for u,v in ((5.6,-5.2),(12.6,-6.8),(6.2,8.6)):fan(m,u,v,height(B,u,v)-.08,.65,.3)
    vents(m,B,((-8.6,-4.6),(-12.4,2.2),(-4.0,4.0),(13.3,12.5),(-3.6,-7.5)),.4)
draw.angle=A
build=turned(draw)
