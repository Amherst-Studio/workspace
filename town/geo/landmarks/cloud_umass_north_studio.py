"""Studio Arts Building, UMass Amherst, toa-10656 (2008). The record has no name.

INFERRED name: the V plan round a central glass cube is the one the university's planning pages describe for this building, and the cube of the
 outline stands .9 m in front of the walls and above the slanted roofs, as the maker of its sun blades writes.
READ (text only; umass.edu planning pages, airolite.com): GUND Partnership, autumn 2008; V-shaped plan round a glass commons cube; red
 brick front with a window wall about three feet in front of it, rising above the slanted roof line; bone-white aluminium blades on the
 window walls; louvred shades on the south windows; openable windows; light-coloured roof; teaching rooms and workshops on the
 ground floor with patios outside, half a storey at street level in the west wing.
MEASURED (2015 public laser scan): the four roof planes and their diagonal ridges (14.1 m down to 10 m), the cube at 15.2 m, two low flat parts
 at 9.7 m, six roof boxes to 16.9 m; the ground falls 2.3 m to the south-west. MEASURED (record): the outline.
INFERRED: two tall storeys, the upper one of studios with windows that follow the roof; what the six roof boxes are (air plant).
INVENTED: window sizes and rhythm, stone bands, metal bays, workshop roller doors, doors, canopies, patios, benches, racks, lamps, spouts.
SEAT: the model keeps the heights of the scan; ground file (raised .94) less scan ground gives .58.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_center_common import *
from cloud_umass_north import prism,spout

NAME='cloud_umass_north_studio';IDS=['toa-10656'];A=-22;SEAT={'toa-10656':.58}
G={0:[0.02,-0.11,-0.08,-0.21,-0.26],1:[-0.26,-0.18],2:[-0.18,-0.25],3:[-0.25,-0.17],4:[-0.17,-1.06],5:[-1.06,-1.69,-2.06,-2.2],6:[-2.2,-2.43,-2.36,-2.36,-2.29,-2.24,-2.29,-2.13,-1.94],
   7:[-1.94,-0.57,-0.11],8:[-0.11,-0.13],9:[-0.13,-0.05,-0.08],10:[-0.08,-0.06],11:[-0.06,-0.07,0,0.02],12:[0.02,-0.03,-0.01,-0.01,-0.04,-0.04],13:[-0.04,-0.16],14:[-0.16,-0.1],15:[-0.1,0.01],
   16:[0.01,0.05,0.14,0.08],17:[0.08,-0.02,-0.03,-0.03,-0.06],18:[-0.06,0.02,0.03,-0.02,-0.02,-0.03,-0.04,-0.05,-0.01],19:[-0.01,0.02]}
BR='#94493a';BR2='#79392e';STONE='#cbc5b6';BONE='#e9e4d6';ROOF='#c9cac5';F1=5.0
NW=lambda u,v:.264*u-.081*v+11.03
NE=lambda u,v:-.2593*u+.0789*v+17.05
WN=lambda u,v:-.0346*u-.2938*v+9.26
WS=lambda u,v:.0438*u+.3743*v+20.2
# doors: where on the wall, width, kind, height
DOORS=[((6.1,-21.5),3.6,'main'),((1.6,-9.65),3.6,'main'),((24.4,-2),3.2,'dock'),((24.4,3.2),1.0,'door'),((24.3,31),1.9,'door'),((5.5,6),2.4,'door'),((5.45,24),2.4,'door'),((-12,-7.25),2.4,'door'),((-31.3,.8),1.9,'door'),((-30,-18),1.9,'door'),((26.95,17),1.0,'door'),((13,36.2),1.9,'door')]

def draw(m,b,lod,pieces):
    R=uv(b['ring'],A);g=slope(R,G,.58-.94)
    rn=lambda v:((17.05-11.03)+(.0789+.081)*v)/(.264+.2593);rw=lambda u:(9.26-20.2-(.0346+.0438)*u)/(.3743+.2938)
    cube=[R[9],R[10],(6.62,-7.72),R[0]];sl=dict(top=0,chunk=7,cope=(ZINC,.12,.3));fl=dict(top=.12,cope=(ZINC,.08,.22))
    Z=zones(R,[('cube',cube,15.15,dict(top=.1,cope=(BONE,.12,.35))),('lowe',[R[13],(40,13.66),(40,20.47),R[16]],9.6,fl),('lown',[R[1],R[2],R[3],R[4]],9.6,fl),
        ('nw',[(4.5,-12),(rn(-12),-12),(rn(60),60),(4.5,60)],NW,sl),('ne',[(rn(-12),-12),(rn(-12),-40),(60,-40),(60,60),(rn(60),60)],NE,sl),
        ('wn',[(-70,rw(-70)),(5.62,rw(5.62)),(5.62,20),(-70,20)],WN,sl)],('ws',WS,sl))
    def look(z,nb,L,s,p0,p1,low):
        n=z['name'];out=nb is None;ga=along(g,p0,p1);tp=min(ztop(z,p0),ztop(z,p1));ex=[];o=[];d=None
        ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L
        for c,w,k in DOORS if out else ():
            x=(c[0]-p0[0])*ux+(c[1]-p0[1])*uy;y=abs((c[0]-p0[0])*uy-(c[1]-p0[1])*ux)
            if y<1.6 and w/2+.2<x<L-w/2-.2:d=(x,w,k);break
        if n=='cube':                                           # the glass commons
            if L<2:return dict(layers=[(99,BONE,'metal_panel')])
            z0=.55 if out else low+.35;zs=[2.95,F1-.35,F1+.1,7.3,9.6,11.9]
            if d:
                x,w,_=d;zd=hi(ga,x-w/2,x+w/2)+.06;o=[O(x,w,zd,zd+2.4,'door',frame=BONE),O(x,w,zd+2.62,14.7,'cw',mul=1.4,frame=BONE,zs=zs)]
                for a,e in ((.45,x-w/2-.22),(x+w/2+.22,L-.45)):
                    if e-a>1:o.append(O((a+e)/2,e-a,z0,14.7,'cw',mul=1.4,frame=BONE,zs=zs))
                ex.append(lambda f,L:entry(f,x,w,zd,ga(x),lod,2.6,2.7,BONE))
            elif 14.7-z0>.8:o=[O(L/2,L-.9,z0,14.7,'cw',mul=1.4,frame=BONE,zs=zs)]
            def blades(f,L):                                    # rows of white blades against the glass
                for k in o:
                    if k['kind']!='cw':continue
                    t=max(k['z0']+.3,8.0)
                    while t<14.5:bx(f,k['x0'],k['x1'],-.06,.1,t,t+.07,BONE,'metal','lr');t+=.55
            if not lod:ex.append(blades)
            return dict(layers=[(99,BONE,'metal_panel')],ops=o,extra=lambda f,L:[e(f,L) for e in ex])
        if not out:return dict(layers=[(99,BR,'brick')])
        dwn=ga(L/2)<-1.1;south=n=='ws' or (s=='S' and n in('nw','ne'))
        if d:
            x,w,k=d;zd=max(ga(x-w/2),ga(x),ga(x+w/2))+.06
            if k=='dock':o.append(O(x,w,zd,zd+3.1,'dock',color='#8b9190'));ex.append(lambda f,L:(bx(f,x-w/2-.5,x+w/2+.5,0,1.3,zd+3.3,zd+3.5,ZINC,'metal_panel',''),bx(f,x-w/2-.4,x+w/2+.4,0,3.4,ga(x)-.7,zd-.015,CONC,'concrete','bd')))
            else:o.append(O(x,w,zd,zd+2.4,'door'));ex.append(lambda f,L:entry(f,x,w,zd,ga(x),lod,2.0,2.7,ZINC,w>1.5))
            if zd+3.4<F1-.3 and w>1.5 and k=='door':o.append(O(x,w,zd+3.1,F1-.35,'win',nv=2,sill=False))
        sh=[]
        if L>1.6:
            nb_=max(1,round((L-.5)/3.4));X=bays(L,nb_,.25);w=min(2.3,(L-.5)/nb_-.8)
            for i,x in enumerate(X):
                k=int(abs(p0[0]*3+p0[1]*2+x*7))
                free=lambda z0,z1:not any(x-w/2-.15<q_['x1'] and x+w/2+.15>q_['x0'] and z0-.1<q_['z1'] and z1+.1>q_['z0'] for q_ in o) and not(d and abs(x-d[0])<w/2+d[1]/2+1.0 and z0<d_top)
                d_top=(zd+3.6) if d else 0
                h=tp-.95
                if h>F1+1.7 and free(F1+.85,h):                 # studio windows as high as the roof lets them
                    o.append(O(x,w,F1+.85,h,'win',nv=2,zs=[t for t in (F1+1.75,F1+4.4) if t<h-.6],sillc=STONE));sh.append((x,w,F1+3.2 if h>F1+3.9 else h+.05))
                if free(1.25,F1-1.0):
                    if n=='ne' and s=='E' and k%3==0:o.append(O(x,w,2.9,F1-1.0,'louv'))
                    else:o.append(O(x,w,1.25,F1-1.0,'win',nv=2,zs=[2.95],blind=True,sillc=STONE));sh.append((x,w,F1-.95))
                if dwn and free(-1.35,-.35):o.append(O(x,w,-1.35,-.35,'win',nv=2,sillc=STONE))
        o=clear(o,p0,p1,g,.12)
        def trim(f,L):
            a,e=f.ends;band(f,F1-.12,F1+.16,.07,STONE,'concrete',o);band(f,.62,.8,.06,STONE,'concrete',o)
            for x,w_,zt in sh:                                 # louvred shades on the south side, metal heads elsewhere
                if not any(abs((k_['x0']+k_['x1'])/2-x)<.01 and k_['z0']<zt-.6<k_['z1']+.2 for k_ in o):continue
                if south:
                    for i in range(4):bx(f,x-w_/2-.1,x+w_/2+.1,.14+i*.19,.26+i*.19,zt,zt+.045,BONE,'metal','')
                    for t in (x-w_/2-.05,x+w_/2+.05):bx(f,t-.025,t+.025,0,.86,zt+.046,zt+.1,DK,'metal','b')
                else:bx(f,x-w_/2-.08,x+w_/2+.08,0,.1,zt-.03,zt+.12,STONE,'concrete')
            if L>4.5 and not(d and d[0]<2) :spout(f,.16 if a<.05 else a+.2,ga(.2)+.1,ztop(z,p0)-.35)
            for i in range(1,int((tp-F1-.9)/.95)+1):           # fine soldier courses across the upper brickwork
                t=F1+.35+i*.95
                if t<tp-.5:band(f,t,t+.075,.02,BR2,'brick',o)
        if not lod:ex.append(trim)
        return dict(layers=[(.62,BR2,'brick'),(99,BR,'brick')],ops=o,extra=lambda f,L:[e(f,L) for e in ex])
    shell(m,Z,lod,-3.2,look,deckcol=ROOF,cope=ZINC)
    # ---- air plant on the ridges, turned with them
    for u,v,t in ((12.2,1.95,17),(15,11.1,17),(17.8,20.6,17),(-9.05,-15.35,-6.7),(-18.65,-14.2,-6.7),(-28.45,-13.0,-6.7)):
        c,s_=math.cos(math.radians(-t if t>0 else t)),math.sin(math.radians(-t if t>0 else t));h=1.38
        P=[(u+x*c-y*s_,v+x*s_+y*c) for x,y in ((-h,-h),(h,-h),(h,h),(-h,h))];zb=(NW(u,v) if t>0 else WN(u,v))-1.0
        prism(m,P,zb,16.85,'metal_panel',ZINC,False)
        if not lod:
            for a,e in zip(P,P[1:]+P[:1]):face(m,a,e,lambda f,L:louvre(f,L/2,1.9,15.1,16.4))
    if lod:return
    hatch(m,4,-15,15.15);vent(m,1,-14,15.15);vent(m,6.5,-17.5,15.15)
    for u,v in ((10,20),(19,6),(21,28),(9,-6),(-38,-7),(-24,-19),(-14,-10),(-6,-20)):
        n=(NW if u<rn(v) else NE) if u>5 else (WN if v>rw(u) else WS);vent(m,u,v,n(u,v),.18,.7)
    # ---- patios of the workshops, benches, bicycles
    for x0,x1,y0,y1 in ((.3,3.86,2,10),(.3,3.86,20,28)):m.box(x0,x1,y0,y1,g(5,(y0+y1)/2)-.5,g(5,(y0+y1)/2)+.05,'concrete',CONC,'d')
    face(m,(5.5,16),(5.5,0),lambda f,L:(bench(f,3,1.6,g(5.5,13)),bench(f,13,1.6,g(5.5,3))))
    face(m,R[9],R[10],lambda f,L:(bench(f,1.5,2.4,g(*R[9])),bikes(f,7.6,4,1.4,g(*R[10]))))
draw.angle=A
build=turned(draw)
