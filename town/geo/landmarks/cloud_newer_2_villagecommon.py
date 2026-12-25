"""University Village, family housing of the University of Massachusetts Amherst (not a landmark itself): one generator for all blocks.
Read: 15 buildings with 150 homes, made of modules (Signature Building Systems); two-bedroom homes of about 1,000 square feet, all-electric,
 playgrounds, community centre (RFS Engineering); the usual home is a townhouse on two floors, the homes for people with disabilities are on one
 floor in the manner of a ranch house (haiku look-up of the same pages).
Measured in the public laser scan of 14 May 2024, all blocks laid on top of each other: ten homes of 4.25 m each in a row (150 homes in 15 blocks);
 walls 12.1 m apart, ridge 9.28 m, roof pitch 1 in 2, eaves 5.95 m; place, width and slope of every porch roof (2.8 to 3.0 m); stoops in front
 and behind, .35 m high with a step; boxes 1.65 m high on the back wall; low annexes with a lean-to roof at both ends; on four blocks the homes at
 the ends are on one floor (ridge 6.28 m) with a slab of 2.2 x 2.4 m before the door; nothing stands out of the roofs. So there are no vents here.
Inferred: the boxes are heat pumps (all-electric); the annexes hold meters, plant and bicycles; doors stand at the porch roofs and back stoops,
 mirrored in pairs; storeys of 2.8 m; shingles, because of the pitch.
Invented, because no page says it: siding and all colours, dirt, stains, worn places and patches, blinds, windows, trim, posts and brackets of the porches, rails, lamps, downspouts, doors of the
 annexes, and all that people have put outside (drawn by lot, another lot for every block)."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_newer_common import *
from cloud_apartments import bike,pot,chair,table,grill,hsh,STUFF
NAME,IDS='cloud_newer_2_villagecommon',[]
FL=.38;Z2=3.18;U=4.25;TR='#d3d0c5';CONC='#98958c';GLS=('#3f535c','#46606a','#394b53','#4c5f63');DK='#33373a';DOORS=('#6a3c37','#3d4e59','#45544a','#6f6146','#4c464f','#45484a')
#    ground floor, upper floor, accent, shingles, slot of the accent
PAL=dict(sage=('#848b7b','#b5b2a3','#667063','#4c4e4e','board_batten'),slate=('#6d7980','#b3b6b3','#525f67','#46494c','clapboard'),sand=('#a39781','#c4bdac','#7d6d58','#574f48','wall_shingle'),
    barn=('#7c564d','#b5a998','#654640','#4a4745','board_batten'),fog=('#959999','#c0c1bb','#6a7375','#4b4d50','board_batten'),straw=('#ac9d7a','#c8bfaa','#77705a','#575049','clapboard'),
    pine=('#626f69','#aaaea2','#4b5752','#494c4b','wall_shingle'),clay=('#957767','#bdb09c','#6e5749','#534b46','clapboard'))
DOORAT=(3.4,5.0,9.3,13.55,17.8);PUMP=(.85,7.5,11.75,15.85,20.2)

STUFF=('#66594a','#4b5450','#6b504a','#4c5a64','#aeaa9e','#5a5d5f','#857660');CALM={'#a4583a':'#7d6152','#c2bba9':'#a19c8f','#3b5a44':'#4a574e'}
def placed(draw,A,dx=0.,dy=0.):
    """build() for a drawing in the frame of the block (u along the row, v towards the front doors), turned by A and moved by dx, dy."""
    def build(b,lod,m,pieces):f=Mesh();draw(f,lod);m.add(f,at=(dx,dy,0),yaw=math.radians(A),recolor=CALM)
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
def win(x,w,z0,z1,n=1,k=0,h=1):return W(x,w,z0,z1,bars=(n-1,h),sill=False,head=None,frame=TR,glass=GLS[int(k*97)%4],depth=.12)
def door(x,k,color,z0=FL,h=2.1,gl=False):return W(x,.95,z0,z0+h,bars=(0,0),sill=False,head=None,frame=color,glass=GLS[1] if gl else color,depth=.1,dr=color,gl=gl)
def clad(f,L,z0,z1,c,ops,lod,slot,base=None,top=False):
    """Wall with its windows, casings and doors."""
    if lod:q(f,0,L,z0,z1,0,c,slot);[q(f,o['x0'],o['x1'],o['z0'],o['z1'],.03,o.get('dr') or o['glass'],'paint' if o.get('dr') else 'glass') for o in ops];return
    wall(f,L,z0,z1,c,ops,lod,slot);weather(f,L,z0,z1,c,ops,slot,z0<.5 if base is None else base,top)
    for o in ops:
        a,b,c0,c1=o['x0'],o['x1'],o['z0'],o['z1'];t=.1
        bx(f,a-t,b+t,0,.045,c1,c1+t+.03,TR,'paint','b');[bx(f,x,x+t,0,.035,c0,c1,TR,'paint','bdu') for x in (a-t,b)]
        if not o.get('dr'):
            bx(f,a-t-.03,b+t+.03,0,.07,c0-.07,c0,TR,'paint','b');q(f,a-t,b+t,c0-.068,c0-.03,.075,mix(TR,MUD,.3),'paint')
            n=o.get('bars',(0,0))[0]+1;w=(b-a)/n;t_=rnd()                    # blinds and curtains, half of them
            for i in range(n):
                if t_<.55:h=(c1-c0)*(.2+.75*rnd() if t_<.3 else .55);q(f,a+i*w+.05,a+(i+1)*w-.05,c1-h,c1-.05,-.112,mix('#a9a592','#6f7476',rnd()),'paint')
                elif t_<.75:q(f,*((a+.09,a+w*.42) if i==0 else (b-w*.42,b-.09)),c0+.06,c1-.05,-.112,mix('#8c8272','#6d7a80',rnd()),'paint')
        else:
            if o['gl']:q(f,a+.09,b-.09,c0+.09,c0+.75,-.06,o['dr'],'wood')
            else:
                for i in (0,1):q(f,a+.18+i*.32,a+.45+i*.32,c0+1.35,c1-.2,-.09,GLS[1],'glass')
                q(f,a+.2,b-.2,c0+.25,c0+1.1,-.095,shade(o['dr'],.85),'wood')
            ragged(f,a+.01,b-.01,c0+.01,.26,-.034,mix(o['dr'],MUD,.25),'wood',step=.13);ragged(f,a+.01,b-.01,c0+.01,.11,-.030,mix(o['dr'],MUD,.45),'wood',step=.13);bx(f,b-.2,b-.14,-.07,-.01,c0+.95,c0+1.12,'#8f8c80','metal')
# ------------------------------------------------------------ age: what rain, feet and time leave behind (near model only)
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
def streak(f,x,z,w,l,d,c,slot,n=None):
    """Drips that run down from z over the width w, each a thin wedge."""
    n=n or max(2,round(w/.07));e=w/n
    for i in range(n):
        if n>2 and rnd()<.25:continue
        a=x-w/2+e*(i+.25*rnd());b=a+e*(.5+.45*rnd());k=l*(.3+.7*rnd());f.poly([(a,-d,z),(a+(b-a)*.5+(rnd()-.5)*.01,-d,z-k),(b,-d,z)],slot,c)
def weather(f,L,z0,z1,c,ops,slot,base,top=False):
    """Boards that have faded differently, splash dirt over the ground, stains under the sills and under the eaves."""
    if L<.4:return
    done=[]
    for i in range(max(1,int(L*(z1-z0)/4.2))):                              # boards replaced or bleached: whole courses, low contrast
        w=.9+2.4*rnd();h=.18*(1+int(1.6*rnd()));x=rnd()*max(.01,L-w);z=z0+.1+rnd()*max(.01,z1-z0-h-.2);w=min(w,L-x)
        t=rnd();cc=mix(c,'#d6d2c4',.04+.05*rnd()) if t<.5 else mix(c,MUD,.04+.07*rnd())
        if any(x<X1 and X0<x+w and z<Z1_ and Z0_<z+h for X0,X1,Z0_,Z1_ in done):continue
        done.append((x,x+w,z,z+h))
        for a,b in gaps(L,ops,z-.13,z+h+.13):
            a,b=max(a,x),min(b,x+w)
            if b-a>.4:q(f,a,b,z,z+h,.0032,cc,slot)
    if base:
        for h,d,t,m_ in ((.75,.010,.07,MUD),(.5,.0132,.14,MUD),(.3,.0164,.23,mix(MUD,MOSS,rnd())),(.13,.0196,.36,MUD)):
            for a,b in gaps(L,ops,z0,z0+h,.12):ragged(f,a,b,z0,h,d,mix(c,m_,t),slot,step=.5 if h>.7 else .27)
    elif not top:ragged(f,0,L,z0,.16,.008,mix(c,MUD,.13),slot)
    for o in ops:
        if o.get('dr'):continue
        for x,w in ((o['x0']-.02,.2),(o['x1']+.02,.2),((o['x0']+o['x1'])/2,(o['x1']-o['x0']-.26)*(.4+.6*rnd()))):
            l=min((.3+.7*rnd()) if w<.2 else .12+.3*rnd(),o['z0']-.09-z0-.03)
            if l>.12 and w/2<x<L-w/2:streak(f,x,o['z0']-.07,w,l,.0066,mix(c,MUD,.07+.08*rnd()),slot)
    if top:
        ragged(f,0,L,z1,.22,.008,mix(c,MUD,.16),slot,up=-1,step=.4)
        for i in range(int(L*.7*rnd()+.5)):
            x=.1+rnd()*(L-.2)
            if not any(o['x0']-.25<x<o['x1']+.25 for o in ops):streak(f,x,z1-.02,.15+.3*rnd(),.4+1.1*rnd(),.0125+i*.0006,mix(c,MUD,.08+.07*rnd()),slot)
def plinth(f,L,z0,z1,lod):
    """Concrete foot of the wall, green and brown towards the ground."""
    q(f,0,L,z0,z1,0,CONC,'concrete')
    if lod or L<.3:return
    h=z1+.02;ragged(f,0,L,-.12,h+.06,.005,mix(CONC,MOSS,.22),'concrete',step=.24);ragged(f,0,L,-.12,h*.75+.06,.008,mix(CONC,MUD,.38),'concrete',step=.2)
    for i in range(int(L/2.6)):x=(i+.15+.7*rnd())*L/int(L/2.6);streak(f,x,z1,.1+.15*rnd(),z1*.8,.012+i*.0006,mix(CONC,MUD,.3),'concrete')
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
def worn(m,u0,u1,v0,v1,z,n=3,c=None):
    """Trodden and stained patches on level concrete, and a crack."""
    c=c or CONC;u0,u1=sorted((u0,u1));v0,v1=sorted((v0,v1));a,b=u1-u0,v1-v0
    for i in range(n):                                                      # each in its own band, so none lies on another
        l,h=u0+a*(i+.04)/n,u0+a*(i+.96)/n;x,y=(l+h)/2,v0+b*(.35+.3*rnd());cc=mix(c,MUD,.07+.12*rnd()) if rnd()<.75 else mix(c,'#c9c5b8',.14)
        m.poly(hull([(min(h,max(l,x+(h-l)*(.3+.25*rnd())*math.cos(k*math.pi/6))),min(v1-.01,max(v0+.01,y+b*(.2+.4*rnd())*math.sin(k*math.pi/6))),z+.0025) for k in range(12)]),'concrete',cc)
    e=.1;zz=z+.0055
    m.poly([(u0,v0,zz),(u1,v0,zz),(u1-e*rnd(),v0+.05+e*rnd(),zz),(u0+a*.5,v0+.03+.06*rnd(),zz),(u0+e*rnd(),v0+.05+e*rnd(),zz)],'concrete',mix(c,MUD,.24))
    m.poly([(u1,v1,zz),(u0,v1,zz),(u0+e*rnd(),v1-.05-e*rnd(),zz),(u0+a*.5,v1-.03-.06*rnd(),zz),(u1-e*rnd(),v1-.05-e*rnd(),zz)],'concrete',mix(c,MUD,.24))
    if rnd()<.6:
        x=u0+a*(.25+.5*rnd());y=v0+.18;zz+=.003
        while y<v1-.2:n_=x+(rnd()-.5)*.22;n_=min(max(n_,u0+.1),u1-.1);w=min(v1-.15,y+.22);m.poly([(x-.007,y,zz),(x+.007,y,zz),(n_+.005,w,zz),(n_-.005,w,zz)],'concrete','#6b675e');x,y=n_,w
def roofwear(m,u0,u1,vr,zr,half,color,k=.5):
    """Dark runs down the shingles, replaced shingles, moss over the eaves."""
    L=u1-u0;n=math.hypot(k,1)
    for s in (1,-1):
        def P(u,t,d):return (u,vr+s*(t+d*k/n),zr-k*t+d/n)
        def put(C,d,c):C=[P(a,b,d) for a,b in C];m.poly(C[::-1] if s>0 else C,'roof_asphalt',c)
        for i in range(int(L/1.5)):
            u=u0+.35+(L-.7)*(i+.2+.6*rnd())/int(L/1.5);w=.15+.35*rnd();t=.3+rnd()*(half-2.2);l=min(1.2+3*rnd(),half-.15-t);K=mix(color,'#25272a',.06+.08*rnd());e=w/4
            for j in range(4):a=u-w/2+j*e;q_=l*(.5+.5*rnd());put([(a+e*.5,t+q_),(a+e*.9,t+l*.08*rnd()),(a+e*.1,t+l*.08*rnd())],.003,K)
        for i in range(int(L/3.4)):
            u=u0+.1+(L-.2)*(i+.45*rnd())/int(L/3.4);t=.4+.29*int(rnd()*(half-1.2)/.29);w=.5+1.1*rnd();h=.29*(1+int(2*rnd()));put([(u,t+h),(u+w,t+h),(u+w,t),(u,t)],.006,mix(color,'#8c857a',.05+.07*rnd()))
        N=int(L/.5);H=[.06+.3*rnd()**2 for _ in range(N+1)]
        for i in range(N):a,b=u0+.02+(L-.04)*i/N,u0+.02+(L-.04)*(i+1)/N;put([(a,half-.01),(b,half-.01),(b,half-H[i+1]),(a,half-H[i])],.009,mix(color,MOSS if s<0 else '#33342f',.25))

def corner(m,u,v,su,sv,z0,z1):
    """White corner board where two walls meet, looking to su, sv."""
    m.box(*sorted((u-su*.12,u+su*.035)),*sorted((v-sv*.12,v+sv*.035)),z0,z1,'paint',TR,'du'+('l' if su>0 else 'r')+('f' if sv>0 else 'b'))
    if z0<.5:h=.25+.3*rnd();m.box(*sorted((u-su*.121,u+su*.039)),*sorted((v-sv*.121,v+sv*.039)),z0,z0+h,'paint',mix(TR,MUD,.13),'du'+('l' if su>0 else 'r')+('f' if sv>0 else 'b'))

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
    for v,s in ((a,-1),(b,1)):
        N=int((u1-u0)/.6);H=[.03+.05*rnd() for _ in range(N+1)]             # green and black line along the gutter
        for i in range(N):a,b=u0+(u1-u0)*i/N,u0+(u1-u0)*(i+1)/N;C=[(a,v+s*.114,ze-.135),(b,v+s*.114,ze-.135),(b,v+s*.114,ze-.135+H[i+1]),(a,v+s*.114,ze-.135+H[i])];m.poly(C if s<0 else C[::-1],'metal',mix('#c4c2b8',MUD,.17))
        m.box(u0+.02,u1-.02,*sorted((v,v+s*.11)),ze-.13,ze-.01,'metal','#c4c2b8','b' if s<0 else 'f')
    for s in (1,-1):p=[(u0+.25,vr+s*.2,zr-.2*k+.05),(u1-.25,vr+s*.2,zr-.2*k+.05),(u1-.25,vr,zr+.05),(u0+.25,vr,zr+.05)];m.poly(p[::-1] if s>0 else p,'roof_asphalt',shade(color,.85))
def spout(m,u,v,s,ze):
    m.box(u-.04,u+.04,*sorted((v+s*.01,v+s*.09)),-.05,ze-.32,'metal','#c4c2b8','du'+('f' if s>0 else 'b'));w=abs(ze-.32)
    m.poly([(u-.04,v+s*.09,ze-.33),(u+.04,v+s*.09,ze-.33),(u+.04,v+s*.8,ze-.12),(u-.04,v+s*.8,ze-.12)][::-s],'metal','#c4c2b8')

def slab(m,u0,u1,v0,sv,d,z,g,step=True,lod=0):
    """Stoop on the wall at v0, d deep to the side sv, with one step before it."""
    lo=min(g(u,v0+sv*d) for u in (u0,u1))-.45
    m.box(u0,u1,*sorted((v0,v0+sv*d)),lo,z,'concrete',CONC,'d'+('f' if sv>0 else 'b'))
    if lod:return
    worn(m,u0,u1,v0+sv*.004,v0+sv*d,z,4);D=(lambda f,L:(ragged(f,0,L,-.1,z*.8+.1,.006,mix(CONC,MUD,.24),'concrete',step=.14),ragged(f,0,L,-.1,z*.4+.1,.009,mix(CONC,MUD,.4),'concrete',step=.14)))
    if not step:side_(m,sv,u0,u1,v0+sv*d,lambda f,L,X:D(f,L))
    for s in (-1,1):u=u0 if s<0 else u1;p,q_=(u,v0),(u,v0+sv*d);face(m,*((p,q_) if (s>0)==(sv>0) else (q_,p)),D)
    if step:worn(m,u0,u1,v0+sv*(d+.004),v0+sv*(d+.33),round(z-.18,3),2);side_(m,sv,u0,u1,v0+sv*(d+.33),lambda f,L,X:ragged(f,0,L,-.1,.2,.006,mix(CONC,MUD,.35),'concrete',step=.14))
    if step:m.box(u0,u1,*sorted((v0+sv*(d+.003),v0+sv*(d+.33))),lo,round(z-.18,3),'concrete',shade(CONC,.96),'d'+('f' if sv>0 else 'b'))
def rail(m,p,q_,z,c=DK):railing(m,p,q_,z,h=.95,color=c,step=1.6,wires=3)

def porch(m,lod,u0,u1,look,c,g,two,k):
    """Flat lean-to roof over a front door (two: over a pair of doors) as measured."""
    v0,v1=6.05,7.45
    m.poly([(u1,v1,2.82),(u0,v1,2.82),(u0,v0,2.99),(u1,v0,2.99)],'roof_seam' if look%2 else 'roof_asphalt',c[3])
    m.poly([(u0,v1,2.66),(u1,v1,2.66),(u1,v0,2.66),(u0,v0,2.66)],'paint',shade(TR,.92))
    m.poly([(u1,v1,2.66),(u0,v1,2.66),(u0,v1,2.82),(u1,v1,2.82)],'paint',TR)
    m.poly([(u1,v0,2.66),(u1,v1,2.66),(u1,v1,2.82),(u1,v0,2.99)],'paint',TR);m.poly([(u0,v1,2.66),(u0,v0,2.66),(u0,v0,2.99),(u0,v1,2.82)],'paint',TR)
    if lod:return
    if look in(1,3):                                                       # posts on the stoop
        for u in (u0+.14,u1-.14)+(((u0+u1)/2,) if two and look==3 else ()):
            zg=min(FL-.02,g(u,v1)-.3) if not(u0+.3<u<u1-.3) else FL-.02
            m.box(u-.07,u+.07,v1-.24,v1-.1,min(zg,g(u,v1)-.3),2.66,'paint',TR,'du')
    else:                                                                  # brackets on the wall
        for u in (u0+.12,u1-.12)+(((u0+u1)/2,) if two else ()):
            m.box(u-.04,u+.04,v0,v0+.08,1.95,2.66,'paint',TR,'uf');a,b=(v0+.08,2.0),(v1-.2,2.66)
            for s in (-1,1):p=[(u+s*.035,a[0],a[1]),(u+s*.035,b[0]-.12,b[1]),(u+s*.035,b[0],b[1]),(u+s*.035,a[0],a[1]-.12)];m.poly(p if s<0 else p[::-1],'paint',TR)
            m.poly([(u-.035,a[0],a[1]-.12),(u-.035,b[0],b[1]),(u+.035,b[0],b[1]),(u+.035,a[0],a[1]-.12)][::-1],'paint',TR)
            m.poly([(u-.035,a[0],a[1]),(u-.035,b[0]-.12,b[1]),(u+.035,b[0]-.12,b[1]),(u+.035,a[0],a[1])],'paint',TR)

def pump(m,u,v,s,g,top=3.5):
    """Outdoor unit of a heat pump on a stand at the back wall (the box in the scan reaches from about .75 to 1.65 m)."""
    a,b=sorted((v+s*.16,v+s*.52));m.box(u-.46,u+.46,a,b,.78,1.62,'metal_panel','#aeb0a8','');m.box(u-.465,u+.465,a-.004,b+.004,.77,.77+.12+.12*rnd(),'metal_panel',mix('#aeb0a8',MUD,.35),'ud');f=v+s*.53
    P=[(u+.12*1+.33*math.cos(i*math.pi/5)-.15,f,1.2+.33*math.sin(i*math.pi/5)) for i in range(10)];m.poly(P if s<0 else P[::-1],'metal','#54595a')
    for x in (u-.36,u+.36):m.box(x-.03,x+.03,a,b,min(g(x,v+s*.4),0)-.2,.78,'metal','#8d9291','du')
    m.box(u+.5,u+.58,*sorted((v+s*.005,v+s*.07)),.9,top,'metal','#d4d3cc','d')

def annex(m,lod,u,vc,s,c,g,k):
    """Low building at the end of a row: u the end wall, s the side (1 = +u), vc its middle."""
    v0,v1=vc-3.3,vc+3.3;ue=u+s*3.1;z=lambda x:3.93-.31*abs(x-u);S_=c[4];lo=-.8
    e=lambda p:p if s>0 else p[::-1];x=u+s*3.7;R=('roof_asphalt',c[3]);T=.16
    m.poly(e([(u,v0-.55,z(u)),(x,v0-.55,z(x)),(x,v1+.55,z(x)),(u,v1+.55,z(u))]),*R);m.poly(e([(x,v0-.55,z(x)-T),(x,v1+.55,z(x)-T),(x,v1+.55,z(x)),(x,v0-.55,z(x))]),'paint',TR)
    for v,t in ((v0-.55,1),(v1+.55,-1)):p=e([(u,v,z(u)-T),(x,v,z(x)-T),(x,v,z(x)),(u,v,z(u))]);m.poly(p if t>0 else p[::-1],'paint',TR)
    if not lod:m.poly(e([(x,v0-.55,z(x)-T),(u,v0-.55,z(u)-T),(u,v1+.55,z(u)-T),(x,v1+.55,z(x)-T)]),'paint',shade(TR,.92))
    zt=z(ue)-T+.02
    def long(f,L):
        n=2.2 if k<.5 else 1.1;o=[]
        plinth(f,L,lo,.18,lod)
        X=L*(.32 if k<.5 else .7)
        clad(f,L,.18,zt,c[2],[W(X,n,.18,2.3,bars=(0,0),sill=False,head=None,frame=TR,glass=shade(c[2],.72),depth=.08,dr=shade(c[2],.72),gl=False)],lod,S_)
        if lod:return
        if n>2:bx(f,X-.03,X+.03,-.07,.0,.2,2.28,TR,'paint','')
        x0=L*(.75 if k<.5 else .3);bx(f,x0-.6,x0+.6,0,.05,1.55,2.35,TR,'paint','b')
        for i in range(6):q(f,x0-.52,x0+.52,1.61+i*.12,1.67+i*.12,.056,'#7f8584','metal')
        for i in range(3):bx(f,L*.5+i*.42-.5,L*.5+i*.42-.2,0,.16,1.0,1.55,'#8f9493','metal','b')
    face(m,*(((ue,v0),(ue,v1)) if s>0 else ((ue,v1),(ue,v0))),long)
    for v,t in ((v0,-1),(v1,1)):
        A,B=((u,v),(ue,v)) if (s>0)==(t<0) else ((ue,v),(u,v))
        def cheek(f,L):
            h0,h1=(z(A[0])-T+.02,z(B[0])-T+.02);plinth(f,L,lo,.18,lod);f.poly([(0,0,.18),(L,0,.18),(L,0,h1),(0,0,h0)],S_,c[2]);lod or weather(f,L,.18,min(h0,h1),c[2],[],S_,True)
        face(m,A,B,cheek)
        if not lod:corner(m,ue,v,s,t,.18,zt)
    m.box(*sorted((ue+s*.003,ue+s*1.6)),*((v0+1.0,v0+3.2) if s>0 else (v1-3.2,v1-1.0)),-.5,.06,'concrete',CONC,'d') if k<.5 and not lod else None
    if k<.5 and not lod:w0=(v0+1.0) if s>0 else (v1-3.2);worn(m,ue+s*.01,ue+s*1.6,w0,w0+2.2,.06,4)

def gablewall(m,lod,u,s,v0,v1,vr,zr,c,slot,k,z0,ops,half=None):
    """End wall under the roof from z0 up."""
    p,r=((u,v0),(u,v1)) if s>0 else ((u,v1),(u,v0));ze=lambda v:zr-.5*abs(v-vr)-.18
    def fn(f,L):
        X=(lambda v:v-v0) if s>0 else (lambda v:v1-v);b=min(ze(v0),ze(v1))
        clad(f,L,z0,b,c,[win(X(v),w,a,h,1,hsh(v,k)) for v,w,a,h in ops],lod,slot)
        f.poly([(0,0,b),(L,0,b)]+([(L,0,ze(r[1]))] if ze(r[1])>b+.004 else [])+[(X(vr),0,zr-.18)]+([(0,0,ze(p[1]))] if ze(p[1])>b+.004 else []),slot,c)
        if not lod and zr>8:
            x=X(vr);[streak(f,x+e,zr-1.75,.2,.7+1.0*rnd(),.006+.001*(e+.31),mix(c,MUD,.22),slot) for e in (-.3,0,.31)];bx(f,x-.35,x+.35,0,.05,zr-1.75,zr-.95,TR,'paint','b')
            for i in range(6):q(f,x-.28,x+.28,zr-1.68+i*.12,zr-1.62+i*.12,.056,'#8b8f8c','metal')
    face(m,p,r,fn)

def stuff(m,u,v,s,g,k,deep):
    """What people leave outside, on the ground beside a stoop. s: 1 front, -1 back."""
    z=g(u,v);col=STUFF[int(k*53)%len(STUFF)];r=k
    if r<.14:bike(m,u,v,z,.1+k,col)
    elif r<.26:pot(m,u-.35,v,z,int(k*91));pot(m,u+.3,v,z,int(k*37),.25)
    elif r<.38:grill(m,u,v,z) if s<0 else pot(m,u,v,z,int(k*71),.3)
    elif r<.52:chair(m,u-.45,v,z,0 if s<0 else math.pi,col);chair(m,u+.45,v,z,(0 if s<0 else math.pi)+.4,col)
    elif r<.62:table(m,u,v-s*.1,z,col);w=v+s*.62;chair(m,u+.1,w,g(u,w),(0 if s>0 else math.pi)+.3*(k-.57)*10,col)
    elif r<.70:                                                            # ride-on toy
        m.box(u-.3,u+.3,v-.14,v+.14,z+.16,z+.34,'paint',('#7d5750','#5c676e','#8d8060')[int(k*389)%3],'');[m.tube((u+a,v+b,z+.12),(u+a,v+b+.05,z+.12),.12,n=7,slot='paint',color='#2e3032') for a in (-.22,.22) for b in (-.2,.15)];m.box(u+.1,u+.14,v-.16,v+.16,z+.55,z+.59,'metal','#2e3032','');m.box(u+.1,u+.14,v-.02,v+.02,z+.34,z+.55,'metal','#2e3032','du')
    elif r<.80:m.box(u-.32,u+.32,v-.3,v+.3,z,z+.95,'paint',('#46564b','#48535d','#4a4d4e')[int(k*61)%3],'d');m.box(u-.35,u+.35,v-.34,v+.34,z+.95,z+1.02,'paint','#2f3234','')

def tidy(m,u,v,sv,look,g):
    """Lamp beside a door."""
    m.box(u-.052,u+.052,*sorted((v+sv*.005,v+sv*.13)),2.0,2.28,'lit_glass','#f0e2b8','b' if sv<0 else 'f')

def row(m,lod,c,look,seed,g,n=5,wings=False):
    """The two-storey row of 2n homes, middle at u=0. look: 0 to 3, porches and the way the colours change."""
    R=lambda *a:dice(seed,*a);E=n*U;V=6.05;lo=-.8;ze=5.83
    def colors(i):                                                         # ground floor, upper floor of home i (0 = at the middle)
        A=(c[2],c[4]);B=(c[0],'clapboard');C=(c[1],'clapboard')
        return ((B,C),(B,C) if i%2 else (C,C),(A,A) if i<2 else (B,B) if i%2 else (C,C),(B,A) if i in(2,4) else (B,C))[look]
    for sg in (-1,1):
        for i in range(n):
            a,b=sorted((sg*i*U,sg*(i+1)*U));d=sg*DOORAT[i];far=sg*(i*U+(1.55 if i==0 else 2.75 if i>1 else 2.55));lowc,upc=colors(i);k=R(sg,i)
            dc=DOORS[int(R(i,sg,3)*97)%6] if look!=1 else DOORS[(seed+(i+sg)%2)%6]
            for sv in (1,-1):
                def fn(f,L,X):
                    plinth(f,L,lo,FL-.06,lod);k1,k2=R(sg,i,sv),R(i,sv,sg)
                    pr=sg*PUMP[i] if sv<0 else None
                    if sv>0:o=[door(X(d),k,dc),win(X(far),1.75,1.1,2.55,2,k1)];up=[win(X(far),1.75,3.95,5.4,2,k2),win(X(d),.75,4.25,5.4,1,k1)]
                    else:
                        o=[door(X(d),k,TR,gl=True),win(X((d+pr)/2+(.2 if abs(pr)>abs(d) else -.2)*sg),1.05 if i!=0 else 1.0,1.62,2.5,2,k1)];up=[win(X((a+b)/2-.95),1.15,4.05,5.4,1,k2),win(X((a+b)/2+.95),1.15,4.05,5.4,1,k1)]
                    clad(f,L,FL-.06,Z2,lowc[0],o,lod,lowc[1]);clad(f,L,Z2,ze,upc[0],up,lod,upc[1],top=True)
                    if not lod and lowc!=upc:bx(f,0,L,0,.04,Z2-.09,Z2+.09,TR,'paint','lrb')
                side_(m,sv,a,b,V,fn) if sv>0 else side_(m,sv,a,b,-V,fn)
                if lod:continue
                tidy(m,d+sg*(.62 if i==0 else -.62),sv*V,sv,look,g)
                if i and (colors(i)!=colors(i-1)):m.box(sg*i*U-.07,sg*i*U+.07,*sorted((sv*V,sv*(V+.045))),FL-.06,ze,'paint',TR,'du'+('f' if sv>0 else 'b'))
                x=sg*((1.35,7.17,11.4,15.7,19.8) if sv>0 else (1.7,6.75,10.95,15.25,19.5))[i];t=R(sg,i,sv,7)
                if t<.8:stuff(m,x,sv*(7.0 if sv>0 else 7.35),sv,g,t,0)
            if not lod:pump(m,sg*PUMP[i],-V,-1,g)
        # porch roofs, stoops
        for i,(p0,p1) in enumerate(((2.2,6.15),(8.2,10.35),(12.45,14.65),(16.75,18.9))[:n-1]):
            two=i==0;x0,x1=sorted((sg*p0,sg*p1));porch(m,lod,x0,x1,look,c,g,two,0);s0,s1=(x0+.35,x1-.35) if look not in(1,3) else (x0+.05,x1-.05)
            slab(m,s0,s1,V,1,1.6,FL-.03,g,lod=lod);t0,t1=sorted((sg*(p0+.45),sg*(p1-.35)));slab(m,t0,t1,-V,-1,1.6,FL-.03,g,lod=lod)
            if lod:continue
            if look==3 or (look==1 and R(i,sg,5)<.5):
                for u in (s0+.06,s1-.06):rail(m,(u,V+.05),(u,V+1.33),FL-.03)
            if two and look in(0,2):
                w=sg*4.2;K='#84786a' if look else '#b3b0a5';m.box(w-.04,w+.04,-V-1.45,-V-.004,FL-.03,2.1,'wood',K,'db')
                for e in (-1,1):face(m,*(((w+.04,-V-1.45),(w+.04,-V-.01)) if e>0 else ((w-.04,-V-.01),(w-.04,-V-1.45))),lambda f,L:(ragged(f,0,L,FL,.42,.004,mix(K,MUD,.2),'wood'),ragged(f,0,L,FL,.18,.008,mix(K,MUD,.42),'wood'),ragged(f,0,L,2.09,.2,.004,mix(K,MUD,.18),'wood',up=-1)))           # screen between the two patios
        if not lod:
            for u in ((sg*(E-.15),) if not wings else ())+((sg*2*U,) if n>4 else (sg*2*U,)):
                for sv in (1,-1):
                    if u!=sg*2*U or sv>0:spout(m,u,sv*V,sv,5.95)
    # ends and roof
    for s in (-1,1):
        O=[(-2.0,1.0,4.35,5.45),(2.0,1.0,4.35,5.45)]+([(-4.75,.9,1.2,2.5),(4.75,.9,1.2,2.5)] if not wings else [])
        def base(f,L):plinth(f,L,lo,FL-.06,lod)
        if not wings:face(m,*(((E,-V),(E,V)) if s>0 else ((-E,V),(-E,-V))),base)
        lowc,upc=colors(n-1)
        gablewall(m,lod,s*E,s,-V,V,0,9.28,upc[0],upc[1],seed+s,FL-.06 if not wings else Z2,O if not wings else [])
        if not lod and not wings:
            for t in (-1,1):corner(m,s*E,t*V,s,t,FL-.06,ze)
    gable(m,lod,-E-.35,E+.35,0,9.28,6.9,c[3],cut=(-V,V))

def wing(m,lod,c,look,seed,g,s,E=17.0):
    """Home on one floor at the end of a row."""
    e0,e1=sorted((s*E,s*25.55));v0,v1=-4.25,7.95;lo=-.8;R=lambda *a:dice(seed,*a);cc,sl=((c[2],c[4]) if look in(0,3) else (c[0],'clapboard'));zt=3.02
    def front(f,L,X):
        plinth(f,L,lo,.24,lod);clad(f,L,.24,zt,cc,[door(X(s*18.4),0,DOORS[(seed+(s>0))%6],z0=.33),win(X(s*20.9),1.75,1.05,2.5,2,R(1,s)),win(X(s*23.7),1.3,1.05,2.5,2,R(2,s))],lod,sl)
    def back(f,L,X):
        plinth(f,L,lo,.24,lod);clad(f,L,.24,zt,cc,[door(X(s*20.6),0,TR,z0=.33,gl=True),win(X(s*18.6),1.2,1.2,2.5,2,R(3,s)),win(X(s*23.3),1.75,1.05,2.5,2,R(4,s))],lod,sl)
    side_(m,1,e0,e1,v1,front);side_(m,-1,e0,e1,v0,back)
    u=s*25.55
    def base(f,L):plinth(f,L,lo,.24,lod)
    face(m,*(((u,v0),(u,v1)) if s>0 else ((u,v1),(u,v0))),base);gablewall(m,lod,u,s,v0,v1,1.85,6.28,cc,sl,seed,.24,[(-2.9,.9,1.2,2.4),(6.6,.9,1.2,2.4)])
    i=s*E                                                                  # the bit of wall in front of the row, and the row's back corner
    zw=lambda v:6.28-.5*abs(v-1.82);T=.2
    def jog(f,L):
        a,b=(v1,6.05) if s>0 else (6.05,v1);plinth(f,L,lo,.24,lod);f.poly([(0,0,.24),(L,0,.24),(L,0,zw(b)-T),(0,0,zw(a)-T)],sl,cc);lod or weather(f,L,.24,min(zw(a),zw(b))-T,cc,[],sl,True)
    face(m,*(((i,6.05),(i,v1)) if s<0 else ((i,v1),(i,6.05))),jog)
    x=i-s*.05;p=[(x,6.05,zw(6.05)-T),(x,v1,zw(v1)-T),(x,v1,zw(8.67)-T),(x,8.67,zw(8.67)-T),(x,8.67,zw(8.67)),(x,6.05,zw(6.05))];m.poly(p if s<0 else p[::-1],'paint',TR)      # barge board there
    p=[(i,6.05,zw(6.05)),(i,8.67,zw(8.67)),(x,8.67,zw(8.67)),(x,6.05,zw(6.05))];m.poly(p[::-1] if s<0 else p,'paint',TR)
    p=[(i,v1,zw(8.67)-T),(i,8.67,zw(8.67)-T),(x,8.67,zw(8.67)-T),(x,v1,zw(8.67)-T)];m.poly(p if s<0 else p[::-1],'paint',TR)
    lc=(c[0],'clapboard') if look!=2 else (c[1],'clapboard')
    face(m,*(((i,-6.05),(i,v0)) if s>0 else ((i,v0),(i,-6.05))),lambda f,L:(plinth(f,L,lo,FL-.06,lod),q(f,0,L,FL-.06,Z2,0,lc[0],lc[1]),lod or weather(f,L,FL-.06,Z2,lc[0],[],lc[1],True)))
    r0,r1=sorted((s*(E-.35 if 0 else E),s*25.95));gable(m,lod,r0,r1,1.82,6.28,6.85,c[3],caps=(s<0,s>0),cut=(v0,v1))
    x0,x1=sorted((s*17.45,s*19.55));slab(m,x0,x1,v1,1,2.4,.31,g,step=False,lod=lod);b0,b1=sorted((s*19.9,s*21.3));slab(m,b0,b1,v0,-1,1.5,.31,g,step=False,lod=lod)
    if lod:return
    for t,v in ((1,v1),(-1,v0)):corner(m,u,v,s,t,.24,zt)
    corner(m,i,v1,-s,1,.24,zt-.35);tidy(m,s*19.2,v1,1,look,g);tidy(m,s*21.4,v0,-1,look,g)
    # ramp from the slab along the front, with a rail
    a,b=s*19.55,s*22.6;zg=g(b,v1+1.8);p=[(a,v1+1.2,.31),(b,v1+1.2,zg+.02),(b,v1+2.4,zg+.02),(a,v1+2.4,.31)];m.poly(p if s>0 else p[::-1],'concrete',CONC)
    for v,t in ((v1+1.2,-1),(v1+2.4,1)):p=[(a,v,zg-.3),(b,v,zg-.3),(b,v,zg+.02),(a,v,.31)];m.poly(p if (t<0)==(s>0) else p[::-1],'concrete',CONC)
    rail(m,(s*17.5,v1+2.34),(s*19.5,v1+2.34),.31);rail(m,(s*17.5,v1+.9),(s*17.5,v1+2.3),.31);pump(m,s*24.7,v0,-1,g,2.75)
    k=R(s,6);stuff(m,s*22.9,v1+.75,1,g,k*.8,0);stuff(m,s*22.3,v0-1.0,-1,g,R(s,9)*.7,0)

def block(kind,palette,look,seed,g):
    """draw(m, lod) of one block: kind 'row' (ten townhouses) or 'wings' (eight, and a home on one floor at each end)."""
    c=PAL[palette]
    def draw(m,lod):
        WS[0]=seed*100.
        if kind=='row':
            row(m,lod,c,look,seed,g)
            for s in (-1,1):annex(m,lod,s*21.25,0,s,c,g,hsh(seed,s,1))
        else:
            row(m,lod,c,look,seed,g,n=4,wings=True)
            for s in (-1,1):wing(m,lod,c,look,seed,g,s);annex(m,lod,s*25.55,2.0,s,c,g,hsh(seed,s,1))
    return draw

def record(id_,x,y,A,zero,kind,palette,look,seed,origin):
    """Names a file for a block with a record needs: put these into its globals."""
    dx,dy=x-origin[0],origin[1]-y;r,z,g=ground(id_,origin,zero,A,dx,dy)
    return dict(IDS=[id_],ORIGIN=origin,ZERO=zero,A=A,SEAT={id_:seat_of(z,zero)},FOOT=foot(kind,A,dx,dy),build=placed(block(kind,palette,look,seed,g),A,dx,dy))
def plain(index,x,y,A,zero,kind,palette,look,seed):
    """The same for a block that is only in the map: the origin is the middle of the block in the scan."""
    r,z,g=ground(f'map {index}',(x,y),zero,A);F=foot(kind,A);a=math.radians(A);c,s=math.cos(a),math.sin(a);h=ground_of(r,[b-zero for b in z])
    return dict(IDS=[],ORIGIN=(x,y),ZERO=zero,A=A,RING=r,GROUND=[b-zero for b in z],FOOT=F,FGROUND=[h(*p) for p in F],build=placed(block(kind,palette,look,seed,g),A))
