"""Enfield House, Hampshire College: the parts shared by its blocks of small flats. Not a landmark itself.

A block is a chain of modules stepping along v. Each module has a flat top and, at one or both ends along u, a steep
shingled slope down to a low eave. Every module's u and v limits, heights and slopes are measured (record ring and
2015 scan) and given by the block's own file, with its doors and colours. FOUND (photos, looked at only; sources in
out/research/toa-504.md): narrow horizontal siding, a different colour from one volume to the next, white corner
boards, window casings and roof edges, white-framed upright windows in pairs and some narrow slot windows, brown-orange
shingle slopes, red-orange doors, small shingled hoods over some doors. None of the photos is tied to one block.
INFERRED: that the photos show Enfield House mods, so this look holds for each block here. MADE UP: which window is where, which volume
has which colour, lamps, bins, benches, bikes, vents, downpipes.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import *

NAME,IDS='cloud_hampshire_college_enfield_common',[]

SAGE='#828966';OCHRE='#b58a4c';PALE='#b9b7ab';BLUE='#8fa5b0';GREY='#8d8d89'
TRIM='#d6d5cc';SHINGLE='#82522c';ROOF='#6d6b66';DOORC='#a8432c';GLASSW='#34424a';CURT='#a8a294';METALD='#55585a'
CONC='#aaa79d';DARKM='#3c3e3f'

def strips(mods):
    """Each module's roof line p = [(u, height), ...] from west to east; a u given twice is a step. -> rectangles."""
    out=[]
    for i,d in enumerate(mods):
        for (a,z0),(b,z1) in zip(d['p'],d['p'][1:]):
            if b-a>.02:out.append(dict(u0=a,u1=b,v0=d['v'][0],v1=d['v'][1],z0=z0,z1=z1,m=i))
    return out

def top(s,u):
    return s['z0']+(s['z1']-s['z0'])*(u-s['u0'])/(s['u1']-s['u0'])

def faces(S):
    """Every piece of wall that shows: (module, side, line, t0, t1, top at t0, top at t1, bottom at t0, bottom at t1).
    side 'S'/'N' run along u at v=line; 'W'/'E' run along v at u=line. Bottom None means the ground."""
    out=[]
    for s in S:
        for side,line in (('S',s['v0']),('N',s['v1'])):
            other='v1' if side=='S' else 'v0'
            near=[o for o in S if o is not s and abs(o[other]-line)<.03 and o['u1']>s['u0']+.01 and o['u0']<s['u1']-.01]
            T=sorted({s['u0'],s['u1'],*[min(max(o[k],s['u0']),s['u1']) for o in near for k in('u0','u1')]})
            for a,b in zip(T,T[1:]):
                if b-a<.02:continue
                o=next((o for o in near if o['u0']<(a+b)/2<o['u1']),None)
                za,zb=top(s,a),top(s,b)
                if o is None:out.append((s['m'],side,line,a,b,za,zb,None,None));continue
                la,lb=top(o,a),top(o,b);da,db=za-la,zb-lb
                if da<.03 and db<.03:continue
                if da<0 or db<0:                                   # the two roof lines cross: keep what shows
                    t=a+(b-a)*da/(da-db);zt=top(s,t)
                    if da<0:a,za,la=t,zt,zt
                    else:b,zb,lb=t,zt,zt
                out.append((s['m'],side,line,a,b,za,zb,la,lb))
        for side,line,z in (('W',s['u0'],s['z0']),('E',s['u1'],s['z1'])):
            other='u1' if side=='W' else 'u0'
            near=[o for o in S if o is not s and abs(o[other]-line)<.03 and o['v1']>s['v0']+.01 and o['v0']<s['v1']-.01]
            T=sorted({s['v0'],s['v1'],*[min(max(o[k],s['v0']),s['v1']) for o in near for k in('v0','v1')]})
            for a,b in zip(T,T[1:]):
                if b-a<.02:continue
                o=next((o for o in near if o['v0']<(a+b)/2<o['v1']),None)
                l=None if o is None else (o['z1'] if side=='W' else o['z0'])
                if l is not None and z<l+.03:continue
                out.append((s['m'],side,line,a,b,z,z,l,l))
    return out

