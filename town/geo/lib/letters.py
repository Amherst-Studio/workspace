"""from letters import sign,signband,blade   (A-Z a-z 0-9 & ' . - and space; height = capital height in m; yaw radians ccw, 0 = faces -Y)
sign(m,text,x,y,z,height,yaw,depth,slot,color,style='sans'|'serif',lod) : letters on the wall plane at (x,y), centred on x, baseline z; returns width.
signband(m,text,x0,x1,y,z0,z1,yaw,color,band='#2b3a35',lod=lod) : fascia board on wall y with letters fitted inside; yaw turns it about its centre.
blade(m,text,x,y,z,height,yaw,color,band=..,lod=lod) : two-sided board standing out from the wall at (x,y), baseline z; returns how far it projects.
Always pass lod=lod (lod 1 = one bar per word). Use capitals of 0.25 m or more for street signs; g j p q y hang 0.26*height below z."""
import math
from functools import lru_cache
import numpy as np
import shapely
from shapely.geometry import Polygon,LineString,box
from shapely.geometry.polygon import orient

GAP=.005                      # letters and boards stand this far off what is behind them
X=.72                         # x-height, capital height = 1
DESC=-.26
MAXTRI=40
STYLES=dict(sans=(.17,.16),serif=(.19,.10))      # vertical and horizontal stroke
SPACE=.42

