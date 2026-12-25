"""The nine apartment blocks of the apartments batch (not a landmark itself): one builder for each of the two families.

greenleaves(P): four condominium blocks in Amherst, 73 m long, two gables over the middle bay, stacked balconies in the recesses.
crossing(P): five apartment blocks in Hadley, 56 m long, three gables on each long side, no outside balconies.
Each cloud_apartments_<name>.py gives the numbers measured at its own building and a seed. The seed only chooses what people change:
curtains, balcony furniture, plants, air conditioners, dishes, bikes, downspouts, patches of newer siding.
READ (text only): Greenleaves is a community of low-rise frame buildings of 2003 to 2010 with shingle roofs, lifts, central air and balconies,
 one listing names vinyl siding; University Crossing has three storeys, built 2000 and 2002. INVENTED for both: see the building files.
Frame: u along the block, v across it, z up. n and s are the sides +v and -v.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_south import *

NAME,IDS='cloud_apartments',[]      # so that building every file in this folder stays harmless
GLZ=('#31424b','#3a4d57','#2a3942','#435660');DRAPE=('#d9d3c4','#c9c4bb','#b7bfc4','#bda98c','#8f9aa0','#a8705f','#6f7f6c','#e4e0d6')
STUFF=('#7a5a3c','#3d4a45','#8b3f35','#35506b','#d8d4c8','#5a5d5f','#b08a4f');LEAFG=('#4c6236','#5d7440','#3f5630');POT=('#a4583a','#6b6f70','#c2bba9')

def fits(X,a,c,m=.12):
    return all(c+m<x0 or a-m>x1 for x0,x1 in X)

# ------------------------------------------------------------ roof
def roof_planes(P):
    """Planes of the roof, in groups for envelope(): the main hip, the lower hip of the end blocks (ends=(east, west, north, south) heights at
    u=0 or v=0), and a group for each gable. Faces of one kind share one slope."""
    r=P['roof'];n,s,e,w=r['n'],r['s'],r['e'],r['w'];x=P.get('ends');q_=round((e[0]+w[0])/2,3);h=.9*P['half']
    al=[g[2] for d in 'NS' for g in r[d]];t=round(sum(al)/len(al),3);t=q_ if abs(t-q_)<.04 else t      # nearly equal slopes made equal
    inner=[c+(q_-k[0])*h for c,k in zip(x[:2] if x else (e[1],w[1]),(e,w))];e,w=[(q_,k[1]+(q_-k[0])*h) for k in (e,w)]
    G=[[('n',(0,-n[0],n[1])),('s',(0,s[0],s[1])),('e',(-e[0],0,inner[0])),('w',(w[0],0,inner[1]))]]
    if x:G.append([('n',(0,-n[0],x[2])),('s',(0,s[0],x[3])),('e',(-e[0],0,e[1])),('w',(w[0],0,w[1]))])
    for sd,k in (('N',1),('S',-1)):
        for u,z,_ in r[sd]:G.append([('g',(t,0,z-t*u)),('g',(-t,0,z+t*u)),('cut',(0,40.*k,0.))])
    return G
def tidy(z):
    """Outline without points that lie on a straight edge (simplify always keeps the first one)."""
    C=list(S.geometry.polygon.orient(z.simplify(.004)).exterior.coords)[:-1]
    dev=lambda a,p,b:abs((b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0]))/(math.dist(a,b) or 1)
    C=[p for i,p in enumerate(C) if dev(C[i-1],p,C[(i+1)%len(C)])>.004] if len(C)>3 else C
    return Polygon(C,[h.coords for h in z.interiors])
def crown(poly,groups):
    """Upper envelope of hip roofs over poly, like envelope() but steady when planes are nearly parallel: -> [(name, plane, polygon)]"""
    x0,y0,x1,y1=(c+d for c,d in zip(poly.bounds,(-5,-5,5,5)));pol=lambda g:S.MultiPolygon([p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>1e-5]).buffer(0)
    def I(a,b):return pol(S.intersection(pol(a),pol(b)))
    def under(p,r):                                            # the part of the box where p <= r
        f=lambda c:(r[0]-p[0])*c[0]+(r[1]-p[1])*c[1]+r[2]-p[2];C=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)];o=[]
        for a,b in zip(C,C[1:]+C[:1]):
            u,v=f(a),f(b)
            if u>=0:o.append(a)
            if (u>=0)!=(v>=0):o.append((a[0]+(b[0]-a[0])*u/(u-v),a[1]+(b[1]-a[1])*u/(u-v)))
        return Polygon(o).buffer(0) if len(o)>2 else Polygon()
    def cell(i,G):
        q_=poly
        for j,(_,p) in enumerate(G):
            if j!=i:q_=I(q_,under(G[i][1],p))
        return q_
    C=[[cell(i,G) for i in range(len(G))] for G in groups];out=[]
    for a,G in enumerate(groups):
        for i,(n,p) in enumerate(G):
            k=C[a][i]
            for b,H in enumerate(groups):
                if b!=a and not k.is_empty:k=pol(S.unary_union([I(I(k,C[b][j]),under(H[j][1],p)).buffer(.003,join_style=2) for j in range(len(H))]).buffer(-.003,join_style=2))
            out+=[(n,p,tidy(z)) for z in getattr(k,'geoms',[k]) if z.geom_type=='Polygon' and z.area>.03]
    return out
def top_of(G):
    f=lambda p,u,v:p[0]*u+p[1]*v+p[2]
    return lambda u,v:max(min(f(p,u,v) for _,p in g) for g in G)
def line(zf,p0,p1,st=.08,tol=.02):
    """Roof height along p0-p1 as a short polyline [(x,z)]."""
    L=math.dist(p0,p1);n=max(1,int(L/st));at=lambda t:(p0[0]+(p1[0]-p0[0])*t,p0[1]+(p1[1]-p0[1])*t);T=[(L*i/n,zf(*at(i/n))) for i in range(n+1)]
    def cut(a,b):                                              # keep the points that matter (Douglas-Peucker)
        w,k=0,None
        for i in range(a+1,b):
            t=(T[i][0]-T[a][0])/(T[b][0]-T[a][0]);d=abs(T[i][1]-T[a][1]-t*(T[b][1]-T[a][1]))
            if d>w:w,k=d,i
        return cut(a,k)[:-1]+cut(k,b) if w>tol else [T[a],T[b]]
    return cut(0,n)
def rim(m,E,zf,lod,color,ov,depth=.2,gutter=None):
    """Fascia, soffit and gutters round the eave outline E."""
    n=len(E)
    for i in range(n):
        p0,p1=E[i],E[(i+1)%n];L=math.dist(p0,p1)
        if L<.02:continue
        T=line(zf,p0,p1)
        def fn(f,L):
            for (a,za),(b,zb) in zip(T,T[1:]):
                f.poly([(a,0,za-depth),(b,0,zb-depth),(b,0,zb),(a,0,za)],'paint',color)
                if lod:continue
                f.poly([(a,ov+.02,za-depth),(b,ov+.02,zb-depth),(b,0,zb-depth),(a,0,za-depth)],'paint',shade(color,.93))
                if gutter and abs(za-zb)<.03 and b-a>1:bx(f,a+.02,b-.02,0,.11,min(za,zb)-.14,min(za,zb)-.02,gutter,'metal','b')
        face(m,p0,p1,fn)

# ------------------------------------------------------------ walls
def pane(f,o,P):
    """Vinyl window or glass door: opening o with reveals, casing, sashes and whatever hangs behind the glass."""
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];d=.07;tr=P['trim'];w=x1-x0;h=z1-z0;k=o['kind'];rv=shade(tr,.86);sd=P['seed'];r=hsh(x0+o.get('id',0)*3.1,z0,sd)
    f.poly([(x0,d,z1),(x1,d,z1),(x1,0,z1),(x0,0,z1)],'paint',rv)
    if not o.get('high'):f.poly([(x0,0,z0),(x1,0,z0),(x1,d,z0),(x0,d,z0)],'paint',rv)      # seen from above only
    f.poly([(x0,d,z0),(x0,d,z1),(x0,0,z1),(x0,0,z0)],'paint',rv);f.poly([(x1,0,z0),(x1,0,z1),(x1,d,z1),(x1,d,z0)],'paint',rv)
    g=GLZ[int(hsh(z0,x0,sd)*4)];lit=False
    s=.05 if k!='slide' else .08;q(f,x0,x1,z0,z1,-d,o.get('sash',tr),'paint');q(f,x0+s,x1-s,z0+s,z1-s,-d+.012,g,'glass')      # frame behind, glass in front of it
    c=DRAPE[int(hsh(o.get('id',0),z0+x0*.7,sd)*len(DRAPE))]
    if k!='hall':                                              # curtains and blinds
        if r<.30:q(f,x0+.05,x1-.05,z1-h*(.22+.55*hsh(x1,z1,sd)),z1-.05,-d+.024,'#dcd9cf','paint')
        elif r<.55:
            e=w*(.14+.12*hsh(x1,z0,sd));q(f,x0+.05,x0+e,z0+.05,z1-.05,-d+.024,c,'paint');q(f,x1-e,x1-.05,z0+.05,z1-.05,-d+.024,c,'paint')
        elif r<.64:q(f,x0+.05,x1-.05,z0+.05,z1-.05,-d+.024,c,'paint')
        elif r<.70:q(f,x0+.05,x0+w*.55,z0+.05,z1-.05,-d+.024,shade(c,.9),'paint')
    n=o.get('n',1)
    for i in range(1,n):q(f,x0+w*i/n-.05,x0+w*i/n+.05,z0+s,z1-s,-d+.04,o.get('sash',tr),'paint')
    if k in('win','hall'):q(f,x0+s,x1-s,(z0+z1)/2-.03,(z0+z1)/2+.03,-d+.036,tr,'paint')
    t=.09                                                       # flat casing
    for a,b,u,v in ((x0-t,x0,z0-t,z1+t*1.4),(x1,x1+t,z0-t,z1+t*1.4),(x0,x1,z1,z1+t*1.4))+(((x0,x1,z0-t,z0),) if k!='slide' else ()):q(f,a,b,u,v,.022,tr,'paint')
def leaf(f,o,P):
    """Solid or glazed door leaf set into opening o."""
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];d=.12;c=o['color'];tr=P['trim'];rv=shade(tr,.84)
    f.poly([(x0,d,z1),(x1,d,z1),(x1,0,z1),(x0,0,z1)],'paint',rv);f.poly([(x0,0,z0),(x1,0,z0),(x1,d,z0),(x0,d,z0)],'concrete',CONC)
    f.poly([(x0,d,z0),(x0,d,z1),(x0,0,z1),(x0,0,z0)],'paint',rv);f.poly([(x1,0,z0),(x1,0,z1),(x1,d,z1),(x1,d,z0)],'paint',rv)
    n=o.get('n',1);w=(x1-x0)/n
    for i in range(n):
        a,b=x0+i*w,x0+(i+1)*w
        if o.get('garage'):
            q(f,a,b,z0,z1,-d,c,'metal_panel')
            for j in range(1,4):q(f,a,b,z0+(z1-z0)*j/4-.02,z0+(z1-z0)*j/4+.02,-d+.01,shade(c,.75),'metal')
            for j in range(4):q(f,a+(b-a)*(j+.18)/4,a+(b-a)*(j+.82)/4,z0+(z1-z0)*.8,z0+(z1-z0)*.95,-d+.024,GLZ[1],'glass')
            continue
        q(f,a,b,z0,z1,-d,c,'paint');gl=o.get('gl',(.45,.93));e=.13
        q(f,a+e,b-e,z0+(z1-z0)*gl[0],z0+(z1-z0)*gl[1],-d+.024,GLZ[0],'glass')
        hx=b-.09 if (i%2==0) else a+.05;bx(f,hx,hx+.04,-d,-d+.07,z0+.95,z0+1.12,'#b9bcbb','metal')
        if i:q(f,a-.02,a+.02,z0,z1,-d+.015,shade(c,.7),'paint')
    t=.1
    for a,b,u,v in ((x0-t,x0,z0,z1+t*1.4),(x1,x1+t,z0,z1+t*1.4),(x0,x1,z1,z1+t*1.4)):q(f,a,b,u,v,.022,tr,'paint')

def boards(f,L,z0,T,layers,ops,lod,P,upper=None):
    """Wall from z0 to the polyline T, in layers [(up to z, colour, slot)], with openings; upper: (colour, slot) of the gable."""
    zr=min(z for _,z in T);cz=sorted({z0,zr,*[t for t,_,_ in layers if z0+.02<t<zr-.02]})
    if lod:
        for a,b in zip(cz,cz[1:]):q(f,0,L,a,b,0,*lay(layers,(a+b)/2))
        for o in ops:
            if o['kind']!='hall' or o['x1']-o['x0']>.8:q(f,o['x0'],o['x1'],o['z0'],o['z1'],.02,o.get('color') or GLZ[int(o['x0']*7)%3],'paint' if o.get('color') else 'glass')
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
        for o in ops:(leaf if o['kind']=='door' else pane)(f,o,P)
    if max(z for _,z in T)>zr+.01:
        c,s=upper or lay(layers,zr)
        for (a,za),(b,zb) in zip(T,T[1:]):                      # one piece for each slope of the edge above
            V=[(a,zr),(b,zr)]+([(b,zb)] if zb>zr+.01 else [])+([(a,za)] if za>zr+.01 else [])
            if len(V)>2:f.poly([(x,0,z) for x,z in V],s,c)

# ------------------------------------------------------------ what people add
def pot(m,x,y,z,k,h=.0):
    m.tube((x,y,z),(x,y,z+.28),.13,.17,n=5,slot='stone',color=POT[k%3]);m.tube((x,y,z+.28),(x,y,z+.62+h),.24,.06,n=5,slot='wood',color=LEAFG[k%3])
def chair(m,x,y,z,a,c):
    k=Mesh();k.box(-.26,.26,-.26,.26,.36,.42,'wood',c,'');k.box(-.26,.26,.2,.26,.42,.9,'wood',c,'d')
    for i in (-.23,.23):k.box(i-.025,i+.025,-.24,.24,0,.36,'wood',c,'du')
    m.add(k,at=(x,y,z),yaw=a)
def table(m,x,y,z,c):
    m.tube((x,y,z+.62),(x,y,z+.67),.36,n=8,slot='wood',color=c);m.tube((x,y,z),(x,y,z+.62),.04,n=4,slot='metal',color=DK,caps=False)
def grill(m,x,y,z):
    m.box(x-.3,x+.3,y-.2,y+.2,z+.55,z+.95,'metal','#2f3233','');[m.box(x+i-.03,x+i+.03,y-.18,y+.18,z,z+.55,'metal',DK,'du') for i in (-.24,.24)]
def dish(m,x,y,z,a):
    """Satellite dish on a short arm, facing a (radians)."""
    c,s=math.cos(a),math.sin(a);m.tube((x,y,z),(x,y,z+.35),.025,n=4,slot='metal',color=METAL,caps=False);m.tube((x+c*.02,y+s*.02,z+.42),(x+c*.12,y+s*.12,z+.47),.07,.25,n=8,slot='paint',color='#a3a6a4')
def bike(m,x,y,z,a,c):
    k=Mesh()
    for u in (-.52,.52):
        for s in (1,-1):k.poly([(u+.31*math.cos(s*t*math.pi/4),-.017*s,.32+.31*math.sin(s*t*math.pi/4)) for t in range(8)],'metal','#2b2d2e')
    for p,r in (((-.52,0,.32),(-.2,0,.75)),((-.2,0,.72),(.42,0,.78)),((.42,0,.9),(.52,0,.32)),((-.05,0,.3),(.42,0,.72)),((-.05,0,.3),(-.22,0,.88)),((-.52,0,.32),(-.05,0,.3))):k.tube(p,r,.024,n=3,slot='metal',color=c,caps=False)
    k.box(-.34,-.12,-.05,.05,.88,.93,'metal','#2b2d2e','');k.box(.38,.43,-.25,.25,.9,.94,'metal','#2b2d2e','')
    m.add(k,at=(x,y,z),yaw=a)
def condenser(m,x,y,z,s=.4,c='#b9bab4'):
    m.box(x-s-.08,x+s+.08,y-s-.08,y+s+.08,z-.35,z+.04,'concrete',CONC,'d');m.box(x-s,x+s,y-s,y+s,z+.04,z+.85,'metal_panel',c,'d');m.tube((x,y,z+.85),(x,y,z+.88),s*.8,n=9,slot='metal',color=DK)
    for e in (.3,.6):
        for a in ((x-s-.006,x+s+.006,y-s-.006,y+s+.006),):m.box(*a,z+e,z+e+.05,'metal',shade(c,.7),'du')

def railing(m,p0,p1,z,lod,c,h=1.02,step=.25,back=True):
    """Balcony railing from p0 to p1, outside on the right."""
    def fn(f,L):
        if lod:q(f,0,L,z+.1,z+h,0,c,'paint');return
        bx(f,0,L,-.03,.03,z+h-.06,z+h,c,'paint','lr');bx(f,0,L,-.02,.02,z+.1,z+.15,c,'paint','lrd' if back else 'lrdb')
        n=max(1,round(L/step));e=.02 if step<.3 else .025
        for i in range(1,n):
            x=L*i/n;q(f,x-e,x+e,z+.15,z+h-.06,.012,c,'paint')
            if back:f.poly([(x+.02,.012,z+.15),(x-.02,.012,z+.15),(x-.02,.012,z+h-.06),(x+.02,.012,z+h-.06)],'paint',c)
    face(m,p0,p1,fn)

def balcony(m,D,W_,zs,P,lod,key,gz):
    """Stack of balconies. D: deck rectangle, W_: wall polygon, zs: floor heights, gz: ground."""
    g=max(parts(D.difference(W_.buffer(.02,join_style=2))),key=lambda p:p.area);g=S.geometry.polygon.orient(g.simplify(.03));C=list(g.exterior.coords)[:-1];n=len(C);sd=P['seed'];c=P['rail'];wb=W_.buffer(.12)
    free=[(C[i],C[(i+1)%n]) for i in range(n) if not wb.contains(Point((C[i][0]+C[(i+1)%n][0])/2,(C[i][1]+C[(i+1)%n][1])/2)) and math.dist(C[i],C[(i+1)%n])>.15]
    u0,v0,u1,v1=D.bounds;sg=1 if v0+v1>0 else -1;vo=v1 if sg>0 else -v0;tp=zs[-1]
    for j,z in enumerate(zs):
        hang=z-gz>.6
        if hang:
            flat(m,g,z,'wood',P['deck']);flat(m,g,z-.24,'wood',shade(P['deck'],.8),up=False)
            for a,b in free:face(m,a,b,lambda f,L:q(f,0,L,z-.24,z,0,P['trim'],'paint'))
            for a,b in free:railing(m,a,b,z,lod,c,step=P.get('step',.25)*(1.2 if abs(a[0]-b[0])<.3 else 1),back=abs(a[0]-b[0])<.3)      # the back of the front rail is only seen from the balcony
        else:
            flat(m,g,z-.03,'concrete',CONC)
            for a,b in free:face(m,a,b,lambda f,L:q(f,0,L,gz-.5,z-.03,0,CONC,'concrete'))
        if lod:continue
        r=hsh(key,j,sd)/P.get('furn',1);x0,x1=u0+.45,u1-.45;y=lambda d:sg*(vo-d);k=int(r*97)
        inner=[p for p in ((x0,y(.55)),(x1,y(.55)),((x0+x1)/2,y(.6))) if g.buffer(-.28).contains(Point(p))]
        if len(inner)<2:continue
        a_,b_=inner[0],inner[1];col=STUFF[k%len(STUFF)];back=0 if sg<0 else math.pi
        if r<.22:chair(m,*a_,z,back+.3,col);chair(m,*b_,z,back-.35,col);inner[2:] and table(m,*inner[2],z,shade(col,.85))
        elif r<.40:chair(m,*a_,z,back+.2,col);pot(m,*b_,z,k)
        elif r<.52:grill(m,*a_,z);chair(m,*b_,z,back-.4,col)
        elif r<.62:bike(m,(a_[0]+b_[0])/2,a_[1],z,.05,STUFF[(k+2)%len(STUFF)])
        elif r<.78:pot(m,*a_,z,k,.2);pot(m,*b_,z,k+1);
        elif r<.84:m.box(a_[0]-.3,a_[0]+.3,a_[1]-.22,a_[1]+.22,z,z+.75,'wood',col,'d')
        if hang and hsh(j,key,sd+5)<P.get('boxes',.25):            # flower box on the rail
            q0=(u0+u1)/2;m.box(q0-.5,q0+.5,*sorted((sg*(vo+.03),sg*(vo+.24))),z+.78,z+.98,'wood',POT[k%3],'');m.box(q0-.46,q0+.46,*sorted((sg*(vo+.05),sg*(vo+.22))),z+.98,z+1.14,'wood',LEAFG[(k+1)%3],'d')
        if hang and hsh(key,sd,j+9)<P.get('dishes',.1):dish(m,u1-.1,sg*(vo+.08),z+1.0,-.9 if sg<0 else -.6)
    # posts from the ground to the top railing
    for x in (u0+.08,u1-.08):
        if Point(x,sg*(vo-.08)).distance(g)<.05:m.box(x-.07,x+.07,*sorted((sg*(vo-.15),sg*(vo-.01))),gz-.6,(tp if tp-gz>.6 else gz)-.24,'paint',P['trim'],'du')

def porch(m,p,W_,zf,lod,P):
    """Gabled entrance canopy. p: side, u, top, half (width), v (front), rise; zf: floor there, g: ground."""
    sg=1 if p['side']=='N' else -1;u,t,h,v=p['u'],p['top'],p['half'],p['v'];sl=p.get('rise',.4);ze=t-sl*h;vw=min((abs(c[1]) for c in W_.exterior.coords if abs(c[0]-u)<11 and c[1]*sg>0),default=v-2)-.6
    k=Mesh();d=v-vw                                            # local: x along, -y out from the wall
    k.poly([(-h,0,ze),(-h,-d,ze),(0,-d,t),(0,0,t)],'roof_asphalt',P['shingle']);k.poly([(0,0,t),(0,-d,t),(h,-d,ze),(h,0,ze)],'roof_asphalt',P['shingle'])
    k.poly([(-h,-d,ze-.22),(h,-d,ze-.22),(h,-d,ze),(0,-d,t),(-h,-d,ze)],'paint',P['trim'])
    for s in (-1,1):
        w=[(s*h,-d,ze-.22),(s*h,0,ze-.22),(s*h,0,ze),(s*h,-d,ze)];k.poly(w if s>0 else w[::-1],'paint',P['trim'])
    k.poly([(-h,0,ze-.22),(h,0,ze-.22),(h,-d,ze-.22),(-h,-d,ze-.22)],'paint',shade(P['trim'],.92))
    if not lod:
        q_=[(-h*.62,-d-.012,ze+.02),(h*.62,-d-.012,ze+.02),(0,-d-.012,t-.16)];k.poly(q_,'clapboard',P['wall'])
        for s in (-1,1):
            x=s*(h-.22);k.box(x-.11,x+.11,-d+.12,-d+.34,zf-.02,ze-.22,'paint',P['trim'],'du');k.box(x-.2,x+.2,-d+.03,-d+.43,zf-.5,zf+.75,'brick' if P.get('piers','brick')=='brick' else 'stone',P['pier'],'d')
        k.tube((0,-d*.5,ze-.36),(0,-d*.5,ze-.22),.16,n=8,slot='lit_glass',color='#eadfb4')
    k.box(-h-.1,h+.1,-d-.4,0,p['g']-.6,zf-.02,'concrete',CONC,'d')
    m.add(k,at=(u,sg*vw,0),yaw=0 if sg<0 else math.pi)

# ------------------------------------------------------------ one block
def block(m,b,lod,P,plan):
    """plan(L,side,mid,wide) -> [(x, width, kind, n)] window columns of a wall; mid: the middle of the wall in u,v."""
    A=P['angle'];R0=uv(b['ring'],A);g=slope(R0,P['G'],P['seat']);sq=square(R0);W0=Polygon(sq).buffer(0).intersection(box(-60,-P['deep'][1],60,P['deep'][0]))
    for k in P.get('cut',()):W0=W0.difference(box(*k))          # entrance canopies that the record counts as building
    W0=max(parts(W0.buffer(-.4,join_style=2).buffer(.4,join_style=2)),key=lambda p:p.area) if P.get('smooth') else max(parts(W0),key=lambda p:p.area)
    W_=S.geometry.polygon.orient(W0.buffer(-P['inset'],join_style=2).simplify(.06));C=list(W_.exterior.coords)[:-1];n=len(C)
    G=roof_planes(P);zf=top_of(G);dv=(P['roof']['s'][1]-P['roof']['n'][1])/(P['roof']['s'][0]+P['roof']['n'][0]);ov=P['over']
    E_=S.affinity.translate(W_.buffer(ov,join_style=2),0,-dv/2);E_=S.geometry.polygon.orient(E_.simplify(.05));E=list(E_.exterior.coords)[:-1]
    pitched(m,crown(E_,G),lod,P['shingle'],'roof_asphalt');rim(m,E,zf,lod,P['trim'],ov,gutter=P['trim'] if not lod else None)
    lo=P.get('lower');Fw=([lo] if lo is not None else [])+list(P['floors']);F=P['floors'];foot=P['foot'];sd=P['seed'];wall_,low=P['wall'],P['low'];cement=P.get('cement');decks=[box(*k) for k in P.get('decks',())]
    ent=P['doors'];rn=lambda *a:hsh(*a,sd)
    for i in range(n):
        p0,p1=C[i],C[(i+1)%n];L=math.dist(p0,p1);ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L;s=side(p0,p1);mid=((p0[0]+p1[0])/2,(p0[1]+p1[1])/2);ga=along(g,p0,p1);T=[(x,z-.03) for x,z in line(zf,p0,p1)];tp=min(z for _,z in T)
        ops=[];taken=[];sl=[];X=lambda c:(c[0]-p0[0])*ux+(c[1]-p0[1])*uy;off=lambda c:abs((c[0]-p0[0])*uy-(c[1]-p0[1])*ux)
        base=lambda x0,x1:hi(ga,max(0,x0),min(L,x1))
        for d in ent:                                           # doors: side, place, width, floor, kind
            c=(d['u'],mid[1]) if s in 'NS' else (mid[0],d['u'])
            if d['side']!=s or not .1+d['w']/2<X(c)<L-.1-d['w']/2 or (s in 'EW' and abs(mid[0])<P['half']-1.5):continue
            x=X(c);o=O(x,d['w'],d['z'],d['z']+d.get('h',2.1),'door',n=d.get('n',1),color=d['color'],garage=d.get('garage'),gl=d.get('gl',(.45,.93)));o['d']=d;ops.append(o);pad=.55 if d.get('hood') else .15;taken.append((x-d['w']/2-pad,x+d['w']/2+pad,o['z0']-1,o['z1']+(.75 if d.get('hood') else .15)))
        for k,D in enumerate(decks):                            # glass doors behind the balconies
            u0,v0,u1,v1=D.bounds
            if s not in 'NS' or (v0+v1)*(1 if s=='N' else -1)<0:continue
            c0,c1=sorted((X((u0,mid[1])),X((u1,mid[1]))));c0,c1=max(c0,.12),min(c1,L-.12)
            if c1-c0<2.2 or off(((u0+u1)/2,mid[1]))>.1 or abs(mid[1])>min(abs(v0),abs(v1))+.9:continue
            x=(c0+c1)/2;w=min(1.85,c1-c0-.4)
            for j,z in enumerate(Fw):
                if z<base(x-w/2,x+w/2)-.35:continue
                ops.append(O(x,w,z+.02,z+2.02,'slide',n=2,id=k+j*13));taken.append((x-w/2-.12,x+w/2+.12,z,z+2.1))
        H=P['win'];jul=[];rh=lambda x:next((za+(zb-za)*(x-a)/(b-a) for (a,za),(b,zb) in zip(T,T[1:]) if a<=x<=b),tp);low_=lambda a,b:min([rh(a),rh(b)]+[z for x,z in T if a<x<b])
        for x,w,kind,nn in plan(L,s,mid):
            u_=p0[0]+x*ux;pl=any(v[0]==s and v[1]<u_<v[2] for v in P.get('plain',()));K0=(w,kind)
            for j,z in enumerate(Fw):
                w,kind=(1.5,'win') if pl and j==0 and K0[1]=='slide' else K0      # a window where a door would open on a ramp
                a,c=(z+.02,z+2.02) if kind=='slide' else (z+H[0],z+H[1])
                if a<base(x-w/2,x+w/2)+(.15 if kind!='slide' else -.1) or c>low_(x-w/2-.1,x+w/2+.1)-.14 or x-w/2<.12 or x+w/2>L-.12:continue
                if any(x-w/2<t[1] and x+w/2>t[0] and a<t[3] and c>t[2] for t in taken):continue
                o=O(x,w,a,c,kind,n=nn,id=i*5+j,high=a>base(0,L)+2.6);ops.append(o);taken.append((x-w/2-.1,x+w/2+.1,a,c))
                if kind=='slide':jul.append((o,j))
        for o in ops:                                          # a window over an entrance canopy starts above its ridge
            for p in P['porches']:
                x=X((p['u'],mid[1]));t=p['top']+.22
                if p['side']==s and o['kind']=='win' and o['x0']<x+p['half']*.7 and o['x1']>x-p['half']*.7 and o['z0']<t<o['z1']-.6:o['z0']=t
        for x,w,z0,z1 in P.get('small',{}).get(s,()):           # small basement windows
            x=X((x,mid[1]))
            if .3<x-w/2 and x+w/2<L-.3 and not any(x-w/2<t[1] and x+w/2>t[0] and z0<t[3] and z1>t[2] for t in taken) and P['half']>abs(mid[0]) and base(x-w,x+w)<z0-.1:ops.append(O(x,w,z0,z1,'hall',n=2))
        fl=F[1]-.32;gb=min(base(0,L)+.22,F[0]-.02);cm=cement if cement and cement>gb+.6 else gb
        layers=[(cm,P['stonec'],P.get('cementslot','block') if cement else 'concrete'),(fl,low,P.get('lowslot','clapboard')),(99,wall_,'clapboard')]
        near=lambda p:Point(p).buffer(.2).difference(W_).area/(.04*math.pi)>.6
        def fn(f,L):
            boards(f,L,foot,T,layers,ops,lod,P,(P['gable'],P.get('gableslot','wall_shingle')) if max(z for _,z in T)>tp+.6 else (wall_,'clapboard'))
            if lod:return
            tr=P['trim'];cn=[near(p0),near(p1)]
            for a,c in ((0,.12),(L-.12,L)):                     # corner boards
                if cn[0 if a==0 else 1]:q(f,a,c,cm,tp-.02,.016,tr,'paint')
            e0,e1=(.12 if cn[0] else 0),L-(.12 if cn[1] else 0)
            for t,h in ((fl,.17),)+(((tp-.19,.17),) if max(z for _,z in T)>tp+.6 else ()):       # belt boards
                x=e0
                for a,c in sorted((o['x0']-.1,o['x1']+.1) for o in ops if o['z0']-.1<t+h and o['z1']+.14>t)+[(e1,e1)]:
                    if a-x>.05:q(f,x,a,t,t+h,.014,tr,'paint')
                    x=max(x,c)
            pk=[t for t in T if .9<t[0]<L-.9 and t[1]>rh(t[0]-.8)+.2 and t[1]>rh(t[0]+.8)+.2]          # louvre in each gable
            for x,z in [t for k,t in enumerate(pk) if not k or t[0]-pk[k-1][0]>.5]:
                h=min(.95,(z-tp)*.42);w=.62 if z-tp>1.2 else .8;zc=z-.62-h;q(f,x-w/2-.08,x+w/2+.08,zc-.08,zc+h+.08,.015,tr,'paint');q(f,x-w/2,x+w/2,zc,zc+h,.022,'#8f9291','metal')
                for r in range(4):q(f,x-w/2,x+w/2,zc+h*(r+.1)/4,zc+h*(r+.42)/4,.03,'#d9d8d2','paint')
            for o in ops:
                x,w=(o['x0']+o['x1'])/2,o['x1']-o['x0']
                if o['kind']=='win' and o.get('n')==1 and hsh(o['x0'],o['z0'],sd+3)<P.get('ac',.0):    # air conditioner in the lower sash
                    bx(f,x-.3,x+.3,0,.34,o['z0']+.02,o['z0']+.4,'#d5d3c9','metal_panel','b');q(f,x-.25,x+.25,o['z0']+.07,o['z0']+.35,.345,'#8d8f8c','metal')
                if o.get('d'):
                    d=o['d'];gz=ga(x);z=d['z']
                    if not d.get('garage'):
                        bx(f,x-w/2-.35,x+w/2+.35,0,d.get('land',1.3),gz-.7,z-.015,CONC,'concrete','bd')
                        if z-gz>.25 and d.get('steps',1):stair(f,x,w+.5,z-.015,gz-.05,d.get('land',1.3),True,CONC)
                    if d.get('hood'):
                        zz=o['z1']+.24;hd=.55;h=w/2+.4;f.poly([(x-h,-hd,zz),(x+h,-hd,zz),(x+h,0,zz+.24),(x-h,0,zz+.24)],'roof_asphalt',P['shingle']);f.poly([(x-h,-hd,zz-.14),(x+h,-hd,zz-.14),(x+h,-hd,zz),(x-h,-hd,zz)],'paint',tr);f.poly([(x-h,0,zz-.14),(x+h,0,zz-.14),(x+h,-hd,zz-.14),(x-h,-hd,zz-.14)],'paint',shade(tr,.9))
                        for e in (-1,1):
                            v=[(x+e*h,-hd,zz-.14),(x+e*h,0,zz-.14),(x+e*h,0,zz+.24),(x+e*h,-hd,zz)];f.poly(v if e>0 else v[::-1],'paint',tr)
                    bx(f,x+w/2+.16,x+w/2+.3,0,.13,o['z0']+1.65,o['z0']+1.92,'#e8dcae','lit_glass')
            for o,j in jul:                                     # shallow railings in front of the glass doors of the upper floors
                x,w,z=(o['x0']+o['x1'])/2,o['x1']-o['x0'],o['z0']
                if j==0:
                    bx(f,x-w/2-.3,x+w/2+.3,0,1.5,ga(x)-.5,max(ga(x)+.05,z-.05),CONC,'concrete','bd')
                    if z-.05-ga(x)>.27:bx(f,x-w/2-.1,x+w/2+.1,1.5,1.85,ga(x)-.5,(ga(x)+z-.05)/2,CONC,'concrete','bd')
                    continue
                h=1.0;c=P['rail'];dd=.22
                bx(f,x-w/2-.12,x+w/2+.12,0,dd,z-.14,z-.02,tr,'paint','b');bx(f,x-w/2-.12,x+w/2+.12,dd-.05,dd,z+h-.05,z+h,c,'paint','');bx(f,x-w/2-.12,x+w/2+.12,dd-.04,dd-.01,z+.08,z+.12,c,'paint','lr')
                for t in range(11):
                    y=x-w/2-.1+(w+.2)*t/10;q(f,y-.012,y+.012,z,z+h-.05,dd-.02,c,'paint')
                for e in (-1,1):
                    y=x+e*(w/2+.11);v=[(y,-dd,z+h-.06),(y,0,z+h-.06),(y,0,z+h),(y,-dd,z+h)];f.poly(v if e>0 else v[::-1],'paint',c);f.poly(v[::-1] if e>0 else v,'paint',c)
                r=hsh(x,z,sd+1)
                if r<P.get('boxes',.25):bx(f,x-.5,x+.5,dd+.01,dd+.2,z+.74,z+.94,POT[int(r*50)%3],'wood','');bx(f,x-.46,x+.46,dd+.03,dd+.18,z+.94,z+1.1,LEAFG[int(r*70)%3],'wood','d')
                elif r>1-P.get('dishes',.1):dish(f,x+w/2-.05,-dd-.06,z+.98,-1.2)
            if L>4:                                             # patches of newer siding
                for k in range(3):
                    if hsh(i,k,sd+2)>P.get('patch',.3):continue
                    x,z=.4+(L-2.6)*hsh(k,i,sd+4),(F[0]+.3)+(tp-F[0]-1.4)*hsh(i*3,k,sd+6);w,h=.9+1.1*hsh(k,sd,i),.36+.5*hsh(sd,i,k);z=round(z/.12)*.12
                    if any(x<t[1]+.1 and x+w>t[0]-.1 and z<t[3]+.2 and z+h>t[2]-.2 for t in taken) or z<fl+.2 and (z+h>fl-.05 or P.get('lowslot')) or z<cm+.1:continue
                    q(f,x,x+w,z,z+h,.01,mix(low if z<fl else wall_,'#ffffff' if hsh(i,sd,k)<.6 else '#6b6a60',.17),'clapboard')
            # downspouts beside the corners and at the long walls, not everywhere
            for x,k in ((.3,0),(L-.3,1),(L/2+.55,2)):
                if L<3 or (k==2 and L<15) or hsh(i,k,sd+7)>P.get('spouts',.42) or not all(x+.12<t[0] or x-.12>t[1] for t in taken):continue
                if s in 'NS' and any(abs(x-X(((D.bounds[0]+D.bounds[2])/2,mid[1])))<(D.bounds[2]-D.bounds[0])/2+.1 and off(((D.bounds[0]+D.bounds[2])/2,(D.bounds[1]+D.bounds[3])/2))<2.4 for D in decks):continue
                zt=line(zf,p0,p1)[0][1]-.25 if k==0 else tp-.2;zt=min(zt,tp-.12);zb=ga(x)+.08
                f.tube((x,-.075,zb),(x,-.075,zt),.045,n=5,slot='metal',color=P['spout'],caps=False);f.tube((x,-.075,zb+.05),(x,-.42,zb),.045,n=5,slot='metal',color=P['spout'],caps=False)
        face(m,p0,p1,fn)
    for k,D in enumerate(decks):
        c=D.centroid;gz=g(c.x,c.y);balcony(m,D,W_,Fw if lo is not None and gz<lo+.7 else F,P,lod,k+1,gz)
    for p in P['porches']:porch(m,dict(p,g=g(p['u'],(p['v']-1)*(1 if p['side']=='N' else -1))),W_,p.get('floor',F[0]),lod,P)
    # side stoops: floor on a block of concrete, steps along the wall towards +v
    for u0,u1,v0,v1,z in P.get('stoops',()):
        e=u0>0;gz=g(u1 if e else u0,v1+1);m.box(u0,u1,v0,v1,gz-1.4,z-.03,'concrete',CONC,'d');railing(m,*(((u1,v0),(u1,v1)) if e else ((u0,v1),(u0,v0))),z,lod,P['rail'],step=.3);railing(m,(u0,v0),(u1,v0),z,lod,P['rail'],step=.3)
        face(m,(u1,v1),(u0,v1),lambda f,L:stair(f,L/2,L-.04,z-.015,gz,0,not lod,CONC,.28))
    # terrace slabs
    for (u0,u1,v0,v1,z) in P.get('terraces',()):
        t=box(u0,v0,u1,v1).difference(W_.buffer(.03))
        for k in parts(t):
            flat(m,k,z,'concrete',P.get('pave','#b5ab9c'));o=S.geometry.polygon.orient(k);cc=list(o.exterior.coords)
            for a,c in zip(cc,cc[1:]):m.poly([(*a,z-.9),(*c,z-.9),(*c,z),(*a,z)],'concrete',CONC)
    for p,q_,z in P.get('rails',()):railing(m,p,q_,z,lod,P['rail'],step=.3)
    for u0,u1,v0,v1,z0,z1 in P.get('ramps',()):                # ramp along the wall, z0 at u0
        m.poly([(u0,v0,z0),(u1,v0,z1),(u1,v1,z1),(u0,v1,z0)],'concrete',P.get('pave','#b5ab9c'));m.poly([(u0,v0,z0-1),(u1,v0,z1-1),(u1,v0,z1),(u0,v0,z0)],'concrete',CONC);m.poly([(u1,v1,z1-1),(u0,v1,z0-1),(u0,v1,z0),(u1,v1,z1)],'concrete',CONC)
        if lod:continue
        for v in (v0+.08,v1-.08):
            m.tube((u0+.1,v,z0+.9),(u1,v,z1+.9),.03,n=5,slot='metal',color=DK,caps=False)
            for k in range(4):x=u0+.12+(u1-u0-.2)*k/3;z=z0+(z1-z0)*(x-u0)/(u1-u0);m.tube((x,v,z-.1),(x,v,z+.9),.025,n=4,slot='metal',color=DK,caps=False)
    # roof: vent pipes along the ridge line, measured stubs
    if lod:return
    for u,v,h in P['vents']:vent(m,u,v,zf(u,v)-.05,.09 if h<.6 else .16,h)
    for u,v,k in P.get('units',()):condenser(m,u,v,g(u,v),.38+.05*(k%2),('#b9bab4','#a9aca6','#c5c2b6')[k%3])
    r=P['rack'];z=g(r[0],r[1]);k=Mesh()                        # bikes at the rack
    for t in range(r[2]):
        x=r[0]+t*.75
        for a,c in (((x,r[1],z-.2),(x,r[1],z+.8)),((x,r[1],z+.8),(x,r[1]+.6,z+.8)),((x,r[1]+.6,z+.8),(x,r[1]+.6,z-.2))):m.tube(a,c,.028,n=5,slot='metal',color=METAL,caps=False)
        if hsh(t,sd,8)<.62:bike(m,x+.16,r[1]+.3,z,math.pi/2+.12*(hsh(t,2,sd)-.5),STUFF[int(hsh(sd,t,1)*7)])
    for k,(u,v,z) in enumerate(P.get('tables',())):            # tables on the terrace
        table(m,u,v,z,'#6d7a72')
        for a in range(4):
            if hsh(k,a,sd)<.8:t=a*math.pi/2+.4*hsh(a,k,sd);chair(m,u+.8*math.sin(t),v-.8*math.cos(t),z,t+math.pi,'#4d5a55')
    for u,v,a in P.get('benches',()):
        z=g(u,v)+P.get('bz',0);k=Mesh();k.box(-.8,.8,-.22,.22,.4,.46,'wood','#7a5a3c','');k.box(-.8,.8,.2,.26,.5,.88,'wood','#7a5a3c','');[k.box(e-.04,e+.04,-.2,.22,-.2,.4,'metal',DK,'du') for e in (-.65,.65)];m.add(k,at=(u,v,z),yaw=a)

# ------------------------------------------------------------ family 1: Greenleaves
def plan_green(P):
    def plan(L,s,mid):
        if s in 'EW':
            if L>10:return [(1.7,.95,'win',1),(4.4,1.75,'win',2),(L/2,1.0,'hall',1),(L-4.4,1.75,'win',2),(L-1.7,.95,'win',1)]
            return [(L/2,.95,'win',1)] if L>2.2 else []
        if 8<L<11.5 and abs(mid[0])>18.5:return [(2.05,1.75,'win',2),(L/2,.85,'win',1),(L-2.05,1.75,'win',2)]        # gabled bays
        if L<3:return [(L/2,min(1.75,L-.9),'win',2 if L>2.5 else 1)] if L>1.7 else []
        if L<6:return [(L/2,1.75,'win',2)]
        if L<10:return [(L/2,1.75,'win',2),(L/2-2.3,.9,'win',1),(L/2+2.3,.9,'win',1)]
        k=max(2,round(L/3.3));return [(x,1.75 if (i+(k//2))%2 else .95,'win',2 if (i+(k//2))%2 else 1) for i,x in enumerate(bays(L,k,.35))]
    return plan
# ------------------------------------------------------------ family 2: University Crossing
def plan_cross(P):
    def plan(L,s,mid):
        if s in 'EW':
            if L>10:return [(1.9,1.5,'win',2),(4.6,.9,'win',1),(L/2,1.0,'hall',1),(L-4.6,.9,'win',1),(L-1.9,1.5,'win',2)]
            return [(L/2,.9,'win',1)] if L>2.6 else []
        if L<3:return [(L/2,.9,'win',1)] if L>1.6 else []
        if L<5.5:return [(L/2,1.5,'win',2)]
        if L<8.2:return [(1.5,.9,'win',1),(L-2.4,1.7,'slide',2)] if mid[0]*(1 if s=='S' else -1)>0 else [(2.4,1.7,'slide',2),(L-1.5,.9,'win',1)]
        if L<12:return [(1.35,.9,'win',1),(L/2-1.55,1.7,'slide',2),(L/2+1.6,1.5,'win',2),(L-1.35,.9,'win',1)]
        k=round(L/2.85);return [(x,(1.7,'slide',2) if i in(1,k-2) else (.9,'win',1) if i%2==k//2%2 else (1.5,'win',2)) for i,x in enumerate(bays(L,k,.3))]
    return lambda L,s,mid:[(t[0],*t[1]) if isinstance(t[1],tuple) else t for t in plan(L,s,mid)]
def greenleaves(P):
    P=dict(dict(inset=.15,over=.35,win=(.62,1.98),half=36.5,trim='#e8e5da',stonec='#a8a398',foot=-1.2,rail='#ebe9e1',deck='#9a8f7f',pier='#8d5b48'),**P)
    f=lambda m,b,lod,pieces:block(m,b,lod,P,plan_green(P));f.angle=P['angle'];return turned(f)
def crossing(P):
    P=dict(dict(inset=.3,over=.35,win=(.6,1.95),half=27.8,trim='#e6e4dc',stonec='#a29d92',foot=-1.2,rail='#4a4f50',deck='#9a8f7f',pier='#8a8276',piers='stone'),**P)
    f=lambda m,b,lod,pieces:block(m,b,lod,P,plan_cross(P));f.angle=P['angle'];return turned(f)
