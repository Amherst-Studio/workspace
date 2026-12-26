"""Shared by the batch northwest-condos: town houses of 1968 made of three nearly square blocks that touch at their corners.

One block (block()) is drawn in its own frame (p,q): p along the 18 m side, q across. It has two halves (p>0 and p<0), turned by
180 degrees against each other. In the half p>0 the roof climbs steeply from the eave at q<0 to a ridge, falls gently, drops by an
upright wall of about 1 m and falls on as a flatter low roof to the eave at q>0. So there are four roof slopes round a cross, and
upright walls stand between them. A block is used as it is (turn 0) or turned by 90 degrees (turn 1).

The complex is Puffton Village. MEASURED (2015 public laser scan, fitted block by block, 95 % of the roof points within 15 cm):
block size, the three slopes, ridge and step positions and heights. SEEN in the complex's own public pictures (of the family of
buildings, not of each one): vertical grooved siding painted blue or white, flat board at the foot, tall narrow windows with flat
white frames, triple windows, dark storm doors, concrete stoops, some with a black pipe rail, parged foundation, light ribbed metal
roof with snow guards, a tall glass strip on a gable, air conditioners. INVENTED: which window sits where on each wall
beyond the order seen at one seam, meters, lamps, mail boxes, vents. Door places follow the steps listed in the records."""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_route9_2_common import *

NAME,IDS='cloud_northwest_condos_common',[]
ANG=7.8
PW,QW=9.0,7.6          # half size of the walls
PR,QR=9.12,7.8         # half size of the roof
QRIDGE,QSTEP=3.04,.29
S1,S2,S3=.885,.325,.196
TH=.14                  # thickness of the roof

SIDING='#648c97';WHITE_SIDING='#d8d6ce';TRIM='#eceae4';STORM=('#473a2b','#42362a','#4d3b2c')
FOUND='#c3c3bc';CONC='#c0bdb2';ASPHALT='#97948c';GUARD='#85898a';IRON='#222423'
GLASSES=('#2c3b43','#38474c','#28343c','#44504f','#585a50')
# light ribbed metal in three tones, judged on the 2025 aerials against the walks and the asphalt
ROOF_LIGHT,ROOF_MIDDLE,ROOF_MID='#c2c4c3','#adafae','#999b9a';ROOF=ROOF_LIGHT
SILL=.36                 # floor and door sill above the building's zero
FOOT=.28                 # top of the foundation

def ground(id_,ring,seat=0.):
    """g(u,v): ground beside the walls, from scan/ground-northwest-condos.txt. ring: the outline in the building frame."""
    p=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'scan','ground-northwest-condos.txt');s=open(p).read().split(f'## {id_}\n')[1].split('## ')[0]
    up=float(s.split('raised ')[1].split()[0]);E=[]
    for l in s.splitlines():
        if l.startswith('edge '):
            k=int(l.split()[1]);h=[float(x)+up-seat for x in l.split(': ')[1].split()];E.append((ring[k],ring[(k+1)%len(ring)],h if len(h)>1 else h*2))
    def g(u,v):
        W_=[];Z=0.
        for a,b,h in E:                                                # weighted by nearness, so there is no jump
            L=math.dist(a,b) or 1;t=max(0,min(1,((u-a[0])*(b[0]-a[0])+(v-a[1])*(b[1]-a[1]))/L/L));d=math.dist((u,v),(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))
            x=t*(len(h)-1);k=min(int(x),len(h)-2);w=1/(d+.3)**4;W_.append(w);Z+=w*(h[k]+(h[k+1]-h[k])*(x-k))
        return Z/sum(W_)
    return g

