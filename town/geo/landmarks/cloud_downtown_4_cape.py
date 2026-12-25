"""The shingled Cape with a gambrel roof, South Prospect Street, Amherst (toa-9433), 1965.

READ (record): single family house, Cape Cod style, 1965, two storeys, front to the east. No public page describes it.
MEASURED (2015 public laser scan): the main roof is a gambrel, ridge 7.15 m, knee 5.7 m, eaves 2.9 m; a wide shed dormer on the west (5.6 m), three dormers
 on the east and two small ones on the west; the south wing, a second gambrel across the end, 5.5 m; the link to the north with two crossing gables (4.0
 and 4.8 m); the garage, a gable of 5.0 m; the low flat room on the west, 3.0 to 3.4 m; the chimney, 8.6 m.
MEASURED (record): the outline.
INFERRED: one floor under the knee and one in the roof; the garage doors on its north gable; the low room on the west is a later glazed room.
INVENTED: charcoal shingles, white trim, brick veneer on the ground floor of the front, cranberry door between flat pilasters, black panelled shutters,
 sash of 6/6, sliding doors, meters, vents, spouts, lamps.
SEAT: the model keeps the heights of the scan; the game ground is .24 m lower than that.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_4_common import *

NAME='cloud_downtown_4_cape';IDS=['toa-9433'];A=8.7;SEAT={'toa-9433':-.24}
WL='#666b6c';TR='#f3f1ea';SH='#23282b';RF='#7a7268';DR='#7d2431';BS='#a9a69c';BRK='#a5654f';F=.5;U=3.1

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,-.24)
    H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.2);L_=dict(H,thick=.14)
    ma=Body((-2.02,6.62,-6.75,6.85),[(1.7,0,6.1),(.6,0,5.75),(-.573,0,8.5),(-1.67,0,13.85)],**H);sh_=Body((-2.0,2.4,-2.95,3.35),[(.369,0,6.3)],**H)
    wg=Body((-6.3,8.35,-12.15,-6.7),[(0,-1.55,-7.55),(0,-.4,1.7),(0,.45,9.77),(0,1.7,23.3)],**H);ln=Body((-.1,4.6,-9.6,-6.3),[(1.4,0,3.4),(.5,0,4.4),(-.45,0,6.6),(-1.5,0,10.9)],**H)
    w1=Body((-4.6,2.3,6.3,10.12),[(0,.459,.16),(0,-.526,8.16)],**H);n1=Body((-1.2,5.36,6.3,10.12),[(.468,0,3.78),(-.577,0,6.12)],**H)
    ga=Body((-10.25,-3.2,6.4,13.2),[(.573,0,8.92),(-.578,0,1.19)],**H);fm=Body((-5.6,-1.4,-2.7,2.95),[(.098,0,3.56)],slot='roof_membrane',color='#8c8a83',trim=TR,thick=.2)
    D=[('E',-3.8,1.25,6.0,4.4),('E',.35,1.15,5.95,4.4),('E',4.2,1.25,5.95,4.4),('W',-3.65,1.0,-1.35,-.25),('W',4.2,1.0,-1.35,-.25)]
    dz=[dormer(s,c,w,f0,b0,5.62,5.9,H,'shed',.16) for s,c,w,f0,b0 in D]
    for q_ in [ma,sh_,wg,ln,w1,n1]+[d[1] for d in dz]:q_.cheek=('wall_shingle',WL)
    Z=tile(R,[(f'd{i}',r,0,dict(bodies=[bd,ma,sh_])) for i,(r,bd) in enumerate(dz)]+[('main',(-1.72,6.3,-7.05,6.6),0,dict(bodies=[ma,sh_,wg,ln])),
              ('fam',(-5.3,-1.72,-2.38,2.64),0,dict(bodies=[fm])),('wing',(-5.95,7.95,-11.75,-7.05),0,dict(bodies=[wg,ln])),('garage',(-9.9,-3.55,6.8,12.87),0,dict(bodies=[ga])),
              ('link',(-3.55,5.06,6.55,9.8),0,dict(bodies=[w1,n1,ga]))],('eave',0,dict(open=True,bodies=[ma,wg,w1,n1,ga,fm,ln])))
    one=lambda x,a,c,w=.95,br=(2,3),**k:W(x,w,a,c,bars=br,frame=TR,depth=.1,sill=False,head=None,**k)
    dr=lambda x,z0,w=1.0,h=2.1,leaf=DR,glass=False,**k:door(x,z0,w,h,leaf,TR,glass,**dict(dict(sill=False,head=None,depth=.12),**k))
    LO=(1.2,2.6);UP=(3.85,5.1)
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];nn=nb['name'] if nb else None;o=[];ok=lambda t,q_=.7:q_<X(t)<L-q_
        pl=lambda t,a,c,w=.95,**k:[one(X(t),a,c,w,**k)] if ok(t,w/2+.16) else []
        if n[0]=='d' and n[1:].isdigit():
            i=int(n[1:])
            if s==D[i][0]:o=[one(L/2,4.25,5.3,.72,(2,3),dm=1)]
        elif n=='main':
            if s=='E':o=[w for t in (-4.6,-2.6,3.1,5.1) for w in pl(t,*LO,sh=1)]+([dr(X(.35),F,1.0,2.1,main=1)] if ok(.35) else [])
            if s=='W':
                o=[w for t in (-1.6,.3,2.2) for w in pl(t,*UP)]+pl(-4.7,*LO)+pl(4.6,*LO)
                if ok(5.6) and not lod:o+=[]
            if s in 'NS':o=[w for t in ((.95,3.75) if s=='N' else (.5,4.45)) for w in pl(t,4.75 if s=='N' else 4.9,5.72 if s=='N' else 5.6,.7 if s=='N' else .6,br=(2,1))]
        elif n=='fam':
            if s=='W':o=[one(X(t),F+.35,2.62,1.25,(0,0),row=1) for t in (-1.6,-.2)]+[W(X(1.55),1.75,F-.02,2.62,bars=(1,0),frame=TR,depth=.1,sill=False,head=None,row=1)]
            if s in 'NS':o=[one(X(t),F+.35,2.62,1.2,(0,0),row=1) for t in (-4.35,-2.85)]
        elif n=='wing':
            if s=='S':o=[w for t in (-4.2,-1.6,.8,3.4,6.1) for w in pl(t,*LO)]
            if s=='N':o=[w for t in (-4.4,-2.3) for w in pl(t,*LO)]
            if s in 'EW':o=[w for t in (-10.6,-8.3) for w in pl(t,*LO,sh=s=='E')]+[w for t in (-10.0,-8.9) for w in pl(t,3.45,4.55,.72,br=(2,3))]
        elif n=='garage':
            if s=='W':o=[one(X(t),1.15,2.2,.85) for t in (8.6,11.0)]
            if s=='E':o=[one(X(11.4),1.15,2.2,.85)] if ok(11.4) else []
            if s=='S':o=[dr(X(-8.6),.3,.9,2.05,leaf='#dcd9d0')]+pl(-6.6,1.15,2.2,.85)
        elif n=='link':
            if s=='E':o=pl(8.2,*LO,1.5,br=(4,3))
            if s=='N':o=[w for t in (1.1,3.6) for w in pl(t,*LO)]+([dr(X(-1.6),F-.1,.95,2.1,leaf=SH)] if ok(-1.6) else [])+pl(2.35,3.35,4.1,.6,br=(1,1))
            if s=='S':o=[dr(X(-2.65),F-.1,.9,2.05,leaf=SH)] if ok(-2.65,.55) else []
        def dress(f,L,o):
            if lod:return
            a,c=f.ends;a+=.012;c-=.012;K=[w for w in o if not w.get('gar')]
            crowned(f,[w for w in K if not w.get('main')],TR,'plain',.08 if not w_dm(o) else .055,.035);blinds(f,[w for w in K if w.get('sh')],SH,'panel',.09,.36)
            if n=='main' and s=='E':
                S_=wallshape(f,z0=F-.21,z1=2.84).intersection(box(a+.13,-9,c-.13,9));skin(f,o,S_,BRK,'brick',.03,.07);bx(f,a,c,0,.07,2.84,3.02,TR,'wood','')
            if n=='wing' and s in 'EW':belt(f,o,a,c,2.98,3.12,.03,TR,'wood')
            if rakes(f,0) and n in('main','wing','garage','link') and L>2 and not(n=='main' and s=='S'):verge(f,.3 if n!='link' else .28,TR,0,.17,'plain',up=.0)
            if n=='garage' and s in 'NS':p_=peak(f);louvre(f,p_[0],.6,p_[1]-1.1,p_[1]-.6)
            for w in o:
                if w.get('main'):
                    x0,x1=w['x0'],w['x1']
                    for x in (x0-.17,x1+.17):bx(f,x-.13,x+.13,0,.09,F-.03,w['z1']+.02,TR,'wood','b');bx(f,x-.07,x+.07,.09,.105,F+.25,w['z1']-.15,shade(TR,.95),'wood','b')
                    bx(f,x0-.34,x1+.34,0,.12,w['z1']+.02,w['z1']+.2,TR,'wood','b')
                    for i in range(2):
                        for j in range(3):q(f,x0+.14+i*(x1-x0-.2)/2,x0+.08+(i+1)*(x1-x0-.2)/2-.02,F+.15+j*.64,F+.68+j*.64,-.095,shade(DR,1.2) if j<2 else '#26313a','wood' if j<2 else 'glass')
                    lamp(f,x1+.62,F+1.75);lamp(f,x0-.62,F+1.75)
                elif w.get('door'):lamp(f,w['x1']+.35,w['z0']+1.7)
            if n[0]!='d':trimmed(f,L,o,TR,F-.22 if n!='garage' else .2,n!='fam' and L>.7)
            if n=='garage' and s=='N':
                lamp(f,X(-6.72),2.1)
                for t in (-8.25,-5.2):                                 # two sectional doors with a row of lights
                    x0,x1=X(t)-1.25,X(t)+1.25;bx(f,x0,x1,0,.02,.02,2.32,'#ece9e0','wood','b');bx(f,x0-.1,x0,0,.05,.02,2.32,TR,'wood','bdu');bx(f,x1,x1+.1,0,.05,.02,2.32,TR,'wood','bdu');bx(f,x0-.1,x1+.1,0,.055,2.32,2.44,TR,'wood','b')
                    for i in range(4):
                        q(f,x0,x1,.02+i*.57,.035+i*.57,.0225,'#a9a69e','wood')
                        for j in range(4):u_=x0+.06+j*.6;q(f,u_+.05,u_+.53,.12+i*.57,.5+i*.57,.0235,'#26313a' if i==3 else '#d6d3c9','glass' if i==3 else 'wood')
            if n=='main' and s=='E':spout(f,L-.25,None,TR)
            if n=='wing' and s=='S':meter(f,X(7.2),n=1);condenser(f,X(-2.9));spout(f,.3,None,TR);spout(f,L-.3,None,TR)
            if n=='wing' and s=='N' and ok(-5.3,.2):gas(f,X(-5.2))
            if n=='wing' and s=='W':bulkhead(f,X(-9.45),1.4,1.6)
        w_dm=lambda o:any(w.get('dm') for w in o)
        return dict(color=WL,slot='wall_shingle',ops=o,base=((F-.24 if n!='garage' else .18),'concrete',BS) if n[0]!='d' else None,extra=dress)
    B=stand(m,Z,lod,-.8,look,cope=TR,g=g)
    flight(m,(6.31,-.55),(6.31,1.25),F-.03,g(7.2,.35),color='#a5604c',slot='brick',rail=None if lod else IRON)
    flight(m,(-5.32,2.45),(-5.32,.65),F-.03,g(-6.2,1.5),color='#a9a49a',slot='concrete',rail=None);flight(m,(-1.0,9.82),(-2.2,9.82),F-.13,g(-1.6,10.6),color='#a9a49a',slot='concrete',rail=None)
    flight(m,(-3.2,6.53),(-2.1,6.53),F-.13,g(-2.6,5.8),color='#a9a49a',slot='concrete',rail=None)
    chim(m,2.5,-.6,6.3,8.65,.95,.7,lod,BRK,'corbel')
    if not lod:vents(m,B,((.9,-4.6),(3.6,2.4),(-3.6,-9.0)),.4)
draw.angle=A
build=turned(draw)
