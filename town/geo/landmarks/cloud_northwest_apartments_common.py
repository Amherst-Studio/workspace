"""The apartment blocks of 1968 in North Amherst, Puffton Village (not a landmark itself): one pavilion, three to a block.

MEASURED (scans of toa-4834, 4804, 4798; 87 to 96 % of roof points within 25 cm): every pavilion is 18.15 x 15.35 m at the roof edge,
 four apartments around the middle. Steep slopes 0.88, shallow 0.33, knee 3.02 m from the middle line; shed slope 0.19 (pinwheel 'P')
 or 0.11 (pavilion 'S' with one half under one broad roof). Only the height differs from pavilion to pavilion.
FOUND https://pufftonvillage.com/ : community map (outline of each block), pictures: grooved blue or white siding, wide white window trim,
 triple windows, dark doors, concrete steps with black rails, light metal roofs with seams and snow stops, condensers, sleeve air
 conditioners, meters. https://amherstwire.com/10843/campus/puffton-village-a-home-away-from-home : built in phases, finished 1972.
INFERRED: which side of an apartment has its door, the windows in the step walls between roofs, the fronts no picture shows.
MADE UP: how doors, curtains, air conditioners, bikes, and shrubs are spread. No fences, patios or fins: the pictures show
 open lawn up to the walls.
The laundry houses beside two blocks: footprint and roof MEASURED, labelled "laundry" on the community map; door and windows MADE UP.

A further block: ./run.sh py landmarks/cloud_northwest_apartments_common.py toa-XXXX prints angle and pavilions; copy a block file, put
them in and give the wall colour from a picture and a new seed.
A block file gives the angle of the outline, the wall colour, a seed and three pavilions (kind, quarter turns, x, y, knee height).
Frames: building = the record turned back by the angle; pavilion = u along the ridges, v across, turned by 90 degree steps in the building.
Quarters of a pavilion: (-u,+v) and (+u,-v) carry the steep gable, the other two a low shed; kind 'S' replaces the two +u quarters
by one roof that rises to a ridge in the middle.
"""
import os,sys,math,json,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mesh import Mesh
from cloud_common import uv,turned,q,bx,shade,slope,stair

NAME,IDS='cloud_northwest_apartments_common',[]      # so that building every file in this folder stays harmless

U,V=18.15,15.35;HU,HV=U/2,V/2;STEEP,SHALLOW,KNEE=.88,.33,3.02
SHED={'P':(3.62,.19),'S':(3.73,.11)}                  # (eave under the knee height, slope)
OV=.3;TH=.15                                           # eave overhang beyond the walls, thickness of the roof
TRIM='#e2e2db';CONC='#b4ad9c';ROOF='#cdd1d2';IRON='#26282a'
WALLS={'white':'#d3d4cd','blue':'#a9cad5'}
DOORS=('#4b342c','#4b342c','#56302b','#373b3e','#5a4132');GLASS=('#27333b','#31404a','#222c33','#3a4a54')
DRAPE=('#d8d2c2','#c6c1b8','#aab4bb','#b59e84','#8c979e','#9a6458','#687866','#e2ded4')

def hsh(*a):
    return (math.sin(sum((x+1.7)*k for x,k in zip(a,(12.9898,78.233,37.719,4.581))))*43758.5453)%1

# ------------------------------------------------------------ roof profiles (z along v)
def at(P,v):
    for (a,za),(b,zb) in zip(P,P[1:]):
        if a-1e-6<=v<=b+1e-6:return za+(zb-za)*(v-a)/(b-a)
    return P[0][1] if v<P[0][0] else P[-1][1]

def cells(kind,zk):
    """[(su, v0, v1, profile, what)]: su is the half in u; 'g' steep gable, 'h' shed, 's' shared half."""
    ze=zk-STEEP*(HV-KNEE);drop,c=SHED[kind];zs=zk-drop;out=[]
    for su in (-1,1):
        if kind=='S' and su>0:
            out.append((1,-HV,HV,[(-HV,ze),(-KNEE,zk),(0,zk+SHALLOW*KNEE),(KNEE,zk),(HV,ze)],'s'));continue
        for sv in (-1,1):
            if su*sv<0:P=[(0,zk-SHALLOW*KNEE),(KNEE,zk),(HV,ze)];w='g'
            else:P=[(0,zs+c*HV),(HV,zs)];w='h'
            if sv<0:P=[(-v,z) for v,z in P[::-1]]
            out.append((su,min(0,sv*HV),max(0,sv*HV),P,w))
    return out

def cuts(P,Q,v0,v1):
    """v where the profiles bend or cross between v0 and v1."""
    s=sorted({v0,v1,*[v for v,_ in P+Q if v0<v<v1]});o=list(s)
    for a,b in zip(s,s[1:]):
        d0,d1=at(P,a)-at(Q,a),at(P,b)-at(Q,b)
        if d0*d1<-1e-8:o.append(a+(b-a)*d0/(d0-d1))
    return sorted(o)

def under(C,u,v):
    """Roof height of the pavilion at (u,v)."""
    for su,v0,v1,P,_ in C:
        if u*su>=0 and v0-1e-6<=v<=v1+1e-6:return at(P,v)

