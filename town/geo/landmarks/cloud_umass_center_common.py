"""Shared by the cloud_umass_center_*.py buildings (not a landmark itself). Built on cloud_common.py (tile, runs, slope).
What it adds: roofs that slope in any direction, walls with a sloping top, walls made of layers of different material,
lean openings (window, curtain wall, louvre, dock, door) so that a building with 600 windows stays inside the limit, and
the ground along the walls read from scan/ground-umass-center.txt."""
import math,os,re,sys
import shapely as S
from shapely.geometry import Polygon,Point,box
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_common import *

NAME,IDS='cloud_umass_center_common',[]      # so that building every file in this folder stays harmless
ALU='#aab0b1';DK='#3f4547';ZINC='#7d858a';CONC='#b7b3a8';WHITE='#d3d1c9'
GLS=('#2c3b43','#33454e','#273439','#3a4c54')

def site(i,ring,seat):
    """Ground beside a wall in model heights. ring: the record's ring in any frame, same order of corners."""
    t=open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'scan','ground-umass-center.txt')).read()
    t=t.split('## '+i+'\n')[1].split('## ')[0];up=float(re.search(r'raised ([\d.-]+)',t)[1])
    return slope(ring,{int(k):[float(x) for x in v.split()] for k,v in re.findall(r'edge (\d+) .*?: (.*)',t)},seat-up)

def mix(a,b,t):
    return '#'+''.join(f'{int(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t):02x}' for i in (1,3,5))
def hsh(*a):
    return (math.sin(sum(x*k for x,k in zip(a,(12.9898,78.233,37.719))))*43758.5453)%1
def O(x,w,z0,z1,kind='win',**k):
    """Opening centred at x. kind: win, cw (curtain wall), louv, dock, door, panel (a recessed coloured panel)."""
    return dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z1,kind=kind,**({'door':True} if kind in('door','dock') else {}),**k)
def grid(L,floors,unit=3.4,w=1.5,edge=.7,skip=(),**k):
    """Regular windows: floors [(z0,z1)], one a bay; skip [(x0,x1,z0,z1)] keeps them out of the way of something else."""
    n=max(1,round((L-2*edge)/unit)) if L>2*edge+w*.8 else 0;o=[]
    if not n:return o
    b=(L-2*edge)/n;w=min(w,b-.35)
    for x in bays(L,n,edge):
        for z0,z1 in floors:
            if not any(x-w/2<s[1] and x+w/2>s[0] and z0<s[3] and z1>s[2] for s in skip):o.append(O(x,w,z0,z1,**k))
    return o