def walls_of(S,mods):
    """Join the pieces that make one wall: same colour, side and line, end to end. -> [(module, side, line, [pieces])],
    pieces as (x0,x1,top0,top1,low0,low1) with x from the wall's left end seen from outside."""
    groups={}
    first={}
    for f in faces(S):
        k=(mods[f[0]]['col'],f[1],round(f[2],2));first.setdefault(k,f[0]);groups.setdefault(k,[]).append(f[3:])
    out=[]
    for k,P in groups.items():
        _,side,line=k;m=first[k]
        P.sort();runs=[[P[0]]]
        for p in P[1:]:
            if abs(p[0]-runs[-1][-1][1])<.03:runs[-1].append(p)
            else:runs.append([p])
        for r in runs:
            a,b=r[0][0],r[-1][1]
            if side in 'SE':q_=[(t0-a,t1-a,z0,z1,l0,l1) for t0,t1,z0,z1,l0,l1 in r];p0,p1=a,b
            else:q_=[(b-t1,b-t0,z1,z0,l1,l0) for t0,t1,z0,z1,l0,l1 in r][::-1];p0,p1=b,a
            ends=dict(S=((p0,line),(p1,line)),N=((p0,line),(p1,line)),E=((line,p0),(line,p1)),W=((line,p0),(line,p1)))[side]
            out.append((m,side,ends[0],ends[1],q_))
    return out

class Wall:
    def __init__(s,P,p0,p1,ground):
        s.P=P;s.L=P[-1][1];s.p0=p0;s.p1=p1;s.g=ground
    def ground(s,x):
        t=x/s.L;return s.g(s.p0[0]+(s.p1[0]-s.p0[0])*t,s.p0[1]+(s.p1[1]-s.p0[1])*t)
    def piece(s,x):
        return next((p for p in s.P if p[0]-1e-6<=x<=p[1]+1e-6),s.P[-1])
    def top(s,x):
        a,b,z0,z1,l0,l1=s.piece(x);return z0+(z1-z0)*(x-a)/(b-a)
    def low(s,x):
        a,b,z0,z1,l0,l1=s.piece(x)
        return s.ground(x)-.25 if l0 is None else l0+(l1-l0)*(x-a)/(b-a)
    def onground(s,x):return s.piece(x)[4] is None
    def fits(s,o,above=.28):
        xs=[o['x0']-.08,(o['x0']+o['x1'])/2,o['x1']+.08]
        if xs[0]<.1 or xs[-1]>s.L-.1:return False
        xs+=[p[0] for p in s.P if xs[0]<p[0]<xs[-1]]
        return all(o['z1']<s.top(x)-above and (o.get('door') or o['z0']>(s.ground(x) if s.onground(x) else s.low(x))+.2) for x in xs)

def skin(f,w,color,ops,lod):
    """The wall itself, sloped top and bottom included, with the openings left out."""
    cuts={0,w.L,*[p[0] for p in w.P],*[p[1] for p in w.P]}
    if not lod:cuts|={x for o in ops for x in (o['x0'],o['x1'])}
    T=sorted(cuts)
    for a,b in zip(T,T[1:]):
        if b-a<.005:continue
        e=1e-5;za,zb=w.top(a+e),w.top(b-e);la,lb=w.low(a+e),w.low(b-e)
        holes=[] if lod else sorted((o for o in ops if o['x0']<a+.001 and o['x1']>b-.001),key=lambda o:o['z0'])
        ya,yb=la,lb
        for o in holes+[None]:
            ha,hb=(za,zb) if o is None else (o['z0'],o['z0'])
            P=[(a,0,ya),(b,0,yb),(b,0,max(hb,yb)),(a,0,max(ha,ya))]
            if max(ha-ya,hb-yb)>.004:
                P=[p for i,p in enumerate(P) if not (i==3 and ha<=ya+.001) and not (i==2 and hb<=yb+.001)]
                f.poly(P,'clapboard',color)
            if o is not None:ya=yb=o['z1']

def casing(f,o,lod):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];t=.09
    for a,b,c,d in ((x0-t,x0,z0,z1),(x1,x1+t,z0,z1),(x0-t,x1+t,z1,z1+t),(x0-t,x1+t,z0-t,z0)):q(f,a,b,c,d,.025,TRIM,'wood')

def window(x,z0,w=.82,h=1.45,k=0):
    return W(x,w,z0,z0+h,frame=TRIM,glass=(GLASSW,'#2b373e','#415159',GLASSW)[k%4],sill=False,head=None,
             bars=(0,1) if w>.5 else (0,0),depth=.09,curtain=(k%5 in (1,3)))

