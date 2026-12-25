"""Long farm barn with a cross barn at its west end, vegetable farm, North Hadley (ma-112792_905977).

READ: the record says mixed use, mostly farm land for vegetables. No public page found that describes this building or says that it is
 gone; vegetable farms in North Hadley are at work.
MEASURED (2015 public laser scan): main barn 59 m long, ridge 9.2 m, steep upper roof with lower, flatter roofs along both sides, down
 to 3.0 m; east part 16 m, ridge 8.8 m, eaves 6.2 and 5.6 m; low link, ridge 7.3 m; cross barn at the west end, ridge 7.45 m; low roof on
 its south side; the ground, which falls 1.3 m at the south-west corner. The south edge of the outline is a metre outside the roof.
MEASURED (record): the outline.
INFERRED: timber barn with side aisles, the usual old barn of this valley, now used for packing and machines; stone foot where the ground
 falls.
INVENTED: boards, colours, all doors and windows, vents, lamps. No signs or names.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_stadium_common import *

NAME='cloud_stadium_barn';IDS=['ma-112792_905977'];A=-1.01
SEAT={'ma-112792_905977':0.}
BD='#7a6a5b';BD2='#6b3f35';TR='#cfcabc';TK='#4e463f';RF='#757b7a';RA='#5d5a56';DR='#5c4a3e';FN='#8d867a'
F=.16
def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,0.);u0,u9=min(p[0] for p in R),max(p[0] for p in R);vs=min(p[1] for p in R)
    K=dict(slot='roof_seam',color=RF,trim=TK,thick=.18);H=dict(slot='roof_asphalt',color=RA,trim=TK,thick=.18)
    main=Body((-26.45,32.9,-4.25,6.25),[S_(1.1,9.25,.655),N_(1.1,9.25,.695)],**K);nl=Body((-26.45,32.9,5.9,11.15),[(0,-.572,4.88+.572*8)],**K);sl=Body((-26.45,32.9,-11.45,-3.9),[(0,.345,4.97+.345*6.05)],**K);sw=Body((-32.9,-26.4,-11.45,-6.0),[(0,.345,4.97+.345*6.05)],**K)
    east=Body((32.4,u9,-5.75,8.95),[S_(2.45,8.82,.4),N_(2.45,8.82,.4)],**H);link=Body((-38.3,-26.2,-6.0,7.35),[S_(1.0,7.33,.335),N_(1.0,7.33,.335)],**H)
    cross=Body((u0,-32.65,-10.2,15.),[W_(-38.35,7.47,.625),E_(-38.35,7.47,.625)],**H);cs=Body((u0,-32.4,vs+.05,-9.7),[(0,.2,3.62+.2*10)],**K)
    w=-32.95
    Z=tile(R,[('cross',(u0+.3,w,-9.9,14.7),0,dict(bodies=[cross,link])),('shed',(u0+.3,w,vs+.35,-9.9),0,dict(bodies=[cs])),('main',(-26.15,32.6,-4.0,6.0),0,dict(bodies=[main])),('north',(-26.15,32.6,6.0,10.85),0,dict(bodies=[nl])),
              ('link',(w,-26.15,-6.0,7.05),0,dict(bodies=[link,sw])),('south',(-26.15,32.6,-11.15,-4.0),0,dict(bodies=[sl])),('south',(w,-26.15,-11.15,-6.0),0,dict(bodies=[sw,link])),('east',(32.6,u9-.3,-5.45,8.65),0,dict(bodies=[east]))],
           ('eave',0,dict(open=True,bodies=[main,nl,sl,sw,east,link,cross,cs])))
    win=lambda x,z0=1.35,w=.95,h=1.15:shop(x,w,z0,z0+h,1,1,TR)
    def look(z,nb,L,s,p0,p1):
        n=z['name'];nn=nb['name'] if nb else None;X=along(s,p0);o=[];sl_=[];co=BD2 if n=='east' else BD
        if nn not in(None,'eave'):

            return dict(color=co,slot='board_batten',ops=o)
        if n=='north' and s=='N':
            U=row(-25.6,32.2,3.6);D=(2,6,10,14);o=[win(X(u),1.25,.95,1.05) for i,u in enumerate(U) if i not in D and i!=8]+[door(X(U[8]),F,1.0,2.1,DR,TR)];sl_=[(U[i],2.9,2.55) for i in D]
        elif n=='south' and s=='S':
            U=row(p0[0]+.4,p1[0]-.4,3.6);D=(4,8,13);o=[win(X(u),1.3,.95,1.05) for i,u in enumerate(U) if i not in D and i not in(6,15)]+[door(X(U[i]),F,1.0,2.1,DR,TR) for i in (6,) if i<len(U)]+([roll(X(U[15]),2.7,F,F+2.6,'#b9b6a8',5)] if len(U)>15 else []);sl_=[(U[i],2.9,2.6) for i in D if i<len(U)]
        elif n=='east' and s=='E':o=[win(X(v),1.35) for v in (-3.6,7.0)]+[win(X(v),4.75,.95,1.15) for v in (-1.2,2.45,6.1)]+[win(X(2.45),7.0,.8,.8)];sl_=[(1.6,4.2,3.5)]
        elif n=='east' and L>8:o=[win(X(u),1.35) for u in (34.6,40.6,46.3)]+[win(X(u),3.95,.95,1.1) for u in (34.6,37.6,40.6,43.5,46.3)]+[door(X(43.5),F,1.0,2.1,DR,TR)];sl_=[(37.6,2.7,2.8)]
        elif n=='cross' and s=='N':o=[win(X(u),1.35) for u in (-41.3,-35.2)]+[win(X(-38.35),5.35,.95,1.1)];sl_=[(-38.35,3.2,3.1)]
        elif n=='cross' and s=='W':o=[win(X(v),1.3) for v in (12.9,6.2,2.8,-3.4,-7.6)];sl_=[(9.6,2.7,2.7)];o+=[door(X(-.4),F,1.0,2.1,DR,TR)]
        elif n=='cross' and s=='E' and L>5:o=[win(L*.25,1.3),win(L*.75,1.3)]
        elif n=='link' and s=='N':o=[door(X(-30.9),F,1.0,2.1,DR,TR),win(X(-28.3),1.35,1.3)]
        elif n=='shed' and s=='S':o=[win(X(u),1.05,1.1,.9) for u in (-41.4,-38.2,-35.)]
        elif n=='main' and L>6:o=[win(X(1.1),6.9,.9,1.0)]
        elif n in('north','south') and L>3.5:o=[win(L/2,1.3)]
        o=[v for v in o if v['x0']>.15 and v['x1']<L-.15];sl_=[t for t in sl_ if t[1]/2+.2<X(t[0])<L-t[1]/2-.2]
        def dress(f,L,o):
            if lod:return
            for v in o:
                if v.get('roll'):continue
                bx(f,v['x0']-.1,v['x0']-.004,0,.035,v['z0'],v['z1'],TR,'wood','bdu');bx(f,v['x1']+.004,v['x1']+.1,0,.035,v['z0'],v['z1'],TR,'wood','bdu');bx(f,v['x0']-.12,v['x1']+.12,0,.05,v['z1']+.004,v['z1']+.13,TR,'wood','b')
            boards(f,L,o,TR if n=='east' else shade(BD,.8),.45)
            for t,w_,h in sl_:
                x=X(t);G=f.g(x,.4);z0=max(G+.08,.02) if G>-.45 else .02;barn_door(f,x,w_,z0,h,DR,shade(TR,.92) if n=='east' else '#8d7c6b',min(1.5,L-x-w_/2-.25));bx(f,x-w_/2-.15,x+w_/2+.15,0,1.1,G-.5,z0-.01,PAD,'concrete','bd')
                if n in('east','north','cross'):pack(f,x,z0+h+.3)
            if n=='north':meter(f,X(U0[8])-1.5,n=2)
        return dict(color=co,slot='board_batten',ops=o,base=(.3,'stone',FN),extra=dress)
    U0=row(-25.6,32.2,3.6)
    B=stand(m,Z,lod,-2.,look,cope=TK,g=g)
    if lod:return
    for u in (-17.,-2.,13.,27.):                                    # ridge vents
        m.box(u-.55,u+.55,.55,1.65,8.8,9.75,'board_batten',shade(BD,.9),'d')
        for t in (-1,1):
            y=1.1+t*.562;P=[(u-.4,y,9.3),(u+.4,y,9.3),(u+.4,y,9.65),(u-.4,y,9.65)];m.poly(P if t<0 else P[::-1],'wood','#3d3833')
        m.box(u-.75,u+.75,.35,1.85,9.75,9.83,'metal_panel',RF,'')
    vents(m,B,((38.,6.),(-38.9,-4.)))
draw.angle=A
build=turned(draw)