def _strokes(ch,v,h):
    """-> (width, list of polygons). Unit capital height, baseline 0."""
    l=v/2;b=h/2;t=1-h/2;xt=X-h/2;S=[]
    def rect(x0,z0,x1,z1):S.append(box(x0,z0,x1,z1))
    def stem(x,z0=0,z1=1):rect(x,z0,x+v,z1)
    def bar(x0,x1,z):rect(x0,z-h/2,x1,z+h/2)                       # horizontal stroke centred on z
    def diag(x0,z0,x1,z1,w=None):                                  # slanted stroke, level ends; x = centre
        k=(w or v*1.04)/2;S.append(Polygon([(x0-k,z0),(x0+k,z0),(x1+k,z1),(x1-k,z1)]))
    def path(*p,closed=False):                                     # centre line, mitred
        P=list(p)
        if closed:
            mid=((P[0][0]+P[1][0])/2,(P[0][1]+P[1][1])/2);P=[mid]+P[1:]+[P[0],mid]
        g=LineString(P).buffer(h/2,cap_style='flat',join_style='mitre',mitre_limit=2.5)
        e=(v-h)/2
        if e>1e-6:                                                 # sweep sideways: thicker verticals
            parts=[]
            for q in getattr(g,'geoms',[g]):
                for tri in shapely.constrained_delaunay_triangles(q).geoms:
                    c=np.array(tri.exterior.coords)[:3]
                    parts.append(shapely.MultiPoint(np.vstack((c-[e,0],c+[e,0]))).convex_hull)
            g=shapely.union_all(parts)
        S.append(g)
    def oct(x0,z0,x1,z1,c=.22):
        cx=min(c,(x1-x0)*.34);cz=min(c,(z1-z0)*.34)
        path((x0+cx,z0),(x1-cx,z0),(x1,z0+cz),(x1,z1-cz),(x1-cx,z1),(x0+cx,z1),(x0,z1-cz),(x0,z0+cz),closed=True)
    def ess(w,top):
        r=w-l;m=top/2+.0;tt=top-h/2;c=min(.17,w*.3);z=top
        path((r,tt-.14*z),(r-c,tt),(l+c,tt),(l,tt-.13*z),(l,m+.11*z),(l+c,m),(r-c,m),(r,m-.11*z),(r,b+.13*z),(r-c,b),(l+c,b),(l,b+.14*z))
    def cee(w,top):
        r=w-l;tt=top-h/2;c=min(.22,(w-v)*.36)
        path((r,tt-.16*top),(r-c,tt),(l+c,tt),(l,tt-c),(l,b+c),(l+c,b),(r-c,b),(r,b+.16*top))
    c=.2
    if ch=='A':
        w=.82;a=w/2;diag(l*1.05,0,a-.04,1);diag(w-l*1.05,0,a+.04,1);bar(w*.22,w*.78,.29)
    elif ch=='B':
        w=.7;r=w-l;stem(0);m=.52
        path((l,t),(r-.19,t),(r-.04,t-.13),(r-.04,m+.11),(r-.18,m),(l,m));path((l,m),(r-.14,m),(r,m-.13),(r,b+.13),(r-.15,b),(l,b))
    elif ch=='C':w=.74;cee(w,1)
    elif ch=='D':
        w=.76;r=w-l;stem(0);path((l,t),(r-.25,t),(r,t-.25),(r,b+.25),(r-.25,b),(l,b))
    elif ch=='E':w=.62;stem(0);bar(l,w,t);bar(l,w*.9,.52);bar(l,w,b)
    elif ch=='F':w=.6;stem(0);bar(l,w,t);bar(l,w*.9,.5)
    elif ch=='G':
        w=.78;r=w-l;path((r,t-.17),(r-.21,t),(l+.21,t),(l,t-.21),(l,b+.21),(l+.21,b),(r-.19,b),(r,b+.18),(r,.46),(w*.5,.46))
    elif ch=='H':w=.74;stem(0);stem(w-v);bar(l,w-l,.51)
    elif ch=='I':w=v;stem(0)
    elif ch=='J':w=.54;r=w-l;path((r,1),(r,b+.18),(r-.17,b),(l+.15,b),(l,b+.17),(l,.3))
    elif ch=='K':w=.72;stem(0);diag(v*.95,.34,w-l,1,v*1.15);diag(w-l,0,w*.40,.57,v*1.2)
    elif ch=='L':w=.58;stem(0);bar(l,w,b)
    elif ch=='M':
        w=.92;stem(0);stem(w-v);a=w/2;diag(a,.18,v*.62,1,v*1.05);diag(a,.18,w-v*.62,1,v*1.05)
    elif ch=='N':w=.76;stem(0);stem(w-v);diag(w-v*.72,0,v*.72,1,v*1.12)
    elif ch=='O':w=.82;oct(l,b,w-l,t,.26)
    elif ch=='P':w=.66;r=w-l;stem(0);path((l,t),(r-.19,t),(r,t-.17),(r,.63),(r-.19,.46),(l,.46))
    elif ch=='Q':w=.82;oct(l,b,w-l,t,.26);diag(w-l*.7,-.08,w*.56,.3,v*1.05)
    elif ch=='R':
        w=.72;r=w-l-.03;stem(0);path((l,t),(r-.19,t),(r,t-.16),(r,.63),(r-.18,.47),(l,.47));diag(w-v*.55,0,w*.45,.47,v*1.1)
    elif ch=='S':w=.66;ess(w,1)
    elif ch=='T':w=.68;bar(0,w,t);stem(w/2-l)
    elif ch=='U':w=.74;r=w-l;path((l,1),(l,b+.21),(l+.2,b),(r-.2,b),(r,b+.21),(r,1))
    elif ch=='V':w=.78;a=w/2;diag(a-.035,0,l,1);diag(a+.035,0,w-l,1)
    elif ch=='W':
        w=1.14;k=v*.95;diag(w*.27,0,v*.5,1,k);diag(w*.29,0,w*.49,1,k);diag(w*.71,0,w*.51,1,k);diag(w*.73,0,w-v*.5,1,k)
    elif ch=='X':w=.74;diag(v*.58,0,w-v*.58,1,v*1.12);diag(w-v*.58,0,v*.58,1,v*1.12)
    elif ch=='Y':w=.74;a=w/2;diag(a,.45,v*.55,1,v*1.08);diag(a,.45,w-v*.55,1,v*1.08);rect(a-l,0,a+l,.5)
    elif ch=='Z':w=.66;bar(0,w,t);bar(0,w,b);diag(v*.72,h*.8,w-v*.72,1-h*.8,v*1.25)
    # ---- lower case
    elif ch=='a':w=.56;r=w-l;stem(w-v,0,X-.14);path((r,X-.2),(r-.15,xt),(l+.06,xt));path((r,.42),(l+.14,.42),(l,.30),(l,b+.12),(l+.14,b),(r-.14,b),(r,b+.13))
    elif ch=='b':w=.6;stem(0);oct(l,b,w-l,xt,.17)
    elif ch=='c':w=.54;cee(w,X)
    elif ch=='d':w=.6;stem(w-v);oct(l,b,w-l,xt,.17)
    elif ch=='e':w=.58;r=w-l;path((r,b+.09),(r-.15,b),(l+.16,b),(l,b+.17),(l,xt-.16),(l+.16,xt),(r-.16,xt),(r,xt-.16),(r,.37),(l,.37))
    elif ch=='f':w=.40;stem(.07,0,.84);path((.07+l,.8),(.07+l,.86),(.07+l+.12,t),(w,t));bar(0,w-.03,xt)
    elif ch=='g':w=.6;r=w-l;stem(w-v,DESC+.14,X);oct(l,b,r,xt,.17);path((r,DESC+.2),(r-.15,DESC+b),(l+.07,DESC+b))
    elif ch=='h':w=.58;r=w-l;stem(0);path((l,xt-.14),(l+.18,xt),(r-.14,xt),(r,xt-.14),(r,0))
    elif ch=='i':w=v;stem(0,0,X);rect(0,.83,v,1)
    elif ch=='j':w=.30;stem(w-v,DESC+.14,X);rect(w-v,.83,w,1);path((w-l,DESC+.2),(w-l-.11,DESC+b),(0,DESC+b))
    elif ch=='k':w=.56;stem(0);diag(v*.9,.19,w-l,X,v*1.1);diag(w-l,0,w*.42,.4,v*1.12)
    elif ch=='l':w=v;stem(0)
    elif ch=='m':
        w=.90;r=w-l;a=w/2;stem(0,0,X);path((l,xt-.14),(l+.14,xt),(a-.09,xt),(a,xt-.11),(a,0));path((a,xt-.14),(a+.14,xt),(r-.11,xt),(r,xt-.12),(r,0))
    elif ch=='n':w=.58;r=w-l;stem(0,0,X);path((l,xt-.14),(l+.18,xt),(r-.14,xt),(r,xt-.14),(r,0))
    elif ch=='o':w=.6;oct(l,b,w-l,xt,.18)
    elif ch=='p':w=.6;stem(0,DESC,X);oct(l,b,w-l,xt,.17)
    elif ch=='q':w=.6;stem(w-v,DESC,X);oct(l,b,w-l,xt,.17)
    elif ch=='r':w=.42;stem(0,0,X);path((l,xt-.17),(l+.17,xt),(w-.08,xt),(w,xt-.07))
    elif ch=='s':w=.52;ess(w,X)
    elif ch=='t':w=.42;r=w;path((.07+l,.91),(.07+l,b+.13),(.07+l+.11,b),(r,b));bar(0,r-.02,xt)
    elif ch=='u':w=.58;r=w-l;stem(w-v,0,X);path((l,X),(l,b+.15),(l+.15,b),(r-.19,b),(r,b+.16))
    elif ch=='v':w=.6;a=w/2;diag(a-.03,0,l,X);diag(a+.03,0,w-l,X)
    elif ch=='w':
        w=.90;k=v*.92;diag(w*.27,0,v*.5,X,k);diag(w*.29,0,w*.49,X,k);diag(w*.71,0,w*.51,X,k);diag(w*.73,0,w-v*.5,X,k)
    elif ch=='x':w=.58;diag(v*.56,0,w-v*.56,X,v*1.1);diag(w-v*.56,0,v*.56,X,v*1.1)
    elif ch=='y':w=.6;a=w/2;diag(a+.02,0,l,X);diag(a-.10,DESC,w-l,X,v*1.08)
    elif ch=='z':w=.52;bar(0,w,xt);bar(0,w,b);diag(v*.7,h*.8,w-v*.7,X-h*.8,v*1.2)
    # ---- digits and marks
    elif ch=='0':w=.64;oct(l,b,w-l,t,.24)
    elif ch=='1':w=.46;a=w-l-.04;rect(a-l,0,a+l,1);diag(.08,.70,a-.02,1,v*1.1)
    elif ch=='2':w=.64;r=w-l;path((l,t-.18),(l+.17,t),(r-.17,t),(r,t-.17),(r,.64),(l,b+.06),(l,b));bar(0,w,b)
    elif ch=='3':
        w=.64;r=w-l;path((l,t-.14),(l+.15,t),(r-.16,t),(r-.03,t-.14),(r-.03,.64),(r-.17,.52),(w*.3,.52))
        path((r-.17,.52),(r,.39),(r,b+.15),(r-.16,b),(l+.15,b),(l,b+.15))
    elif ch=='4':w=.70;a=w*.74;rect(a-l,0,a+l,1);bar(0,w,.27);diag(v*.55,.27,a-.01,1,v*1.05)
    elif ch=='5':
        w=.64;r=w-l;bar(l*.4,w-.03,t);rect(l*.4,.5,l*.4+v,t);path((l*.4+l,.55),(r-.18,.57),(r,.41),(r,b+.16),(r-.17,b),(l+.14,b),(l,b+.14))
    elif ch=='6':w=.64;r=w-l;oct(l,b,r,.6,.17);path((l,.4),(l,t-.26),(l+.24,t),(r-.04,t))
    elif ch=='7':w=.62;bar(0,w,t);diag(w*.28,0,w-v*.6,1-h*.6,v*1.18)
    elif ch=='8':w=.64;oct(l+.03,.52,w-l-.03,t,.15);oct(l,b,w-l,.52,.17)
    elif ch=='9':w=.64;r=w-l;oct(l,.40,r,t,.17);path((r,.6),(r,b+.26),(r-.24,b),(l+.04,b))
    elif ch=='&':
        w=.80;diag(w-v*.55,0,w*.22,.74,v*1.05)
        path((w*.22,.74),(w*.22,.86),(w*.34,t),(w*.50,t),(w*.62,.86),(w*.62,.73),(l,.34),(l,b+.12),(w*.27,b),(w*.50,b),(w*.70,.22),(w-l,.50))
    elif ch=="'":w=v;S.append(Polygon([(0,.68),(v*.55,.68),(v,1),(0,1)]))
    elif ch=='.':w=v;rect(0,0,v,v)
    elif ch=='-':w=.36;bar(0,w,.40)
    else:raise ValueError(f'letters: no glyph for {ch!r}')
    return w,S

