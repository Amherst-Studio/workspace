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
Invented, because no page says it: siding and all colours, windows, trim, posts and brackets of the porches, rails, lamps, downspouts, doors of the
 annexes, and all that people have put outside (drawn by lot, another lot for every block)."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_newer_common import *
from cloud_apartments import bike,pot,chair,table,grill,hsh,STUFF
NAME,IDS='cloud_newer_2_villagecommon',[]
FL=.38;Z2=3.18;U=4.25;TR='#e6e4dc';CONC='#a9a69e';GLS=('#3f535c','#46606a','#394b53','#4c5f63');DK='#33373a';DOORS=('#7c2f2b','#2f4a5c','#36513f','#8a6a34','#4b3a52','#3b3f42')
#    ground floor, upper floor, accent, shingles, slot of the accent
PAL=dict(sage=('#8b9682','#c9c6b4','#5f6f5c','#4c4e4e','board_batten'),slate=('#6f8291','#c8ccca','#465a6b','#46494c','clapboard'),sand=('#b9a684','#ddd5c0','#8a6f4e','#574f48','wall_shingle'),
    barn=('#8a4a3f','#c9bba6','#6b362f','#4a4745','board_batten'),fog=('#a3a8a8','#dcddd8','#66747a','#4b4d50','board_batten'),straw=('#c7ae72','#e3dcc6','#7d7250','#575049','clapboard'),
    pine=('#5c7067','#bfc4b6','#3f5149','#494c4b','wall_shingle'),clay=('#a9775b','#d6c7b0','#74503d','#534b46','clapboard'))
DOORAT=(3.4,5.0,9.3,13.55,17.8);PUMP=(.85,7.5,11.75,15.85,20.2)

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
def win(x,w,z0,z1,n=1,k=0,h=1):return W(x,w,z0,z1,bars=(n-1,h),sill=False,head=None,frame=TR,glass=GLS[int(k*97)%4],depth=.12)
def door(x,k,color,z0=FL,h=2.1,gl=False):return W(x,.95,z0,z0+h,bars=(0,0),sill=False,head=None,frame=color,glass=GLS[1] if gl else color,depth=.1,dr=color,gl=gl)
def clad(f,L,z0,z1,c,ops,lod,slot):
    """Wall with its windows, casings and doors."""
    if lod:q(f,0,L,z0,z1,0,c,slot);[q(f,o['x0'],o['x1'],o['z0'],o['z1'],.03,o.get('dr') or o['glass'],'paint' if o.get('dr') else 'glass') for o in ops];return
    wall(f,L,z0,z1,c,ops,lod,slot)
    for o in ops:
        a,b,c0,c1=o['x0'],o['x1'],o['z0'],o['z1'];t=.1
        bx(f,a-t,b+t,0,.045,c1,c1+t+.03,TR,'paint','b');[bx(f,x,x+t,0,.035,c0,c1,TR,'paint','bdu') for x in (a-t,b)]
        if not o.get('dr'):bx(f,a-t-.03,b+t+.03,0,.07,c0-.07,c0,TR,'paint','b')
        else:
            if o['gl']:q(f,a+.09,b-.09,c0+.09,c0+.75,-.06,o['dr'],'wood')
            else:
                for i in (0,1):q(f,a+.18+i*.32,a+.45+i*.32,c0+1.35,c1-.2,-.09,GLS[1],'glass')
                q(f,a+.2,b-.2,c0+.25,c0+1.1,-.095,shade(o['dr'],.85),'wood')
            bx(f,b-.2,b-.14,-.07,-.01,c0+.95,c0+1.12,'#b9b6aa','metal')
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
    for v,s in ((a,-1),(b,1)):m.box(u0+.02,u1-.02,*sorted((v,v+s*.11)),ze-.13,ze-.01,'metal','#d9d8d2','b' if s<0 else 'f')
    for s in (1,-1):p=[(u0+.25,vr+s*.2,zr-.2*k+.05),(u1-.25,vr+s*.2,zr-.2*k+.05),(u1-.25,vr,zr+.05),(u0+.25,vr,zr+.05)];m.poly(p[::-1] if s>0 else p,'roof_asphalt',shade(color,.85))