def hole(f,o,col,slot):
    x0,x1,z0,z1,k=o['x0'],o['x1'],o['z0'],o['z1'],o['kind'];w=x1-x0;h=z1-z0
    dp=o.get('depth',{'cw':.14,'panel':.07,'door':.3,'dock':.35}.get(k,.17));rv=o.get('reveal',shade(col,.78));fr=o.get('frame',ALU)
    f.poly([(x0,dp,z1),(x1,dp,z1),(x1,0,z1),(x0,0,z1)],slot,rv);f.poly([(x0,0,z0),(x1,0,z0),(x1,dp,z0),(x0,dp,z0)],'concrete',o.get('sillc',shade(CONC,.95)))
    f.poly([(x0,dp,z0),(x0,dp,z1),(x0,0,z1),(x0,0,z0)],slot,rv);f.poly([(x1,0,z0),(x1,0,z1),(x1,dp,z1),(x1,dp,z0)],slot,rv)
    d=-dp+.03;gl=o.get('glass') or GLS[int(hsh(x0,z0,w)*4)]
    def V(x,t=.06,a=z0,b=z1):q(f,max(x0,x-t/2),min(x1,x+t/2),a,b,d,fr,'metal')
    def H(z,t=.06,e=.008):q(f,x0,x1,max(z0,z-t/2),min(z1,z+t/2),d+e,fr,'metal')
    if k=='panel':q(f,x0,x1,z0,z1,-dp,o['color'],o.get('pslot','metal_panel'));return
    if k=='louv':
        q(f,x0,x1,z0,z1,-dp,'#3a3d3e','metal');n=max(2,int(h/.28))
        for i in range(n):
            z=z0+h*i/n;f.poly([(x0,dp-.12,z),(x1,dp-.12,z),(x1,dp-.02,z+h/n*.7),(x0,dp-.02,z+h/n*.7)],'metal',o.get('color',METAL))
        return
    if k=='dock':
        q(f,x0,x1,z0,z1,-dp,o.get('color','#8d9392'),'metal_panel')
        for i in range(1,max(2,int(h/.6))):q(f,x0,x1,z0+i*.6-.02,z0+i*.6+.02,d,'#5f6566','metal')
        return
    q(f,x0,x1,z0,z1,-dp,gl,'glass')
    if k=='door':
        n=max(1,round(w/1.05));t=w/n;zt=min(z1,z0+2.25);lf=o.get('leaf',DK)
        for i in range(n):
            a,b=x0+i*t+.03,x0+(i+1)*t-.03
            q(f,a,a+.1,z0,zt,d,lf,'metal');q(f,b-.1,b,z0,zt,d,lf,'metal');q(f,a+.1,b-.1,z0,z0+.25,d,lf,'metal');q(f,a+.1,b-.1,zt-.1,zt,d,lf,'metal')
            hx=b-.2 if i%2==0 else a+.15;bx(f,hx,hx+.04,-dp+.04,-dp+.1,z0+.85,z0+1.25,'#b9bcbb','metal')
        if z1>zt+.1:H(zt+.06,.12,.006)
        return
    if k=='cw':
        n=max(1,round(w/o.get('mul',1.5)))
        for i in range(n+1):V(x0+w*i/n,.07)
        for z in o.get('zs',()):
            if z0+.2<z<z1-.2:H(z)
        for a,b in o.get('span',()):                       # opaque glass in front of the floors
            if a>z0+.1 and b<z1+.01:q(f,x0,x1,a,b,-dp+.012,o.get('spanc','#4d5b60'),'glass')
        H(z0,.14);H(z1,.14);return
    V(x0,.12);V(x1,.12);H(z0,.14);H(z1,.12)
    for i in range(1,o.get('nv',1)+1):V(x0+w*i/(o.get('nv',1)+1),.055)
    for z in o.get('zs',()):H(z0+z if z<z0 else z,.055)
    if o.get('blind') and hsh(z1,x0,3)<.4:q(f,x0+.06,x1-.06,z1-h*(.25+.5*hsh(x1,z0)),z1-.06,-dp+.014,'#a9a69a','paint')
    if o.get('sill',True):bx(f,x0-.05,x1+.05,0,.05,z0-.1,z0,o.get('sillc',shade(CONC,.95)),'concrete')

def lay(layers,z):
    for t,c,s in layers:
        if z<t-1e-6:return c,s
    return layers[-1][1:]

