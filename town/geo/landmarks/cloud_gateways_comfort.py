"""Comfort Inn & Suites, Route 9, Hadley (ma-113850_901746): a three-storey hotel of 2000 with cross gables, a pillared canopy and a low pool house.

SEEN (pictures of a hotel listing: the front from both corners, the east side, the terrace; facts in records/facts/gateways-comfort.json): warm beige plaster;
 olive corner strips with a wider block half way up, olive shutters; white windows with small panes and white heating units; rough tan block on the ground
 floor of the big gables; dark grey shingles, pale eaves, white downpipes; dark metal roof over the ground floor on slim round white columns; centre of the
 front in darker olive with one tall round-headed window and the sign in the gable over it; round-headed window at the top of the north-east gable and of the
 south-west gable; half-round vents in the other east gables; canopy with a plastered gable and a deep beam on pairs of thick round white columns; small
 gabled porch behind it; pool house with a white half-glazed door, glazed double doors and a low stone base; plant and a tan enclosure at the south-west gable.
MEASURED (2015 public laser scan): long block with its ridge at 12.66 m, slope .33, eaves 9.4 m; four cross gables on the east and two on the west, 12.1 to
 12.6 m; the raised crossing at 13.6 m; the gable over the middle of the front, 12.85 m; the west wing, ridge 12.6 m, with its cross gable at 12.05 m; the
 pool house, 3.8 to 6.4 m; the canopy, 10 m by 12 m, ridge 6.46 m, slope .34; the porch behind it, 4.1 m; the metal roof, 3.2 m at its edge, 1.0 to 2.3 m
 deep: all along the front, between the east gables and round the terrace, not on the north-west.
MEASURED (record): the outline; its east side follows the cross gables, the walls between them stand 1.8 m further in, as the scan shows.
INFERRED: the west side, the north end and the south-east gable, which no picture shows, like the east side; floors at .4, 3.3 and 6.25 m.
INVENTED: size of the window panes, doors at the west gables and the north end, lamps, planters, vents, dirt.
SEAT: the model keeps the heights of the scan; the game ground is .30 m lower.
"""
import os,random,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_gateways import *
from old_campus_common import arc
from letters import sign as letters

NAME='cloud_gateways_comfort';IDS=['ma-113850_901746'];A=-4.0;SEAT={'ma-113850_901746':-.30}
WAL='#d3ccb7';OLV='#958d74';DEEP='#a59d86';BLK='#b8a98c';TR='#dcd7c9';RF='#55534f';MET='#3b3937';FR='#e4e3dd';COL='#e3e0d6';LF='#dedcd4';UNIT='#d6d4cc'
GL=('#3b484d','#465358','#3f4e55','#36444a','#59656a');F=(.42,3.3,6.25);EV=9.35;BZ=F[1]-.12                 # BZ: top of the block ground floor
S_=.333;UW,UE,VS,VN=-5.4,12.6,-30.48,45.95;EB=13.95
XE=[(42.65,12.1,.6,3.33),(20.5,12.6,.67,3.55),(5.15,12.55,.67,3.45)];XW=[(32.3,12.5,.67,-6.54,4.5),(9.0,12.55,.67,-6.72,4.5)]
BSE=(-24.55,-13.35);MID=2.95                                                                                    # MID: middle of the front

def column(m,u,v,z0,z1,r,n=10,foot=True):
    """Round white column, a little thinner at the top, on a square foot and under a square cap."""
    k=r*1.32
    if foot:m.box(u-k,u+k,v-k,v+k,z0,z0+r*.8,'paint',COL,'d')
    m.box(u-k,u+k,v-k,v+k,z1-r*.55,z1,'paint',COL,'u')
    m.tube((u,v,z0+(r*.8 if foot else 0)),(u,v,z1-r*.55),r,r*.84,n,'paint',COL,caps=False)