class Block:
    """c: centre (u,v); turn: 0 long side along u, 1 along v; ridge: height of the two ridges; low: height of the low roof at the step;
    step: where the step is (q); own: {half: roof section} for a half whose scan shows another section, as points (q, height) from one
    eave to the other in that half's own sense (two points at one q are a step)."""
    def __init__(s,c,turn,ridge,low,step=QSTEP,own=None):
        s.c=c;s.turn=turn;s.zr=ridge
        std=[(-QR,ridge+S1*(-QR+QRIDGE)),(-QRIDGE,ridge),(step,ridge-S2*(step+QRIDGE)),(step,low),(QR,low-S3*(QR-step))]
        s.prof={h:(own or {}).get(h,std) for h in (1,-1)}
    def uv(s,p,q_):return (s.c[0]+p,s.c[1]+q_) if not s.turn else (s.c[0]-q_,s.c[1]+p)
    def pq(s,u,v):
        du,dv=u-s.c[0],v-s.c[1];return (du,dv) if not s.turn else (dv,-du)
    def zE(s,q_,half=1):
        """Top of the roof of one half, q in that half's own sense."""
        P=s.prof[half]
        for (a,za),(e,ze) in zip(P,P[1:]):
            if q_<e and e>a:return za+(ze-za)*(q_-a)/(e-a)
        (a,za),(e,ze)=P[-2],P[-1];return za+(ze-za)*(q_-a)/(e-a)
    def z(s,half,q_):return s.zE(q_*half,half)
    def breaks(s,half):return [q_ for q_,_ in s.prof[half][1:-1]]
    def steps(s,half):
        """(q, upper height, lower height) of each step of one half."""
        P=s.prof[half];return [(a,za,ze) for (a,za),(e,ze) in zip(P,P[1:]) if a==e]
    def cover(s,u,v):
        """Roof height here if (u,v) is inside this block's walls, else None."""
        p,q_=s.pq(u,v)
        if abs(p)>PW+.01 or abs(q_)>QW+.01:return None
        return s.z(1 if p>=0 else -1,q_)

def crossings(b):
    """q where the two halves change which one is higher."""
    out={0.,-QR,QR,-QW,QW,*[k*q_ for h in (1,-1) for q_ in b.breaks(h) for k in (h,1,-1)]}
    X=[-QR+i*.01 for i in range(int(2*QR/.01)+1)]
    for x0,x1 in zip(X,X[1:]):
        d0=b.z(1,x0)-b.z(-1,x0);d1=b.z(1,x1)-b.z(-1,x1)
        if d0*d1<0 or (d0-.25)*(d1-.25)<0 or (d0+.25)*(d1+.25)<0:out.add(round(x1,2))
    return sorted(out)

def roofs(m,b,lod,color):
    edge=TRIM
    cuts=crossings(b)
    for half in (1,-1):
        T=Mesh()                                                       # drawn as the half p>0, then turned by 180 degrees
        P_=b.prof[half];S=[(a,za,e,ze) for (a,za),(e,ze) in zip(P_,P_[1:]) if e>a]
        for n_,(a,za0,e,ze0) in enumerate(S):
            zf=lambda t,a=a,za0=za0,e=e,ze0=ze0:za0+(ze0-za0)*(t-a)/(e-a)
            drop=n_+1<len(S) and abs(S[n_+1][1]-ze0)>.05                  # this sheet ends at a step: it runs a little over it
            ends=(n_==0,drop or n_==len(S)-1)
            if drop:e+=.2
            za,zb=zf(a),zf(e)
            T.poly([(0,a,za),(PR,a,za),(PR,e,zb),(0,e,zb)],'metal_panel',color)
            if not lod:
                T.poly([(0,e,zb-TH),(PR,e,zb-TH),(PR,a,za-TH),(0,a,za-TH)],'wood',shade(edge,.86))
                x=.15
                while x<PR-.05:                                        # ribs down the slope
                    T.poly([(x-.024,a,za+.004),(x,a,za+.018),(x,e,zb+.018),(x-.024,e,zb+.004)],'metal_panel',shade(color,1.0))
                    T.poly([(x,a,za+.018),(x+.024,a,za+.004),(x+.024,e,zb+.004),(x,e,zb+.018)],'metal_panel',shade(color,.9))
                    x+=.3
            P=[(PR,a,za-TH),(PR,e,zb-TH),(PR,e,zb),(PR,a,za)];T.poly(P,'wood',edge)
            C=[a]+[c for c in cuts if a+.02<c<e-.02]+[e];R=[]         # along p=0: the edge shows where this half is the higher
            for c0,c1 in zip(C,C[1:]):
                mid=(c0+c1)/2
                if zf(mid)>b.zE(-mid,-half)+.02:
                    if R and R[-1][1]==c0:R[-1][1]=c1
                    else:R.append([c0,c1])
            for c0,c1 in R:
                P=[(-.012,c0,zf(c0)),(-.012,c1,zf(c1)),(-.012,c1,zf(c1)-TH),(-.012,c0,zf(c0)-TH)];T.poly(P,'wood',edge)
            for j,(y,sg) in enumerate(((a,-1),(e,1))):
                if not ends[j]:continue
                z_=zf(y);p0=0
                P=[(p0,y,z_-TH),(PR,y,z_-TH),(PR,y,z_),(p0,y,z_)];T.poly(P if sg<0 else P[::-1],'wood',edge)
        m.add(T,yaw=0 if half>0 else math.pi)