def slab(f,L,z0,T,layers,ops,lod,a_=0,b_=None,gap=1.7):
    """Wall from z0 up to the polyline T [(x,z)..]; layers [(up to z, colour, slot)..] from the bottom."""
    zr=min(z for _,z in T);cz=sorted({z0,zr,*[t for t,_,_ in layers if z0+.02<t<zr-.02]})
    ops=[o for o in ops if o['x0']>-.01 and o['x1']<L+.01 and o['z1']<zr-.08 and o['z0']>z0-.01] if zr>z0 else []
    if lod:
        for a,b in zip(cz,cz[1:]):q(f,0,L,a,b,0,*lay(layers,(a+b)/2))
        rows={}
        for o in ops:
            if o['z1']-o['z0']>1.05 and o['x1']-o['x0']>.55 and o['kind']!='panel':rows.setdefault((o['z0'],o['z1'],o['kind'] in('dock','louv')),[]).append(o)
        for (a,b,s),r in sorted(rows.items(),key=lambda x:str(x)):
            r.sort(key=lambda o:o['x0']);G=[]
            for o in r:
                if G and o['x0']-G[-1][1]<gap:G[-1][1]=o['x1'];G[-1][2]+=o['x1']-o['x0']
                else:G.append([o['x0'],o['x1'],o['x1']-o['x0']])
            for x0,x1,w in G:q(f,x0,x1,a,b,.03,mix(lay(layers,(a+b)/2)[0],METAL if s else GLASS,min(1,w/(x1-x0)*1.05)),'metal' if s else 'glass')
    else:
        cuts=sorted({0,L,*[o['x0'] for o in ops],*[o['x1'] for o in ops]});R=[]
        for a,b in zip(cuts,cuts[1:]):
            if b-a<.002:continue
            z=z0;sg=[]
            for o in sorted((o for o in ops if o['x0']<a+.001 and o['x1']>b-.001),key=lambda o:o['z0']):
                if o['z0']>z+.002:sg.append((z,o['z0']))
                z=max(z,o['z1'])
            if zr>z+.002:sg.append((z,zr))
            if R and R[-1][2]==sg:R[-1][1]=b
            else:R.append([a,b,sg])
        for a,b,sg in R:
            for s0,s1 in sg:
                c=[s0,*[t for t in cz if s0+.01<t<s1-.01],s1]
                for u,w in zip(c,c[1:]):q(f,a,b,u,w,0,*lay(layers,(u+w)/2))
        for o in ops:hole(f,o,*lay(layers,(o['z0']+o['z1'])/2))
    if max(z for _,z in T)>zr+.01:
        P=[(0,zr),(L,zr)]+[(x,z) for x,z in reversed(T)];P=[p for i,p in enumerate(P) if math.dist(p,P[i-1])>.01]
        if len(P)>2:f.poly([(x,0,z) for x,z in P],*lay(layers,zr+.1)[::-1])

def height(z,p):
    d=z['deck'];return d(*p) if callable(d) else d
def ztop(z,p):
    t=z['o'].get('topz');return t if t is not None else height(z,p)+z['o'].get('top',.4)
def zones(ring,specs,rest):
    """tile() of cloud_common, where a deck may also be a plane (u,v)->height. o: top, topz, chunk, cope, eave."""
    out=tile(ring,[(n,s,0,o) for n,s,d,o in specs],(rest[0],0,rest[2]));D={n:d for n,_,d,_ in specs};D[rest[0]]=rest[1]
    cl=[]
    for z in out:                                         # drop hair-thin spikes left by the cutting
        for p in parts(z['poly'].buffer(-.02,join_style=2).buffer(.02,join_style=2)):
            cl.append(dict(z,poly=S.geometry.polygon.orient(p.simplify(.03)),deck=D[z['name']]))
    return cl

def pieces_of(z,nb,p0,p1):
    """Split a run where the two roofs cross, and a long run under a sloping roof into shorter ones."""
    L=math.dist(p0,p1);at=lambda t:(p0[0]+(p1[0]-p0[0])*t/L,p0[1]+(p1[1]-p0[1])*t/L);cut=[0,L]
    if nb is not None and (callable(z['deck']) or callable(nb['deck'])) and L>.6:
        n=int(L/.1)+2;s=[height(z,at(L*i/n))-height(nb,at(L*i/n)) for i in range(n+1)]
        cut+=[L*i/n for i in range(1,n) if (s[i]>.03)!=(s[i-1]>.03)]
    if callable(z['deck']) and abs(ztop(z,at(0))-ztop(z,at(L)))>1 and L>10 and z['o'].get('chunk'):
        n=max(1,round(L/z['o']['chunk']));cut+=[L*i/n for i in range(1,n)]
    cut=sorted(cut);return [(at(a),at(b)) for a,b in zip(cut,cut[1:]) if b-a>.05]