# ------------------------------------------------------------ roof
def roof(m,C,lod):
    for su,v0,v1,P,w in C:
        # neighbour across u=0, neighbour across v=0
        across=[c for c in C if c[0]==-su and c[1]<v1-.01 and c[2]>v0+.01]
        other=next((c for c in C if c is not None and c[0]==su and c[3] is not P),None)
        S=cuts(P,across[0][3] if across else P,v0,v1)
        for c in across[1:]:S=sorted(set(S+cuts(P,c[3],max(v0,c[1]),min(v1,c[2]))))
        for a,b in zip(S,S[1:]):
            if b-a<.02:continue
            za,zb=at(P,a),at(P,b);mid=(a+b)/2
            nb=next((c for c in across if c[1]-1e-6<=mid<=c[2]+1e-6),None)
            high=nb is not None and at(P,mid)>at(nb[3],mid)+.05
            x0,x1=(-HU,.22 if high else 0.) if su<0 else (-.22 if high else 0.,HU)
            aa,bb,za_,zb_=a,b,za,zb
            if other is not None and w!='s':                     # over the lower roof across the middle line
                if abs(a)<1e-6 and za>at(other[3],0)+.05:aa=-.22;za_=za-.22*(zb-za)/(b-a)
                if abs(b)<1e-6 and zb>at(other[3],0)+.05:bb=.22;zb_=zb+.22*(zb-za)/(b-a)
            top=[(x0,aa,za_),(x1,aa,za_),(x1,bb,zb_),(x0,bb,zb_)]
            m.poly(top,'roof_seam',ROOF)
            if lod:continue
            m.poly([(x,y,z-TH) for x,y,z in top[::-1]],'paint',shade(TRIM,.86))
            # edge boards: the outer ends in u, the step over the lower roof, and the eaves
            for x,inner in ((x0,su>0),(x1,su<0)):
                if inner and not high:continue
                Q=[(x,aa,za_-TH),(x,bb,zb_-TH),(x,bb,zb_),(x,aa,za_)]
                m.poly(Q if x==x1 else Q[::-1],'paint',TRIM)
            for y,z in ((aa,za_),(bb,zb_)):
                if abs(abs(y)-HV)<1e-6 or (abs(abs(y)-.22)<1e-6):
                    Q=[(x0,y,z-TH),(x1,y,z-TH),(x1,y,z),(x0,y,z)]
                    m.poly(Q if y==aa else Q[::-1],'paint',TRIM)
        if lod:continue
        for v,z in P[1:-1]:                                      # ridge and knee caps
            if z>at(P,v-.1)+.001 or z>at(P,v+.1)+.001:
                x0,x1=(-HU,0) if su<0 else (0,HU);m.box(x0,x1,v-.07,v+.07,z-.02,z+.045,'metal',shade(ROOF,.86),'d')

# ------------------------------------------------------------ walls
def sheet(f,L,br,bot,top,ops,color,slot):
    """Wall from the line bot(x) to the line top(x), with holes for the openings."""
    X=sorted({0.,L,*[x for x in br if 0<x<L],*[o[k] for o in ops for k in ('x0','x1')]})
    for a,b in zip(X,X[1:]):
        if b-a<.003:continue
        zl=[bot(a+1e-5),bot(b-1e-5)];hi=[top(a+1e-5),top(b-1e-5)]
        for o in sorted((o for o in ops if o['x0']<a+.002 and o['x1']>b-.002),key=lambda o:o['z0'])+[None]:
            zh=[o['z0']]*2 if o else hi
            d0,d1=zh[0]-zl[0],zh[1]-zl[1]
            if max(d0,d1)>.004:
                Q=[(a,0,zl[0]),(b,0,zl[1])]
                if d1>.004:Q.append((b,0,max(zh[1],zl[1])))
                if d0>.004:Q.append((a,0,max(zh[0],zl[0])))
                if len(Q)>2:f.poly(Q,slot,color)
            if o:zl=[o['z1']]*2

def window(f,o,sd):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];d=.09;n=o.get('n',1);r=hsh(x0,z0,sd);rv=shade(TRIM,.85)
    f.poly([(x0,d,z1),(x1,d,z1),(x1,0,z1),(x0,0,z1)],'paint',rv);f.poly([(x0,0,z0),(x1,0,z0),(x1,d,z0),(x0,d,z0)],'paint',rv)
    f.poly([(x0,d,z0),(x0,d,z1),(x0,0,z1),(x0,0,z0)],'paint',rv);f.poly([(x1,0,z0),(x1,0,z1),(x1,d,z1),(x1,d,z0)],'paint',rv)
    q(f,x0,x1,z0,z1,-d,GLASS[int(hsh(z0,x0,sd)*4)],'glass')
    c=DRAPE[int(hsh(sd,x0*3,z0)*len(DRAPE))]
    if r<.4:q(f,x0+.04,x1-.04,z1-(z1-z0)*(.18+.6*hsh(x1,z1,sd)),z1-.03,-d+.012,'#d6d4ca','paint')          # blind
    elif r<.66:
        e=(x1-x0)/n*(.14+.16*hsh(x1,z0,sd));q(f,x0+.04,x0+e,z0+.04,z1-.04,-d+.012,c,'paint');q(f,x1-e,x1-.04,z0+.04,z1-.04,-d+.012,c,'paint')
    for i in range(1,n):q(f,x0+(x1-x0)*i/n-.055,x0+(x1-x0)*i/n+.055,z0,z1,-d+.06,TRIM,'paint')
    q(f,x0,x1,(z0+z1)/2-.025,(z0+z1)/2+.025,-d+.026,TRIM,'paint')                                        # the sashes meet
    t=.09
    for a,b,u,v in ((x0-t,x0,z0-t,z1+t),(x1,x1+t,z0-t,z1+t),(x0,x1,z1,z1+t),(x0,x1,z0-t,z0)):q(f,a,b,u,v,.022,TRIM,'paint')
    bx(f,x0-t,x1+t,0,.06,z0-t-.04,z0-t,TRIM,'paint','b')

