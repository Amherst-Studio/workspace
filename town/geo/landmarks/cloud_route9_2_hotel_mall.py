"""Three-storey hotel by Hampshire Mall, Route 9, Hadley, the Courtyard (ma-114338_901842): a long flat-topped building with a
sloped roof edge all round, two wings to the south, raised blocks at both ends and in the middle, two corner towers and a drive-in canopy.
Every main feature with its source: records/facts/route9-courtyard.json. In short:

READ (hotel listings): 96 rooms on three floors, an indoor pool and a restaurant; still a hotel in 2026.
MEASURED (2015 public laser scan): roof 11.0 m with sloped edges down to 9.8 m; end blocks 13.05 m; middle block 14.5 m with five dormers
 4.2 m apart; corner towers with a point at 15.5 m over a lower skirt at 11.4 to 12.7 m; the front porch 3.2 m, the low back 3.65 m;
 the canopy, 4.8 m at the edge and 6.0 m at the ridge; white rails on the middle block (15.6), the end blocks (14.2), the porch (4.2)
 and the low back (4.6); chimneys 17.4 m and 15.6 m; the side porch at the east end; the brick garden walls, 1.9 m, the pergola, 2.7 m.
MEASURED (record): the outline, built 2007, three storeys. The outline sits about a metre east of the scan at the east end; walls
 follow the scan there and stay inside the outline.
SEEN (pictures of a hotel listing: the north front from the north-east, the north-east corner, the terrace; looked at, not copied):
 white clapboard on the long front and on the towers over a brick ground floor; red brick on the middle and end blocks; dark shingles,
 white dormers and lanterns, brick chimneys, white windows with grey room units under them, black shutters on the white walls, pale
 lintels on the brick; the open front porch on white posts; the canopy with a white pediment on clusters of round columns with brick
 feet; the sign on the north-east tower; the east porch; brick walls with stone caps and lanterns and black iron fence at the terrace.
SEEN (state aerials 2021 and 2025): the pale terrace, the pergola, the rails, the places of the chimneys.
INFERRED: west side like the east; walls and windows of the back and of the wings; what lies behind the front porch; pool and
 restaurant in the low back part.
INVENTED: side and service doors, roof units, lamps, vents. The gazebo on the lawn stands too far out to belong to this model.
"""
import os,random,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_route9_2_common import *
from letters import sign as letters

NAME='cloud_route9_2_hotel_mall';IDS=['ma-114338_901842'];A=13.37
SEAT={'ma-114338_901842':-.22}   # the model keeps the heights of the scan; the game ground here is that much lower
WHT='#d9d8d1';BRK='#996a5c';LIN='#c9bfa8';TR='#e0dfd8';RF='#46474a';FR='#dfdfda';SHT='#2b2d2f';GLS='#3d4a50';LF='#d5d4cd';IRN='#26282a';PAV='#c3b59b'
TW=dict(nes=31.3,nws=-35.1);FL=(.18,3.42,6.46);MG=(-13.2,-9.0,-4.9,-.9,3.1);EG=(-8.9,-4.7,-.5);HB=3.3   # HB: top of the brick ground floor
FRONT=(23.9,19.7,15.5,11.3,7.1,-17.4,-21.0,-24.8,-28.9)                      # windows along the white front

def rail(m,a,b,z,h=.85,step=.24,post=2.4,ends=(1,1)):
    """White rail with flat balusters and a post every few metres."""
    L=math.dist(a,b);t=Mesh();c=TR
    if L<.4:return
    t.box(0,L,-.035,.035,z+h-.08,z+h,'wood',c,'lr');t.box(0,L,-.025,.025,z+.08,z+.14,'wood',c,'lr')
    k=max(1,round(L/post));n=max(1,round(L/k/step))
    for i in range(k+1):
        x=L*i/k
        if (i>0 or ends[0]) and (i<k or ends[1]):t.box(x-.07,x+.07,-.07,.07,z,z+h+.08,'wood',c,'d')
        if i<k:
            for j in range(1,n):
                y=x+L/k*j/n
                for s in (1,-1):P=[(y-.022,-.004*s,z+.14),(y+.022,-.004*s,z+.14),(y+.022,-.004*s,z+h-.08),(y-.022,-.004*s,z+h-.08)];t.poly(P if s>0 else P[::-1],'wood',c)
    m.add(t,at=(a[0],a[1],0),yaw=math.atan2(b[1]-a[1],b[0]-a[0]))