def shell(m,Z,lod,foot,look,deckcol=MEMB,cope=CONC,copeslot='metal',thick=.3,back='#8b8a84',gap=1.7):
    """look(zone,neighbour,L,side,p0,p1,low) -> dict(layers, ops, extra=fn(f,L), cope=(colour,out,high))."""
    R0=runs(Z);R=[]
    for z,nb,p0,p1 in R0:
        for a,b in (pieces_of(z,nb,p0,p1) if callable(z['deck']) or (nb and callable(nb['deck'])) else [(p0,p1)]):R.append((z,nb,a,b))
    for z,nb,p0,p1 in R:
        L=math.dist(p0,p1);n=max(1,int(L/.6)) if callable(z['deck']) and z['o'].get('topz') is None else 1
        at=lambda t:(p0[0]+(p1[0]-p0[0])*t,p0[1]+(p1[1]-p0[1])*t)
        T=[(L*i/n,ztop(z,at(i/n))) for i in range(n+1)];keep=[T[0]]              # drop points on a straight line
        for i in range(1,len(T)-1):
            (xa,za),(xb,zb),(xc,zc)=keep[-1],T[i],T[-1]
            if abs(zb-(za+(T[i+1][1]-za)*(xb-xa)/(T[i+1][0]-xa)))>.015:keep.append(T[i])
        T=keep+[T[-1]]
        if nb is not None:
            if height(z,at(.5))<height(nb,at(.5))+.12:continue
            low=min(height(nb,at(t)) for t in (0,.5,1))-.06
        else:low=foot
        if max(t for _,t in T)<low+.12:continue
        k=look(z,nb,L,side(p0,p1),p0,p1,low)
        if k is None:continue
        ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L;G=z['poly'].buffer(.01)
        a_=.1 if G.contains(Point(p0[0]-ux*.05+uy*.05,p0[1]-uy*.05-ux*.05)) else 0;b_=.1 if G.contains(Point(p1[0]+ux*.05+uy*.05,p1[1]+uy*.05-ux*.05)) else 0
        cc,cd,ch=k.get('cope',z['o'].get('cope',(cope,.07,.2)))
        def fn(f,L):
            f.ends=(a_,L-b_);slab(f,L,min(low,min(t for _,t in T)),T,k['layers'],k.get('ops',()),lod,gap=gap)
            if k.get('extra'):k['extra'](f,L)
            if lod or not ch:return
            for (xa,za),(xb,zb) in zip(T,T[1:]):
                xa,xb=max(xa,a_),min(xb,L-b_)
                if xb-xa<.02:continue
                e=.006
                f.poly([(xa,-cd,za-ch),(xb,-cd,zb-ch),(xb,-cd,zb+e),(xa,-cd,za+e)],copeslot,cc)
                f.poly([(xa,-cd,za+e),(xb,-cd,zb+e),(xb,0,zb+e),(xa,0,za+e)],copeslot,cc)
                f.poly([(xa,0,za-ch),(xb,0,zb-ch),(xb,-cd,zb-ch),(xa,-cd,za-ch)],copeslot,shade(cc,.8))
            for x,s in ((T[0][0]+a_,0),(T[-1][0]-b_,1)):
                zt=T[-s][1]+.006;P=[(x,0,zt-ch-.006),(x,-cd,zt-ch-.006),(x,-cd,zt),(x,0,zt)];f.poly(P if s else P[::-1],copeslot,cc)
        face(m,p0,p1,fn)
    for z in Z:
        o=z['o'];dk=z['deck'];sl,co=o.get('roofslot','roof_membrane'),o.get('roofc',deckcol)
        if not z['roof']:continue
        c=z['poly'].representative_point();c=(c.x,c.y);par=ztop(z,c)-height(z,c)
        if lod:flat(m,z['poly'],dk if callable(dk) else dk+(.1 if par>.1 else 0),sl,co);continue
        if par<.1:flat(m,z['poly'],dk,sl,co);continue
        rects=[]
        for y,nb,a,b in R0:
            mid=((a[0]+b[0])/2,(a[1]+b[1])/2)
            if y is not z or (nb is not None and height(nb,mid)>height(z,mid)-.3):continue
            L=math.dist(a,b);ux,uy=(b[0]-a[0])/L,(b[1]-a[1])/L;e=thick
            rects.append(Polygon([(a[0]-ux*e,a[1]-uy*e),(b[0]+ux*e,b[1]+uy*e),(b[0]+ux*e-uy*e,b[1]+uy*e+ux*e),(a[0]-ux*e-uy*e,a[1]-uy*e+ux*e)]))
        if not rects:flat(m,z['poly'],dk,sl,co);continue
        st=S.union_all(rects).intersection(z['poly']).simplify(.01);tp=lambda u,v:ztop(z,(u,v))
        flat(m,st,tp,copeslot,cope);flat(m,z['poly'].difference(st).buffer(-.01,join_style=2).buffer(.01,join_style=2).simplify(.03),dk,sl,co);edge=z['poly'].boundary
        for p in parts(st):
            p=S.geometry.polygon.orient(p)
            for r in (p.exterior,*p.interiors):
                C=list(r.coords)
                for a,b in zip(C,C[1:]):
                    if math.dist(a,b)<.02 or edge.distance(Point((a[0]+b[0])/2,(a[1]+b[1])/2))<.02:continue
                    m.poly([(*a,height(z,a)),(*b,height(z,b)),(*b,tp(*b)),(*a,tp(*a))],'concrete',back)
    return R