def skirt(m,p0,p1,d,g,zi=3.75,ze=3.2,ext=(0,0),step=3.6,lod=0,cols=True,ends=(1,1)):
    """Metal roof over the ground floor along the wall p0->p1 (outside on the right), on slim columns. ext: how much further its edge runs than the wall."""
    def fn(f,L):
        a,b_=-ext[0],L+ext[1];zb=ze-.3
        f.poly([(a,-d,ze),(b_,-d,ze),(L,-.012,zi),(0,-.012,zi)],'metal_panel',MET)
        f.poly([(a,-d,zb),(b_,-d,zb),(b_,-d,ze),(a,-d,ze)],'wood',TR)
        f.poly([(b_,-d,zb),(a,-d,zb),(0,-.012,zb),(L,-.012,zb)],'stucco',shade(WAL,.9))
        if ends[0]:f.poly([(a,-.012,zb),(a,-d,zb),(a,-d,ze),(0,-.012,zi)],'wood',TR)
        if ends[1]:f.poly([(b_,-d,zb),(L,-.012,zb),(L,-.012,zi),(b_,-d,ze)],'wood',TR)
        if lod:return
        n=max(1,round(L/.62))
        for i in range(1,n):x=L*i/n;f.poly([(x-.02,-d,ze+.02),(x+.02,-d,ze+.02),(x+.02,-.012,zi+.02),(x-.02,-.012,zi+.02)],'metal_panel',shade(MET,1.45))
        bx(f,a,b_,d+.003,d+.1,ze-.1,ze+.01,TR,'metal','')
        if cols:
            k=max(1,round((L-.5)/step))
            for i in range(k+1):
                x=.25+(L-.5)*i/k;t=Mesh();column(t,x,-d+.2,f.g(x,d)-.1,zb,.125,8);f.add(t)
    def go(f,L):
        ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L;f.g=lambda x,d_=.3:g(p0[0]+ux*x+uy*d_,p0[1]+uy*x-ux*d_);fn(f,L)
    face(m,p0,p1,go)