def profile_(fn,L,breaks):
    X=sorted({0.,L,*[x for x in breaks if .01<x<L-.01]})
    return [[(a,fn(a+1e-4)),(b,fn(b-1e-4))] for a,b in zip(X,X[1:])]

def window(x,w,z0,z1,n,bars=(0,1),grp=None,**k):
    return dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z1,bars=bars,frame=TRIM,glass=GLASSES[n%5],depth=.07,sill=False,head=None,grp=grp,**k)

def triple(x,z0,z1,n,key):
    """Three tall windows side by side behind one frame."""
    return [window(x+i*.84,.76,z0,z1,n+i+1,grp=key) for i in (-1,0,1)]

def frames(f,o,fe=.085,d=.03):
    """Flat white frames round the openings; windows of one group share theirs. A door's jambs run up to the soffit."""
    G={}
    for k,w in enumerate(o):G.setdefault(w.get('grp') or k,[]).append(w)
    for W in G.values():
        x0,x1,z0,z1=W[0]['x0'],W[-1]['x1'],W[0]['z0'],W[0]['z1']
        if W[0].get('door'):
            for a,e in ((x0-.075,x0),(x1,x1+.075)):q(f,a,e,z0,min(at(f.top,a),at(f.top,e,False))-.012,d,TRIM,'paint')
            q(f,x0,x1,z1,z1+.07,d,TRIM,'paint');continue
        for a,e in [(x0-fe,x0),(x1,x1+fe)]+[(a['x1'],b['x0']) for a,b in zip(W,W[1:])]:q(f,a,e,z0,z1,d,TRIM,'paint')
        q(f,x0-fe,x1+fe,z1,z1+fe,d,TRIM,'paint');q(f,x0-fe,x1+fe,z0-fe,z0,d,TRIM,'paint')
        for a,e,zz in ((x0-fe,x1+fe,z1+fe),):f.poly([(a,-d,zz),(e,-d,zz),(e,0,zz),(a,0,zz)],'paint',TRIM)
        for a,s_ in ((x0-fe,-1),(x1+fe,1)):
            P=[(a,-d,z0-fe),(a,0,z0-fe),(a,0,z1+fe),(a,-d,z1+fe)];f.poly(P if s_<0 else P[::-1],'paint',TRIM)