def spout(m,u,v,s,ze):
    m.box(u-.04,u+.04,*sorted((v+s*.01,v+s*.09)),-.05,ze-.32,'metal','#d9d8d2','du'+('f' if s>0 else 'b'));w=abs(ze-.32)
    m.poly([(u-.04,v+s*.09,ze-.33),(u+.04,v+s*.09,ze-.33),(u+.04,v+s*.8,ze-.12),(u-.04,v+s*.8,ze-.12)][::-s],'metal','#d9d8d2')

def slab(m,u0,u1,v0,sv,d,z,g,step=True,lod=0):
    """Stoop on the wall at v0, d deep to the side sv, with one step before it."""
    lo=min(g(u,v0+sv*d) for u in (u0,u1))-.45
    m.box(u0,u1,*sorted((v0,v0+sv*d)),lo,z,'concrete',CONC,'d'+('f' if sv>0 else 'b'))
    if step and not lod:m.box(u0,u1,*sorted((v0+sv*(d+.003),v0+sv*(d+.33))),lo,round(z-.18,3),'concrete',shade(CONC,.96),'d'+('f' if sv>0 else 'b'))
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
    a,b=sorted((v+s*.16,v+s*.52));m.box(u-.46,u+.46,a,b,.78,1.62,'metal_panel','#cfd0ca','');f=v+s*.525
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
        q(f,0,L,lo,.18,0,CONC,'concrete')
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
            h0,h1=(z(A[0])-T+.02,z(B[0])-T+.02);q(f,0,L,lo,.18,0,CONC,'concrete');f.poly([(0,0,.18),(L,0,.18),(L,0,h1),(0,0,h0)],S_,c[2])
        face(m,A,B,cheek)
        if not lod:corner(m,ue,v,s,t,.18,zt)
    m.box(*sorted((ue+s*.003,ue+s*1.6)),*((v0+1.0,v0+3.2) if s>0 else (v1-3.2,v1-1.0)),-.5,.06,'concrete',CONC,'d') if k<.5 and not lod else None

def gablewall(m,lod,u,s,v0,v1,vr,zr,c,slot,k,z0,ops,half=None):
    """End wall under the roof from z0 up."""
    p,r=((u,v0),(u,v1)) if s>0 else ((u,v1),(u,v0));ze=lambda v:zr-.5*abs(v-vr)-.18
    def fn(f,L):
        X=(lambda v:v-v0) if s>0 else (lambda v:v1-v);b=min(ze(v0),ze(v1))
        clad(f,L,z0,b,c,[win(X(v),w,a,h,1,hsh(v,k)) for v,w,a,h in ops],lod,slot)
        f.poly([(0,0,b),(L,0,b)]+([(L,0,ze(r[1]))] if ze(r[1])>b+.004 else [])+[(X(vr),0,zr-.18)]+([(0,0,ze(p[1]))] if ze(p[1])>b+.004 else []),slot,c)
        if not lod and zr>8:
            x=X(vr);bx(f,x-.35,x+.35,0,.05,zr-1.75,zr-.95,TR,'paint','b')
            for i in range(6):q(f,x-.28,x+.28,zr-1.68+i*.12,zr-1.62+i*.12,.056,'#8b8f8c','metal')
    face(m,p,r,fn)

def stuff(m,u,v,s,g,k,deep):
    """What people leave outside, on the ground beside a stoop. s: 1 front, -1 back."""
    z=g(u,v);col=STUFF[int(k*53)%len(STUFF)];r=k
    if r<.14:bike(m,u,v,z,.1+k,col)
    elif r<.26:pot(m,u-.35,v,z,int(k*91));pot(m,u+.3,v,z,int(k*37),.25)
    elif r<.38:grill(m,u,v,z) if s<0 else pot(m,u,v,z,int(k*71),.3)
    elif r<.52:chair(m,u-.45,v,z,0 if s<0 else math.pi,col);chair(m,u+.45,v,z,(0 if s<0 else math.pi)+.4,col)
    elif r<.62:table(m,u,v,z,col);chair(m,u-.75,v,z,1.4,col)
    elif r<.70:                                                            # ride-on toy
        m.box(u-.3,u+.3,v-.14,v+.14,z+.16,z+.34,'paint',('#c4473a','#3f7fb5','#e0b43c')[int(k*89)%3],'');[m.tube((u+a,v+b,z+.12),(u+a,v+b+.05,z+.12),.12,n=7,slot='paint',color='#2e3032') for a in (-.22,.22) for b in (-.2,.15)];m.box(u+.1,u+.14,v-.16,v+.16,z+.55,z+.59,'metal','#2e3032','');m.box(u+.1,u+.14,v-.02,v+.02,z+.34,z+.55,'metal','#2e3032','du')
    elif r<.80:m.box(u-.32,u+.32,v-.3,v+.3,z,z+.95,'paint',('#3b5a44','#38506b','#4a4d4e')[int(k*61)%3],'d');m.box(u-.35,u+.35,v-.34,v+.34,z+.95,z+1.02,'paint','#2f3234','')