def hood(f,x,z,w=1.7,d=.85):
    """A small shingled roof on two white brackets over a door."""
    a,b=x-w/2,x+w/2
    f.poly([(a,-d,z),(b,-d,z),(b,0,z+.42),(a,0,z+.42)],'roof_asphalt',SHINGLE)
    f.poly([(a,0,z-.02),(b,0,z-.02),(b,-d,z-.02),(a,-d,z-.02)],'wood',TRIM)
    q(f,a,b,z-.09,z,d,TRIM,'wood')
    for xx,sg in ((a,-1),(b,1)):
        P=[(xx,-d,z-.02),(xx,0,z-.02),(xx,0,z+.42),(xx,-d,z)]
        f.poly(P if sg<0 else P[::-1],'wood',TRIM)
    for xx in (a+.08,b-.08):
        f.tube((xx,-.05,z-.75),(xx,-d+.12,z-.06),.04,n=5,slot='wood',color=TRIM,caps=False)

def doorway(f,w,x,lod,hooded):
    zg=w.ground(x)+.22
    o=W(x,.95,zg,zg+2.1,door=True,frame=TRIM,leaf=DOORC,depth=.12)
    return o

def doorstep(f,w,x,hooded,k):
    """Step, lamp, mailbox and the hood; the steps go down into the ground."""
    zg=w.ground(x)+.22;g=zg-.5
    bx(f,x-.85,x+.85,0,.85,g,zg-.002,CONC,'concrete','b')
    bx(f,x-1.0,x+1.0,.85,1.2,g,zg-.11,'#99968d','concrete','b')
    if hooded:hood(f,x,zg+2.3)
    side=1 if x+1.0<w.L-.2 else -1
    lamp(f,x+side*.82,zg+1.6)
    q(f,x-side*.82-.12,x-side*.82+.12,zg+1.35,zg+1.6,.02,DARKM,'metal')                  # mailbox
    if k%2==0:bx(f,x-side*.9-.2,x-side*.9+.2,.08,.2,zg+1.65,zg+1.68,METALD,'metal','')

def recycle(f,x,d,z,c):
    bx(f,x-.3,x+.3,d,d+.55,z,z+.9,c,'metal','d')
    bx(f,x-.33,x+.33,d-.03,d+.58,z+.9,z+.97,DARKM,'metal','d')

def chair(f,x,d,z):
    bx(f,x-.3,x+.3,d,d+.55,z+.35,z+.4,'#8a3f45','wood','')
    bx(f,x-.3,x+.3,d,d+.06,z+.4,z+.95,'#8a3f45','wood','')
    for a in (x-.27,x+.23):
        for b in (d+.02,d+.49):bx(f,a,a+.04,b,b+.04,z,z+.35,'#8a3f45','wood','du')