def door(f,o,sd):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];d=.1;c=o['color'];rv=shade(TRIM,.83)
    f.poly([(x0,d,z1),(x1,d,z1),(x1,0,z1),(x0,0,z1)],'paint',rv);f.poly([(x0,0,z0),(x1,0,z0),(x1,d,z0),(x0,d,z0)],'concrete',CONC)
    f.poly([(x0,d,z0),(x0,d,z1),(x0,0,z1),(x0,0,z0)],'paint',rv);f.poly([(x1,0,z0),(x1,0,z1),(x1,d,z1),(x1,d,z0)],'paint',rv)
    q(f,x0,x1,z0,z1,-d,c,'paint')
    if hsh(x0,sd,3)<.65:                                                                                  # storm door
        q(f,x0+.1,x1-.1,z0+1.02,z1-.12,-d+.014,GLASS[1],'glass');q(f,x0+.1,x1-.1,z0+.14,z0+.9,-d+.014,shade(c,.8),'paint')
        q(f,x0,x1,z0+.94,z0+.98,-d+.022,shade(c,1.3),'paint')
    else:
        for a in (x0+.14,(x0+x1)/2+.04):
            for u,v in ((.2,.8),(1.0,1.5),(1.66,1.9)):q(f,a,a+(x1-x0)/2-.18,z0+u,z0+v,-d+.014,shade(c,.82),'paint')
    bx(f,x1-.13,x1-.08,-d,-d+.07,z0+.98,z0+1.1,'#b8b9b4','metal','b')
    t=.09
    for a,b,u,v in ((x0-t,x0,z0,z1+t),(x1,x1+t,z0,z1+t),(x0,x1,z1,z1+t)):q(f,a,b,u,v,.022,TRIM,'paint')

def sleeve_ac(f,x,z):
    """Air conditioner through the wall, under a window."""
    bx(f,x-.33,x+.33,0,.09,z,z+.42,'#8d918f','metal','b');q(f,x-.28,x+.28,z+.05,z+.3,.093,'#34383a','metal')
    for i in range(3):q(f,x-.28,x+.28,z+.08+i*.07,z+.1+i*.07,.096,'#9ba09e','metal')

def condenser(f,x,d,gz):
    bx(f,x-.45,x+.45,d-.45,d+.45,gz-.3,gz+.08,CONC,'concrete','d');bx(f,x-.36,x+.36,d-.36,d+.36,gz+.08,gz+.82,'#787d7c','metal','d')
    for i in range(6):q(f,x-.32,x+.32,gz+.16+i*.1,gz+.2+i*.1,d+.364,'#34383a','metal')
    f.tube((x,-d,gz+.82),(x,-d,gz+.85),.27,n=8,slot='metal',color='#2e3234')
    f.tube((x+.3,-d+.36,gz+.35),(x+.3,-.02,gz+.75),.022,n=4,slot='metal',color=IRON,caps=False)

def meters(f,x,gz):
    bx(f,x-.16,x+.16,0,.08,gz+.5,gz+1.95,'#6d716f','metal','b')
    for i in range(4):
        z=gz+.72+i*.34
        f.tube((x,-.08,z),(x,-.19,z),.13,n=8,slot='metal',color='#9ea3a2');f.tube((x,-.19,z),(x,-.21,z),.08,n=8,slot='glass',color='#c9d2d4')
    bx(f,x-.62,x-.26,0,.12,gz+.75,gz+1.3,'#777b78','metal','b');bx(f,x-.47,x-.42,0,.05,gz-.3,gz+.75,'#777b78','metal','b')

def ball():
    """An icosahedron cut once: 80 faces, corners on the unit sphere."""
    f=(1+5**.5)/2
    V=[(-1,f,0),(1,f,0),(-1,-f,0),(1,-f,0),(0,-1,f),(0,1,f),(0,-1,-f),(0,1,-f),(f,0,-1),(f,0,1),(-f,0,-1),(-f,0,1)]
    unit=lambda v:tuple(c/math.hypot(*v) for c in v);V=[unit(v) for v in V];F=[]
    for a,b,c in ((0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)):
        A,B,C=V[a],V[b],V[c];ab,bc,ca=(unit([p+q_ for p,q_ in zip(x,y)]) for x,y in ((A,B),(B,C),(C,A)))
        F+=[(A,ab,ca),(B,bc,ab),(C,ca,bc),(ab,bc,ca)]
    return F
BALL=ball()