def _tris(g):
    out=[]
    for tri in shapely.constrained_delaunay_triangles(g).geoms:
        c=np.array(orient(tri,1.).exterior.coords)[:3]
        a,b=c[1]-c[0],c[2]-c[0]
        if a[0]*b[1]-a[1]*b[0]>4e-5:out.append(c)
    return out

@lru_cache(None)
def glyph(ch,style='sans'):
    """(width, front triangles, side edges) in capital-height units, at most MAXTRI triangles when extruded."""
    v,h=STYLES[style];w,S=_strokes(ch,v,h)
    zmin,zmax=(DESC,1) if ch in 'gjpqy' else (-.09,1) if ch=='Q' else (0,1)
    g=shapely.union_all(S).intersection(box(-.05,zmin,w+.05,zmax))
    g=shapely.set_precision(g,.002).simplify(.007)
    polys=[orient(p,1.) for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>1e-3]
    front=[t for p in polys for t in _tris(p)];edges=[];serifs=[]
    for p in polys:
        for ring in [p.exterior,*p.interiors]:
            c=np.array(ring.coords)
            for a,b in zip(c,c[1:]):
                d=b-a;n=float(np.hypot(*d))
                if n>1e-4:edges.append((a,b,d[1]/n,-d[0]/n,n))
    if style=='serif' and ch not in "'.-&":
        e,f=.075,.085;wedges=[]
        for a,b,nx,nz,n in edges:
            if abs(nz)>.999 and .5*v<n<1.6*v and any(abs(a[1]-z)<.004 for z in(0,1,X,DESC)):   # end of a stem
                z=a[1];up=-f if nz>0 else f;x0,x1=sorted((a[0],b[0]))
                wedges+=[[(x0,z),(x0,z+up),(x0-e,z)],[(x1,z),(x1+e,z),(x1,z+up)]]
            elif abs(nx)>.999 and .6*h<n<1.4*h:                                               # end of an arm
                x=a[0];z0,z1=sorted((a[1],b[1]));back=-f if nx>0 else f
                for top in(1,X):
                    if abs(z1-top)<.004:wedges.append([(x,z0),(x+back,z0),(x,z0-e)])
                if abs(z0)<.004:wedges.append([(x,z1),(x,z1+e),(x+back,z1)])
        for q in wedges:
            rest=Polygon(q).difference(g)
            for p in getattr(rest,'geoms',[rest]):
                if p.geom_type=='Polygon' and p.area>8e-4 and len(front)+len(serifs)<MAXTRI-12:serifs+=_tris(p)
    front+=serifs
    # sides, as far as the triangle budget goes: undersides first, then flanks, tops last
    edges.sort(key=lambda s:(0 if s[3]<-.3 else 1 if s[3]<.7 else 2,-s[4]))
    sides=[(s[0],s[1]) for s in edges[:max(0,(MAXTRI-len(front))//2)]]
    return w,front,sides

def _gap(style):return .20 if style=='serif' else .13
def _norm(text):return text.replace('’',"'").replace('–','-')

def _layout(text,style):
    """-> (total width, [(char,left)], [(word left, word right, top)]) in capital-height units."""
    x=0;pos=[];words=[];start=None;top=X;g=_gap(style)
    for ch in _norm(text):
        if ch==' ':
            if start is not None:words.append((start,x-g,top));start=None;top=X
            x+=SPACE;continue
        if start is None:start=x
        if ch.isupper() or ch.isdigit() or ch in 'bdfhklt&':top=1
        pos.append((ch,x));x+=glyph(ch,style)[0]+g
    if start is not None:words.append((start,x-g,top))
    return (x-g if pos else 0),pos,words

def width(text,height,style='sans'):return _layout(text,style)[0]*height

def sign(m,text,x,y,z,height,yaw=0,depth=.08,slot='paint',color='#f2efe6',style='sans',lod=0):
    W,pos,words=_layout(text,style);c,s=math.cos(yaw),math.sin(yaw)
    def P(u,out,up):                      # u along the text, out from the wall, up
        return (x+u*c+out*s, y+u*s-out*c, z+up)
    f=GAP+depth;left=-W*height/2
    if lod:
        for a,b,top in words:
            u0,u1=left+a*height,left+b*height;z0,z1=.14*height,(top-.18)*height
            m.poly([P(u0,f,z0),P(u1,f,z0),P(u1,f,z1),P(u0,f,z1)],slot,color)
        return W*height
    for ch,at in pos:
        _,front,sides=glyph(ch,style);u=left+at*height
        for t in front:m.poly([P(u+px*height,f,pz*height) for px,pz in t],slot,color)
        for a,b in sides:
            A,B=(u+a[0]*height,a[1]*height),(u+b[0]*height,b[1]*height)
            m.poly([P(A[0],GAP,A[1]),P(B[0],GAP,B[1]),P(B[0],f,B[1]),P(A[0],f,A[1])],slot,color)
    return W*height

def _slab(m,cx,cy,yaw,u0,u1,o0,o1,z0,z1,slot,color,skip=''):
    """A box in a turned frame: u along the wall, o = distance out from it."""
    from mesh import Mesh
    t=Mesh();t.box(u0,u1,-o1,-o0,z0,z1,slot,color,skip);m.add(t,(cx,cy,0),yaw)

def signband(m,text,x0,x1,y,z0,z1,yaw=0,depth=.04,slot='paint',color='#f2efe6',style='sans',lod=0,band='#2b3a35',band_slot='paint',proud=.07,margin=.2):
    """Returns the capital height used."""
    W,pos,_=_layout(text,style);cx=(x0+x1)/2;w=abs(x1-x0)
    low=DESC if any(ch in 'gjpqy' for ch,_ in pos) else 0
    hh=z1-z0;cap=min(hh*.64/(1-low),(w-2*margin)/max(W,1e-6))
    _slab(m,cx,y,yaw,-w/2,w/2,0,proud,z0,z1,band_slot,band,'b')
    base=(z0+z1)/2-cap*(1+low)/2;s,c=math.sin(yaw),math.cos(yaw)
    sign(m,text,cx+proud*s,y-proud*c,base,cap,yaw,depth,slot,color,style,lod)
    return cap

def blade(m,text,x,y,z,height=.28,yaw=0,depth=.015,slot='paint',color='#f2efe6',style='sans',lod=0,band='#2b3a35',band_slot='paint',standoff=.14,thick=.07):
    """Returns the distance the board reaches out from the wall."""
    W,pos,_=_layout(text,style);pad=.45*height;L=W*height+2*pad
    low=DESC if any(ch in 'gjpqy' for ch,_ in pos) else 0
    z0,z1=z+(low-.42)*height,z+1.42*height;c,s=math.cos(yaw),math.sin(yaw)
    _slab(m,x,y,yaw,-thick/2,thick/2,standoff,standoff+L,z0,z1,band_slot,band)
    if not lod:
        for za in(z0+.12*height,z1-.22*height):_slab(m,x,y,yaw,-.018,.018,0,standoff,za,za+.04,'metal','#3a3d40','fb')
    mid=standoff+L/2
    for side in(1,-1):
        u,o=side*thick/2,mid
        sign(m,text,x+u*c+o*s,y+u*s-o*c,z,height,yaw+side*math.pi/2,depth,slot,color,style,lod)
    return standoff+L
