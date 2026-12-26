"""University Village, family housing of the University of Massachusetts Amherst (not a landmark itself): one generator for all blocks.
Read: 15 buildings with 150 homes, made of modules (Signature Building Systems); two-bedroom homes of about 1,000 square feet, all-electric,
 playgrounds, community centre (RFS Engineering); the usual home is a townhouse on two floors, the homes for people with disabilities are on one
 floor in the manner of a ranch house (summary of the same pages). Opened in August 2022.
Seen in the photographs of the finished village on the maker's page (signaturebuildingsystems.com, student housing, modular townhouses; one from
 the ground, one from the air over the north-west corner; looked at, not copied):
 fronts and backs: every home has its own colour and its own siding; upright boards with two single windows upstairs take turns with lap siding with
 one paired window; taupe, grey, light grey and cream in ONE fixed order along the row (ORDER below), a row near the east end has the order turned
 round; white boards between the homes, white band between the floors on the homes with upright boards only; white windows with a small grid in the
 upper half; dark red doors, single or in pairs, in a white panel; small sloping hoods with dark shingles, a white beam and slanting white braces;
 concrete landing with one step and bent black pipe rails; black wall lanterns; behind: door and window side by side in a white panel, no hood, heat
 pumps on stands. Grey shingles, white gutters, two white downspouts a side; on the front slope near the ridge a white pipe and up to three low
 black vents a home. End walls: upright boards, a band at the eaves, lap siding in the triangle, one small window. The low annex at one end is an open
 shelter with white posts, at the other end a closed room with two white doors and a heat pump at the side. Homes on one floor: a corner porch
 with white posts under the main roof, one paired window, a ramp. Street lamps: black posts with a glass acorn.
Measured in the public laser scan of 14 May 2024, all blocks laid on top of each other: ten homes of 4.25 m each in a row (150 homes in 15 blocks);
 walls 12.1 m apart, ridge 9.28 m, roof pitch 1 in 2, eaves 5.95 m; place, width and slope of every hood (1.4 m deep, 2.8 to 3.0 m high); stoops
 in front and behind, .35 m high with a step; the heat pumps up to 1.65 m; annexes with a lean-to roof at both ends; on four blocks the homes at the
 ends are on one floor (ridge 6.28 m) with a landing of 2.2 x 2.4 m; the porch there reaches 1.9 m in under the roof and is 4.4 m wide.
Inferred: the colours of the two hidden homes in the middle of the rows with homes on one floor; the closed end of the blocks the photographs do not show
 (each thin file says which); storeys of 2.8 m; the exact shades, between a photograph in the sun and one in the shade; places of the lamps.
Invented: what stands in the open shelters and beside the doors, blinds, the light dirt near the ground (the village is four years old)."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_newer_common import *
from cloud_apartments import bike,pot,chair,table,grill,hsh
NAME,IDS='cloud_newer_2_villagecommon',[]
FL=.38;Z2=3.18;U=4.25;TR='#dddbd4';CONC='#c4bfb2';GLS=('#36444a','#3f4e54','#303d43','#46555a');DK='#25282a';RED='#642022';ROOF='#959390';HOOD='#50545a'
TAUPE,GREY,LIGHT,CREAM='#8b8073','#a6a29b','#bbb7ad','#d3d0c8';BB,LAP='board_batten','clapboard'
# homes from left to right as one stands before the doors
ORDER=dict(row=((TAUPE,BB),(GREY,LAP),(LIGHT,BB),(CREAM,LAP),(TAUPE,BB),(LIGHT,BB),(TAUPE,LAP),(LIGHT,BB),(CREAM,LAP),(TAUPE,BB)),
    wings=((LIGHT,BB),(GREY,LAP),(TAUPE,BB),(CREAM,LAP),(GREY,LAP),(TAUPE,BB),(CREAM,LAP),(LIGHT,BB)))
DOORAT=(3.4,5.0,9.3,13.55,17.8);PUMP=(.85,7.5,11.75,15.95,20.25)
STUFF=('#4d6b8a','#4b5450','#6b504a','#4c5a64','#aeaa9e','#5a5d5f','#857660')
def placed(draw,A,dx=0.,dy=0.):
    """build() for a drawing in the frame of the block (u along the row, v towards the front doors), turned by A and moved by dx, dy."""
    def build(b,lod,m,pieces):f=Mesh();draw(f,lod);m.add(f,at=(dx,dy,0),yaw=math.radians(A))
    return build
def ground(key,origin,zero,A,dx=0.,dy=0.):
    r,z=outline(key,origin);h=ground_of(r,[a-zero for a in z]);a=math.radians(A);c,s=math.cos(a),math.sin(a)
    return r,z,(lambda u,v:h(dx+u*c-v*s,dy+u*s+v*c))
def foot(kind,A,dx=0.,dy=0.):
    """The walls of the block in map axes."""
    if kind=='row':P=[(-21.25,-6.05),(21.25,-6.05),(21.25,-3.3),(24.35,-3.3),(24.35,3.3),(21.25,3.3),(21.25,6.05),(-21.25,6.05),(-21.25,3.3),(-24.35,3.3),(-24.35,-3.3),(-21.25,-3.3)]
    else:
        H=[(17,-6.05),(17,-4.25),(25.55,-4.25),(25.55,-1.3),(28.65,-1.3),(28.65,5.3),(25.55,5.3),(25.55,7.95),(17,7.95),(17,6.05)];P=H+[(-u,v) for u,v in H[::-1]]
    a=math.radians(A);c,s=math.cos(a),math.sin(a);return [(round(dx+u*c-v*s,2),round(dy+u*s+v*c,2)) for u,v in P]

def side_(m,sd,u0,u1,v,fn):
    """Wall from u0 to u1 at v that looks to sd (1 front, -1 back). fn(f, L, X), X(u) = place along the wall."""
    if sd>0:face(m,(u1,v),(u0,v),lambda f,L:fn(f,L,lambda u:u1-u))
    else:face(m,(u0,v),(u1,v),lambda f,L:fn(f,L,lambda u:u-u0))
def win(x,w,z0,z1,n=1,k=0,h=1):return W(x,w,z0,z1,bars=(n-1,h),sill=False,head=None,frame=TR,glass=GLS[int(k*97)%4],depth=.06)
def door(x,k,color,z0=FL,h=2.05,gl=False):return W(x,.92,z0,z0+h,bars=(0,0),sill=False,head=None,frame=TR,glass=GLS[1] if gl else color,depth=.07,dr=color,gl=gl)
def clad(f,L,z0,z1,c,ops,lod,slot,base=None,top=False):
    """Wall with its windows, casings and doors."""
    if lod:q(f,0,L,z0,z1,0,c,slot);[q(f,o['x0'],o['x1'],o['z0'],o['z1'],.03,o.get('dr') or o['glass'],'paint' if o.get('dr') else 'glass') for o in ops];return
    wall(f,L,z0,z1,c,ops,lod,slot);weather(f,L,z0,z1,c,ops,slot,z0<.5 if base is None else base)
    for o in ops:
        a,b,c0,c1=o['x0'],o['x1'],o['z0'],o['z1'];t=.1
        bx(f,a-t,b+t,0,.045,c1,c1+t+.02,TR,'paint','b');[bx(f,x,x+t,0,.035,c0,c1,TR,'paint','bdu') for x in (a-t,b)]
        if not o.get('dr'):
            bx(f,a-t-.03,b+t+.03,0,.06,c0-.1,c0,TR,'paint','b')
            n=o.get('bars',(0,0))[0]+1;w=(b-a)/n;t_=rnd();zm=(c0+c1)/2
            for i in range(n):
                p,r=a+i*w+.05,a+(i+1)*w-.05
                if o.get('grid',1):q(f,(p+r)/2-.012,(p+r)/2+.012,zm,c1-.05,-.028,TR,'wood');q(f,p,r,(zm+c1)/2-.012,(zm+c1)/2+.012,-.028,TR,'wood')
                if t_<.45:h=(c1-c0)*(.2+.6*rnd() if t_<.25 else .48);q(f,p,r,c1-h,c1-.05,-.045,mix('#b9b6ab','#8f9290',rnd()),'paint')       # blinds
        else:
            d=o['dr']
            o['gl'] or q(f,a,b,c0,c1,-.062,d,'paint')
            if o['gl']:q(f,a+.09,b-.09,c0+.09,c0+.75,-.03,d,'wood')
            else:
                for i in (0,1):
                    q(f,a+.17+i*.32,a+.42+i*.32,c1-.42,c1-.24,-.05,GLS[1],'glass')
                    for h0,h1 in ((.2,.75),(.88,1.5)):q(f,a+.15+i*.33,a+.44+i*.33,c0+h0,c0+h1,-.055,shade(d,.82),'wood')
            q(f,a,b,c0,c0+.04,-.02,'#8f8c80','metal');bx(f,b-.17,b-.12,-.05,.0,c0+.95,c0+1.1,'#8f8c80','metal')
def part(f,x0,x1,z0,z1,c,ops,lod,slot):
    """clad() for the stretch x0 to x1 of a wall."""
    if x1-x0<.02:return
    g=Mesh();clad(g,x1-x0,z0,z1,c,[dict(o,x0=o['x0']-x0,x1=o['x1']-x0) for o in ops if o['x0']>=x0-.01 and o['x1']<=x1+.01],lod,slot);f.add(g,at=(x0,0,0))
# ------------------------------------------------------------ four years of rain and feet (near model only)
WS=[0.]
def rnd():WS[0]+=1;return hsh(WS[0],WS[0]*.37,7.1)
def mix(a,b,t):return '#'+''.join(f'{int(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t):02x}' for i in (1,3,5))
def dice(seed,*a):return hsh(seed*1.31+.7,sum(x*(1+.618*i) for i,x in enumerate(a)),a[0]*.53+len(a))
MUD,MOSS='#4d463b','#4c5341'
def gaps(L,O,z0,z1,e=.13):
    """Stretches of a wall between the openings that reach into z0 to z1."""
    x=.0;o=[]
    for a,b in sorted((o_['x0']-e,o_['x1']+e) for o_ in O if o_['z0']<z1 and o_['z1']>z0):
        if a-x>.12:o.append((x,a))
        x=max(x,b)
    return o+([(x,L)] if L-x>.12 else [])
def ragged(f,x0,x1,z0,h,d,c,slot,up=1,step=.22):
    """Strip with an uneven edge along z0, up or down; the edge wanders, it does not jump."""
    n=max(1,round((x1-x0)/step));H=[];v=.55+.35*rnd()
    for i in range(n+1):v=min(1,max(.4,v+(rnd()-.5)*.38));H.append(h*v)
    X=[x0+(x1-x0)*(i+(.35*(rnd()-.5) if 0<i<n else 0))/n for i in range(n+1)]
    for a,b,p,q_ in zip(X,X[1:],H,H[1:]):
        P=[(a,-d,z0),(b,-d,z0),(b,-d,z0+q_),(a,-d,z0+p)] if up>0 else [(a,-d,z0-p),(b,-d,z0-q_),(b,-d,z0),(a,-d,z0)];f.poly(P,slot,c)
def streak(f,x,z,w,l,d,c,slot,n=2):
    """Drips that run down from z over the width w, each a thin wedge."""
    e=w/n
    for i in range(n):a=x-w/2+e*(i+.25*rnd());b=a+e*(.5+.45*rnd());k=l*(.3+.7*rnd());f.poly([(a,-d,z),(a+(b-a)*.5+(rnd()-.5)*.01,-d,z-k),(b,-d,z)],slot,c)
def weather(f,L,z0,z1,c,ops,slot,base,top=False):
    """A thin splash line over the ground and a few faint runs under the sills."""
    if L<.4:return
    if base:
        for a,b in gaps(L,ops,z0,z0+.3,.12):ragged(f,a,b,z0,.26,.010,mix(c,MUD,.09),slot,step=.6)
    for o in ops:
        if o.get('dr') or rnd()<.6:continue
        l=min(.2+.35*rnd(),o['z0']-.12-z0-.03)
        if l>.12:streak(f,o['x0'] if rnd()<.5 else o['x1'],o['z0']-.1,.14,l,.0066,mix(c,MUD,.08),slot)
def plinth(f,L,z0,z1,lod):
    """Concrete foot of the wall, a little green towards the ground."""
    q(f,0,L,z0,z1,0,CONC,'concrete')
    if lod or L<.3:return
    ragged(f,0,L,-.12,z1+.02,.006,mix(CONC,MOSS,.2),'concrete',step=.7)
def hull(P):
    """Convex outline of points at one height, anticlockwise: a patch without folded triangles."""
    P=sorted(set(P));o=[]
    for Q in (P,P[::-1]):
        k=len(o)
        for p in Q:
            while len(o)>k+1 and (o[-1][0]-o[-2][0])*(p[1]-o[-2][1])-(o[-1][1]-o[-2][1])*(p[0]-o[-2][0])<=1e-5:o.pop()
            o.append(p)
        o.pop()
    return o
def worn(m,u0,u1,v0,v1,z,n=1,c=None):
    """Trodden patches on level concrete."""
    c=c or CONC;u0,u1=sorted((u0,u1));v0,v1=sorted((v0,v1));a,b=u1-u0,v1-v0
    for i in range(n):                                                      # each in its own band, so none lies on another
        l,h=u0+a*(i+.04)/n,u0+a*(i+.96)/n;x,y=(l+h)/2,v0+b*(.35+.3*rnd());cc=mix(c,MUD,.06+.08*rnd())
        m.poly(hull([(min(h,max(l,x+(h-l)*(.3+.25*rnd())*math.cos(k*math.pi/4))),min(v1-.01,max(v0+.01,y+b*(.2+.4*rnd())*math.sin(k*math.pi/4))),z+.0025) for k in range(8)]),'concrete',cc)
def roofwear(m,u0,u1,vr,zr,half,color,k=.5):
    """A thin green line over the eaves of the back slope."""
    L=u1-u0;n=math.hypot(k,1)
    for s in (1,-1):
        def P(u,t,d):return (u,vr+s*(t+d*k/n),zr-k*t+d/n)
        def put(C,d,c):C=[P(a,b,d) for a,b in C];m.poly(C[::-1] if s>0 else C,'roof_asphalt',c)
        if s<0:
            N=int(L/1.4);H=[.05+.16*rnd()**2 for _ in range(N+1)]
            for i in range(N):a,b=u0+.02+(L-.04)*i/N,u0+.02+(L-.04)*(i+1)/N;put([(a,half-.01),(b,half-.01),(b,half-H[i+1]),(a,half-H[i])],.009,mix(color,MOSS,.2))

def corner(m,u,v,su,sv,z0,z1):
    """White corner board where two walls meet, looking to su, sv."""
    m.box(*sorted((u-su*.12,u+su*.035)),*sorted((v-sv*.12,v+sv*.035)),z0,z1,'paint',TR,'du'+('l' if su>0 else 'r')+('f' if sv>0 else 'b'))
def gable(m,lod,u0,u1,vr,zr,half,color,k=.5,caps=(True,True),t=.2,cut=None):
    """Roof with two slopes, fascia, soffit and gutters. cut: walls (v0, v1) it stands on."""
    ze=zr-k*half;a,b=vr-half,vr+half;R=('roof_asphalt',color)
    m.poly([(u0,a,ze),(u1,a,ze),(u1,vr,zr),(u0,vr,zr)],*R);m.poly([(u1,b,ze),(u0,b,ze),(u0,vr,zr),(u1,vr,zr)],*R)
    m.poly([(u0,a,ze-t),(u1,a,ze-t),(u1,a,ze),(u0,a,ze)],'paint',TR);m.poly([(u1,b,ze-t),(u0,b,ze-t),(u0,b,ze),(u1,b,ze)],'paint',TR)
    for v,s in ((a,1),(b,-1)):
        w=(cut[0] if s>0 else cut[1])+s*.02;p=[(u0,v,ze-t),(u0,w,ze-t),(u1,w,ze-t),(u1,v,ze-t)];m.poly(p if s>0 else p[::-1],'paint',shade(TR,.93))
    for u,s,on in ((u0,-1,caps[0]),(u1,1,caps[1])):
        if not on:continue
        for v,e in ((a,1),(b,-1)):                                         # barge boards, and their underside
            w=cut[0] if e>0 else cut[1];p=[(u,v,ze-t),(u,w,ze-t),(u,w,zr-k*abs(w-vr)-t),(u,vr,zr-t),(u,vr,zr),(u,v,ze)];m.poly(p if s*e>0 else p[::-1],'paint',TR)
            if not lod:i=u-s*.32;p=[(u,v,ze-t),(i,v,ze-t),(i,vr,zr-t),(u,vr,zr-t)];m.poly(p if s*e>0 else p[::-1],'paint',shade(TR,.9))
    if lod:return
    roofwear(m,u0,u1,vr,zr,half,color,k)
    for v,s in ((a,-1),(b,1)):m.box(u0+.02,u1-.02,*sorted((v,v+s*.11)),ze-.13,ze-.01,'metal',TR,'b' if s<0 else 'f')
    for s in (1,-1):p=[(u0+.25,vr+s*.2,zr-.2*k+.05),(u1-.25,vr+s*.2,zr-.2*k+.05),(u1-.25,vr,zr+.05),(u0+.25,vr,zr+.05)];m.poly(p[::-1] if s>0 else p,'roof_asphalt',shade(color,.9))
def vents(m,pipes,lows,vr=0.,zr=9.28,k=.5):
    """On the front slope: white pipes (place along the ridge, distance from it) and low black vents."""
    for u,t in pipes:z=zr-k*t;m.tube((u,vr+t,z-.05),(u,vr+t,z+.75),.05,n=6,slot='paint',color=TR);m.tube((u,vr+t,z-.06),(u,vr+t,z+.09),.13,.06,n=6,slot='paint',color=TR,caps=False)
    for u,t,w in lows:z=zr-k*t;m.box(u-w,u+w,vr+t-w,vr+t+w,z-.12,z+.17,'metal','#2a2c2e','d');m.box(u-w-.05,u+w+.05,vr+t-w-.05,vr+t+w+.05,z+.17,z+.21,'metal','#2a2c2e','d')
def spout(m,u,v,s,ze):
    m.box(u-.04,u+.04,*sorted((v+s*.045,v+s*.12)),-.05,ze-.32,'metal',TR,'du'+('f' if s>0 else 'b'))
    m.poly([(u-.04,v+s*.12,ze-.33),(u+.04,v+s*.12,ze-.33),(u+.04,v+s*.8,ze-.12),(u-.04,v+s*.8,ze-.12)][::-s],'metal',TR)

def slab(m,u0,u1,v0,sv,d,z,g,step=True,lod=0):
    """Landing on the wall at v0, d deep to the side sv; step: None, or where the step before it begins and ends."""
    lo=min(g(u,v0+sv*d) for u in (u0,u1))-.45;E='d'+('f' if sv>0 else 'b')
    m.box(u0,u1,*sorted((v0,v0+sv*d)),lo,z,'concrete',CONC,E)
    if lod:return
    worn(m,u0,u1,v0+sv*.004,v0+sv*d,z,1);side_(m,sv,u0,u1,v0+sv*d,lambda f,L,X:ragged(f,0,L,-.1,z*.6+.1,.006,mix(CONC,MUD,.18),'concrete',step=.7))
    if step:s0,s1=(u0,u1) if step is True else step;m.box(s0,s1,*sorted((v0+sv*(d+.012),v0+sv*(d+.33))),lo,round(z-.18,3),'concrete',shade(CONC,.97),E)
def pipe(m,u,v0,sv,d,z):
    """The bent black rail beside the step: one pipe from the landing round to the step."""
    P=[(d-.2,z-.02),(d-.2,z+.72),(d-.12,z+.86),(d+.08,z+.88),(d+.62,z+.55),(d+.68,z+.46),(d+.6,z+.39),(d+.3,z+.38),(d+.2,z+.31),(d+.2,z-.2)]
    for a,b in zip(P,P[1:]):m.tube((u,v0+sv*a[0],a[1]),(u,v0+sv*b[0],b[1]),.024,n=4,slot='metal',color=DK,caps=False)
def rail(m,p,q_,z,c=DK):railing(m,p,q_,z,h=.95,color=c,step=1.6,wires=2)
def lantern(m,u,v,sv,z=2.0):
    """Black lantern on the wall."""
    a,b=sorted((v+sv*.005,v+sv*.17));k='b' if sv<0 else 'f';m.box(u-.06,u+.06,a,b,z+.2,z+.27,'metal',DK,k);m.box(u-.045,u+.045,a+.02,b-.02,z,z+.2,'lit_glass','#e9e2cf',k)

def hood(m,lod,u0,u1,two):
    """Lean-to roof over a front door (two: over a pair of doors) as measured: 1.4 m deep, on slanting braces."""
    v0,v1=6.05,7.45
    m.poly([(u1,v1,2.82),(u0,v1,2.82),(u0,v0,2.99),(u1,v0,2.99)],'roof_asphalt',HOOD)
    m.poly([(u0,v1,2.70),(u1,v1,2.70),(u1,v0,2.70),(u0,v0,2.70)],'paint',shade(TR,.92))
    m.poly([(u1,v1,2.70),(u0,v1,2.70),(u0,v1,2.82),(u1,v1,2.82)],'paint',TR)
    m.poly([(u1,v0,2.70),(u1,v1,2.70),(u1,v1,2.82),(u1,v0,2.99)],'paint',TR);m.poly([(u0,v1,2.70),(u0,v0,2.70),(u0,v0,2.99),(u0,v1,2.82)],'paint',TR)
    if lod:return
    m.box(u0+.2,u1-.2,v1-.3,v1-.2,2.55,2.70,'paint',TR,'u')                 # beam under the edge, braces from it to the wall
    for u in (u0+.3,u1-.3):
        m.box(u-.05,u+.05,v0+.03,v0+.1,1.5,2.70,'paint',TR,'uf');a,b=(v0+.1,1.62),(v1-.2,2.55);e=.05
        for s in (-1,1):p=[(u+s*e,a[0],a[1]),(u+s*e,b[0]-.16,b[1]),(u+s*e,b[0],b[1]),(u+s*e,a[0],a[1]-.14)];m.poly(p if s<0 else p[::-1],'paint',TR)
        m.poly([(u-e,a[0],a[1]-.14),(u-e,b[0],b[1]),(u+e,b[0],b[1]),(u+e,a[0],a[1]-.14)][::-1],'paint',shade(TR,.95));m.poly([(u-e,a[0],a[1]),(u-e,b[0]-.16,b[1]),(u+e,b[0]-.16,b[1]),(u+e,a[0],a[1])],'paint',TR)

def pump(m,u,v,s,g,lo=.62,w=.46):
    """Heat pump on a stand at the back wall (the box in the scan reaches up to 1.65 m), its pipes in a white cover."""
    a,b=sorted((v+s*.16,v+s*.52));c='#c3c2ba';m.box(u-w,u+w,a,b,lo,1.62,'metal_panel',c,'');f=v+s*.53;r=.36
    P=[(u+r*math.cos(i*math.pi/5)-.06,f,(lo+1.62)/2+r*math.sin(i*math.pi/5)) for i in range(10)];m.poly(P if s<0 else P[::-1],'metal','#4b5052')
    for x in (u-w+.08,u+w-.08):m.box(x-.03,x+.03,a,b,min(g(x,v+s*.4),0)-.2,lo,'metal','#b0b2ae','du')
    m.box(u+w+.04,u+w+.11,*sorted((v+s*.005,v+s*.07)),.5,1.3,'metal',TR,'d')

def annex(m,lod,u,vc,s,g,k,opened):
    """Low building at the end of a row: u the end wall, s the side (1 = +u), vc its middle. opened: the shelter with posts, else the closed room."""
    v0,v1=vc-3.3,vc+3.3;ue=u+s*3.1;z=lambda x:3.93-.31*abs(x-u);lo=-.8;c=TAUPE;S_=LAP if opened else BB
    e=lambda p:p if s>0 else p[::-1];x=u+s*3.7;R=('roof_asphalt',ROOF);T=.16
    m.poly(e([(u,v0-.55,z(u)),(x,v0-.55,z(x)),(x,v1+.55,z(x)),(u,v1+.55,z(u))]),*R);m.poly(e([(x,v0-.55,z(x)-T),(x,v1+.55,z(x)-T),(x,v1+.55,z(x)),(x,v0-.55,z(x))]),'paint',TR)
    for v,t in ((v0-.55,1),(v1+.55,-1)):p=e([(u,v,z(u)-T),(x,v,z(x)-T),(x,v,z(x)),(u,v,z(u))]);m.poly(p if t>0 else p[::-1],'paint',TR)
    if not lod:m.poly(e([(x,v0-.55,z(x)-T),(u,v0-.55,z(u)-T),(u,v1+.55,z(u)-T),(x,v1+.55,z(x)-T)]),'paint',shade(TR,.92))
    zt=z(ue)-T+.02;D=shade(c,.45)
    def long(f,L):
        if opened and not lod:return
        plinth(f,L,lo,.18,lod)
        if opened:clad(f,L,.18,zt,c,[W(L/2,L-1.6,.2,2.25,bars=(0,0),glass=D,dr=D)],lod,S_);return
        clad(f,L,.18,zt,c,[door(.8,0,TR,z0=.2),door(L-.8,0,TR,z0=.2)],lod,S_)
        if not lod:
            for t in (1.6,L-1.6):bx(f,t-.05,t+.05,0,.15,1.95,2.2,DK,'metal','b')
            bx(f,L*.5-.2,L*.5+.2,0,.13,1.0,1.55,'#8f9493','metal','b')
    face(m,*(((ue,v0),(ue,v1)) if s>0 else ((ue,v1),(ue,v0))),long)
    for v,t in ((v0,-1),(v1,1)):
        A,B=((u,v),(ue,v)) if (s>0)==(t<0) else ((ue,v),(u,v))
        def cheek(f,L):
            h0,h1=(z(A[0])-T+.02,z(B[0])-T+.02);wide=A[0]==u;X=lambda d:d if wide else L-d      # d from the end wall of the row
            if opened and not lod:
                a,b=sorted((X(.3),X(1.95)));plinth(f,L,lo,.12,lod);r=lambda x:h0+(h1-h0)*x/L
                for p,p_ in ((0,a),(b,L)):q(f,p,p_,.12,2.3,0,c,S_)
                f.poly([(0,0,2.3),(L,0,2.3),(L,0,h1),(0,0,h0)],S_,c)
                for p in (a-.1,b):bx(f,p,p+.1,0,.035,.12,2.3,TR,'paint','bd')
                bx(f,a-.1,b+.1,0,.035,2.3,2.42,TR,'paint','b')
                bx(f,a-.1,a,-.12,0,.12,2.29,TR,'paint','bduf');bx(f,b,b+.1,-.12,0,.12,2.29,TR,'paint','bduf');i,j=sorted((X(2.05),X(3.0)));f.poly([(j,.12,.12),(i,.12,.12),(i,.12,2.8),(j,.12,2.8)],S_,shade(c,.8))
                return
            plinth(f,L,lo,.18,lod);f.poly([(0,0,.18),(L,0,.18),(L,0,h1),(0,0,h0)],S_,c)
            if opened:q(f,*sorted((X(.3),X(1.95))),.2,2.25,.03,D,'paint')
            elif not lod:
                weather(f,L,.18,min(h0,h1),c,[],S_,True)
                if t<0:bx(f,X(1.6)-.5,X(1.6)+.5,0,.03,.4,1.75,TR,'paint','b')
        face(m,A,B,cheek)
        if not lod:corner(m,ue,v,s,t,.18,zt)
    if lod:return
    if not opened:
        pump(m,u+s*1.6,v0-.03,-1,g)
        for w in (v0+.8,v1-.8):m.box(*sorted((ue+s*.003,ue+s*1.1)),w-.65,w+.65,-.5,.1,'concrete',CONC,'d')
        m.tube((u+s*1.3,vc-.8,z(u+s*1.3)-.05),(u+s*1.3,vc-.8,z(u+s*1.3)+.45),.04,n=6,slot='paint',color=TR);return
    # the shelter: floor, posts and header on the long side, ceiling dark, bicycles (invented)
    m.box(*sorted((u,ue-s*.01)),v0+.01,v1-.01,-.5,.12,'concrete',CONC,'dfb');a,b=sorted((ue-s*.14,ue))
    for w in (v0+.09,v0+1.0,v0+2.55,vc+.75,v1-1.0,v1-.09):m.box(a,b,w-.07,w+.07,.12,2.3,'paint',TR,'du')
    for w0,w1 in ((v0+.14,v0+.93),(v1-.93,v1-.14)):m.box(a+.02,b-.02,w0,w1,.12,2.3,LAP,c,'dufb')
    m.box(a,b,v0,v1,2.3,zt+.02,LAP,c,'ufb');m.box(a-.02,b+.02,v0,v1,2.29,2.42,'paint',TR,'ufb')
    m.poly([(u+s*.02,v0+.1,.12),(u+s*.02,v1-.1,.12),(u+s*.02,v1-.1,FL),(u+s*.02,v0+.1,FL)][::1 if s>0 else -1],'concrete',CONC)
    for i in range(4):
        if hsh(k,i,3)<.75:bike(m,u+s*1.25,vc-1.9+i*1.2,.12,.06*(i%3-1)+(math.pi if s<0 else 0),STUFF[int(hsh(i,k)*97)%7])

def gablewall(m,lod,u,s,v0,v1,vr,zr,c,slot,k,z0,ops,floor_=False,tri=None):
    """End wall under the roof from z0 up: boards to the band at the eaves, lap siding in the triangle."""
    p,r=((u,v0),(u,v1)) if s>0 else ((u,v1),(u,v0));ze=lambda v:zr-.5*abs(v-vr)-.18;tri=tri or c
    def fn(f,L):
        X=(lambda v:v-v0) if s>0 else (lambda v:v1-v);b=min(ze(v0),ze(v1));O=[dict(win(X(v),w,a,h,1,.9,0),grid=0) for v,w,a,h in ops]
        if floor_:clad(f,L,z0,Z2-.08,c,[],lod,slot);clad(f,L,Z2-.08,b,c,O,lod,slot,base=False)
        else:clad(f,L,z0,b,c,O,lod,slot)
        f.poly([(0,0,b),(L,0,b)]+([(L,0,ze(r[1]))] if ze(r[1])>b+.004 else [])+[(X(vr),0,zr-.18)]+([(0,0,ze(p[1]))] if ze(p[1])>b+.004 else []),LAP,tri)
        if not lod:
            bx(f,0,L,0,.04,b-.17,b+.01,TR,'paint','blr')
            if floor_:bx(f,0,L,0,.04,Z2-.17,Z2,TR,'paint','blr')
    face(m,p,r,fn)

def stuff(m,u,v,s,g,k):
    """What people leave outside, on the ground beside a stoop. s: 1 front, -1 back."""
    z=g(u,v);col=STUFF[int(k*53)%len(STUFF)];r=k
    if r<.10:bike(m,u,v,z,.1+k,col)
    elif r<.24:pot(m,u-.35,v,z,int(k*91));pot(m,u+.3,v,z,int(k*37),.25)
    elif r<.32:grill(m,u,v,z) if s<0 else pot(m,u,v,z,int(k*71),.3)
    elif r<.42:chair(m,u-.45,v,z,0 if s<0 else math.pi,col);chair(m,u+.45,v,z,(0 if s<0 else math.pi)+.4,col)
    elif r<.52:m.box(u-.28,u+.28,v-.28,v+.28,z,z+.9,'paint','#2d4a78' if r<.48 else '#48535d','d');m.box(u-.31,u+.31,v-.32,v+.32,z+.9,z+.97,'paint','#2c3e5c' if r<.48 else '#2f3234','')

def lamp(m,u,v,z):
    """Lamp of the paths: black post, glass acorn, pointed cap."""
    B=('metal',DK);m.lathe([(.14,z-.3),(.14,z+.12),(.075,z+.2),(.06,z+3.05),(.1,z+3.1),(.1,z+3.2),(.07,z+3.25)],n=8,center=(u,v),slot='metal',color=DK)
    m.lathe([(.12,z+3.25),(.2,z+3.5),(.21,z+3.66)],n=8,center=(u,v),slot='lit_glass',color='#dcdcd2');m.lathe([(.23,z+3.66),(.23,z+3.71),(.12,z+3.8),(.09,z+3.9),(.03,z+4.0),(0,z+4.15)],n=8,center=(u,v),slot='metal',color=DK)

def row(m,lod,order,seed,g,n=5,wings=False):
    """The two-storey row of 2n homes, middle at u=0. order: 1, or -1 for the row with its colours the other way round."""
    R=lambda *a:dice(seed,*a);E=n*U;V=6.05;lo=-.8;ze=5.83;O=ORDER['wings' if wings else 'row'][::order]
    home=lambda sg,i:O[n-1-i if sg>0 else n+i]
    for sg in (-1,1):
        for i in range(n):
            a,b=sorted((sg*i*U,sg*(i+1)*U));d=sg*DOORAT[i];c,sl=home(sg,i);at=lambda t:sg*(i*U+t)
            pair=sl==LAP;t1,t2=((1.2,3.0) if i==0 else (1.4,3.1))
            f0,f1=((2.5,U) if i==0 else (0,1.7) if i==1 else (0,1.98));b0,b1=((1.9,U) if i==0 else (0,2.3))       # white panels, front and back
            for sv in (1,-1):
                def fn(f,L,X):
                    plinth(f,L,lo,FL-.06,lod);k1,k2,k3=R(sg,i,sv),R(i,sv,sg),R(sv,i,sg)
                    p0,p1=sorted((X(at(f0)),X(at(f1))) if sv>0 else (X(at(b0)),X(at(b1))))
                    up=[win(X(at(U*.5)),1.62,3.88,5.32,2,k2)] if pair else [win(X(at(t)),.8,3.88,5.32,1,k) for t,k in ((t1,k1),(t2,k2))]
                    if sv>0:o=[win(X(at(1.2 if i==0 else 3.05)),.82,.95,2.42,1,k3),door(X(d),0,RED)];zp=Z2-.08
                    else:o=[door(X(d),0,RED if k3>.12 else '#2e3134'),win(X(at(2.40 if i==0 else 1.83)),.68,.95,2.42,1,k3)];zp=2.62
                    if lod:clad(f,L,FL-.06,ze,c,up+o,1,sl);q(f,p0,p1,FL-.06,zp,.015,TR,'paint');[q(f,w['x0'],w['x1'],w['z0'],w['z1'],.04,w.get('dr') or w['glass'],'paint' if w.get('dr') else 'glass') for w in o if w['x0']>=p0];return
                    z1=Z2-.08;part(f,0,p0,FL-.06,z1,c,o,0,sl);part(f,p1,L,FL-.06,z1,c,o,0,sl);part(f,p0,p1,FL-.06,zp,TR,o,0,'paint')
                    if zp<z1:q(f,p0,p1,zp,z1,0,c,sl);bx(f,p0,p1,0,.03,zp-.04,zp+.06,TR,'paint','b')
                    clad(f,L,z1,ze,c,up,0,sl,base=False)
                    if not pair:bx(f,0,L,0,.04,Z2-.17,Z2,TR,'paint','blr')
                    bx(f,0,L,0,.03,5.44,5.63,TR,'paint','blru')
                    q(f,0,L,FL-.09,FL-.0,.02,TR,'paint')
                side_(m,sv,a,b,sv*V,fn)
                if lod:continue
                if i or sg>0:u=sg*i*U;m.box(u-.06,u+.06,*sorted((sv*V,sv*(V+.043))),FL-.06,5.5,'paint',TR,'du'+('f' if sv>0 else 'b'))
                lantern(m,d+sg*(-.72 if i==0 else .72)*(1 if sv>0 else -.88),sv*V,sv)
                t=R(sg,i,sv,7);x=at((1.35,2.95,2.95,2.95,2.9)[i])
                if t<.52 and sv>0:stuff(m,x,7.0,sv,g,t)
                elif t<.52:stuff(m,x+sg*.1,-7.45,sv,g,t)
            if not lod:pump(m,sg*PUMP[i],-V,-1,g)
        for i,(p0,p1) in enumerate(((2.2,6.15),(8.2,10.35),(12.45,14.65),(16.75,18.9))[:n-1]):
            two=i==0;x0,x1=sorted((sg*p0,sg*p1));hood(m,lod,x0,x1,two);D=(sg*3.4,sg*5.0) if two else (sg*DOORAT[i+1],)
            s0,s1=min(D)-(.62 if two else .7),max(D)+(.62 if two else .7);slab(m,x0+.2,x1-.2,V,1,1.6,FL-.03,g,step=(s0,s1),lod=lod);slab(m,x0+.35,x1-.35,-V,-1,1.6,FL-.03,g,step=(s0,s1),lod=lod)
            if lod:continue
            for u in (s0+.05,s1-.05):pipe(m,u,V,1,1.6,FL-.03)
            for u in (D if two else (s1-.05,)):pipe(m,u,-V,-1,1.6,FL-.03)
        if not lod:
            for sv in (1,-1):spout(m,sg*(2*U+.14),sv*V,sv,5.95)
            P=[(sg*(i*U+3.4),1.35) for i in range(1,n)]+[(sg*.75,1.35)];Q=[(sg*.25,1.6,.12),(sg*3.5,1.5,.09),(sg*3.95,1.5,.09)]
            for i in range(1,n):Q+=[(sg*(i*U+3.4+.3),1.1,.13)]+[(sg*(i*U+3.4+.75),1.55,.13)]*(i<n-1)+[(sg*(i*U+3.4+1.2),1.95,.09)]*(i<n-1)
            vents(m,P,Q)
    # ends and roof
    for s in (-1,1):
        c,sl=home(s,n-1)
        def base(f,L):plinth(f,L,lo,FL-.06,lod)
        if not wings:face(m,*(((E,-V),(E,V)) if s>0 else ((-E,V),(-E,-V))),base)
        gablewall(m,lod,s*E,s,-V,V,0,9.28,c,sl,seed+s,FL-.06 if not wings else Z2,[(0,.62,4.75,5.38)] if not wings else [],floor_=not wings,tri=mix(c,'#b5b0aa',.25))
        if not lod and not wings:
            for t in (-1,1):corner(m,s*E,t*V,s,t,FL-.06,5.63)
    gable(m,lod,-E-.35,E+.35,0,9.28,6.9,ROOF,cut=(-V,V))

def wing(m,lod,order,seed,g,s,E=17.0):
    """Home on one floor at the end of a row, with its corner porch beside the row."""
    e0,e1=sorted((s*E,s*25.55));v0,v1=-4.25,7.95;lo=-.8;R=lambda *a:dice(seed,*a);cc,sl=TAUPE,BB;zt=3.02;P=21.4;vp=6.05;zp=2.62
    red=RED;pw=lambda X,u,k:win(X(s*u),1.75,1.05,2.45,2,k)
    a0,a1=sorted((s*P,s*25.55));p0,p1=sorted((s*E,s*P))
    def front(f,L,X):
        plinth(f,L,lo,.24,lod);clad(f,L,.24,zt,cc,[pw(X,23.6,R(1,s))],lod,sl)
    def inner(f,L,X):
        clad(f,L,.31,zp,cc,[door(X(s*18.55),0,red,z0=.33),win(X(s*20.2),.8,1.0,2.4,1,R(2,s))],lod,sl)
    def back(f,L,X):
        plinth(f,L,lo,.24,lod);o=[door(X(s*20.6),0,red,z0=.33),win(X(s*19.55),.72,.95,2.38,1,R(3,s)),pw(X,23.5,R(4,s))];a,b=sorted((X(s*19.0),X(s*21.25)))
        if lod:clad(f,L,.24,zt,cc,o,1,sl);return
        part(f,0,a,.24,zt,cc,o,0,sl);part(f,b,L,.24,zt,cc,o,0,sl);part(f,a,b,.24,2.6,TR,o,0,'paint');q(f,a,b,2.6,zt,0,cc,sl)
    side_(m,1,a0,a1,v1,front);side_(m,1,p0,p1,vp,inner);side_(m,-1,e0,e1,v0,back)
    pu=s*P;face(m,*(((pu,vp),(pu,v1)) if s<0 else ((pu,v1),(pu,vp))),lambda f,L:q(f,0,L,.24,zp,0,cc,sl))
    m.poly([(p0,vp,zp),(p0,v1,zp),(p1,v1,zp),(p1,vp,zp)],'paint',shade(TR,.92))                       # ceiling of the porch
    side_(m,1,p0,p1,v1,lambda f,L,X:q(f,0,L,zp,zt,0,TR,'paint'));side_(m,1,p0,p1,v1,lambda f,L,X:q(f,0,L,lo,.31,0,CONC,'concrete'))
    m.poly([(p0,vp,.31),(p1,vp,.31),(p1,v1,.31),(p0,v1,.31)],'concrete',CONC)
    u=s*25.55
    def base(f,L):plinth(f,L,lo,.24,lod)
    face(m,*(((u,v0),(u,v1)) if s>0 else ((u,v1),(u,v0))),base);gablewall(m,lod,u,s,v0,v1,1.85,6.28,cc,sl,seed,.24,[],tri=mix(cc,'#b5b0aa',.25))
    i=s*E                                                                  # the bit of gable over the porch in front of the row, and the row's back corner
    zw=lambda v:6.28-.5*abs(v-1.82);T=.2
    def jog(f,L):
        a,b=(v1,vp) if s>0 else (vp,v1);f.poly([(0,0,zp),(L,0,zp),(L,0,zw(b)-T),(0,0,zw(a)-T)],sl,cc);plinth(f,L,lo,.31,lod)
    face(m,*(((i,vp),(i,v1)) if s<0 else ((i,v1),(i,vp))),jog)
    x=i-s*.05;p=[(x,6.05,zw(6.05)-T),(x,v1,zw(v1)-T),(x,v1,zw(8.67)-T),(x,8.67,zw(8.67)-T),(x,8.67,zw(8.67)),(x,6.05,zw(6.05))];m.poly(p if s<0 else p[::-1],'paint',TR)      # barge board there
    p=[(i,6.05,zw(6.05)),(i,8.67,zw(8.67)),(x,8.67,zw(8.67)),(x,6.05,zw(6.05))];m.poly(p[::-1] if s<0 else p,'paint',TR)
    p=[(i,v1,zw(8.67)-T),(i,8.67,zw(8.67)-T),(x,8.67,zw(8.67)-T),(x,v1,zw(8.67)-T)];m.poly(p if s<0 else p[::-1],'paint',TR)
    O=ORDER['wings'][::order];lc=O[0] if s>0 else O[-1]
    face(m,*(((i,-6.05),(i,v0)) if s>0 else ((i,v0),(i,-6.05))),lambda f,L:(plinth(f,L,lo,FL-.06,lod),q(f,0,L,FL-.06,Z2,0,lc[0],lc[1])))
    r0,r1=sorted((s*E,s*25.95));gable(m,lod,r0,r1,1.82,6.28,6.85,ROOF,caps=(s<0,s>0),cut=(v0,v1))
    x0,x1=sorted((s*17.45,s*19.55));slab(m,x0,x1,v1,1,2.4,.31,g,step=False,lod=lod);b0,b1=sorted((s*19.9,s*21.3));slab(m,b0,b1,v0,-1,1.5,.31,g,step=(b0+.1,b1-.1),lod=lod)
    for t in (17.12,19.6,21.28):m.box(s*t-.08,s*t+.08,v1-.18,v1-.02,.31,zp,'paint',TR,'du')
    if lod:return
    for t,v in ((1,v1),(-1,v0)):corner(m,u,v,s,t,.24,zt-.2)
    m.box(*sorted((i-s*.03,i+s*.09)),-6.09,-5.99,FL-.06,Z2,'paint',TR,'du');lantern(m,s*19.3,vp,1);lantern(m,s*21.45,v0,-1)
    # ramp from the landing along the front, with rails; the place where it begins is measured
    a,b=s*19.55,s*22.6;zg=g(b,v1+1.8);p=[(a,v1+1.2,.31),(b,v1+1.2,zg+.02),(b,v1+2.4,zg+.02),(a,v1+2.4,.31)];m.poly(p if s>0 else p[::-1],'concrete',CONC)
    for v,t in ((v1+1.2,-1),(v1+2.4,1)):p=[(a,v,zg-.3),(b,v,zg-.3),(b,v,zg+.02),(a,v,.31)];m.poly(p if (t<0)==(s>0) else p[::-1],'concrete',CONC)
    rail(m,(s*17.5,v1+2.34),(s*19.5,v1+2.34),.31);rail(m,(s*17.5,v1+.5),(s*17.5,v1+2.3),.31);pump(m,s*24.75,v0,-1,g)
    for v in (v1+1.26,v1+2.34):
        for h in (.5,.92):m.tube((a,v,.31+h),(b,v,zg+.02+h),.022,n=4,slot='metal',color=DK,caps=False)
        for t in (.02,.5,.98):w=a+(b-a)*t;zb=.31+(zg+.02-.31)*t;m.tube((w,v,zb),(w,v,zb+.92),.022,n=4,slot='metal',color=DK,caps=False)
    vents(m,[(s*20.9,1.5)],[],1.82,6.28);k=R(s,6);stuff(m,s*24.6,v1+.75,1,g,k*.8);stuff(m,s*22.3,v0-1.0,-1,g,R(s,9)*.7)

def block(kind,order,shelter,seed,g):
    """draw(m, lod) of one block: kind 'row' (ten townhouses) or 'wings' (eight, and a home on one floor at each end); order: see row();
    shelter: the end (1 = +u) whose annex is the open shelter."""
    def draw(m,lod):
        WS[0]=seed*100.
        if kind=='row':
            row(m,lod,order,seed,g)
            for s in (-1,1):annex(m,lod,s*21.25,0,s,g,hsh(seed,s,1),s==shelter)
        else:
            row(m,lod,order,seed,g,n=4,wings=True)
            for s in (-1,1):wing(m,lod,order,seed,g,s);annex(m,lod,s*25.55,2.0,s,g,hsh(seed,s,1),s==shelter)
        if not lod:
            for u in (-7.4,10.6):lamp(m,u,10.0,g(u,10.0))
    return draw

def record(id_,x,y,A,zero,kind,order,shelter,seed,origin):
    """Names a file for a block with a record needs: put these into its globals."""
    dx,dy=x-origin[0],origin[1]-y;r,z,g=ground(id_,origin,zero,A,dx,dy)
    return dict(IDS=[id_],ORIGIN=origin,ZERO=zero,A=A,SEAT={id_:seat_of(z,zero)},FOOT=foot(kind,A,dx,dy),build=placed(block(kind,order,shelter,seed,g),A,dx,dy))
def plain(index,x,y,A,zero,kind,order,shelter,seed):
    """The same for a block that is only in the map: the origin is the middle of the block in the scan."""
    r,z,g=ground(f'map {index}',(x,y),zero,A);F=foot(kind,A);a=math.radians(A);c,s=math.cos(a),math.sin(a);h=ground_of(r,[b-zero for b in z])
    return dict(IDS=[],ORIGIN=(x,y),ZERO=zero,A=A,RING=r,GROUND=[b-zero for b in z],FOOT=F,FGROUND=[h(*p) for p in F],build=placed(block(kind,order,shelter,seed,g),A))