def grooves(f,o,color,base,L):
    """The vertical grooves of the plywood siding, 20 cm apart."""
    x=.2
    while x<L-.13:
        lo=max(at(f.low,x),FOOT+.2 if base else at(f.low,x));hi=min(at(f.top,x-.007),at(f.top,x+.007,False))-.004
        gaps=[]
        for w in o:
            if w['x0']-.1<x<w['x1']+.1:gaps.append((w['z0']-.09,99 if w.get('door') else w['z1']+.09))
        z=lo
        for a,e in sorted(gaps)+[(99,99)]:
            if min(a,hi)-z>.06:q(f,x-.007,x+.007,z,min(a,hi),.004,shade(color,.82),'paint')
            z=max(z,e)
        x+=.2

def footboard(f,o,color,L):
    """The flat board in the wall's colour above the foundation."""
    for x0,x1 in free(f,[w for w in o if w.get('door')],.012,L-.012,FOOT,FOOT+.2,.08):
        bx(f,x0,x1,0,.022,FOOT,FOOT+.2,shade(color,.96),'paint','bd')

def condenser(f,x,d=.45,color='#a9aca8'):
    """The shared one, with the pipe's two boxes kept from sharing a bottom face."""
    z=f.g(x,d+.4);bx(f,x-.5,x+.5,d-.05,d+.9,z-.5,z+.06,'#9d9a92','concrete','b');bx(f,x-.4,x+.4,d,d+.8,z+.06,z+.86,color,'metal_panel','')
    f.tube((x,-d-.4,z+.86),(x,-d-.4,z+.9),.3,n=10,slot='metal',color='#5f6362');bx(f,x-.03,x+.03,0,.06,z+.3,z+1.3,'#d5d3ca','metal','')
    bx(f,x-.02,x+.02,.06,d+.02,z+.32,z+.36,'#d5d3ca','metal','')