def dormer(m,p0,p1,rise,eave,lod,w=1.55,h=.95):
    """White gabled dormer on a roof slope; p0->p1 is the wall line below it, eave the roof height there."""
    def fn(f,L):
        c=L/2;a,b=c-w/2,c+w/2;d=-.12;zb=eave-.12*rise*-1+.0;zt=zb+h;zr=zt+.55;back=lambda z:-(z-eave)/rise
        f.poly([(a,-d,zb),(b,-d,zb),(b,-d,zt),(c,-d,zr),(a,-d,zt)],'wood',WHT)
        for x,s in ((a,-1),(b,1)):
            P=[(x,-d,zb),(x,-d,zt),(x,-back(zt),zt)];f.poly(P if s<0 else P[::-1],'wood',shade(WHT,.95))
            o=.16;y=x+s*o;ze=zt-o*(zr-zt)/(w/2);e=d+.14;u=.05
            P=[(y,-e,ze+u),(c,-e,zr+u),(c,-back(zr+u),zr+u),(y,-back(ze+u),ze+u)];f.poly(P if s<0 else P[::-1],'roof_asphalt',RF)
            if not lod:P=[(y,-e,ze-.1),(c,-e,zr-.1),(c,-e,zr+u),(y,-e,ze+u)];f.poly(P if s<0 else P[::-1],'wood',TR)
        if lod:q(f,c-.36,c+.36,zb+.14,zt-.04,d+.02,GLS,'glass');return
        q(f,c-.44,c+.44,zb+.06,zt+.04,d+.02,TR,'wood');q(f,c-.36,c+.36,zb+.14,zt-.04,d+.032,GLS,'glass')
        q(f,c-.02,c+.02,zb+.14,zt-.04,d+.045,TR,'wood');q(f,c-.36,c+.36,(zb+zt)/2+.03,(zb+zt)/2+.08,d+.05,TR,'wood')
    face(m,p0,p1,fn)
