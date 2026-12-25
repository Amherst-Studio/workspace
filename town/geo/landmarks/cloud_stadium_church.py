"""Large church of 2006 with steep crossed roofs and a square lantern, Hadley (ma-113529_903191).

READ: the record says church, 2006. Its place fits the Methodist church on North Maple Street, built about 2006 and in use (read on public
 pages); no page read describes the building, so the name is not certain.
MEASURED (2015 public laser scan): two crossed roofs as steep as 45 degrees, ridges 15.4 m; square lantern over the crossing, a ledge at
 16.4 m, eaves 20.6 m, point 23.9 m; lower roofs round them - ends 8.8 m, sides of the east arm 6.7 to 5.0 m, aisles 4.5 to 3.4 m, their
 slope easing near the edge; west wing, ridge 8.85 m, eaves 3.4 m; flat strip 3.4 m along its south side; the ground.
MEASURED (record): the outline, which is the edge of the roofs; the walls stand 0.35 m behind it.
INFERRED: the lantern has windows, because it stands over the crossing; clerestory windows between the upper and the lower roofs.
INVENTED: clapboards and stone foot, colours, all windows and doors, which side the entrances are on, canopies, lamps, meters, roof units. No signs,
 names or crosses.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_stadium_common import *

NAME='cloud_stadium_church';IDS=['ma-113529_903191'];A=2.89
SEAT={'ma-113529_903191':0.}
WL='#c4bca6';TR='#dedacd';RF='#5a5e60';ST='#969082';DR='#5d4636';FL='#77766f'
F=.14
def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,0.)
    K=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.28);c=.5;v0=1.25
    nave=Body((-5.95,6.95,-13.75,16.25),[W_(c,15.4,.98),E_(c,15.4,.98)],**K);arm=Body((-8.45,26.53,-5.4,7.45),[S_(v0,15.45,.98),N_(v0,15.45,.98)],**K)
    O=[(-7.88,-20.28),(10.02,-20.28),(10.02,-10.52),(9.69,-10.52),(9.69,20.71),(-8.23,20.71),(-8.23,-7.62),(-7.88,-7.62)]
    eg=Body(O,[W_(c,8.82,.71),E_(c,8.82,.71)],**K);ea=Body(O,[W_(-7.5,3.72,.35),E_(7.5,4.08,.355)],**K)
    sn=Body((6.2,26.53,6.8,13.01),[(0,-.34,6.74+.34*8)],**K);ss=Body((6.2,26.53,-10.52,-4.7),[(0,.33,6.5+.33*6)],**K)
    wg=Body((-26.89,-7.8,-7.62,9.9),[S_(1.2,8.85,.74),N_(1.2,8.85,.74)],**K);wo=Body((-26.89,-7.8,-7.62,9.9),[S_(-6.,4.07,.27),N_(8.,4.12,.4)],**K)
    strip=Body((-31.05,-7.5,-12.13,-7.3),[(0,0,3.42)],slot='roof_membrane',color=FL,trim=TR,thick=.32);cap=pyramid(.73,1.08,3.42,0,20.6,.95,**K)
    low=[eg,ea];e=.35
    Z=tile(R,[('lantern',(-2.12,3.58,-1.77,3.93),0,dict(bodies=[cap])),('nave',(-5.6,6.6,-13.4,15.9),0,dict(bodies=[nave,arm])),('arm',(-8.1,26.18,-5.05,7.1),0,dict(bodies=[arm,nave])),
              ('side',(6.6,26.18,7.1,12.66),0,dict(bodies=[sn]+low)),('side',(6.6,26.18,-10.17,-5.05),0,dict(bodies=[ss]+low)),
              ('west',(-26.54,-8.1,-7.27,9.55),0,dict(bodies=[wg,wo])),('strip',(-30.7,-7.53,-11.78,-7.27),0,dict(bodies=[strip])),
              ('end',(-7.88,9.34,15.9,20.36),0,dict(bodies=low)),('end',(-7.53,9.67,-19.93,-13.4),0,dict(bodies=low)),
              ('aisle',(-7.88,-5.6,7.1,15.9),0,dict(bodies=low)),('aisle',(-7.53,-5.6,-13.4,-5.05),0,dict(bodies=low)),('aisle',(6.6,9.34,12.66,15.9),0,dict(bodies=low)),('aisle',(6.6,9.67,-13.4,-10.17),0,dict(bodies=low))],
           ('eave',0,dict(open=True,bodies=[nave,arm,sn,ss,wg,wo,strip,cap]+low)))
    win=lambda x,z0=.95,w=1.1,h=1.55:shop(x,w,z0,z0+h,1,1,TR)
    two=lambda x,w=1.9,h=2.3:W(x,w,F,F+h,door=True,frame=TR,leaf=DR,depth=.2,sill=False,head=None)
    def gable_win(x,z0,half,ridge,n,w=1.15,sl=.98):                  # tall panes that follow the slope of the roof
        return [shop(x+t,w,z0,ridge-sl*(abs(t)+w/2)-.75,0,3 if ridge-z0>5 else 2,TR) for t in [(i-(n-1)/2)*half for i in range(n)]]
    def look(z,nb,L,s,p0,p1):
        n=z['name'];nn=nb['name'] if nb else None;X=along(s,p0);o=[];out=nn in(None,'eave')
        if n=='lantern':o=[shop(L/2+t,1.45,16.75,19.95,1,2,TR) for t in (-1.72,0,1.72)]
        elif n=='nave':
            if s in 'NS' and L>8:o=gable_win(X(c),9.25,1.42,15.4,5)
            elif s in 'WE' and L>2:o=[win(x,5.35 if nn=='aisle' else 7.35,1.05,2.5 if nn=='aisle' else 1.25) for x in row(.3,L-.3,1.95)]
        elif n=='arm':
            if s=='E' and L>8:o=gable_win(X(v0),4.05,1.5,15.45,7,1.2)+[two(X(v0))]+[win(X(v0)+t,F+.5,1.2,2.4) for t in (-4.4,-2.7,2.7,4.4)]
            elif s=='W' and L>8:o=gable_win(X(v0),9.35,1.5,15.45,5,1.15)
            elif s in 'NS' and L>8:o=[win(X(u),7.3,1.1,1.35) for u in (8.4,10.5,12.6,14.7,16.8,18.9,21.,23.1,25.)]
        elif n=='side' and out:
            if s in 'NS':o=[win(X(u),.95,1.15,2.5) for u in (11.6,14.1,16.6,19.1,21.6,24.1)]+([door(X(10.2),F,1.0,2.15,DR,TR)] if s=='S' and L>16 else [])
            elif L>3:o=[win(L*.3,.95,1.15,2.5),win(L*.7,.95,1.15,2.5)]
        elif n=='end' and out:
            if s in 'NS' and L>8:o=[two(X(c))]+[win(X(c)+t,F,1.0,2.3) for t in (-1.65,1.65)]+[win(X(c)+t,.95,1.1,1.6) for t in (-6.2,-4.2,4.2,6.2)]+gable_win(X(c),4.15,1.35,8.82,3,1.1,.71)
            elif L>3:o=[win(x) for x in row(.4,L-.4,2.1)]
        elif n=='aisle' and out:
            if L>6:o=[win(x) for x in row(.5,L-.5,2.3)]
            elif L>2:o=[win(L/2)]
        elif n=='west' and out:
            if s=='N':o=[win(X(u)) for u in (-24.7,-22.4,-20.1,-15.5,-13.2,-10.9)]+[door(X(-17.8),F,1.0,2.15,DR,TR)]
            elif s=='W' and L>8:o=[win(X(v)) for v in (-5.6,-3.2,5.6,8.0)]+[two(X(1.2))]+[win(X(1.2)+t,F,.9,2.3) for t in (-1.6,1.6)]+[win(X(1.2)+t,4.4,1.05,1.9) for t in (-1.35,0,1.35)]
        elif n=='strip' and out:
            if s=='S':o=[win(X(u),.95,1.25,1.5) for u in (-29.2,-26.7,-24.2,-21.7,-16.7,-14.2,-11.7,-9.3)]+[two(X(-19.2),1.8,2.2)]
            elif s=='W':o=[win(X(v),.95,1.25,1.5) for v in (-10.6,-8.5)]
            elif L>2:o=[door(L/2,F,1.0,2.15,DR,TR)]
        o=[v for v in o if v['x0']>.18 and v['x1']<L-.18]
        def dress(f,L,o):
            if lod:return
            for v in o:
                if n!='lantern' and v['x1']-v['x0']<1.4 and not(v['z0']>4 and n in('nave','arm') and s in 'NSWE' and v['z1']-v['z0']>2.6):
                    bx(f,v['x0']-.1,v['x0']-.004,0,.035,v['z0'],v['z1'],TR,'wood','bdu');bx(f,v['x1']+.004,v['x1']+.1,0,.035,v['z0'],v['z1'],TR,'wood','bdu');bx(f,v['x0']-.12,v['x1']+.12,0,.05,v['z1']+.004,v['z1']+.13,TR,'wood','b')
                if v.get('door') and v['x1']-v['x0']>1.6:            # small flat canopy on two posts
                    x=(v['x0']+v['x1'])/2;zt=v['z1']+.22;bx(f,x-1.75,x+1.75,0,1.9,zt,zt+.24,TR,'wood','b');bx(f,x-1.8,x+1.8,0,2.3,-.7,F-.02,ST,'concrete','bd')
                    for t in (-1.5,1.5):bx(f,x+t-.08,x+t+.08,1.62,1.78,F-.02,zt,TR,'wood','bdu')
                elif v.get('door'):pack(f,(v['x0']+v['x1'])/2,v['z1']+.38)
            if L>.6:boards(f,L,o,TR,.62)
            if n=='lantern':
                bx(f,*((-.3,L+.3) if s in 'NS' else (.002,L-.002)),0,.3,16.28,16.46,TR,'wood','');bx(f,*((-.05,L+.05) if s in 'NS' else (.002,L-.002)),0,.06,20.02,20.3,TR,'wood','b')
                for x in (.13,L/2-.86,L/2+.86,L-.13):bx(f,x-.11,x+.11,0,.07,16.47,20.01,TR,'wood','bdu')
            if n in('nave','arm') and s in 'NSEW' and L>8 and (n,s) not in(('nave','W'),('nave','E')) and not(n=='arm' and s in 'NS'):
                zb=min([v['z0'] for v in o if v['z0']>3.5] or [9.3]);band(f,[],zb-.24,zb-.06,TR,.07,'wood',*((.4,L-.4) if n=='nave' or s=='W' else ()))
            if n=='west' and s=='N':condenser(f,X(-19.));condenser(f,X(-12.05));meter(f,X(-9.6),n=2)
            if n=='strip' and s=='S':gas(f,X(-15.45))
            if s in 'NS' and out and n in('west','side') and L>10:
                for x in (.3,L-.3):spout(f,x)
        return dict(color=WL,slot='clapboard',ops=o,base=(.48,'stone',ST),extra=dress)
    B=stand(m,Z,lod,-1.2,look,cope=TR,g=g)
    if lod:return
    for u,v in ((-24.,-9.5),(-15.,-9.6)):unit(m,u,v,3.42,2.2,1.5,1.15)
    vents(m,B,((-20.,4.5),(-14.,-3.),(4.,18.5),(18.,9.5)))
draw.angle=A
build=turned(draw)