def rounded(f,o,wall,fan=6):
    """Turns a square opening into a round-headed one: wall pieces in its corners, white ring, spreading bars."""
    x0,x1,z1=o['x0'],o['x1'],o['z1'];c=(x0+x1)/2;r=(x1-x0)/2;zs=z1-r;A_=arc(o,12);G=arc(o,12,.13);h=6
    f.poly([(x0,-.002,z1)]+[(x,-.002,z) for x,z in A_[:h+1]],'stucco',wall);f.poly([(x1,-.002,z1),(x1,-.002,zs)]+[(x,-.002,z) for x,z in A_[:h-1:-1][1:]],'stucco',wall)
    for a,b,c_,e in zip(A_,A_[1:],G[1:],G):f.poly([(e[0],-.05,e[1]),(a[0],-.05,a[1]),(b[0],-.05,b[1]),(c_[0],-.05,c_[1])],'wood',FR)
    for a in (x0-.13,x1+.001):bx(f,a,a+.129,0,.05,o['z0'],zs,FR,'wood','bu')
    bx(f,x0-.2,x1+.2,0,.1,o['z0']-.1,o['z0'],FR,'wood','b');bx(f,x0+.02,x1-.02,-.1,-.03,zs-.06,zs+.06,FR,'wood','lr')
    for k in range(1,fan):
        t=math.pi*k/fan;ux,uz=math.cos(t),math.sin(t);px,pz=-uz*.02,ux*.02
        f.poly([(c+px,.06,zs+.06+pz),(c-px,.06,zs+.06-pz),(c+ux*r*.98-px,.06,zs+uz*r*.98-pz),(c+ux*r*.98+px,.06,zs+uz*r*.98+pz)],'wood',FR)

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,-.30);H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.24)
    main=Body((-6.1,13.05,-30.85,46.35),[(S_,0,11.53),(-S_,0,13.79)],**H)
    bod=[main]
    for v,z,s,h in XE:bod.append(Body((4,14.4,v-h-.35,v+h+.35),[S_ and (0,s,z-s*v),(0,-s,z+s*v)],**H))
    for v,z,s,u,h in XW:bod.append(Body((u-.45,4,v-h-.35,v+h+.35),[(0,s,z-s*v),(0,-s,z+s*v)],**H))
    se=Body((-.5,14.4,-26.2,-12.4),[(0,-.45,11.1-.45*14),(0,.5,11.0+.5*24.4),(-S_,0,15.6),(.5,0,11.55)],**H)
    r1=Body((-.5,9,-28.5,-13),[(.5,0,11.55),(-.5,0,15.65),(0,.4,13.6+.4*24.5),(0,-.5,13.6-.5*18.5)],**H)
    r2=Body((4,14.4,-24.0,-14.6),[(0,.67,13.55+.67*19.3),(0,-.67,13.55-.67*19.3),(-S_,0,13.55+S_*9.2)],**H)
    bod+=[se,r1,r2]
    wing=Body((-18.95,4,-28.7,-9.45),[(0,-.331,6.28),(0,.331,18.92)],**H)
    wg=Body((-19.4,-12.75,-30.4,-19.1),[(.68,0,12.05+.68*16.6),(-.68,0,12.05-.68*16.6)],**H)
    bk=[(0,.22,10.55+.22*31.2),(0,-.4,10.9-.4*29.6)];s1=Body((-3.9,.4,-31.4,-27.6),bk,**H);s2=Body((5.6,8.95,-31.4,-27.6),bk,**H)
    s3=Body((-7.5,-3.0,-30.1,-26.6),[(0,.14,9.55+.14*29.7)],**H)
    cg=Body((MID-3.3,MID+3.3,-31.1,-24.5),[W_(MID,12.85,.5),E_(MID,12.85,.5)],**H)            # gable over the middle of the front
    bod+=[wing,wg,s1,s2,s3,cg]
    pool=Body((-27.45,-18.5,-28.75,-10.75),[(S_,0,12.83),(0,.37,3.75+.37*28.2)],**H);pn=Body((-27.45,-14.4,-12.6,-7.7),[(S_,0,12.83),(-S_,0,-2.2)],**H)
    por=Body((-1.95,8.95,-43.5,-30.6),[(.337,0,5.35),(-.337,0,7.56)],**H)
    Z=[]
    Z.append(('main',(UW,UE,VS,VN),0,dict(bodies=bod)))
    for i,(v,z,s,h) in enumerate(XE):Z.append((f'e{i}',(UE,EB,v-h,v+h),0,dict(bodies=bod)))
    Z.append(('e3',(UE,EB,*BSE),0,dict(bodies=bod)))
    for i,(v,z,s,u,h) in enumerate(XW):Z.append((f'w{i}',(u,UW,(27.78,4.7)[i],(36.83,13.73)[i]),0,dict(bodies=bod)))
    Z+=[('wing',(-18.5,UW,-28.3,-9.6),0,dict(bodies=bod)),('wg',(-18.95,-13.15,-29.99,-28.3),0,dict(bodies=bod)),('sb',(-7.14,-3.46,-29.66,-28.3),0,dict(bodies=bod)),
        ('sb2',(-3.46,.05,-30.98,-29.6),0,dict(bodies=bod)),('sb3',(6.0,8.5,-30.98,VS),0,dict(bodies=bod)),('sb4',(-5.4,-3.46,-30.48,-29.66),0,dict(bodies=bod)),
        ('box',(-20.2,-18.5,-22.6,-19.6),9.95,dict(par=.16)),('pool',(-27.04,-18.5,-28.37,-11.1),0,dict(bodies=[pool])),('pn',(-27.04,-18.5,-11.1,-8.08),0,dict(bodies=[pn])),('low',(-18.5,-14.3,-9.6,-8.08),0,dict(bodies=[pn])),
        ('porch',(-1.5,8.5,-43.11,-30.98),0,dict(open=True,bodies=[por]))]
    # the outline between the cross gables on the east is wider than the walls: take the strip out
    keep=[]
    cuts=[VS]+sorted([v-h for v,_,_,h in XE]+[v+h for v,_,_,h in XE]+list(BSE))+[VN]
    for a,b_ in zip(cuts[::2],cuts[1::2]):keep.append((f'gap{a:.0f}',(UE,14.6,a,b_),0,dict(open=True,bodies=[main])))
    for i,(v,z,s,h) in enumerate(XE):keep.append((f'lip{i}',(EB,14.6,v-h,v+h),0,dict(open=True,bodies=bod)))
    keep.append(('lip3',(EB,14.6,*BSE),0,dict(open=True,bodies=bod)));keep.append(('nstrip',(-5.4,14.6,VN,47.6),0,dict(open=True,bodies=bod)))
    ZZ=tile(R,Z+keep,('eave',0,dict(open=True,bodies=bod+[pool,pn])))
    def unit(x,k,w=1.05,h=1.42,ac=True,sh=1,**o):
        z=F[k]+(.5 if k==0 else .98);return shop(x,w,z,z+h+(.25 if k==0 else 0),2 if w<1.5 else 5,3,FR,ac=ac and k>0,sh=sh and k>0,depth=.12,glass=GL[(int(abs(x)*7)+k*2)%5],**o)
    dr=lambda x,w=1.0,glass=True,**k:door(x,F[0],w,2.15,LF,FR,glass,**k)
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];nn=nb['name'] if nb else None;o=[];mid=L/2;out=nn is None or nb['o'].get('open')
        lo=min(p0[1],p1[1]) if s in 'EW' else min(p0[0],p1[0]);hi=lo+L;col=WAL;low=n in('pool','pn','low');blk=False
        pair=lambda c,fl=(1,2),t=1.1:[unit(c+e,k) for e in (-t,t) for k in fl]
        rnd=lambda c,w,z0,z1:shop(c,w,z0,z1,0,0,FR,depth=.12,glass=GL[1],round=True)
        def side_(k0=1.0,doors=True):                                      # rooms in pairs, a glazed door under the metal roof
            k=max(1,round(L/6.6));r=[]
            for i,c in enumerate(bays(L,k,.2)):
                r+=pair(c) if L>4.2 else [unit(c,1),unit(c,2)]
                if doors and L>4.2:r+=[shop(c-1.3,1.05,F[0]+.5,F[0]+2.15,2,3,FR,depth=.12,glass=GL[i%5])]+([dr(c+1.2,1.0)] if i%2==0 else [shop(c+1.2,1.05,F[0]+.5,F[0]+2.15,2,3,FR,depth=.12,glass=GL[3])])
            return r
        if n=='main' and s=='S' and lo<1.5 and hi>5:                        # olive middle of the front
            col=DEEP;o=[rnd(X(MID),2.1,5.0,10.1),W(X(MID),1.9,F[0],F[0]+2.3,door=True,frame=FR,leaf=LF,depth=.2,sill=False,head=None)]+[shop(X(MID)+t,.95,F[0]+.1,F[0]+2.3,1,3,FR) for t in (-1.65,1.65)]
        elif n=='main' and s=='N' and L>5:
            blk=True;o=[unit(X(u),k,1.9) for u in (lo+3,lo+L-3) for k in (0,1,2)]+[dr(mid)]+[unit(mid,k,ac=False,sh=0) for k in (1,2)]
        elif n in('sb','sb2','sb3','sb4') or n=='main' and s=='S':
            if s=='S':o=[unit(mid,k,1.05 if L>1.7 else .8,sh=L>2.2) for k in (0,1,2)] if L>1.3 else []
        elif n=='main' and L>1.2:o=side_() if out else []
        elif n=='e0' and s=='E' or n=='wg' and s=='S':
            blk=True;c=X(-16.55) if n=='wg' else mid;o=[rnd(c,1.95,F[2]+.98,F[2]+3.3),unit(c,1,1.95)]+([unit(mid,0,1.95)] if n=='e0' else []);o[0].update(ac=True,sh=1,flat=F[2]+2.3)
        elif n in('e1','e2','e3') and s=='E':
            blk=True;o=pair(mid,t=1.12) if n!='e3' else [unit(x,k) for x in bays(L,4,.6) for k in (1,2)];o+=[unit(mid-1.3,0),dr(mid+1.3)] if n!='e3' else [unit(x,0,1.9) for x in bays(L,3,.6)]
        elif n in('w0','w1') and s=='W':blk=True;o=pair(mid-2.0,t=1.1)+pair(mid+2.0,t=1.1)+[dr(mid),unit(mid-2.6,0),unit(mid+2.6,0)]
        elif n in('e0','e1','e2','e3','w0','w1','wg'):blk=out
        elif n=='wing' and L>2:
            if s=='N':o=side_()
            elif s=='S':
                o=[unit(X(u),k) for u in (-9.6,) for k in (1,2)]+[door(X(-10.6),F[0],1.0,2.15,LF,FR,False)] if L>4 else []
            elif s=='W' and L>1.5:o=[unit(x,2,ac=False,sh=0) for x in bays(L,max(1,round(L/3.4)),.3)]
        elif n=='box' and s=='W':o=[unit(mid,2,1.2,ac=False,sh=0)]
        elif n in('pool','pn'):
            fr_=lambda x,w=1.85:W(x,w,F[0],F[0]+2.2,door=True,frame=FR,leaf=LF,depth=.12,sill=False,head=None,nostep=True)
            if s=='N':o=[] if n=='pool' else [fr_(X(-21.7)),dr(X(-25.5),1.0)]
            elif s=='W':o=[shop(x,2.0,F[0]+.75,F[0]+2.3,5,2,FR,depth=.12,glass=GL[i%5]) for i,x in enumerate(bays(L,max(1,round(L/3)),.4))]
            elif s=='S':o=[shop(x,2.0,F[0]+.75,F[0]+2.3,5,2,FR,depth=.12,glass=GL[2]) for x in bays(L,2,.4)]
        elif n=='low' and s=='N':o=[dr(X(-17.5),1.0)]
        o=[w for w in o if w['x0']>.12 and w['x1']<L-.12]
        def dress(f,L,o):
            if lod or L<.35:return
            a,e=f.ends;zb=max(at(f.low,mid),BZ+.16 if blk else F[0]-.2);r=random.Random(int(L*100)+int(abs(p0[0])*10))
            done=[]
            for v in o:
                if v.get('round'):rounded(f,v,col,8 if L>4.5 else 6)
                elif not v.get('door'):casing(f,v,FR,.1,.03)
                elif v['x1']-v['x0']<1.5:casing(f,v,FR,.14,.03)
                if v.get('round') and v['x1']-v['x0']>1:
                    c=(v['x0']+v['x1'])/2;zs=v['z1']-(v['x1']-v['x0'])/2;w=v['x1']-v['x0']
                    for t in range(1,6):q(f,v['x0']+w*t/6-(.045 if t==3 else .018),v['x0']+w*t/6+(.045 if t==3 else .018),v['z0'],zs-.06,-.085,FR,'wood')
                    k=max(2,round((zs-v['z0'])/.42))
                    for t in range(1,k):q(f,v['x0'],v['x1'],v['z0']+(zs-v['z0'])*t/k-.018,v['z0']+(zs-v['z0'])*t/k+.018,-.08,FR,'wood')
                if v.get('sh'):
                    zt=v.get('flat',v['z1'])
                    for x in (v['x0']-.52,v['x1']+.13):
                        if x>a+.02 and x+.39<e-.02 and not any(w is not v and w['x0']-.12<x+.39 and w['x1']+.12>x and w['z0']<zt and w['z1']>v['z0'] for w in o) and not any(abs(y-x)<.4 and abs(h-v['z0'])<1 for y,h in done):
                            done.append((x,v['z0']));bx(f,x,x+.39,0,.045,v['z0'],zt,OLV,'wood','b')
                            for h in (.08,.53):q(f,x+.06,x+.33,v['z0']+(zt-v['z0'])*h,v['z0']+(zt-v['z0'])*(h+.39),.05,shade(OLV,.88),'wood')
            for v in o:
                if v.get('ac'):
                    c=(v['x0']+v['x1'])/2;z=v['z0'];w=.52;bx(f,c-w,c+w,0,.09,z-.5,z-.09,UNIT,'metal','b')
                    for i in range(1,4):q(f,c-w+.04,c+w-.04,z-.5+i*.1-.01,z-.5+i*.1+.01,.095,shade(UNIT,.72),'metal')
                    if z-.6>at(f.low,c)+.6 and r.random()<.7:
                        for t in (-.42,-.05+r.random()*.2,.4):q(f,c+t,c+t+.05+r.random()*.06,z-.75-r.random()*.35,z-.505,.008,shade(col,.94),'stucco')
            if not out:return
            zt=at(f.top,mid)
            if not low and n!='box':
                for x0,x1,e_,sm in ((a+.002,a+.3,a<.05,f.seam[0]),(e-.3,e-.002,L-e<.05,f.seam[1])):          # olive corner strips
                    if not e_ or sm or L<1.4:continue
                    zc=min(at(f.top,x0+.01),at(f.top,x1-.01))-.25;xa,xb=(x0+.012,x1+.26) if x0<mid else (x0-.26,x1-.012)
                    if zc>zb+2:
                        bx(f,x0,x1,0,.045,zb,zc,OLV,'stucco','bdu')
                        for z_,h_ in ((6.0,.42),(zc-.36,.36)):
                            if z_>zb+.4 and z_+h_<=zc+.01 and not any(w['x0']-.14<xb and w['x1']+.14>xa and w['z0']<z_+h_ and w['z1']>z_ for w in o):bx(f,xa,xb,0,.075,z_,z_+h_-.004,OLV,'stucco','b')
            if blk:
                band(f,o,BZ,BZ+.14,shade(OLV,.95),.07,'stucco')
            rake=[(a_,b_) for a_,b_ in f.top if abs(b_[1]-a_[1])>.3 and b_[0]-a_[0]>.6]
            for a_,b_ in rake:                                                   # olive board under the sloping eaves
                f.poly([(a_[0]+.002,-.03,a_[1]-.52),(b_[0]-.002,-.03,b_[1]-.52),(b_[0]-.002,-.03,b_[1]-.26),(a_[0]+.002,-.03,a_[1]-.26)],'stucco',OLV)
            if n in('e1','e2','w0','w1','e3') and s in 'EW' and L>4 or n=='main' and s=='N':
                zv=max(p_[1] for sg in f.top for p_ in sg)-1.75;P=[(mid+.42*math.cos(math.pi*k/8),zv+.42*math.sin(math.pi*k/8)) for k in range(9)];O=[(mid+.54*math.cos(math.pi*k/8),zv+.54*math.sin(math.pi*k/8)) for k in range(9)]
                f.poly([(x,-.03,z_) for x,z_ in P],'metal',shade(TR,.72));bx(f,mid-.6,mid+.6,0,.06,zv-.1,zv,TR,'wood','b')
                for a_,b_,c_,d_ in zip(P,P[1:],O[1:],O):f.poly([(a_[0],-.05,a_[1]),(d_[0],-.05,d_[1]),(c_[0],-.05,c_[1]),(b_[0],-.05,b_[1])],'wood',TR)
                for k in (.12,.24):w=.42*math.cos(math.asin(k/.42))-.02;q(f,mid-w,mid+w,zv+k-.012,zv+k+.012,.036,shade(TR,.5),'metal')
            if n=='main' and s in 'EW' and L>3:
                for x in (a+.42,e-.42):
                    if not any(w['x0']-.2<x<w['x1']+.2 for w in o):spout(f,x,EV-.3,TR,3.75 if s=='E' or p0[1]<5 else None)
                band(f,o,EV-.42,EV-.14,OLV,.04,'stucco')
            if low and out:
                for x0,x1 in free(f,o,a+.003,e-.003,-.6,F[0]+.42,.16):bx(f,x0,x1,0,.05,-.9,F[0]+.42,'#8d8069','stone','bd')
                if n=='pn' and s=='N':pack(f,X(-19.4),2.85)
            foot=(BLK,'block') if blk else (col,'stucco')
            if not low:                                                          # splashed foot of the wall
                for x0,x1 in free(f,o,a+.32,e-.32,-.6,.75,.16):
                    k=max(1,round((x1-x0)/2.5));X_=[x0+(x1-x0)*i/k for i in range(k+1)]
                    for u_,v_ in zip(X_,X_[1:]):za,ze=f.g(u_)+.26+.1*math.sin(u_*2.1),f.g(v_)+.26+.1*math.sin(v_*2.1);f.poly([(u_,-.012,f.g(u_)-.3),(v_,-.012,f.g(v_)-.3),(v_,-.012,ze),(u_,-.012,za)],foot[1],shade(foot[0],.9))
            if n in('w0','w1') and s=='W':pack(f,mid+.95,2.45)
            if n=='wing' and s=='S' and L>4:
                pack(f,X(-10.6)+.9,2.5)
                for u_ in (-12.0,-8.6):bx(f,X(u_)-.45,X(u_)+.45,.45,.8,f.g(X(u_),.6)-.1,f.g(X(u_),.6)+.95,'#b9bab4','metal','d')
            if n=='wg' and s=='S':
                bx(f,.35,2.9,.06,1.3,f.g(1.5,.7)-.3,f.g(1.5,.7)+1.95,'#84705a','wood','d');q(f,1.6,1.63,f.g(1.5,1.3),f.g(1.5,1.3)+1.85,1.305,'#5d4e3e','wood')
                for x in (3.7,5.2):bx(f,x-.42,x+.42,.35,.7,f.g(x,.5)-.1,f.g(x,.5)+(.85 if x<4 else .6),'#c9cac4','metal','d')
            if n=='main' and s=='S' and lo<1.5 and hi>5:
                c=X(MID);t=.5
                letters(f,'Comfort',c+t,-.01,10.95,.62,0,.08,'paint','#2a3550','serif',lod);letters(f,'INN & SUITES',c+t,-.01,10.6,.24,0,.06,'paint','#2a3550','sans',lod)
                for i_,(dx,dz,rr,cc) in enumerate(((0,0,.44,'#d9702c'),(.1,.07,.27,'#e8b33d'))):f.poly([(c-1.25+dx+rr*math.cos(math.pi*k/9),-.05-.02*i_,11.08+dz+rr*math.sin(math.pi*k/9)) for k in range(18)],'paint',cc)
        return dict(color=col,slot='stucco',ops=o,base=(BZ,'block',BLK) if blk else None,extra=dress)
    B=stand(m,ZZ,lod,-1.0,look,cope=TR,g=g)
    # ---- metal roof over the ground floor
    K=dict(g=g,lod=lod)
    skirt(m,(-8.0,-29.66),(-5.4,-29.66),1.3,ends=(1,0),step=2.4,**K);skirt(m,(-5.4,VS),(MID-2.45,VS),1.42,ends=(1,0),step=2.9,**K);skirt(m,(MID+2.45,VS),(UE,VS),1.42,ext=(0,1.1),ends=(0,0),step=3.2,**K)
    skirt(m,(UE,VS),(UE,BSE[0]-.02),1.1,ext=(1.42,0),ends=(0,1),**K)
    for a,b_ in ((-13.33,1.68),(8.62,16.93),(24.07,39.3)):skirt(m,(UE,a),(UE,b_),1.38,**K)
    skirt(m,(UW,4.68),(UW,-9.6),2.3,ext=(0,-1.6),ends=(1,0),**K);skirt(m,(UW,-9.6),(-14.3,-9.6),1.6,ext=(-2.3,0),ends=(0,0),**K)
    # ---- canopy: deep beam and plastered gable on pairs of thick round columns
    zc=3.92;zt=4.5;ur=8.0;ul=-1.0;v0,v1=-42.75,-32.6;um=3.28
    for u in (-.55,7.55):
        for v in (-42.3,-41.35,-36.3,-35.35) if not lod else (-41.8,-35.8):
            if lod:m.box(u-.4,u+.4,v-.7,v+.7,-1.0,zc,'paint',COL,'du')
            else:column(m,u,v,g(u,v)-.12,zc,.29,12)
    for u in (ul,ur):m.box(u-(0 if u<0 else .5),u+(.5 if u<0 else 0),v0,v1,zc,zt,'stucco',OLV,'u')
    m.box(ul+.5,ur-.5,v0,v0+.5,zc,zt,'stucco',OLV,'lru');m.box(ul+.5,ur-.5,v1-.5,v1,zc,zt,'stucco',OLV,'lru')
    m.poly([(ul+.5,v1-.5,zc+.35),(ur-.5,v1-.5,zc+.35),(ur-.5,v0+.5,zc+.35),(ul+.5,v0+.5,zc+.35)],'stucco',WAL)
    zu=lambda u:5.35+.337*min(u,6.557-u)-.24
    for v,sg in ((v0+.06,1),(v1-.06,-1)):
        P=[(ul,v,zt),(ur,v,zt),(ur,v,zu(ur)),(um,v,zu(um)),(ul,v,zu(ul))];m.poly(P[::sg],'stucco',shade(OLV,1.12))
    # ---- small gabled porch at the door
    vp=-33.3;zr=4.12;hw=2.9;ze=zr-.3*hw
    for sg in (-1,1):
        P=[(MID+sg*hw,vp,ze),(MID,vp,zr),(MID,VS-.02,zr),(MID+sg*hw,VS-.02,ze)];m.poly(P if sg<0 else P[::-1],'metal_panel',MET)
        P=[(MID+sg*hw,vp,ze-.2),(MID,vp,zr-.2),(MID,vp,zr),(MID+sg*hw,vp,ze)];m.poly(P[::-1] if sg<0 else P,'wood',TR)
        P=[(MID+sg*hw,vp,ze-.2),(MID+sg*hw,vp,ze),(MID+sg*hw,VS-.02,ze),(MID+sg*hw,VS-.02,ze-.2)];m.poly(P if sg<0 else P[::-1],'wood',TR)
    m.poly([(MID-hw,VS-.02,ze-.2),(MID+hw,VS-.02,ze-.2),(MID+hw,vp,ze-.2),(MID-hw,vp,ze-.2)],'stucco',WAL)
    m.poly([(MID-hw+.1,vp+.1,ze-.2),(MID+hw-.1,vp+.1,ze-.2),(MID,vp+.1,zr-.2)],'stucco',OLV)
    if lod:return
    for u in (MID-2.45,MID+2.45):column(m,u,vp+.3,g(u,vp)-.12,ze-.2,.15,8)
    for v,sg in ((v0,1),(v1,-1)):                                                                                # returns of the gable at its corners
        for u in (ul,ur):m.box(u-(.25 if u<0 else .75),u+(.75 if u<0 else .25),v-.12*sg if sg>0 else v-.0,(v+.3) if sg>0 else v+.12,zt+.01,zt+.2,'wood',TR,'')
    m.box(-1.6,8.6,-33.2,-30.99,-.8,F[0]-.02,'concrete','#aaa59a','dr')
    for u in (.2,5.7):
        z=F[0]-.02;m.box(u-.24,u+.24,-32.9,-32.42,z,z+.55,'paint',COL,'d');m.box(u-.2,u+.2,-32.86,-32.46,z+.55,z+1.05,'paint','#46603b','d')
    # ---- roofs
    vents(m,B,[(-1.6,v) for v in (-9,1.5,15.5,24.5,40.5)]+[(9.4,v) for v in (-8,-2,12.4,27.5,34.5)]+[(-10,-15.2),(-15.2,-14.2),(-9.2,-23.4)],.45)
    for v in (-6.0,11.8,29.0):fan(m,1.2,v,11.86,.55,.3)
draw.angle=A
build=turned(draw)