def block(mods,doors,angle,ground,extras=()):
    """doors: (side, line, position along the line, hooded). extras: (kind, side, line, position) of yard things."""
    def draw(m,b,lod,pieces):
        ring=uv(b['ring'],angle);g=ground(ring)
        S=strips(mods);used=set();n=0;nd=[0]
        for mi,side,p0,p1,P in walls_of(S,mods):
            d=mods[mi];color=d['col'];w=Wall(P,p0,p1,g);L=w.L;n+=1
            if L<.02:continue
            along=(1 if p1[0]>p0[0] else -1) if side in 'SN' else (1 if p1[1]>p0[1] else -1)
            a0=p0[0] if side in 'SN' else p0[1];line=p0[1] if side in 'SN' else p0[0]
            def fn(f,L):
                ops=[];mine=[]
                for j,(ds,dl,pos,hooded) in enumerate(doors):
                    x=(pos-a0)*along
                    if ds==side and abs(dl-line)<.08 and .55<x<L-.55:
                        o=doorway(f,w,x,lod,hooded)
                        if not w.fits(o,.12):continue
                        ops.append(o);mine.append((x,hooded and w.fits(o,.75),j));used.add(j)
                def free(o,gap=.32):
                    near=lambda p:.62 if p.get('door') else gap                   # leave the lamp and mailbox room
                    return w.fits(o) and all(o['x1']+near(p)<p['x0'] or o['x0']-near(p)>p['x1'] or o['z1']+.3<p['z0'] or o['z0']-.3>p['z1'] for p in ops)
                # windows: end walls (W, E) and long walls (S, N) each in their own rhythm
                if L>=1.6:
                    cols=max(1,int((L+.6)/(3.2 if side in 'WE' else 3.6)))
                    for c in range(cols):
                        cx=L*(c+.5)/cols+(.25 if (n+c)%3==0 else -.15 if (n+c)%3==1 else 0)
                        for fl in range(3):
                            k=n*5+c*3+fl;z0=fl*2.85+.95
                            if k%7==3:cand=[window(cx,z0+.1,.38,1.35,k)]                 # a slot window
                            elif L/cols>2.5 and k%4!=2:cand=[window(cx-.52,z0,k=k),window(cx+.52,z0,k=k+1)]
                            else:cand=[window(cx,z0,k=k)]
                            got=[o for o in cand if free(o,.12)]
                            if not got:got=[o for o in [window(cx,z0,.62,1.2,k)] if free(o)]
                            ops+=got
                skin(f,w,color,ops,lod)
                for o in ops:
                    if lod:
                        q(f,o['x0'],o['x1'],o['z0'],o['z1'],.03,DOORC if o.get('door') else GLASSW,'glass');continue
                    opening(f,o,color,'clapboard');casing(f,o,lod)
                    if o.get('curtain'):q(f,o['x0']+.1,o['x0']+(o['x1']-o['x0'])*.55,(o['z0']+o['z1'])/2+.05,o['z1']-.08,-.05,CURT,'glass')
                # roof edges: a white board along each top, level or raked
                for a,bb,z0,z1,l0,l1 in w.P:
                    lvl=abs(z1-z0)<.02;h=.24 if lvl else .2
                    out=-.05-(mi%3)*.004
                    h0=min(h,z0-w.low(a+1e-5));h1=min(h,z1-w.low(bb-1e-5))
                    if max(h0,h1)<.03:continue
                    f.poly([(a,out,z0-h0),(bb,out,z1-h1),(bb,out,z1+.05),(a,out,z0+.05)],'wood',TRIM)
                    if not lod:f.poly([(a,out,z0+.05),(bb,out,z1+.05),(bb,.04,z1+.05),(a,.04,z0+.05)],'wood',TRIM)
                if lod:return
                # corner boards
                for x,x0,x1 in ((1e-4,.0,.12),(L-1e-4,L-.12,L)):
                    zt=w.top(x)-.2;zb=w.low(x)
                    if zt-zb>.3:q(f,x0,x1,zb,zt,.032+(mi%3)*.003,TRIM,'wood')
                # base: a dark sill line along the ground
                for a,bb,z0,z1,l0,l1 in w.P:
                    if l0 is not None:continue
                    ga,gb=w.ground(a),w.ground(bb)
                    spans=[(a,bb)]
                    for x,_,_ in mine:
                        spans=[s for p,q_ in spans for s in ((p,min(q_,x-.62)),(max(p,x+.62),q_)) if s[1]-s[0]>.05]
                    for s0,s1 in spans:
                        za=ga+(gb-ga)*(s0-a)/(bb-a);zb=ga+(gb-ga)*(s1-a)/(bb-a)
                        f.poly([(s0,-.04,za-.2),(s1,-.04,zb-.2),(s1,-.04,zb+.22),(s0,-.04,za+.22)],'concrete','#77756d')
                        f.poly([(s0,-.04,za+.22),(s1,-.04,zb+.22),(s1,0,zb+.22),(s0,0,za+.22)],'concrete','#77756d')
                for x,hooded,j in mine:doorstep(f,w,x,hooded,j)
                # a belt board between the storeys on some walls
                if (mi+n)%3==0 and all(p[2]>3.4 and p[3]>3.4 and p[4] is None for p in w.P):
                    z=2.66
                    spans=[(.12,L-.12)]
                    for o in ops:
                        if o['z0']<z+.14 and o['z1']>z:spans=[s for p,q_ in spans for s in ((p,min(q_,o['x0']-.1)),(max(p,o['x1']+.1),q_)) if s[1]-s[0]>.05]
                    for s0,s1 in spans:q(f,s0,s1,z,z+.13,.028,TRIM,'wood')
                # downpipe on some longer walls, a meter box on others
                if L>5 and n%3==0 and w.onground(.3) and w.top(.3)>2.8:
                    x=.3;f.tube((x,-.11,w.ground(x)-.03),(x,-.11,w.top(x)-.25),.045,n=5,slot='concrete',color=METALD,caps=False)
                if L>4 and n%4==1 and w.onground(L-.7):
                    o=dict(x0=L-.95,x1=L-.45,z0=0,z1=0)
                    if all(p['x1']<L-1.05 or p['z0']>1.5 for p in ops):bx(f,o['x0'],o['x1'],0,.13,w.ground(L-.7)+.6,w.ground(L-.7)+1.15,METALD,'concrete','b')
            face(m,p0,p1,fn)
        # roofs: flat tops in membrane, slopes in shingle with a little overhang at the low edge
        for i,s in enumerate(S):
            u0,u1,v0,v1,z0,z1=(s[k] for k in ('u0','u1','v0','v1','z0','z1'))
            flat=abs(z1-z0)<.02;z=(.004*(s['m']%3))
            m.poly([(u0,v0,z0+z),(u1,v0,z1+z),(u1,v1,z1+z),(u0,v1,z0+z)],'roof_membrane' if flat else 'roof_asphalt',ROOF if flat else SHINGLE)
            if not flat and not lod:
                lo,zl,dx=(u0,z0,-.16) if z0<z1 else (u1,z1,.16)
                k=(z1-z0)/(u1-u0);ze=zl+k*dx
                # only where nothing stands beyond the low edge
                if not any(o['u0']-.02<lo+dx<o['u1']+.02 and o['v0']<(v0+v1)/2<o['v1'] for o in S):
                    A=[(lo+dx,v0,ze),(lo,v0,zl),(lo,v1,zl),(lo+dx,v1,ze)]
                    if dx>0:A=[(lo,v0,zl),(lo+dx,v0,ze),(lo+dx,v1,ze),(lo,v1,zl)]
                    m.poly(A,'roof_asphalt',SHINGLE)
                    under=[(p[0],p[1],p[2]-.05) for p in A[::-1]];m.poly(under,'wood',TRIM)
                    E=[(lo+dx,v0,ze-.1),(lo+dx,v1,ze-.1),(lo+dx,v1,ze),(lo+dx,v0,ze)]
                    m.poly(E if dx>0 else E[::-1],'wood',TRIM)
        if not lod:
            for i,d in enumerate(mods):
                v0,v1=d['v']
                flats=[(q_[0]-p_[0],p_[0],q_[0],p_[1]) for p_,q_ in zip(d['p'],d['p'][1:]) if abs(p_[1]-q_[1])<.02]
                if not flats:continue
                _,a,b_,H=max(flats)
                if b_-a>2.2 and v1-v0>2:
                    for t,r in ((.3,.11),(.68,.16)) if i%2==0 else ((.55,.13),):
                        x=a+(b_-a)*t;y=v0+(v1-v0)*(.6 if t<.5 else .4)
                        m.tube((x,y,H),(x,y,H+.35),r,n=7,slot='concrete',color=METALD)
                        m.tube((x,y,H+.35),(x,y,H+.42),r*1.45,n=7,slot='concrete',color='#3f4243')
            for kind,side,line,pos in extras:
                p0,p1=dict(S=((pos,line),(pos+1,line)),N=((pos,line),(pos-1,line)),E=((line,pos),(line,pos+1)),W=((line,pos),(line,pos-1)))[side]
                def fn(f,L):
                    z=g((p0[0]+p1[0])/2,(p0[1]+p1[1])/2)-.02
                    if kind=='bins':
                        recycle(f,0,.12,z,'#2c5a9c');recycle(f,.72,.12,z,'#4a5145')
                    elif kind=='bench':bench(f,0,.15,z)
                    elif kind=='bikes':bikes(f,-.8,3,.35,z)
                    elif kind=='deck':
                        bx(f,-1.35,1.35,0,1.4,z-.1,z+.2,'#8a7a63','wood','b')
                        for i in range(1,7):q(f,-1.35+i*.385,-1.34+i*.385,z-.05,z+.2,1.405,'#5e5243','wood')
                    elif kind=='chairs':chair(f,-.4,.9,z);chair(f,.5,1.2,z)
                    elif kind=='ac':
                        bx(f,-.33,.33,0,.32,3.82,4.22,'#b4b3ab','metal','b')
                        for i in range(4):q(f,-.27,.27,3.88+i*.08,3.91+i*.08,.325,DARKM,'metal')
                face(m,p0,p1,fn)
        missing=[doors[j] for j in range(len(doors)) if j not in used]
        if missing:print('DOORS NOT PLACED',missing)
    draw.angle=angle
    return turned(draw)