def shrub(m,x,y,z,r,c):
    """A lumpy, smooth shaded bush, a little wider than tall, with small leaves standing out of it (about 220 triangles)."""
    def at_(d,k=1.):
        key=[round(t,3) for t in d];R=r*k*(.86+.3*hsh(key[0]+x,key[1]+y,key[2]))
        return (x+d[0]*R*1.1,y+d[1]*R*.95,z+r*.62+d[2]*R*.95)
    for t in BALL:m.poly([at_(d) for d in t],'stucco',c,True)
    for i in range(46):
        h=1-1.55*(i+.5)/46;t=i*2.39996+6*hsh(x,y);w=math.sqrt(1-h*h);d=(w*math.cos(t),w*math.sin(t),h)
        o=at_(d,.98);tip=at_(d,1.13+.06*hsh(i,x,y));e=(-math.sin(t),math.cos(t),0);g=(-h*math.cos(t),-h*math.sin(t),w);k=r*(.2+.09*hsh(y,i,x))
        P=[tuple(o[j]+e[j]*k for j in range(3)),tuple(o[j]+g[j]*k for j in range(3)),tuple(o[j]-e[j]*k-g[j]*k*.6 for j in range(3))]
        col=shade(c,.92+.42*hsh(i,y,x))
        for u,v in ((P[0],P[1]),(P[1],P[2]),(P[2],P[0])):m.poly([u,v,tip],'wood',col)

def bike(f,x,d,z,c):
    for u in (-.5,.5):
        P=[(x+u+.3*math.cos(t*math.pi/5),-d,z+.31+.3*math.sin(t*math.pi/5)) for t in range(10)]
        for a,b in zip(P,P[1:]+P[:1]):f.tube(a,b,.022,n=3,slot='metal',color='#2b2d2e',caps=False)
    for a,b in (((-.5,.31),(-.2,.74)),((-.2,.72),(.4,.76)),((.38,.9),(.5,.31)),((-.05,.3),(.4,.72)),((-.05,.3),(-.22,.86)),((-.5,.31),(-.05,.3))):
        f.tube((x+a[0],-d,z+a[1]),(x+b[0],-d,z+b[1]),.022,n=3,slot='metal',color=c,caps=False)