def tidy(m,u,v,sv,look,g):
    """Lamp beside a door."""
    m.box(u-.052,u+.052,*sorted((v+sv*.005,v+sv*.13)),2.0,2.28,'lit_glass','#f0e2b8','b' if sv<0 else 'f')

def row(m,lod,c,look,seed,g,n=5,wings=False):
    """The two-storey row of 2n homes, middle at u=0. look: 0 to 3, porches and the way the colours change."""
    R=lambda *a:hsh(*a,seed);E=n*U;V=6.05;lo=-.8;ze=5.83
    def colors(i):                                                         # ground floor, upper floor of home i (0 = at the middle)
        A=(c[2],c[4]);B=(c[0],'clapboard');C=(c[1],'clapboard')
        return ((B,C),(B,C) if i%2 else (C,C),(A,A) if i<2 else (B,B) if i%2 else (C,C),(B,A) if i in(2,4) else (B,C))[look]
    for sg in (-1,1):
        for i in range(n):
            a,b=sorted((sg*i*U,sg*(i+1)*U));d=sg*DOORAT[i];far=sg*(i*U+(1.55 if i==0 else 2.75 if i>1 else 2.55));lowc,upc=colors(i);k=R(sg,i)
            dc=DOORS[int(R(i,sg,3)*97)%6] if look!=1 else DOORS[(seed+(i+sg)%2)%6]
            for sv in (1,-1):
                def fn(f,L,X):
                    q(f,0,L,lo,FL-.06,0,CONC,'concrete');k1,k2=R(sg,i,sv),R(i,sv,sg)
                    pr=sg*PUMP[i] if sv<0 else None
                    if sv>0:o=[door(X(d),k,dc),win(X(far),1.75,1.1,2.55,2,k1)];up=[win(X(far),1.75,3.95,5.4,2,k2),win(X(d),.75,4.25,5.4,1,k1)]
                    else:
                        o=[door(X(d),k,TR,gl=True),win(X((d+pr)/2+(.2 if abs(pr)>abs(d) else -.2)*sg),1.05 if i!=0 else 1.0,1.62,2.5,2,k1)];up=[win(X((a+b)/2-.95),1.15,4.05,5.4,1,k2),win(X((a+b)/2+.95),1.15,4.05,5.4,1,k1)]
                    clad(f,L,FL-.06,Z2,lowc[0],o,lod,lowc[1]);clad(f,L,Z2,ze,upc[0],up,lod,upc[1])
                    if not lod and lowc!=upc:bx(f,0,L,0,.04,Z2-.09,Z2+.09,TR,'paint','lrb')
                side_(m,sv,a,b,V,fn) if sv>0 else side_(m,sv,a,b,-V,fn)
                if lod:continue
                tidy(m,d+sg*(.62 if i==0 else -.62),sv*V,sv,look,g)
                if i and (colors(i)!=colors(i-1)):m.box(sg*i*U-.07,sg*i*U+.07,*sorted((sv*V,sv*(V+.045))),FL-.06,ze,'paint',TR,'du'+('f' if sv>0 else 'b'))
                x=far if sv>0 else (d+sg*(-1.45 if i==0 else 1.45));t=R(sg,i,sv,7)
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
                w=sg*4.2;m.box(w-.04,w+.04,-V-1.45,-V-.004,FL-.03,2.1,'wood','#a98d68' if look else TR,'db')           # screen between the two patios
        if not lod:
            for u in ((sg*(E-.15),) if not wings else ())+((sg*2*U,) if n>4 else (sg*2*U,)):
                for sv in (1,-1):
                    if u!=sg*2*U or sv>0:spout(m,u,sv*V,sv,5.95)
    # ends and roof
    for s in (-1,1):
        O=[(-2.0,1.0,4.35,5.45),(2.0,1.0,4.35,5.45)]+([(-4.75,.9,1.2,2.5),(4.75,.9,1.2,2.5)] if not wings else [])
        def base(f,L):q(f,0,L,lo,FL-.06,0,CONC,'concrete')
        if not wings:face(m,*(((E,-V),(E,V)) if s>0 else ((-E,V),(-E,-V))),base)
        lowc,upc=colors(n-1)
        gablewall(m,lod,s*E,s,-V,V,0,9.28,upc[0],upc[1],seed+s,FL-.06 if not wings else Z2,O if not wings else [])
        if not lod and not wings:
            for t in (-1,1):corner(m,s*E,t*V,s,t,FL-.06,ze)
    gable(m,lod,-E-.35,E+.35,0,9.28,6.9,c[3],cut=(-V,V))