def block(m,b,lod,g,others,color,roofc,seed=0):
    """One block into m (building frame). g(u,v): ground; others: the other blocks of the building."""
    T=Mesh()
    G=lambda p,q_:g(*b.uv(p,q_))
    def cover(p,q_):
        u,v=b.uv(p,q_);h=[z for o in others for z in [o.cover(u,v)] if z is not None]
        return max(h) if h else None
    def wall(p0,p1,top,breaks,ops,extra=None,low=None,base=True,corners=(False,False)):
        L=math.dist(p0,p1);ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L
        at_=lambda x,d:(p0[0]+ux*x+uy*d,p0[1]+uy*x-ux*d)
        if low is None:                                                # outer wall: down to the ground or to the roof next door
            C=[cover(*at_(x*.05+.025,.06)) for x in range(int(L/.05))]
            br=[i*.05 for i in range(1,len(C)) if (C[i] is None)!=(C[i-1] is None)]
            lowf=lambda x:(lambda c:-1.5 if c is None else c-.05)(C[min(int(x/.05),len(C)-1)])
            lo=profile_(lowf,L,br+list(breaks));hidden=lambda x:C[max(0,min(int(x/.05),len(C)-1))] is not None
        else:lo=profile_(low,L,breaks);hidden=lambda x:False
        xs=list(breaks)+[p[0] for s_ in lo for p in s_]                # and where the roof next door crosses this one
        for (xa,za),(xb,zb) in lo:
            for x0,x1 in zip(*[sorted({xa,xb,*[t for t in breaks if xa<t<xb]})[k:] for k in (0,1)]):
                d0=top(x0+1e-4)-(za+(zb-za)*(x0-xa)/(xb-xa));d1=top(x1-1e-4)-(za+(zb-za)*(x1-xa)/(xb-xa))
                if d0*d1<0:xs.append(x0+(x1-x0)*d0/(d0-d1))
        lo=profile_(lambda x,lo=lo:at(lo,x),L,xs);tp=profile_(lambda x:max(top(x),at(lo,x)),L,xs)
        def fn(f,L):
            f.ends=(0,L);f.top=tp;f.low=lo;f.seam=(False,False);f.g=lambda x,d=.3:G(*at_(x,d))
            keep=[o for o in ops if not any(hidden(x) for x in (o['x0']-.3,(o['x0']+o['x1'])/2,o['x1']+.3))]
            o=upwall(f,lo,tp,color,keep,lod,'paint',(FOOT,'concrete',FOUND) if base else None)
            f.near=lambda x,d,at_=at_:cover(*at_(x,d)) is not None
            if lod:return
            for i,(x,sg) in enumerate(((0,1),(L,-1))):
                if corners[i] and not hidden(min(max(x+sg*.1,0),L-.01)):
                    a_,b_=sorted((x+sg*.002,x+sg*.16));z1=min(at(tp,a_),at(tp,b_,False))-.01
                    a_,b_=(.002,.09) if sg>0 else (L-.09,L-.002)
                    bx(f,a_,b_,0,.028,FOOT+.2,z1,TRIM,'wood','bdu')
                    if i==1:bx(f,L-.002,L+.028,0,.028,FOOT+.2,z1,TRIM,'wood','bdu')
            frames(f,o);grooves(f,o,color,base,L)
            if base:footboard(f,o,color,L)
            if extra:extra(f,L,o,hidden)
        face(T,p0,p1,fn)

    def doorstep(f,o,rail):
        """Concrete slab with steps down to the walk, lamp and mail box."""
        x=(o['x0']+o['x1'])/2;zg=f.g(x,.6);z=max(o['z0']-.02,zg+.06)
        bx(f,x-.8,x+.8,0,.95,zg-.5,z,CONC,'concrete','bd')
        n=min(3,max(1,round((z-zg)/.17)));h=(z-zg)/n;d=.95
        for i in range(1,n):
            bx(f,x-.62,x+.62,d,d+.3,zg-.5,z-h*i,shade(CONC,1-.05*i),'concrete','bd');d+=.3
        def walk(d0,d1):
            z0,z1=f.g(x,d0)+.025,f.g(x,d1)+.025;f.poly([(x-.55,-d1,z1),(x+.55,-d1,z1),(x+.55,-d0,z0),(x-.55,-d0,z0)],'concrete',ASPHALT)
            for s_,xx in ((-1,x-.55),(1,x+.55)):
                P=[(xx,-d0,z0),(xx,-d1,z1),(xx,-d1,z1-.3),(xx,-d0,z0-.3)];f.poly(P if s_<0 else P[::-1],'concrete','#64625d')
        for d0,d1 in ((d-.08,2.3),(2.3,3.3)):
            if not any(f.near(x+t,d1+.2) for t in (-.7,0,.7)):walk(d0,d1)
        if rail:
            xr=x+.74
            for dd,zz in ((.1,z),(.9,z),(d+.15,zg)):f.tube((xr,-dd,zz-.05),(xr,-dd,zz+.86),.022,n=5,slot='metal',color=IRON)
            f.tube((xr,-.05,z+.86),(xr,-.9,z+.86),.022,n=5,slot='metal',color=IRON);f.tube((xr,-.9,z+.86),(xr,-d-.15,zg+.86),.022,n=5,slot='metal',color=IRON)
            f.tube((xr,-.1,z+.45),(xr,-.9,z+.45),.014,n=4,slot='metal',color=IRON)
        xl=o['x1']+.17
        bx(f,xl,xl+.16,0,.11,SILL+1.62,SILL+1.84,'#d9d7cf','metal','b');q(f,xl+.03,xl+.13,SILL+1.66,SILL+1.79,.116,'#cfd0c0','lit_glass')
        bx(f,xl,xl+.2,0,.07,SILL+1.15,SILL+1.4,'#2e302f','metal','b')
    def eave_extra(sg):
        def extra(f,L,o,hidden):
            for d_ in o:
                if d_.get('door'):doorstep(f,d_,(seed+sg+int(d_['x0']>L/2))%3==0)
        return extra

    # ---- the two eave walls (doors): q=-QW from p=-PW to PW, and q=+QW the other way
    for sg,p0,p1 in ((-1,(-PW,-QW),(PW,-QW)),(1,(PW,QW),(-PW,QW))):
        L=2*PW
        pof=lambda x,sg=sg:(x-PW) if sg<0 else (PW-x)
        xof=lambda p,sg=sg:(p+PW) if sg<0 else (PW-p)
        top=lambda x,sg=sg,pof=pof:b.z(1 if pof(x)>=0 else -1,sg*QW)-.14
        ops=[];Z0=SILL+.4
        for k,half in enumerate((1,-1)):
            steep=b.z(half,sg*QW)<b.z(-half,sg*QW)
            x=xof(half*3.65);Z1=min(SILL+2.1,b.z(half,sg*QW)-.14-.1)  # heads under this half's eave
            ops.append(dict(x0=x-.47,x1=x+.47,z0=SILL,z1=Z1,door=True,leaf=STORM[(seed+k+sg)%3],frame=STORM[(seed+k+sg)%3],depth=.1,glass=GLASSES[(k+seed)%5],head=None,sill=False))
            ops.append(window(xof(half*1.45),.78,Z0,Z1,seed+k+1+2*(sg>0)))
            if steep:ops+=triple(xof(half*6.45),Z0,Z1,seed+k+(sg>0),f't{k}')
            else:ops.append(window(xof(half*6.3),.78,Z0,Z1,seed+k+3))
        ops.sort(key=lambda o:o['x0'])
        wall(p0,p1,top,[PW],ops,eave_extra(sg),corners=(True,True))
    # ---- the two gable end walls: p=+PW and p=-PW
    for half,p0,p1 in ((1,(PW,-QW),(PW,QW)),(-1,(-PW,QW),(-PW,-QW))):
        L=2*QW;xq=lambda qq:qq+QW                                      # qq: q in the half's own sense
        top=lambda x,half=half:b.zE(x-QW,half)-.14
        br=[xq(t) for t in b.breaks(half)]
        k=seed+(half>0);strip=(k%2==0)
        ops=[window(xq(-5.7),.78,SILL+.4,SILL+2.1,k),window(xq(-1.3),.78,SILL+.55,SILL+2.05,k+1),
             window(xq(3.2),.78,SILL+.5,SILL+1.95,k+2),window(xq(5.35),.7,SILL+.5,SILL+1.95,k+3,grp='pair'),window(xq(6.13),.7,SILL+.5,SILL+1.95,k+4,grp='pair'),
             window(xq(-4.6),.75,3.15,4.45,k+1),window(xq(-.95),.75,3.45,4.9,k+3)]
        if strip:ops.append(window(xq(-2.55),.42,2.85,5.95,k+2,bars=(0,3)))
        else:ops.append(window(xq(-2.9),.75,3.5,4.85,k+2))
        ops.sort(key=lambda o:o['x0'])
        def extra(f,L,o,hidden,half=half,k=k):
            for n_,w in enumerate(o):                                   # air conditioners in two of the windows
                if (k+n_)%4==1 and w['x1']-w['x0']>.6:
                    x=(w['x0']+w['x1'])/2;z=w['z0']+.01
                    bx(f,x-.3,x+.3,-.08,.28,z,z+.4,'#d3d2ca','metal','');q(f,x-.25,x+.25,z+.05,z+.34,.285,'#8b8e8b','metal')
            end=xq(4.1) if half>0 else .65                              # meters clear of the windows: between two of them, or at the steep end
            if not hidden(end) and not hidden(end+.7):meter(f,end,n=2)
            x=L*.5+1.0
            if not hidden(x) and not any(f.near(x+t,d) for t in (-.5,.5) for d in (.5,1.4)):condenser(f,x,.35)
            x=L*.5-3.6
            if k%2 and not hidden(x) and not any(f.near(x+t,d) for t in (-.5,.5) for d in (.5,1.4)):condenser(f,x,.35)
        wall(p0,p1,top,br,ops,extra,corners=(True,True))
    # ---- the upright walls on the roof: at the two steps
    for half in (1,-1):
        for qs,za,zb in b.steps(half):
            if za-zb<.2:continue
            p0,p1=((PW,qs),(0.,qs)) if half>0 else ((-PW,-qs),(0.,-qs))
            wall(p0,p1,lambda x,za=za:za-.14,[],[],low=lambda x,zb=zb:zb-.03,base=False,corners=(True,False))
    # ---- and along the middle, facing the lower half
    cuts=crossings(b)                                             # out to the eave ends, so the seam is closed
    R=[]
    for a,e in zip(cuts,cuts[1:]):
        mid=(a+e)/2;d=b.z(1,mid)-b.z(-1,mid);s_=1 if d>.03 else -1 if d<-.03 else 0
        if R and R[-1][2]==s_:R[-1][1]=e
        else:R.append([a,e,s_])
    for a,e,s_ in R:
        if not s_ or e-a<.05:continue
        br0=[t for t in {k*q_ for h in (1,-1) for q_ in b.breaks(h) for k in (h,)} if a+.02<t<e-.02]
        if s_>0:                                                       # half p>0 is higher: wall faces -p, x runs from q=e down to a
            p0,p1=(0.,e),(0.,a);qx=lambda x,e=e:e-x;xq=lambda t,e=e:e-t
        else:
            p0,p1=(0.,a),(0.,e);qx=lambda x,a=a:a+x;xq=lambda t,a=a:t-a
        hi=lambda x,s_=s_,qx=qx:b.z(s_,qx(x))-.14
        lo=lambda x,s_=s_,qx=qx:b.z(-s_,qx(x))-.03
        t=-2.3*s_                                                      # small upper window above the low roof next door
        z3=b.z(-s_,t)                                                  # the roof below it
        ops=[window(xq(t),.75,z3+.22,z3+1.25,seed+2)] if a+.6<t<e-.6 else []
        wall(p0,p1,hi,[xq(t_) for t_ in br0],ops,low=lo,base=False)
    # ---- roofs and what stands on them
    roofs(T,b,lod,roofc)
    if not lod:
        for half in (1,-1):
            S=Mesh()
            for p,q_ in ((2.2,-2.3),(2.9,-2.3),(6.3,-1.4),(2.0,4.2)):
                z=b.zE(q_,half);S.tube((p,q_,z-.1),(p,q_,z+.28),.06,n=7,slot='metal',color='#8b8e8d')
            S.box(6.9,7.3,-2.4,-2.0,b.zE(-2.0,half)-.05,b.zE(-2.4,half)+.14,'metal','#a0a3a0','d')
            # snow guards in two small rows above the doors: this half's doors lie under this half's two eaves
            for y,dy in ((-QR+.75,.36),(QR-.75,-.36)):
                for row,n_ in ((0,4),(1,3)):
                    for i in range(n_):
                        x=3.65-.45+.3*i+.15*row;yy=y+dy*row;z=b.zE(yy,half)
                        S.box(x-.03,x+.03,yy-.03,yy+.03,z-.02,z+.055,'metal',GUARD,'d')
            T.add(S,yaw=0 if half>0 else math.pi)
    m.add(T,at=(b.c[0],b.c[1],0),yaw=math.pi/2 if b.turn else 0)

def building(id_,blocks,color=SIDING,roofc=ROOF,seed=0):
    """build() for a building of three blocks; blocks: list of Block arguments. roofc: one tone, or one for each block."""
    B=[Block(*a) for a in blocks]
    def draw(m,b,lod,pieces):
        g=ground(id_,uv(b['ring'],ANG))
        for i,bl in enumerate(B):block(m,bl,lod,g,[o for o in B if o is not bl],shade(color,(1.0,.975,1.02)[i]),roofc if isinstance(roofc,str) else roofc[i],seed+i*3)
    draw.angle=ANG
    return turned(draw)