# ------------------------------------------------------------ things that stand against walls and on roofs
def along(g,p0,p1):
    L=math.dist(p0,p1);return lambda x:g(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L)
def entry(f,x,w,z,gz,lod,d=2.6,over=2.7,cap=ALU,posts=True,slot='metal_panel'):
    """Canopy, stoop, steps and lamps round a door at x with its threshold at z; gz: ground there."""
    bx(f,x-w/2-.8,x+w/2+.8,0,d,z+over,z+over+.26,cap,slot,'b')
    if lod:return
    if posts:
        for s in (-1,1):f.tube((x+s*(w/2+.55),-d+.25,min(gz,z)-.4),(x+s*(w/2+.55),-d+.25,z+over),.07,n=6,slot='metal',color=DK,caps=False)
    bx(f,x-w/2-.7,x+w/2+.7,0,d-.4,min(gz,z)-1.2,z-.015,CONC,'concrete','bd')
    if z-gz>.22:stair(f,x,w+.6,z-.015,gz-.05,d-.4,True,CONC)
    for s in (-1,1):bx(f,x+s*(w/2+.32)-.06,x+s*(w/2+.32)+.06,.0,.12,z+1.75,z+2.15,'#e8dcae','lit_glass')
def fins(f,xs,z0,z1,d=.3,t=.08,color=ALU,slot='metal_panel'):
    for x in xs:bx(f,x-t/2,x+t/2,0,d,z0,z1,color,slot,'bd')
def band(f,z0,z1,d=.06,color=CONC,slot='concrete',ops=()):
    """Projecting band along a wall, stopping at openings it would cross."""
    a,e=f.ends
    for g0,g1 in sorted((o['x0']-.02,o['x1']+.02) for o in ops if o['z0']<z1 and o['z1']>z0)+[(e,e)]:
        if g0-a>.06:bx(f,a,g0,0,d,z0,z1,color,slot)
        a=max(a,g1)