# ------------------------------------------------------------ one pavilion, in its own frame
def pavilion(m,P,lod,k,env):
    kind,zk=P['kind'],P['zk'];C=cells(kind,zk);g=env['g'];wall=env['wall'];sd=env['seed']*7+k;floor=env['floor'][k]
    roof(m,C,lod)
    # ------ outer walls: (p0, p1, half su, sign of v or 0, which side)
    a,b=HU-OV,HV-OV;runs=[]
    for su,v0,v1,Pr,w in C:
        lo,hi=max(v0,-b),min(v1,b)
        x0,x1=(-a,0) if su<0 else (0,a)
        if v1>.01:runs.append(((x1,b),(x0,b),su,1,Pr,w,'eave'))
        if v0<-.01:runs.append(((x0,-b),(x1,-b),su,-1,Pr,w,'eave'))
        if su<0:runs.append(((-a,hi),(-a,lo),su,(v0+v1)/2,Pr,w,'end'))
        else:runs.append(((a,lo),(a,hi),su,(v0+v1)/2,Pr,w,'end'))
    for p0,p1,su,sv,Pr,w,face_ in runs:
        L=math.dist(p0,p1);uid=int(su>0)*2+int(sv>0)                        # the apartment this wall belongs to
        dx,dy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L;out=(dy,-dx)
        uvx=lambda x:(p0[0]+dx*x,p0[1]+dy*x)
        hidden=lambda x,d=.5:env['inside'](k,(uvx(x)[0]+out[0]*d,uvx(x)[1]+out[1]*d))
        gr=lambda x:g(k,(uvx(x)[0]+out[0]*.3,uvx(x)[1]+out[1]*.3))
        if face_=='eave':
            top=lambda x,z=at(Pr,sv*b)-TH:z;br=[]
        else:
            top=lambda x,Pr=Pr:at(Pr,uvx(x)[1])-TH
            br=[(v-p0[1])/dy for v,_ in Pr]
        zt=lambda x0,x1:min(top(x0),top(x1),*[top(t) for t in br if x0<t<x1])
        ops=[];extra=[]
        def add(x,wd,z0,h,fn=window,**kw):
            if x-wd/2<.22 or x+wd/2>L-.22:return None
            if z0+h>zt(x-wd/2-.1,x+wd/2+.1)-.14:return None
            if any(hidden(t) for t in (x-wd/2,x,x+wd/2)):return None
            if any(x-wd/2-.22<o['x1'] and x+wd/2+.22>o['x0'] and z0-.2<o['z1'] and z0+h+.2>o['z0'] for o in ops):return None
            o=dict(x0=x-wd/2,x1=x+wd/2,z0=z0,z1=z0+h,fn=fn,**kw);ops.append(o);return o
        if face_=='eave':
            # from the outer corner inwards: three windows together, the door, one window; the neighbour is the mirror image
            X=lambda s:L-s if (p0[0]*su)<(p1[0]*su) else s
            flip=hsh(sd,uid,1)<.22
            tri,dr,one=(6.2,4.25,1.9) if flip else (2.05,4.45,6.6)
            add(X(tri),2.3,floor+.78,1.38,n=3,tri=True)
            dcol=DOORS[int(hsh(sd,uid,5)*len(DOORS))]
            entry=add(X(dr),.95,floor,2.1,door,color=dcol)
            add(X(one),.78,floor+.72,1.44)
            if entry:extra.append(('entry',(entry['x0']+entry['x1'])/2,dcol,1 if X(1)>X(0) else -1))
        else:
            wid=L
            if w=='s':                                             # the broad gable end of two apartments
                for s,sgn in ((1.5,1),(3.9,1)):
                    for x in (s,L-s):add(x,.8,floor+.62,1.5,id=s)
                for x in (L/2-.62,L/2+.62):
                    add(x,.72,floor+.15,2.05);add(x,.72,floor+2.85,1.55)
                for x in (L/2-2.6,L/2+2.6):add(x,.85,floor+3.0,1.0)
            elif w=='g':
                for f_ in (.2,.47,.76):add(L*f_,.74,floor+.6,1.5)
                for f_ in (.38,.64):
                    for h in (1.5,1.1,.75):
                        if add(L*f_,.74,floor+2.85,h):break
            else:
                for f_ in (.24,.55,.82):add(L*f_,.74,floor+.6,1.5 if f_!=.55 else 1.25)
        br_=br+[L]
        sheet(m_:=Mesh(),L,br_,lambda x:floor,lambda x:max(floor,top(x)),ops,wall,'board_batten')
        sheet(m_,L,br_,lambda x:env['base'],lambda x:floor,[],CONC,'concrete')
        if lod:
            for o in ops:q(m_,o['x0'],o['x1'],o['z0'],o['z1'],.02,o.get('color') or GLASS[1],'paint' if 'color' in o else 'glass')
        else:
            for o in ops:o['fn'](m_,o,sd)
            # corner boards at the outer corners
            for x,c_ in ((0,p0),(L,p1)):
                if abs(abs(c_[0])-a)<.01 and abs(abs(c_[1])-b)<.01 or abs(c_[0])<.01:
                    s0,s1=(x,x+.1) if x==0 else (x-.1,x)
                    q(m_,s0,s1,floor,top((s0+s1)/2)-.01,.02,TRIM,'paint')
            # what hangs on the wall
            gz=gr(L/2)
            for o in ops:
                if o['fn'] is window and o.get('tri') is None and o['z0']<floor+1 and floor-gr(o['x0'])<.6 and hsh(o['x0'],sd,uid,11)<(.4 if face_=='end' else .12) and o['z0']-.5>floor-.05:
                    sleeve_ac(m_,(o['x0']+o['x1'])/2,o['z0']-.55)
            for kind_,x,dcol,dirn in [e for e in extra]:
                z=floor;gz_=gr(x);r=hsh(sd,uid,7)
                bx(m_,x-.68,x+.68,0,.42,gz_-.4,z-.012,CONC,'concrete','bd');stair(m_,x,1.36,z-.012,gz_+.02,.42,False,CONC)
                n=max(1,math.ceil((z-gz_-.03)/.17));D=.42+n*.3
                for xr in (x-.64,x+.64):
                    if hsh(sd,uid,13)<.8:
                        m_.tube((xr,-.08,z+.9),(xr,-.4,z+.9),.022,n=4,slot='metal',color=IRON,caps=False);m_.tube((xr,-.4,z+.9),(xr,-D+.12,gz_+1.0),.022,n=4,slot='metal',color=IRON,caps=False)
                        for dd,zz in ((.1,z),(.4,z),(D-.12,gz_+.1)):m_.tube((xr,-dd,zz-.1),(xr,-dd,zz+.9 if dd<.5 else zz+.9),.018,n=4,slot='metal',color=IRON,caps=False)
                sx=x+dirn*.78                                              # lamp, mail box and bell beside the door
                bx(m_,sx-.06,sx+.06,0,.11,z+1.68,z+1.92,IRON,'metal','b');q(m_,sx-.045,sx+.045,z+1.71,z+1.86,.113,'#e6d9a8','lit_glass')
                bx(m_,sx-.13,sx+.11,0,.09,z+1.12,z+1.42,'#2d2f31' if r<.7 else '#8a8d8c','metal','b')
                if r<.33:bx(m_,x-.4,x+.4,.06,.38,z-.012,z+.004,['#5b4a3a','#3f4a3e','#4a4446'][int(r*9)%3],'wood','bd')
                elif r<.5:
                    at_=[gr(x+dirn*1.7+w_) for w_ in (-.5,.5)]
                    if min(at_)>-.09 and .9<x+dirn*1.7<L-.9:bike(m_,x+dirn*1.7,.3,max(at_),['#7a2f2a','#2e4a6b','#3b4a38','#b0852f'][int(r*97)%4])
                elif r<.66:
                    px=x-dirn*.5;m_.tube((px,-.2,z-.012),(px,-.2,z+.22),.09,.12,n=6,slot='stone',color='#9a5a40');m_.tube((px,-.2,z+.22),(px,-.2,z+.45),.15,.03,n=6,slot='wood',color='#4d6038')
                if hsh(sd,uid,17)<.4 and not .33<=r<.5:                                        # a clipped shrub between the doors
                    px=x+dirn*2.05
                    if .7<px<L-.7 and not hidden(px,1):
                        shrub(m_,px,-.62,gr(px),.3+.13*hsh(sd,uid,19),['#4d6638','#5a7340','#466035'][int(hsh(sd,uid,23)*3)])
                # snow stops on the roof above the door
                for i,(du,dv) in enumerate(((-.5,.55),(0,.55),(.5,.55),(-.25,.85),(.25,.85))):
                    zz=at(Pr,sv*(HV-dv));m_.box(x+du-.035,x+du+.035,dv-OV-.025,dv-OV+.025,zz-.01,zz+.05,'metal','#8a9093','d')
            if face_=='end':
                if hsh(sd,uid,29)<.8:
                    x=L*(.2+.55*hsh(sd,uid,31))
                    if not hidden(x,1.2):
                        for j in range(1+int(hsh(sd,uid,37)<.45)):condenser(m_,x+j*.95,.6,gr(x+j*.95))
                if w!='g' or su<0:
                    x=L-.55 if su>0 else .9
                    if not hidden(x,.8) and not any(o['x0']-.75<x<o['x1']+.3 and o['z0']<floor+2 for o in ops):meters(m_,x,gr(x))
                if L>6:bx(m_,L*.35,L*.35+.34,0,.05,floor+.04,floor+.24,'#56595b','metal','b')     # crawl space vent
            elif abs(p1[0]-p0[0])>6:
                x=.14 if (p0[0]*su)>(p1[0]*su) else L-.14                        # downpipe at the outer corner
                if not hidden(x):
                    m_.tube((x,-.07,gr(x)+.12),(x,-.07,top(x)-.02),.038,n=6,slot='paint',color=TRIM,caps=False)
                    m_.tube((x,-.07,gr(x)+.12),(x,-.34,gr(x)+.06),.038,n=6,slot='paint',color=TRIM)
        m.add(m_,at=(p0[0],p0[1],0),yaw=math.atan2(dy,dx))
    # ------ walls between roofs of different height
    def step(p0,p1,prof_lo,prof_hi,n_win,uid):
        L=math.dist(p0,p1)
        if L<.05:return
        f=Mesh();lo=lambda x:prof_lo(x)-.02;hi=lambda x:prof_hi(x)-TH
        br=[x for x in n_win[0]];ops=[]
        for x,wd,h in n_win[1]:
            base=max(lo(x-wd/2-.1),lo(x+wd/2+.1))+.28
            if x-wd/2>.2 and x+wd/2<L-.2:
                h=min(h,min(hi(x-wd/2-.1),hi(x+wd/2+.1))-base-.2)
                if h>.45:ops.append(dict(x0=x-wd/2,x1=x+wd/2,z0=base,z1=base+h))
        sheet(f,L,br+[L],lo,lambda x:max(lo(x),hi(x)),ops,wall,'board_batten')
        for o in ops:
            if lod:q(f,o['x0'],o['x1'],o['z0'],o['z1'],.02,GLASS[1],'glass')
            else:window(f,o,sd+uid)
        m.add(f,at=(p0[0],p0[1],0),yaw=math.atan2(p1[1]-p0[1],p1[0]-p0[0]))
    left=[c for c in C if c[0]<0];right=[c for c in C if c[0]>0]
    for l in left:                                                          # along u=0
        for r in right:
            v0,v1=max(l[1],r[1],-b),min(l[2],r[2],b)
            if v1-v0<.05:continue
            S=cuts(l[3],r[3],v0,v1)
            groups=[]
            for s0,s1 in zip(S,S[1:]):
                if s1-s0<.02:continue
                sign=1 if at(l[3],(s0+s1)/2)>at(r[3],(s0+s1)/2) else -1
                if groups and groups[-1][2]==sign:groups[-1][1]=s1
                else:groups.append([s0,s1,sign])
            for s0,s1,sign in groups:
                hiP,loP=(l[3],r[3]) if sign>0 else (r[3],l[3]);L=s1-s0
                if max(at(hiP,v)-at(loP,v) for v in (s0,(s0+s1)/2,s1))<.2:continue
                # seen from +u when the left side is higher
                P0,P1,vx=((0,s0),(0,s1),lambda x,s0=s0:s0+x) if sign>0 else ((0,s1),(0,s0),lambda x,s1=s1:s1-x)
                brk=[abs(v-P0[1]) for v,_ in l[3]+r[3] if s0<v<s1]
                lo_=lambda x,loP=loP,vx=vx:at(loP,vx(x));hi_=lambda x,hiP=hiP,vx=vx:at(hiP,vx(x))
                diff=[(hi_(x)-lo_(x),x) for x in (L*.3,L*.5,L*.7)]
                wins=[(x,.72,1.3) for x in (L*.3,L*.62)]
                step(P0,P1,lo_,hi_,(brk,wins),int(sign>0)*2+int(s0>=-.01))
    for su in (-1,1):                                                       # along v=0
        pair=[c for c in C if c[0]==su and c[4]!='s']
        if len(pair)<2:continue
        s_,n_=sorted(pair,key=lambda c:c[1]);zs_,zn=at(s_[3],0),at(n_[3],0)
        x0,x1=(-a,0) if su<0 else (0,a)
        if abs(zs_-zn)<.2:continue
        if zs_>zn:P0,P1=(x1,0),(x0,0)                                        # seen from +v
        else:P0,P1=(x0,0),(x1,0)
        L=x1-x0
        step(P0,P1,lambda x,z=min(zs_,zn):z,lambda x,z=max(zs_,zn):z,([],[(L*.27,1.05,.85),(L*.7,.72,.85)]),5+su)
    # ------ roof things
    if not lod:
        for su,v0,v1,Pr,w in C:
            if w=='h':continue
            u=su*(1.6+4.5*hsh(sd,su,v0+53));v=(v0+v1)/2 if w!='s' else .9
            v=math.copysign(2.4 if w=='g' else .9,v);z=at(Pr,v)
            m.tube((u,v,z-.08),(u,v,z+.42),.055,n=6,slot='metal',color='#54585a');m.tube((u,v,z+.42),(u,v,z+.47),.09,n=6,slot='metal',color='#7c8183')