def chimney(m,u,v,w,d,z0,z1,lod):
    stack(m,u,v,z0,z1,w,d,lod,color='#93604f',pots=0)

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,-.22);H=dict(slot='roof_asphalt',color=RF,trim=TR)
    F=dict(cap=11.02,over=.4,thick=.3,**H)
    roof=[hipped(-40.9,35.05,-7.55,11.05,10.15,.75,sides='WSN',**F),hipped(-22.9,26.2,0,12.05,10.15,.75,sides='WN',**F),hipped(30,38.5,-7.55,5.45,10.15,.75,sides='ESN',**F),
          hipped(-40.0,-22.95,-18.1,-5,10.15,.75,sides='WES',**F),hipped(-29.95,-22.95,-19.35,-5,10.15,.75,sides='WES',**F),
          hipped(20.1,37.4,-18.15,-5,10.15,.75,sides='WES',**F),hipped(20.1,29.2,-19.5,-5,10.15,.75,sides='WES',**F)]
    k=dict(cap=13.05,over=.4,thick=.3,**H)
    wb=[hipped(-41.7,-33.7,-11.0,1.5,12.05,1.2,**k)];eb=[hipped(29.8,39.1,-11.0,1.5,12.05,1.2,**k)]
    mid=[hipped(-15.2,5.0,3.4,13.0,12.25,1.5,cap=14.5,over=.33,thick=.3,**H)]
    sk=dict(cap=12.75,over=.5,thick=.3,**H)
    nws=hipped(-38.6,-31.6,5.6,12.1,11.9,.95,**sk);nes=hipped(27.3,35.3,5.3,11.75,11.9,.95,**sk)
    nw=pyramid(-35.35,8.7,2.4,0,14.3,.5,thick=.25,**H);ne=pyramid(31.75,8.4,2.4,0,14.45,.5,thick=.25,**H)
    can=[Body((-3.6,6.4,15.95,26.5),[(0,0,4.82)],thick=.55,**H),Body((-1.42,4.42,15.95,26.5),[W_(1.5,6.03,.42),E_(1.5,6.03,.42)],thick=.3,**H)]
    porch=[Body((-23.1,30.75,10.5,15.92),[(0,0,3.32)],slot='roof_membrane',color='#8a8883',trim=TR,thick=.6)]
    main=[(-40.0,-18.1),(-29.95,-18.1),(-29.95,-19.35),(-22.95,-19.35),(-22.95,-7.55),(20.1,-7.55),(20.1,-19.5),(29.2,-19.5),(29.2,-18.15),(37.4,-18.15),(37.4,-11.0),(38.5,-11.0),
          (38.5,5.45),(27.3,5.45),(27.3,10.6),(26.0,10.6),(26.0,12.05),(-22.9,12.05),(-22.9,11.05),(-40.9,11.05),(-40.9,-11.0),(-40.0,-11.0)]
    Z=tile(R,[('nw',(-37.35,-33.35,6.7,10.7),0,dict(bodies=[nw])),('ne',(29.75,33.75,6.4,10.4),0,dict(bodies=[ne])),('nws',(-39,-31.6,5.6,12.1),0,dict(bodies=[nws])),('nes',(27.3,35.3,5.3,11.75),0,dict(bodies=[nes])),
              ('wb',(-41.7,-33.7,-11.0,1.5),0,dict(bodies=wb)),('eb',(29.8,39.1,-11.0,1.5),0,dict(bodies=eb)),('mid',(-15.2,5.0,3.4,13.0),0,dict(bodies=mid)),('main',main,0,dict(bodies=roof)),
              ('south',[(-13.05,-15.2),(18.5,-15.2),(18.5,-10.72),(20.12,-10.72),(20.12,-7.0),(-13.05,-7.0)],3.6,dict(par=.2)),('north',(-22.95,30.6,11.0,15.75),0,dict(open=True,bodies=porch))],('eave',0,dict(open=True,bodies=roof+porch+can)))
    HOTEL=('main','wb','eb','nws','nes','mid')
    def look(z,nb,L,s,p0,p1):
        n=z['name'];nn=nb['name'] if nb else None;X=along(s,p0);o=[];out=nn in(None,'eave','north');strip=nn=='south';brick=n in('mid','eb','wb')
        room=lambda x,f,ac=True:shop(x,1.75,f+.8,f+2.4,3,1,FR,ac=ac,glass=GLS)
        small=lambda x,z0:shop(x,.85,z0,z0+.9,1,1,FR,glass=GLS)
        big=lambda x,w=2.3,v=2,h=1:shop(x,w,FL[0]+.35,2.6,v,h,FR,glass=GLS)
        dr=lambda x,w=1.0,glass=False,**k:door(x,FL[0],w,2.15,LF,FR,glass,**k)
        inside=lambda us:[x for x in map(X,us) if 1.0<x<L-1.0]
        if n in('nw','ne'):return dict(color=WHT,slot='wood',ops=[shop(L/2+t,.85,12.98,13.86,1,1,FR,glass='#5f7177') for t in (-1.1,0,1.1)] if L>3 else [],extra=lambda f,L,o:None if lod else [bx(f,x0,x1,0,.03,12.7,14.1,TR,'wood','bdu') for x0,x1 in ((.002,.2),(L-.2,L-.002))])
        if n=='mid' and s=='N' and out:
            o=[room(x,f) for x in inside(MG) for f in FL[1:]];c=X(1.6)
            if .5<c<L-.5:o+=[W(c,2.2,FL[0],2.6,door=True,frame=FR,leaf='#4c4a47',depth=.25,sill=False,head=None)]+[shop(c+t,1.1,FL[0]+.06,2.6,0,1,FR,glass=GLS) for t in (-1.85,1.85)]
            o+=[big(x,2.6) for x in inside((-13.0,-9.4,-5.8,-2.2))]
        elif n=='main' and s=='N' and out and L>5:
            o=[room(x,f) for x in inside(FRONT) for f in FL[1:]]+[big(x,2.6,3) for x in inside((6.9,10.2,13.5))]
            o+=[big(x,1.7,1) for x in inside((-17.6,-26.5))]+[dr(x,1.05) for x in inside((17.2,-20.8))]+[W(x,2.6,FL[0],2.55,door=True,solid=True,frame=FR,leaf='#d0cfc8',depth=.1,sill=False,head=None) for x in inside((20.6,24.6))]
        elif n in('nws','nes') and s=='N':o=[small(X(TW[n]+t),h) for t in (-2.35,0,2.35) for h in ((5.95,) if n=='nes' else (5.95,9.15)) if .5<X(TW[n]+t)<L-.5]
        elif n in HOTEL and (out or strip) and L>1.9:
            tower=n in('nws','nes');k=max(1,round(L/(3.9 if not tower else 6)));B=inside(EG) if n in('eb','wb') and L>9 else bays(L,k,.3) if L>3 else [L/2]
            near=n=='main' and s in 'EW' and p0[1]>1 and p1[1]>1                 # white pieces beside the towers: no windows on the ground floor
            for i,x in enumerate(B):
                for j,f in enumerate(FL):
                    if j==0 and (strip or tower or near):continue
                    if j==0 and out and (n=='main' and L>10 and i==k//2 or n in('eb','wb') and L>9 and abs(x-X(-.5))<.1):o.append(dr(x,1.1,n!='main'));continue
                    o.append(room(x,f) if L>2.6 else shop(x,1.1,f+.8,f+2.4,1,1,FR,glass=GLS))
        elif n=='south' and out:
            if s=='S':
                if L>10:o=[big(x,2.4,3) for x in bays(L,4,.3)]
                elif L>7:o=[big(x,2.0,1) for x in (1.7,L-1.7)]+[W(L/2,1.9,FL[0],2.55,door=True,frame=FR,leaf='#d5d4cd',glass=GLS,depth=.16,sill=False,head=None)]
                else:o=[big(x,1.5,1) for x in bays(L,max(1,round(L/2.8)),.15)] if L>2.4 else []
            elif L>2.4:o=[big(x,1.7,1) for x in bays(L,max(1,round(L/2.8)),.15)]
        o=[v for v in o if v['x0']>.15 and v['x1']<L-.15]
        def dress(f,L,o):
            if lod or n not in HOTEL+('south',):return
            if out:
                for v in o:
                    if v.get('door') and v['x1']-v['x0']<1.5:
                        if n!='south':pack(f,v['x1']+.42,2.35)
                        if nn=='eave':stoop(f,v)
            if brick:
                ptac(f,o,'#d3d0c7')
                for v in o:
                    if v['z1']>3.2 or v.get('ac'):bx(f,v['x0']-.14,v['x1']+.14,0,.03,v['z1']+.003,v['z1']+.27,LIN,'stone','b')
                if out or strip:band(f,o,at(f.top,L/2)-.42,at(f.top,L/2)-.06,TR,.07,'wood')
            else:
                ptac(f,o,'#b7b5ad')
                for v in o:
                    if v.get('ac'):
                        for x in (v['x0']-.5,v['x1']+.06):
                            if x>f.ends[0]+.01 and x+.44<f.ends[1]-.01:bx(f,x,x+.44,0,.045,v['z0'],v['z1'],SHT,'wood','bu')
                if (out or strip) and n!='south' and L>.5:
                    a,e=f.ends;zt=at(f.top,L/2)-.05;zb=max(at(f.low,L/2),HB+.17 if n in('nws','nes') else .1)
                    for x0,x1,e_,sm in ((a+.002,a+.16,a<.05,f.seam[0]),(e-.16,e-.002,L-e<.05,f.seam[1])):
                        if e_ and not sm and L>1.2 and zt>zb+1:bx(f,x0,x1,0,.03,zb,zt-.3,TR,'wood','bdu')
                    band(f,o,zt-.3,zt,TR,.05,'wood')
                if n in('nws','nes') and out and L>.5:band(f,o,HB-.02,HB+.16,TR,.06,'wood')
            r=random.Random(int(L*100)+int(p0[0]*10));foot=(BRK,'brick') if brick or n in('nws','nes') else (WHT,CLAP);wl=(BRK,'brick') if brick else (WHT,CLAP)
            for v in o:                                      # rain marks under the room units
                if v.get('ac') and v['z0']>3 and v['z0']-.55>at(f.low,v['x0'])+1.3 and r.random()<.6:
                    for t in (.12,.35+r.random()*.3,1.3):x=v['x0']+.35+t*.8;w=.05+r.random()*.07;q(f,x,x+w,v['z0']-.8-r.random()*.45,v['z0']-.53,.014,shade(wl[0],.95),wl[1])
            if out and L>.6:                                 # splashed foot of the wall
                for x0,x1 in free(f,o,f.ends[0]+.17,f.ends[1]-.17,-.6,.42):
                    k=max(1,round((x1-x0)/2.5));X_=[x0+(x1-x0)*i/k for i in range(k+1)]
                    for a,e in zip(X_,X_[1:]):za,ze=f.g(a)+.24+.1*math.sin(a*2.1),f.g(e)+.24+.1*math.sin(e*2.1);f.poly([(a,-.014,f.g(a)-.3),(e,-.014,f.g(e)-.3),(e,-.014,ze),(a,-.014,za)],foot[1],shade(foot[0],.93))
            if n=='main' and out and L>12:
                for x in (.6,L-.6):spout(f,x,9.75,TR)
            if n=='south' and out:band(f,o,2.95,3.3,TR,.06,'wood')
            if n=='mid' and s=='N':
                for t in (-3.0,3.0):
                    if .3<X(1.6)+t<L-.3:lamp(f,X(1.6)+t,2.05)
            if n=='nes' and s=='N':
                for x in [x for x in (X(TW[n]+t) for t in (-1.95,-.65,.65,1.95)) if .1<x<L-.1]:f.tube((x,0,10.72),(x,-.5,10.78),.025,n=5,slot='metal',color=TR,caps=False);f.tube((x,-.5,10.5),(x,-.5,10.8),.16,.05,8,'metal',TR)
        return dict(color=BRK if brick else WHT,slot='brick' if brick else CLAP,ops=o,base=(HB,'brick',BRK) if n in('nws','nes') else None,extra=dress)
    B=stand(m,Z,lod,-1.3,look,cope=TR,g=g)
    yn=max(v for u,v in R if u>30.7 and v<13)               # the sign on the north-east tower
    yn=min(yn,11.75)
    def name(f,L):
        letters(f,'COURTYARD',L/2,-.01,8.95,1.0,0,.1,'paint','#1f6a45','serif',lod);letters(f,'Marriott',L/2+.4,-.01,8.05,.62,0,.08,'paint','#a3282c','serif',lod)
    face(m,(35.3,yn),(27.3,yn),name)
    # dormers, chimneys, rails on the roofs
    for u in MG:dormer(m,(u+1.5,13.0),(u-1.5,13.0),1.5,12.25,lod)
    for v in EG:dormer(m,(39.1,v-1.5),(39.1,v+1.5),1.2,12.05,lod);dormer(m,(-41.7,v+1.5),(-41.7,v-1.5),1.2,12.05,lod)
    for u,v,w,d,z0,z1 in ((-12.15,8.3,1.4,2.3,14.4,17.4),(2.2,8.4,1.4,2.3,14.4,17.4),(33.85,-.95,1.5,1.5,12.95,15.55),(34.0,-8.9,1.5,1.5,12.95,15.6)):chimney(m,u,v,w,d,z0,z1,lod)
    # canopy: ceiling, pediment, clusters of round columns on brick feet
    m.poly([(-1.42,26.5,4.27),(4.42,26.5,4.27),(4.42,15.95,4.27),(-1.42,15.95,4.27)],'wood',shade(TR,.9))
    for y,s in ((26.4,1),(16.05,-1)):P=[(4.42,y,4.27),(-1.42,y,4.27),(-1.42,y,4.8),(1.5,y,5.9),(4.42,y,4.8)];m.poly(P if s>0 else P[::-1],'wood',WHT)
    m.box(-1.42,4.42,26.4,26.5,4.66,4.82,'wood',TR,'lr')
    for u,s in ((-2.8,-1),(5.6,1)):
        for v,t in ((17.3,-1),(25.5,1)):
            z=g(u,v);m.box(u-.68,u+.68,v-.68,v+.68,z-.6,1.12,'brick',BRK,'du')
            if lod:m.box(u-.4,u+.4,v-.4,v+.4,1.12,4.27,'wood',TR,'du');continue
            m.box(u-.75,u+.75,v-.75,v+.75,1.12,1.24,'concrete',LIN,'')
            for a,c in ((s*.36,t*.36),(-s*.36,t*.36),(s*.36,-t*.36)):
                m.tube((u+a,v+c,1.24),(u+a,v+c,1.36),.3,n=10,slot='wood',color=TR);m.tube((u+a,v+c,1.36),(u+a,v+c,4.1),.24,.2,12,'wood',TR,caps=False);m.tube((u+a,v+c,4.1),(u+a,v+c,4.268),.29,n=10,slot='wood',color=TR)
    # front porch posts and rail
    U=[-22.7+3.2*i for i in range(7)]+[8.2+3.7*i for i in range(7)]
    if lod:
        for u in U[::2]:m.box(u-.14,u+.14,15.3,15.58,-.5,2.74,'wood',TR,'du')
    else:
        posts(m,[(u,15.45) for u in U if u<-3.9 or u>7],-.5,2.73,.14,TR)
        rail(m,(30.45,15.62),(6.6,15.62),3.33);rail(m,(-3.8,15.62),(-22.85,15.62),3.33);rail(m,(30.45,12.4),(30.45,15.62),3.33,ends=(1,0));rail(m,(-22.85,15.62),(-22.85,12.4),3.33,ends=(0,1))
        for a,c in (((3.35,5.1),(3.35,11.4)),((3.35,11.4),(-13.55,11.4)),((-13.55,11.4),(-13.55,5.1))):rail(m,a,c,14.5,1.05,.3,2.8,(1,0))
        for a,c in (((30.3,-9.8),(37.5,-9.8)),((37.5,-9.8),(37.5,.05)),((37.5,.05),(30.3,.05)),((-35.2,.25),(-40.85,.25)),((-40.85,.25),(-40.85,-9.6)),((-40.85,-9.6),(-35.2,-9.6))):rail(m,a,c,13.05,1.1,.3,2.8,(1,0))
    # small porch with a balcony at the east door
    z=2.9
    m.box(39.1,41.6,-1.75,1.55,z,3.5 if lod else 3.34,'wood',TR,'l' if lod else 'lu')
    for v in (-1.4,1.2):
        m.box(41.0,41.55,v-.28,v+.28,-.8,.95,'brick',BRK,'du')
        if lod:m.box(41.1,41.45,v-.17,v+.17,.95,z,'wood',TR,'du');continue
        m.box(40.95,41.6,v-.33,v+.33,.95,1.05,'concrete',LIN,'');m.tube((41.28,v,1.05),(41.28,v,2.76),.19,.16,12,'wood',TR,caps=False);m.tube((41.28,v,2.76),(41.28,v,z),.24,n=10,slot='wood',color=TR);m.tube((41.28,v,1.05),(41.28,v,1.17),.25,n=10,slot='wood',color=TR)
    if not lod:
        m.box(39.1,41.7,-1.85,1.65,3.34,3.5,'wood',TR,'l');rail(m,(39.25,-1.6),(41.45,-1.6),3.5,post=2.2,ends=(1,0));rail(m,(41.45,-1.6),(41.45,1.4),3.5,post=1.5);rail(m,(41.45,1.4),(39.25,1.4),3.5,post=2.2,ends=(0,1))
        m.box(39.1,41.7,-1.85,1.65,-.6,.12,'concrete',PAD,'dl')
    # terrace at the back: paving, brick walls with stone caps, iron fence and gates between them, pergola
    S0=Polygon([(-13.6,-21.98),(19.85,-21.98),(19.85,-10.7),(-13.6,-10.7)]).difference(Polygon(R).buffer(.02,join_style=2))
    for p in parts(S0):flat(m,p,.1,'concrete',PAV)
    WL=[(-23.7,-21.3),(-17.4,-12.3),(-8.5,-3.5),(.1,5.0),(8.8,13.7),(17.5,20.3)]
    for a,c in WL:
        m.box(a,c,-22.42,-22.0,-.9,1.76,'brick',BRK,'du');m.box(a-.06,c+.06,-22.48,-21.94,1.76,1.9,'concrete',LIN,'')
    for u in (20.08,-23.5):m.box(u-.21,u+.21,-22.0,-19.9,-.9,1.76,'brick',BRK,'duf');m.box(u-.27,u+.27,-21.94,-19.86,1.76,1.9,'concrete',LIN,'f')
    if lod:
        m.box(-21.0,-17.2,-18.3,-10.4,2.55,2.7,'wood',TR,'');return
    for i,((_,a),(c,_)) in enumerate(zip(WL,WL[1:])):
        gate=i in(1,3);L=c-a
        for z in (.22,1.42):m.box(a,c,-22.235,-22.185,z,z+.05,'metal',IRN,'lr')
        for j in range(1,int(L/.15)):
            x=a+j*.15
            for s in (1,-1):y=-22.21-.004*s;P=[(x-.011,y,-.1),(x+.011,y,-.1),(x+.011,y,1.55),(x-.011,y,1.55)];m.poly(P if s>0 else P[::-1],'metal',IRN)
        for x in ((a+L/2-.75,a+L/2+.75) if gate else (a+L/2,)):m.box(x-.04,x+.04,-22.25,-22.17,-.5,1.72,'metal',IRN,'d')
        if gate:
            for x in (a-.3,c+.3):m.box(x-.05,x+.05,-22.26,-22.16,1.9,2.0,'metal',IRN,'d');m.box(x-.13,x+.13,-22.34,-22.08,2.0,2.3,'lit_glass','#e6dcb8','d');m.box(x-.17,x+.17,-22.38,-22.04,2.3,2.38,'metal',IRN,'')
    for u in (-20.8,-17.4):
        for v in (-18.0,-14.35,-10.7):m.box(u-.08,u+.08,v-.08,v+.08,-.4,2.4,'wood',TR,'du')
        m.box(u-.05,u+.05,-18.4,-10.3,2.4,2.58,'wood',TR,'')
    for i in range(14):v=-18.3+i*.6;m.box(-21.1,-17.1,v-.025,v+.025,2.58,2.72,'wood',TR,'')
    for u,v,w,d in ((-27,4,2.6,1.8),(-19.5,6,2.6,1.8),(11,2,3.0,2.0),(17,6,2.4,1.6),(24.5,-3,2.6,1.8),(-28,-8,2.4,1.6)):unit(m,u,v,11.02,w,d,1.25)
    for u,v in ((-32,-14),(-36,-14),(27,-13),(33,-14),(-10,-2),(-2,-2),(6,-3),(-24,-12),(22,8),(12,8)):fan(m,u,v,11.02,.7,.32)
    pipes(m,((-30,8),(-21,-1),(-6,0),(3,0),(14,-4),(28,-7),(24,-16),(-26,-16)),11.02);pipes(m,((4,-9),(-9,-12.8)),3.6);fan(m,-.5,-13.2,3.6)
    # white rail round the low back roof, on its outside edges
    e=[(-12.85,-8.1),(-12.85,-12.3),(-10.05,-12.3),(-10.05,-14.95),(1.75,-14.95),(1.75,-10.35),(6.45,-10.35),(6.45,-12.15),(14.55,-12.15),(14.55,-10.55),(18.45,-10.55),(18.45,-10.4)]
    for p,r in zip(e,e[1:]):rail(m,p,r,3.8,.85,.3,2.6,(1,0))
draw.angle=A
build=turned(draw)