def rtu(m,x,y,z,w=3,d=2,h=1.5,lod=0,color='#a3a6a4'):
    """Rooftop unit on a kerb, with a louvred side and fans."""
    m.box(x-w/2,x+w/2,y-d/2,y+d/2,z+(0 if lod else .25),z+h,'metal_panel',color,'d')
    if lod:return
    m.box(x-w/2+.1,x+w/2-.1,y-d/2+.1,y+d/2-.1,z,z+.25,'metal',DK,'du')
    for i in range(max(1,int(w/1.6))):m.tube((x-w/2+.8+i*1.5,y,z+h),(x-w/2+.8+i*1.5,y,z+h+.2),min(.55,d*.35),n=8,slot='metal',color=METAL)
    m.box(x-w*.35,x+w*.2,y-d/2-.02,y-d/2,z+.5,z+h-.25,'metal','#5d6263','bdu')
def vent(m,x,y,z,r=.2,h=.6):
    m.tube((x,y,z-.05),(x,y,z+h),r,n=7,slot='metal',color=METAL)
def hatch(m,x,y,z):
    m.box(x-.6,x+.6,y-.5,y+.5,z,z+.45,'metal_panel','#8c9190','d')

def dorm(z,nb,L,p0,p1,low,g,FL,lod,br,br2,base,trim='#b9b3a4',unit=3.35,w=1.55,doors=(),strips=(),panel=ZINC,cap=ZINC,ext=(),top_=None,topc=None,alt=True):
    """One wall of a Honors College hall: storeys at the heights FL, a darker base up to `base`, paired windows with a zinc
    panel. doors [(x, sill, width)], strips [(x, width, z0, z1)] of curtain wall, top_: height where the material changes to topc."""
    out=nb is None;ga=along(g,p0,p1);top=min(ztop(z,p0),ztop(z,p1));fl=[f for f in FL if f+2.9<top and f>low-.1];ex=list(ext)
    o=[O(x,a,z0,z0+2.4,'door') for x,z0,a in doors]
    o+=[O(x,a,z0,z1,'cw',mul=1.15,zs=[f+2.5 for f in FL],span=[(f-.35,f+.12) for f in FL if z0+.5<f<z1-.5]) for x,a,z0,z1 in strips]
    skip=[(x-a/2-.8,x+a/2+.8,-9,z0+3.0) for x,z0,a in doors]+[(x-a/2-.3,x+a/2+.3,z0-.5,z1+.5) for x,a,z0,z1 in strips]
    wn=grid(L,[(f+.75,f+2.6) for f in fl],unit=unit,w=w,skip=skip,nv=1,blind=True)
    if panel and not lod and L>5:
        for k in list(wn):
            e=round(k['z0']/3.3)%2 if alt else 1;x=k['x1']+.02 if e else k['x0']-.62
            if .1<x<L-.7 and not any(x<d['x1']+.05 and x+.6>d['x0']-.05 and k['z0']<d['z1']+.1 and k['z1']>d['z0']-.1 for d in o):k['pan']=x
    o+=wn
    if out:o=clear(o,p0,p1,g,.35)
    pn=[(k['pan'],k['z0'],k['z1']) for k in o if 'pan' in k]
    ex.append(lambda f,L:[q(f,x,x+.6,a,b_,.015,panel,'metal_panel') for x,a,b_ in pn])
    for x,z0,a in doors:ex.append(lambda f,L,x=x,z0=z0,a=a:entry(f,x,a,z0,ga(x),lod,2.4,2.7,cap,a>1.8))
    if out and L>1 and not lod and top>base+1:ex.append(lambda f,L:band(f,base-.08,base+.1,.05,trim,'concrete',o))
    if out and not lod and L>16:ex.append(lambda f,L:[downpipe(f,x,top-.6) for x in (.35,L-.35)])
    layers=[(base,br2,'brick'),(top_ or 99,br,'brick')]+([(99,topc,'metal_panel')] if top_ else [])
    return dict(layers=layers,ops=o,extra=lambda f,L:[e(f,L) for e in ex])

def hi(ga,x0,x1):
    """Highest ground along part of a wall."""
    return max(ga(x0+(x1-x0)*i/6) for i in range(7))