# ------------------------------------------------------------ one block
def ground_rows(i):
    """Ground along each edge of the record's ring, from scan/ground-northwest-apartments.txt."""
    out={};on=False
    for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','scan','ground-northwest-apartments.txt')):
        if l.startswith('## '):on=l.split()[1]==i
        elif on and l.startswith('edge '):out[int(l.split()[1])]=[float(x) for x in l.split(':')[1].split()]
    return out

def laundry(f,S,lod,g,wall,sd):
    """The small house beside a block. S = (x, y, heading in degrees, length, width, eave at the near end, eave at the
    high end, side of the door +1 or -1). Its roof rises along its length and drops short at the far end."""
    ox,oy,head,L,W,za,zb,side=S;a=math.radians(head);c,s_=math.cos(a),math.sin(a);w=W/2;ur=L-1.2;ze=3.2
    at_=lambda u,v:(ox+u*c-v*s_,oy+u*s_+v*c)
    P=[(-.2,za-.05),(ur,zb),(L+.2,ze)]
    z=lambda u:at(P,u)
    gs=[g(*at_(u,v)) for u in (0,L/3,2*L/3,L) for v in (-w,w)];floor=max(gs)+.15;base=max(-1.45,min(-.65,min(gs)-.3))
    m=Mesh();V=lambda u,v,h:(u,v,h)
    for (u0,z0),(u1,z1) in zip(P,P[1:]):
        o=w+.2;top=[V(u0,-o,z0),V(u1,-o,z1),V(u1,o,z1),V(u0,o,z0)]
        m.poly(top,'roof_seam',ROOF)
        if lod:continue
        m.poly([(x,y,h-TH) for x,y,h in top[::-1]],'paint',shade(TRIM,.86))
        m.poly([(u0,-o,z0-TH),(u1,-o,z1-TH),(u1,-o,z1),(u0,-o,z0)],'paint',TRIM)
        m.poly([(u1,o,z1-TH),(u0,o,z0-TH),(u0,o,z0),(u1,o,z1)],'paint',TRIM)
    if not lod:
        for u,h,sg in ((P[0][0],P[0][1],-1),(P[-1][0],P[-1][1],1)):
            Q=[(u,-w-.2,h-TH),(u,w+.2,h-TH),(u,w+.2,h),(u,-w-.2,h)];m.poly(Q if sg>0 else Q[::-1],'paint',TRIM)
        for u,v in ((1.6,.4),(3.1,.4)):m.tube((u,v,z(u)-.05),(u,v,z(u)+.5),.11,n=8,slot='metal',color='#8a9093')
    for p0,p1,face_ in (((0,-w),(L,-w),-1),((L,-w),(L,w),0),((L,w),(0,w),1),((0,w),(0,-w),0)):
        Ln=math.dist(p0,p1);dx,dy=(p1[0]-p0[0])/Ln,(p1[1]-p0[1])/Ln
        top=lambda x,p0=p0,dx=dx:z(p0[0]+dx*x)-TH
        br=[(ur-p0[0])/dx] if abs(dx)>.5 else []
        ops=[]
        if face_==side:
            X=lambda u,p0=p0,dx=dx:(u-p0[0])/dx
            ops.append(dict(x0=X(L*.3)-.48,x1=X(L*.3)+.48,z0=floor,z1=floor+2.05,fn=door,color=DOORS[0]))
            for u in (L*.58,L*.8):ops.append(dict(x0=X(u)-.4,x1=X(u)+.4,z0=floor+.95,z1=floor+1.95,fn=window))
        elif face_==0 and p0[0]>0:ops.append(dict(x0=Ln/2-.4,x1=Ln/2+.4,z0=floor+.95,z1=floor+1.95,fn=window))
        ops=[o for o in ops if o['z1']<min(top(o['x0']-.1),top(o['x1']+.1))-.1]
        f_=Mesh()
        sheet(f_,Ln,br+[Ln],lambda x:floor,top,ops,wall,'board_batten');sheet(f_,Ln,[Ln],lambda x:base,lambda x:floor,[],CONC,'concrete')
        for o in ops:
            if lod:q(f_,o['x0'],o['x1'],o['z0'],o['z1'],.02,o.get('color') or GLASS[1],'paint' if 'color' in o else 'glass')
            else:o['fn'](f_,o,sd)
        if not lod:
            for x0_ in (0,Ln-.1):q(f_,x0_,x0_+.1,floor,top(x0_+.05)-.01,.02,TRIM,'paint')
            if face_==side:
                o=ops[0];gz=g(*at_(L*.3,side*(w+.3)));cx=(o['x0']+o['x1'])/2
                bx(f_,cx-.68,cx+.68,0,.8,gz-.3,floor-.012,CONC,'concrete','bd')
        m.add(f_,at=(p0[0],p0[1],0),yaw=math.atan2(dy,dx))
    f.add(m,at=(ox,oy,0),yaw=a)

