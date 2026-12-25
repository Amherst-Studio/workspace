"""Shade Tree Laboratory, UMass Amherst, toa-10738 ("Shade Trees Laboratory" in the records).

READ (text only; umass.edu, YouMass index): the laboratory was set up in 1935 against the Dutch elm disease; the index of campus buildings
 gives 1949 for the building; it became the plant diagnostic laboratory. No page read describes its walls.
MEASURED (2015 public laser scan): eleven roof parts: north block (ridge 9.9 m), flat link 4.7 m, cross gable 6.6 m, east block (ridge 9.4 m),
 south block 6.2 m with a lean-to, west gable 6.2 m, long south-west wing 6.1 m, three small low parts; the chimney to 11.45 m; the ground.
 MEASURED (record): the outline, the paved court and the two flights of steps.
INFERRED: farm-like laboratory buildings joined over the years; two storeys in the north and east blocks, one elsewhere.
INVENTED: painted clapboard on a concrete base, asphalt shingles, all windows, doors, garage and sliding doors, gable louvres, vents,
 downspouts, corner boards, colours, the bench, racks, lamps. Trees stand over the roof in the scan on the west and east.
SEAT: the model keeps the heights of the scan; the ground file (raised 0) reads .47 m higher, so the seat is .47.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_center_common import *
from cloud_umass_north import spout,rollup,hood

NAME='cloud_umass_north_shade';IDS=['toa-10738'];A=-2;SEAT={'toa-10738':.47}
G={0:[-1.16,-1.35],1:[-1.35,-1.17],2:[-1.17,-1.12],3:[-1.12,-0.19],4:[-0.19,-0.2],5:[-0.2,-0.08],6:[-0.08,-0.06],7:[-0.06,0.25],8:[0.25,0.39],9:[0.39,0.51],10:[0.51,1.35],11:[1.35,1.4],
   12:[1.4,1.84],13:[1.84,1.67],14:[1.67,1.94,1.97],15:[1.97,1.84,1.83],16:[1.83,1.94],17:[1.94,1.95],18:[1.95,1.87],19:[1.87,1.85],20:[1.85,1.63],21:[1.63,1.86],22:[1.86,1.83],23:[1.83,1.85],
   24:[1.85,1.77],25:[1.77,1.73],26:[1.73,1.51],27:[1.51,1.06,0.81],28:[0.81,0.9,0.97,0.98,1.06,1.08],29:[1.08,1.06],30:[1.06,1.15],31:[1.15,1.15],32:[1.15,1.81],33:[1.81,1.68],34:[1.68,0.79],
   35:[0.79,0.5],36:[0.5,0.64],37:[0.64,0.43],38:[0.43,0.54],39:[0.54,0.46],40:[0.46,0.28,0.14,-0.28,-1.16]}
CL='#d9d2bd';CL2='#b9b29d';TR='#f0ece0';GRN='#3f5548';BASE='#a29d92';SH='#5b5954';BRK='#8a4b3c'
P=dict(north_w=lambda u,v:8.93+.7*u,north_e=lambda u,v:10.88-.68*u,cross_s=lambda u,v:2.76+.93*v,cross_n=lambda u,v:10.9-1.05*v,east_w=lambda u,v:.0+.79*u,east_e=lambda u,v:19.5-.85*u,
    south_w=lambda u,v:3.68+.6*u,south_e=lambda u,v:8.85-.66*u,lean=lambda u,v:7.31-.42*u,west_n=lambda u,v:-1.32-1.05*v,west_s=lambda u,v:12.98+.95*v,wing_n=lambda u,v:-8.55-.85*v,wing_s=lambda u,v:21.08+.87*v)
RN=1.413;RC=4.111;RE=11.89;RS=4.103;RW=-7.15;RG=-17.227          # the ridges
# windows by part: (sill, head)
WIN=dict(north=[(2.25,3.75),(4.75,5.95)],link=[(2.15,3.8)],cross=[(2.1,3.5)],east=[(2.7,4.15),(4.9,5.85)],south=[(1.55,3.2)],lean=[(2.25,3.25)],west=[(1.75,3.25)],wing=[(.75,2.05)],stub=[(1.6,3.0)],b1=[],b2=[(1.0,2.3)],bay=[])
# doors: place on the wall, width, kind
DOORS=[((-3.7,16.2),1.0,'door'),((-3.7,24.5),1.0,'door'),((2.6,30.67),1.0,'door'),((6.94,20.6),1.0,'door'),((7.63,24.5),1.0,'door'),((1.1,8.5),1.0,'door'),((1.4,1.3),1.7,'door'),((15.6,1.2),2.6,'slide'),
    ((10.6,-4.93),2.6,'slide'),((3.2,-4.92),1.0,'door'),((-4.78,-7.2),1.0,'door'),((4.1,-17.61),1.0,'door'),((7.22,-14.2),1.0,'door'),((-5.2,-13.4),2.7,'roll'),((-9.4,-13.4),2.7,'roll'),((-13.6,-13.4),2.7,'roll'),((-18.2,-13.4),1.0,'door'),
    ((-20.7,-15.4),1.0,'door'),((-20.71,-21.9),.9,'door'),((-9.8,-21.98),1.0,'door'),((-15.4,-21.05),1.0,'door')]

def stuck(f,x,w,z0,z1,kind='win'):
    """Window or louvre set on the face of a gable, in a white casing."""
    for a,b,p,r in ((x-w/2-.12,x+w/2+.12,z1,z1+.14),(x-w/2-.16,x+w/2+.16,z0-.1,z0),(x-w/2-.12,x-w/2,z0,z1),(x+w/2,x+w/2+.12,z0,z1)):bx(f,a,b,0,.07,p,r,TR,'paint','')
    if kind=='win':
        q(f,x-w/2,x+w/2,z0,z1,.015,GLS[1],'glass');q(f,x-.025,x+.025,z0,z1,.03,TR,'paint')
        for i in (1,2):q(f,x-w/2,x+w/2,z0+(z1-z0)*i/3-.02,z0+(z1-z0)*i/3+.02,.034,TR,'paint')
    else:
        q(f,x-w/2,x+w/2,z0,z1,.012,'#4b4f4c','wood')
        for i in range(int((z1-z0)/.16)):bx(f,x-w/2,x+w/2,.012,.05,z0+i*.16+.05,z0+i*.16+.1,CL2,'wood','')

def draw(m,b,lod,pieces):
    R=uv(b['ring'],A);g=slope(R,G,.47);X=99
    sl=dict(top=0,cope=(TR,.24,.2),roofslot='roof_asphalt',roofc=SH);fl=dict(top=.1,cope=(TR,.1,.2),roofc='#8b8a85')
    B=lambda u0,u1,v0,v1:(u0,u1,v0,v1)
    Z=zones(R,[('bay',B(R[26][0]-.01,X,23,26),3.55,fl),('b1',[R[1],R[2],R[3],(-20.7,-21.04),(-22,-21.04),(-22,-23)],1.75,fl),('b2',[R[5],R[6],(-8.4,-21.05),R[4]],3.05,fl),('stub',B(-2.6,1.045,-11.9,-9.675),3.85,fl),
        ('north_w',B(-9,RN,R[21][1]-.004,40),P['north_w'],sl),('north_e',B(RN,X,R[21][1]-.004,40),P['north_e'],sl),
        ('cross_s',[(-9,1.29),(5.02,1.29),(8.31,RC),(-9,RC)],P['cross_s'],sl),('cross_n',[(-9,RC),(8.31,RC),(5.98,5.88),(-9,5.88)],P['cross_n'],sl),('link',[(-9,5.88),(5.98,5.88),(5.98,6.72),(2.5,6.72),(2.5,19),(-9,19)],4.62,fl),
        ('east_w',B(5.17,RE,R[13][1],7),P['east_w'],sl),('east_e',B(RE,X,R[13][1],7),P['east_e'],sl),
        ('west_s',[(-9,-9.675),(.2,-9.675),(RS,RW),(-9,RW)],P['west_s'],sl),('west_n',[(-9,RW),(RS,RW),(.3,-4.9),(-9,-4.85)],P['west_n'],sl),
        ('lean',B(6.55,X,-8.515,-4.9),P['lean'],sl),('south_w',[(.1,-9.675),(1.045,-9.675),(1.045,-17.612),(RS,-17.7),(RS,-4.8),(.1,-4.8)],P['south_w'],sl),('south_e',B(RS,8,-17.7,-4.8),P['south_e'],sl),
        ('wing_n',B(-22,3,RG,-13),P['wing_n'],sl)],('wing_s',P['wing_s'],sl))
    near=lambda p:min(math.dist(p,r) for r in R)<.06          # true corners only, not the ridge ends
    def look(z,nb,L,s,p0,p1,low):
        n=z['name'].split('_')[0];out=nb is None;ga=along(g,p0,p1);tp=min(ztop(z,p0),ztop(z,p1));th=max(ztop(z,p0),ztop(z,p1));o=[];ex=[];ds=[];bs=math.ceil((hi(ga,0,L)+.3)/.24)*.24 if out else -9
        ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L
        for c,w,k in DOORS if out else ():
            x=(c[0]-p0[0])*ux+(c[1]-p0[1])*uy
            if abs((c[0]-p0[0])*uy-(c[1]-p0[1])*ux)<.3 and w/2+.12<x<L-w/2-.12:
                zd=hi(ga,max(0,x-w/2),min(L,x+w/2))+.07;h=min(2.12,tp-.32-zd);ds.append((x,w,k,zd,h))
                o.append(O(x,w,zd,zd+h,'dock' if k=='roll' else 'door',frame=TR,color=TR,leaf=GRN,glass=GRN if k=='slide' else None))
        for a,c in WIN[n]:
            if a<low+.3 or c>tp-.25 or L<1.5:continue
            for x in bays(L,max(1,round((L-.6)/2.35)),.3):
                w=min(1.05,L-.8)
                if any(x-w/2-.2<x_+w_/2+.15 and x+w/2+.2>x_-w_/2-.15 and a<zd+h+.35 for x_,w_,_,zd,h in ds):continue
                o.append(O(x,w,a,c,'win',nv=1,zs=[(a+c)/2],frame=TR,blind=True,sill=False))
        if out:o=clear(o,p0,p1,g,.3)
        def trim(f,L):
            e0,e1=f.ends
            for k in o:                                         # casings
                x0,x1,z0,z1=k['x0'],k['x1'],k['z0'],k['z1'];d=k.get('door')
                for a,c,p,r in ((x0-.11,x1+.11,z1,z1+.13),(x0-.11,x0,z0,z1),(x1,x1+.11,z0,z1))+(() if d else ((x0-.15,x1+.15,z0-.09,z0),)):bx(f,a,c,0,.055,p,r,TR,'paint','')
            t=math.floor(max(bs if out else low,low)/.24+.05)*.24+.24
            while t<th-.12:                                     # shadow lines of the clapboards
                if t<tp-.2:a,e=e0+.02,e1-.02
                else:                                           # shorter in a gable
                    d=(t+.12-ztop(z,p0))/(ztop(z,p1)-ztop(z,p0))*L if abs(ztop(z,p1)-ztop(z,p0))>.05 else 0
                    a,e=(max(d,e0),e1) if ztop(z,p1)>ztop(z,p0) else (e0,min(d,e1))
                for x0,x1 in sorted((k['x0']-.12,k['x1']+.12) for k in o if k['z0']-.1<t+.02 and k['z1']+.14>t)+[(e,e)]:
                    if x0-a>.05:q(f,a,x0,t,t+.028,.008,CL2,'wood')
                    a=max(a,x1)
                t+=.24
            if out:
                for x in ([0] if e0<.05 and L>1 and near(p0) else [])+([L-.14] if e1>L-.05 and L>1 and near(p1) else []):bx(f,x,x+.14,0,.03,bs,(tp if abs(th-tp)<.05 else ztop(z,p0 if x==0 else p1))-.2,TR,'paint','bu')
                if abs(th-tp)<.05 and L>6 and n not in('stub',):spout(f,.32,ga(.3)+.08,tp-.2,'#d8d4c8')
                for x,w,k,zd,h in ds:
                    gz=ga(x)
                    if k in('door',):
                        bx(f,x-w/2-.35,x+w/2+.35,0,1.25,gz-.7,zd-.015,CONC,'concrete','bd')
                        if zd+h+.5<tp:hood(f,x,w+.8,zd+h+.17,1.1,GRN)
                        bx(f,x+w/2+.22,x+w/2+.34,0,.13,zd+1.6,zd+1.9,'#e8dcae','lit_glass')
                        if zd-gz>.25:stair(f,x,w+.3,zd-.015,gz-.05,1.25,False,CONC)
                    elif k=='slide':
                        bx(f,x-w/2-.3,x+w*1.05,.06,.14,zd+h+.14,zd+h+.24,DK,'metal','')
                        for e in (-1,1):q(f,x+e*w/4-.02,x+e*w/4+.02,zd,zd+h,-.2,TR,'paint')
                        bx(f,x-w/2-.2,x+w/2+.2,0,1.6,gz-.7,zd-.015,CONC,'concrete','bd')
                    else:bx(f,x-w/2-.2,x+w/2+.2,0,2.4,gz-.7,zd-.015,CONC,'concrete','bd')
        if not lod:ex.append(trim)
        return dict(layers=[(bs,BASE,'concrete'),(99,CL,'wood')],ops=o,extra=lambda f,L:[e(f,L) for e in ex])
    shell(m,Z,lod,-2.2,look,cope=TR,copeslot='paint')
    # ---- chimney
    m.box(.85,2.05,23.85,25.1,8.9,11.3,'brick',BRK,'d');m.box(.77,2.13,23.77,25.18,11.05,11.45,'brick' if lod else 'concrete',shade(BRK,.85) if lod else BASE,'' if not lod else 'd')
    if lod:return
    for u in (1.15,1.75):m.tube((u,24.5,11.4),(u,24.5,11.75),.16,n=8,slot='brick',color=BRK)
    # ---- gable windows and louvres
    for p,e,L_ in (((6.94,30.67),(-3.68,30.68),[(5.53,1.0,7.05,8.35,'win'),(3.6,.8,6.75,7.75,'win'),(7.5,.8,6.75,7.75,'win')]),((-3.7,18.42),(6.96,18.41),[(5.11,1.0,7.05,8.35,'win'),(5.11-3.6,.9,5.3,6.2,'win'),(5.11+3.4,.9,5.1,6.1,'win'),(5.11+3.4,.9,2.3,3.8,'win')]),
        ((15.61,6.69),(5.98,6.69),[(3.72,.95,6.5,7.8,'win')]),((5.18,-4.94),(15.58,-4.94),[(6.71,.95,6.5,7.8,'win')]),((-3.72,5.88),(-3.9,2),[]),
        ((-4.77,-4.9),(-4.78,-9.67),[(2.25,.8,4.2,5.05,'louv')]),((1.26,-17.61),(7.22,-17.62),[(2.84,.8,4.2,5.05,'louv')]),((-20.7,-13.33),(-20.71,-21.04),[(3.9,.8,3.5,4.7,'louv')])):
        face(m,p,e,lambda f,L:[stuck(f,*k) for k in L_])
    # ---- roofs
    for u,v,k,h in ((-1.5,21.5,'north_w',.6),(4.4,28,'north_e',.5),(9.5,-2.5,'east_w',.6),(13.8,3.4,'east_e',.5),(-7,-16,'wing_n',.6),(-15.5,-18.8,'wing_s',.5),(3,-14,'south_w',.6)):vent(m,u,v,P[k](u,v),.12,h)
    for v in (-1.5,3):                                          # round ventilators on the ridge of the east block
        m.tube((RE,v,9.2),(RE,v,9.75),.24,n=8,slot='metal',color=METAL,caps=False);m.tube((RE,v,9.75),(RE,v,9.95),.4,n=8,slot='metal',color='#b3b8b7')
    rtu(m,-1.2,14.5,4.62,1.9,1.4,1.0);hatch(m,-1.4,9.5,4.62)
    # ---- the paved court with its steps, seats and plants; steps of the bay
    c=[(-3.2,-4.86),(5.12,-4.88),(5.12,1.24),(-3.2,1.26)];zc=1.27
    m.box(-3.2,5.1,-4.84,1.24,-.6,zc,'stone','#9c978b','d')
    face(m,(-3.2,1.2),(-3.2,-4.8),lambda f,L:(stair(f,3,1.6,zc-.01,g(-4.8,-5)-.02,.0,True,CONC),[bx(f,a,c_,-.3,.02,zc,zc+.45,'#8d887c','stone','d') for a,c_ in ((.02,2),(4,5.95))]))
    face(m,(5.17,1.28),(5.17,-4.92),lambda f,L:bench(f,2.2,.9,zc))
    face(m,(-3.7,14),(-3.72,6),lambda f,L:bikes(f,1.2,5,1.4,g(-3.7,11)))
draw.angle=A
build=turned(draw)
