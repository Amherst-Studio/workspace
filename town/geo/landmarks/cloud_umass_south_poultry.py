"""Tillson Farm Poultry Building #2, UMass Amherst, toa-3639.

READ: no public page was found that describes this building; only its name and its farm.
MEASURED (2015 public laser scan): the long west barn (ridge 6.78 m, eaves 5.4 m), its south-east wing (ridge 6.78 m, eaves 5.25 m) and the
 lower brooder wing behind it (ridge 5.0 m, eaves 2.2 m), the north wing (ridge 4.85 m, eaves 3.1 m); the ground, 1.9 m over the zero on the
 west and south-west and level with it in the court. MEASURED (record): the outline.
INFERRED: the west barn has two storeys on the court side and one on the hill side; poultry houses with many windows and roof ventilators;
 fences across the open east side of the court (a thin line in the scan).
INVENTED: red clapboard, white trim, concrete base, all windows, doors, hatches, ventilators, feed bins, fence details, lamps, colours.
SEAT: the model keeps the heights of the scan; the ground file (raised 0) reads 1.12 m lower, so the seat is -1.12.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_south import *

NAME='cloud_umass_south_poultry';IDS=['toa-3639'];A=-4.8;SEAT={'toa-3639':-1.12}
G={0:[-1.35,-1.22],1:[-1.22,-0.94,-0.75,-0.68,-0.63,-0.56,-0.47,-0.42,-0.38,-0.54],2:[-0.54,-0.36,-0.21,-0.05,0.11,0.38,0.47,0.56,0.64,0.71],3:[0.71,0.71],4:[0.71,0.71],5:[0.71,0.64],
   6:[0.64,0.65],7:[0.65,-0.73,-1.1,-1.2,-1.28,-1.33,-1.3,-0.98],8:[-0.98,-1.18],9:[-1.18,-1.26,-1.26,-1.27,-1.26,-1.16,-0.76,0.46],10:[0.46,0.4,0.14,-0.62,-0.66,-0.62],11:[-0.62,-0.98,-1.07,-1.08,-1.1,-1.06,-1.17,-1.35],
   }
CL='#8f3f33';CL2='#74332a';TR='#ece7d9';BASE='#a29d92';SH='#63605a';LEAF='#7d3a30';FR='#ece7d9';GAL='#aab0ae'
UR,VS,VN,UE=-13.45,-16.35,21.25,.85                             # the ridges, and the end of the high south wing
P=dict(west_w=lambda u,v:6.8+.29*(u-UR),west_e=lambda u,v:6.8-.255*(u-UR)*1.05,south_s=lambda u,v:6.78+.315*(v-VS),south_n=lambda u,v:6.78-.3*(v-VS),
    low_s=lambda u,v:4.95+.60*(v-VS),low_n=lambda u,v:4.95-.555*(v-VS),north_s=lambda u,v:4.85+.52*(v-VN),north_n=lambda u,v:4.85-.55*(v-VN))
# windows by part: rows (sill, head)
WIN=dict(west=[(.95,2.15),(3.35,4.75)],south=[(.95,2.15),(3.35,4.55)],low=[(.75,1.75)],north=[(1.0,2.45)])
DOORS=[((-18.2,14),1.0,'door'),((-18.2,-6),2.6,'slide'),((-13.5,24.7),2.8,'slide'),((-13.2,-22.0),2.6,'slide'),((-8.3,9.5),1.0,'door'),((-8.3,-1.5),2.8,'slide'),((-8.3,15.4),1.0,'door'),((-4.5,-11.1),1.0,'door'),((8.6,-11.1),.95,'door'),((21.8,-11.1),.95,'door'),
    ((28.2,-16.2),1.9,'door'),((30.0,21.4),1.0,'door'),((2.5,18.35),1.0,'door'),((13.5,18.35),1.0,'door'),((25.2,18.35),1.0,'door'),((7.5,24.7),1.0,'door'),((-2.5,-20.9),1.0,'door'),((16,-20.85),.95,'door')]

def draw(m,b,lod,pieces):
    r0=uv(b['ring'],A);g=slope(r0,G,-1.12);R=[p for p in r0];X=99
    sl=dict(top=0,cope=(TR,.26,.17),roofslot='roof_asphalt',roofc=SH)
    ul=[(-X,-X),(UR,-X),(UR,X),(-X,X)]
    uc=min(R,key=lambda p:math.dist(p,(-8.3,18.3)))[0];up=UR+.05
    Z=zones(R,[('west_w',ul,P['west_w'],sl),
        ('north_s',(uc,X,10,VN),P['north_s'],sl),('north_n',(uc,X,VN,X),P['north_n'],sl),
        ('low_s',(UE,X,-X,VS),P['low_s'],sl),('low_n',(UE,X,VS,-5),P['low_n'],sl),
        ('south_s',[(up,VS),(-8.2,-20.9),(UE,-20.95),(UE,VS)],P['south_s'],sl),
        ('south_n',[(up,VS),(UE,VS),(UE,-11.0),(-8.3,-11.1)],P['south_n'],sl)],('west_e',P['west_e'],sl))
    near=lambda p:min(math.dist(p,r) for r in R)<.06
    def look(z,nb,L,s,p0,p1,low):
        n=z['name'].split('_')[0];out=nb is None;ga=along(g,p0,p1);h0,h1=ztop(z,p0),ztop(z,p1);tp,th=min(h0,h1),max(h0,h1);o=[];ds=[];bs=math.ceil((hi(ga,0,L)+.25)/.22)*.22 if out else -9
        if not out:return dict(layers=[(99,CL,'wood')],ops=[])
        for x,w,k in doors_on(DOORS,p0,p1,L):
            zd=hi(ga,x-w/2,x+w/2)+.08;h=min(2.7 if k=='slide' else 2.08,tp-.3-zd);ds.append((x,w,k,zd,h));o.append(O(x,w,zd,zd+h,'door',frame=TR,leaf=LEAF,glass=LEAF if k=='slide' else None))
        gable=abs(h1-h0)>.6
        for a,c in WIN[n]:
            if c>tp-.22 or L<1.5:continue
            for x in bays(L,max(1,round((L-.6)/(2.1 if n in('low','north') else 2.45))),.3):
                w=min(1.15,L-.8)
                if a<hi(ga,max(0,x-.6),min(L,x+.6))+.35:continue
                if any(abs(x-x_)<w/2+w_/2+.28 and a<zd+h+.3 for x_,w_,_,zd,h in ds):continue
                o.append(O(x,w,a,c,'win',nv=1 if n in('west','south') else 2,zs=[(c-a)/2],frame=FR,sill=False))
        o=clear(o,p0,p1,g,.2)
        def trim(f,L):
            e0,e1=f.ends
            for k in o:casing(f,k,TR)
            zt=lambda x:h0+(h1-h0)*x/L
            t=math.floor(bs/.22+.05)*.22+.22
            while t<th-.12:
                a,e=e0+.02,e1-.02
                if t>tp-.2 and gable:
                    q_=(t+.14-h0)/(h1-h0)*L;a,e=(max(a,q_),e) if h1>h0 else (a,min(e,q_))
                if e-a>.1:laps(f,o,a,e,t,t+.01,t,CL2,'wood',t=.026)
                t+=.33 if n in('west','south') else .28
            for x,p in ((0,p0),(L-.13,p1)):
                if near(p):bx(f,x,x+.13,0,.035,bs,(h0 if x==0 else h1)-.2,TR,'paint','bu')
            if not gable and L>6:
                for x in [.35,L-.35]+([L/2+.9] if L>25 else []):
                    if not any(k['x0']-.2<x<k['x1']+.2 for k in o):spout(f,x,ga(x)+.05,tp-.2,'#d8d4c8')
            for x,w,k,zd,h in ds:
                gz=ga(x);bx(f,x-w/2-.3,x+w/2+.3,0,1.1 if k=='door' else 1.8,gz-.7,zd-.015,CONC,'concrete','bd')
                if k=='door':
                    if zd+h+.5<tp:hood(f,x,w+.8,zd+h+.17,.95,SH)
                    bx(f,x+w/2+.2,x+w/2+.32,0,.13,zd+1.6,zd+1.9,'#e8dcae','lit_glass')
                else:
                    bx(f,x-w/2-.3,min(L-.05,x+w*1.05),.06,.14,zd+h+.14,zd+h+.24,DK,'metal','')
                    for e in (-1,1):                            # white crosses on the sliding doors
                        c=x+e*w/4;W2=w/4-.1
                        for a_,b_ in (((c-W2,zd+.12),(c+W2,zd+h-.12)),((c-W2,zd+h-.12),(c+W2,zd+.12))):
                            dx,dz=b_[0]-a_[0],b_[1]-a_[1];l=math.hypot(dx,dz);nx,nz=-dz/l*.05,dx/l*.05;f.poly([(a_[0]+nx,.13,a_[1]+nz),(a_[0]-nx,.13,a_[1]-nz),(b_[0]-nx,.13,b_[1]-nz),(b_[0]+nx,.13,b_[1]+nz)],'paint',TR)
                    if zd+h+1.0<tp:lamp(f,x,zd+h+.5)
        return dict(layers=[(bs,BASE,'concrete'),(99,CL,'wood')],ops=o,extra=lambda f,L:trim(f,L) if not lod else None)
    shell(m,Z,lod,-1.7,look,cope=TR,copeslot='paint')
    # ---- gable louvres and loft doors; ventilators on the ridges
    if not lod:
        for p,e,L_ in (((-8.3,24.7),(-18.2,24.7),[(5.15,1.0,4.95,5.95,'louv')]),((-17.5,-22.0),(-8.9,-22.0),[(4.05,1.0,4.95,5.95,'louv')]),((28.2,-20.8),(28.2,-11.1),[(4.45,.8,3.1,3.95,'louv')]),((30.0,18.4),(30.0,24.7),[(2.85,.8,3.2,4.0,'louv')])):
            face(m,p,e,lambda f,L:[stuck(f,*k) for k in L_])
        face(m,(UE,-20.9),(UE,-11.1),lambda f,L:stuck(f,4.55,1.0,5.35,6.1,'louv'))
    def cup(u,v,z,r=.36):
        m.tube((u,v,z-.35),(u,v,z+.42),r,n=10 if not lod else 5,slot='metal',color=GAL,caps=False);m.tube((u,v,z+.42),(u,v,z+.72),r*1.5,.08,n=10 if not lod else 5,slot='metal',color='#c0c5c3')
    for v in (19,11.5,4,-3.5,-11):cup(UR,v,6.8)
    cup(-4.5,VS,6.78)
    for u in (6,13,20,26):cup(u,VS,4.95,.27)
    for u in (-3,6,15,24):cup(u,VN,4.85,.27)
    m.box(-10.2,-9.6,-5.0,-4.4,5.4,6.95,'brick','#8a4b3c','d');m.box(-10.28,-9.52,-5.08,-4.32,6.8,7.0,'concrete',BASE,'')
    # ---- feed bins and court fence
    if not lod:
        for u,v in ((-6.6,16.6),(26.0,-9.6)):
            z=g(-8.3,16) if u<0 else g(26,-11)
            for a in range(4):
                t=math.pi/4+a*math.pi/2;m.tube((u+.85*math.cos(t),v+.85*math.sin(t),z-.3),(u+.85*math.cos(t),v+.85*math.sin(t),z+1.7),.045,n=5,slot='metal',color=GAL,caps=False)
            m.tube((u,v,z+.75),(u,v,z+1.6),.14,.95,n=12,slot='metal',color=GAL);m.tube((u,v,z+1.6),(u,v,z+3.5),.95,n=12,slot='metal',color=GAL,caps=False);m.tube((u,v,z+3.5),(u,v,z+4.0),.98,.18,n=12,slot='metal',color='#c0c5c3')
        U=26.3;V=[-10.6+(18.0+10.6)*i/12 for i in range(13)];zf=lambda v:g(28.2,-11.1)+(g(30,18.4)-g(28.2,-11.1))*(v+11)/29
        for i,v in enumerate(V):
            m.box(U-.06,U+.06,v-.06,v+.06,zf(v)-.5,zf(v)+1.35,'wood','#8b8272','d')
            if i and i!=6:
                for t in (.35,.75,1.15):m.poly([(U-.09,V[i-1],zf(V[i-1])+t-.06),(U-.09,V[i-1],zf(V[i-1])+t+.06),(U-.09,v,zf(v)+t+.06),(U-.09,v,zf(v)+t-.06)],'wood','#968d7c');m.poly([(U-.065,v,zf(v)+t-.06),(U-.065,v,zf(v)+t+.06),(U-.065,V[i-1],zf(V[i-1])+t+.06),(U-.065,V[i-1],zf(V[i-1])+t-.06)],'wood','#968d7c')
draw.angle=A
build=turned(draw)