def block(B):
    """B: id, angle, wall ('white' or 'blue'), seed, pavs [(kind, quarter turns, x, y, knee height)], shed (see laundry)
    where one stands inside the record's outline -> build()."""
    rows=ground_rows(B['id'])
    P=[dict(kind=k,turn=t,at=(x,y),zk=z+.003*i) for i,(k,t,x,y,z) in enumerate(B['pavs'])]
    R=[((1,0),(0,1),(-1,0),(0,-1))[p['turn']%4] for p in P]
    def to_block(k,p):c,s=R[k];x,y=P[k]['at'];return (x+p[0]*c-p[1]*s,y+p[0]*s+p[1]*c)
    def to_pav(k,p):c,s=R[k];x,y=p[0]-P[k]['at'][0],p[1]-P[k]['at'][1];return (x*c+y*s,-x*s+y*c)
    def inside(k,p):
        """Is the point (pavilion k's frame) within another pavilion?"""
        w=to_block(k,p)
        if B.get('shed'):
            ox,oy,head,L,W=B['shed'][:5];c,s_=math.cos(math.radians(head)),math.sin(math.radians(head));x,y=w[0]-ox,w[1]-oy
            if -.3<x*c+y*s_<L+.3 and abs(-x*s_+y*c)<W/2+.3:return True
        for j in range(len(P)):
            if j!=k:
                u,v=to_pav(j,w)
                if abs(u)<HU-OV+.05 and abs(v)<HV-OV+.05:return True
        return False
    def draw(f,b,lod,pieces):
        g=slope(uv(b['ring'],B['angle']),rows)
        gk=lambda k,p:g(*to_block(k,p))
        ring_=[(x,y) for x in (-HU,-HU/2,0,HU/2,HU) for y in (-HV,-HV/2,0,HV/2,HV) if abs(x)==HU or abs(y)==HV]
        floor=[max(gk(k,p_) for p_ in ring_)+.3 for k in range(len(P))]
        base=max(-1.45,min(-.65,min(gk(k,p_) for k in range(len(P)) for p_ in ring_)-.3))
        env=dict(g=gk,inside=inside,wall=WALLS[B['wall']],seed=B['seed'],floor=floor,base=base)
        for k,p in enumerate(P):
            m=Mesh();pavilion(m,p,lod,k,env)
            f.add(m,at=(p['at'][0],p['at'][1],0),yaw=math.pi/2*p['turn'])
        if B.get('shed'):laundry(f,B['shed'],lod,g,env['wall'],env['seed']*7+5)
    draw.angle=B['angle'];return turned(draw)