def wing(m,lod,c,look,seed,g,s,E=17.0):
    """Home on one floor at the end of a row."""
    e0,e1=sorted((s*E,s*25.55));v0,v1=-4.25,7.95;lo=-.8;R=lambda *a:hsh(*a,seed);cc,sl=((c[2],c[4]) if look in(0,3) else (c[0],'clapboard'));zt=3.02
    def front(f,L,X):
        q(f,0,L,lo,.24,0,CONC,'concrete');clad(f,L,.24,zt,cc,[door(X(s*18.4),0,DOORS[(seed+(s>0))%6],z0=.33),win(X(s*20.9),1.75,1.05,2.5,2,R(1,s)),win(X(s*23.7),1.3,1.05,2.5,2,R(2,s))],lod,sl)
    def back(f,L,X):
        q(f,0,L,lo,.24,0,CONC,'concrete');clad(f,L,.24,zt,cc,[door(X(s*20.6),0,TR,z0=.33,gl=True),win(X(s*18.6),1.2,1.2,2.5,2,R(3,s)),win(X(s*23.3),1.75,1.05,2.5,2,R(4,s))],lod,sl)
    side_(m,1,e0,e1,v1,front);side_(m,-1,e0,e1,v0,back)
    u=s*25.55
    def base(f,L):q(f,0,L,lo,.24,0,CONC,'concrete')
    face(m,*(((u,v0),(u,v1)) if s>0 else ((u,v1),(u,v0))),base);gablewall(m,lod,u,s,v0,v1,1.85,6.28,cc,sl,seed,.24,[(-2.9,.9,1.2,2.4),(6.6,.9,1.2,2.4)])
    i=s*E                                                                  # the bit of wall in front of the row, and the row's back corner
    zw=lambda v:6.28-.5*abs(v-1.82);T=.2
    def jog(f,L):
        a,b=(v1,6.05) if s>0 else (6.05,v1);q(f,0,L,lo,.24,0,CONC,'concrete');f.poly([(0,0,.24),(L,0,.24),(L,0,zw(b)-T),(0,0,zw(a)-T)],sl,cc)
    face(m,*(((i,6.05),(i,v1)) if s<0 else ((i,v1),(i,6.05))),jog)
    x=i-s*.05;p=[(x,6.05,zw(6.05)-T),(x,v1,zw(v1)-T),(x,v1,zw(8.67)-T),(x,8.67,zw(8.67)-T),(x,8.67,zw(8.67)),(x,6.05,zw(6.05))];m.poly(p if s<0 else p[::-1],'paint',TR)      # barge board there
    p=[(i,6.05,zw(6.05)),(i,8.67,zw(8.67)),(x,8.67,zw(8.67)),(x,6.05,zw(6.05))];m.poly(p[::-1] if s<0 else p,'paint',TR)
    p=[(i,v1,zw(8.67)-T),(i,8.67,zw(8.67)-T),(x,8.67,zw(8.67)-T),(x,v1,zw(8.67)-T)];m.poly(p if s<0 else p[::-1],'paint',TR)
    lc=(c[0],'clapboard') if look!=2 else (c[1],'clapboard')
    face(m,*(((i,-6.05),(i,v0)) if s>0 else ((i,v0),(i,-6.05))),lambda f,L:(q(f,0,L,lo,FL-.06,0,CONC,'concrete'),q(f,0,L,FL-.06,Z2,0,lc[0],lc[1])))
    r0,r1=sorted((s*(E-.35 if 0 else E),s*25.95));gable(m,lod,r0,r1,1.82,6.28,6.85,c[3],caps=(s<0,s>0),cut=(v0,v1))
    x0,x1=sorted((s*17.45,s*19.55));slab(m,x0,x1,v1,1,2.4,.31,g,step=False);b0,b1=sorted((s*19.9,s*21.3));slab(m,b0,b1,v0,-1,1.5,.31,g,step=False)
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