# ------------------------------------------------------------ measuring a further block
def measure(i):
    """Fit the family to scan/<i>.npz -> (angle, [(kind, turn, x, y, knee height)], share of roof points within 25 cm for each).
    ./run.sh py landmarks/cloud_northwest_apartments_common.py toa-4910 toa-4869 ...  prints them."""
    import numpy as np
    from scipy.optimize import least_squares
    from shapely.geometry import Polygon,box
    here=os.path.dirname(os.path.abspath(__file__))
    ring=next(b for b in json.load(open(here+'/../records/buildings.json')) if b['id']==i)['ring']
    p=np.load(f'{here}/../scan/{i}.npz')['p']/100.
    E=[(b[0]-a[0],b[1]-a[1]) for a,b in zip(ring,ring[1:]+ring[:1])]
    A=math.degrees(np.angle(sum(math.hypot(*e)**2*np.exp(4j*math.atan2(e[1],e[0])) for e in E))/4)     # edges mod 90 degrees
    R=uv(ring,A);left=Polygon(R).buffer(0);q=np.array(uv(p[:,:2],A));z=p[:,2]
    out=[];share=[]
    for n in range(3):                                                  # the rectangle that covers most of what is left
        best=None
        for x,y in R:
            for w,h in ((U,V),(V,U)):
                for sx in (-1,1):
                    for sy in (-1,1):
                        c=(x+sx*w/2,y+sy*h/2);r=box(c[0]-w/2,c[1]-h/2,c[0]+w/2,c[1]+h/2)
                        s=r.intersection(left).area-.5*r.difference(Polygon(R).buffer(.3)).area
                        if best is None or s>best[0]:best=(s,c,w,h,r)
        _,c,w,h,r=best;left=left.difference(r.buffer(.3))
        d=q-c;sel=(np.abs(d[:,0])<w/2)&(np.abs(d[:,1])<h/2)&(z>2.3)
        idx=np.where(sel)[0];idx=idx[np.random.default_rng(1).permutation(len(idx))[:3000]]
        fits=[]
        for turn in ((0,1,2,3)):
            if (turn%2==0)!=(w>h):continue
            ck,sk=((1,0),(0,1),(-1,0),(0,-1))[turn]
            u=d[idx,0]*ck+d[idx,1]*sk;v=-d[idx,0]*sk+d[idx,1]*ck
            for kind in ('P','S'):
                if kind=='P' and turn>1:continue                          # 'P' looks the same turned half round
                def res(x):
                    C=cells(kind,x[0]);a=u-x[1];b=v-x[2];m=np.zeros_like(a)
                    for su,v0,v1,P,_ in C:
                        k=(a*su>=0)&(b>=v0-(9 if v0<0 and v0<=-HV else 0))&(b<=v1+(9 if v1>=HV else 0))
                        m[k]=np.interp(b[k],[s for s,_ in P],[t for _,t in P])
                    return m-z[idx]
                sol=least_squares(res,[6.8,0,0],bounds=([5.8,-.8,-.8],[8.0,.8,.8]),loss='cauchy',f_scale=.15)
                fits.append((sol.cost,kind,turn,sol.x,float(np.mean(np.abs(res(sol.x))<.25))))
        _,kind,turn,x,in25=min(fits,key=lambda f:f[0])
        ck,sk=((1,0),(0,1),(-1,0),(0,-1))[turn]
        out.append((kind,turn,round(float(c[0]+x[1]*ck-x[2]*sk),2),round(float(c[1]+x[1]*sk+x[2]*ck),2),round(float(x[0]),2)));share.append(round(in25,2))
    return round(A,2),out,share

if __name__=='__main__':
    for i in sys.argv[1:]:print(i,*measure(i))
