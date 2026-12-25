"""Hull, benches, transom, fittings of a riveted 14 foot aluminium boat. x right, y forward, z up, metres.
Origin on the centre line, half way along the length, at the lowest point of the keel."""
import numpy as np,sys,os,json
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,os.path.join(H,'..','motorcycle')]
from importlib.util import spec_from_file_location as _s,module_from_spec as _m
_q=_s('boat_textures',H+'/textures.py');TX=_m(_q);_q.loader.exec_module(TX)
from meshlib import *
from scipy.interpolate import PchipInterpolator as Pc,LinearNDInterpolator as LN
LEN,BEAM=4.29,1.448;YA,YB=-LEN/2,LEN/2;TK=.0025;TILT=np.tan(np.radians(13));ALU,WHITE,BLK='#c9cbc9','#ffffff','#17181a'
# section amidships: half breadth, height, how far the pressed spray rail stands out
SEC=[(0,0,0),(.15,.018,0),(.33,.042,0),(.47,.066,0),(.555,.095,0),(.605,.140,0),(.625,.196,0),(.627,.200,.038),(.632,.214,.043),(.640,.238,.020),(.647,.262,0),(.668,.350,0),(.690,.450,0),(.707,.548,0)]
LOD_J=[None,[0,2,4,5,6,8,10,11,13],[0,4,8,13]];X0=np.array(SEC);GS=np.r_[0,np.cumsum(np.hypot(*np.diff(X0[:,:2],axis=0).T))];GS/=GS[-1]
T0=[0,.03,.08,.15,.22,.30,.38,.46,.54,.61,.68,.74,.79,.84,.88,.915,.948,.957,.970,.986,1.];LOD_T=[None,[0,.05,.11,.18,.26,.34,.42,.50,.58,.66,.74,.81,.87,.915,.948,.957,.98,1.],[0,.35,.68,.90,1.]]
# stem: forefoot curve, then a nearly straight stem that leans forward
b0,b1,b2,b3=np.array([YB-.66,.004]),np.array([YB-.17,.012]),np.array([YB-.085,.36]),np.array([YB-.012,.742])
_c=np.array([(1-t)**2*b0+2*t*(1-t)*b1+t*t*b2 for t in np.linspace(0,1,40)]+[b2+(b3-b2)*t for t in np.linspace(0,1,20)[1:]]);_l=np.r_[0,np.cumsum(np.hypot(*np.diff(_c,axis=0).T))];_l/=_l[-1]
stem=lambda q:np.stack([np.interp(q,_l,_c[:,0]),np.interp(q,_l,_c[:,1])],-1)
_qs=float(np.interp(.468,_c[30:,1],_l[30:]));SR=GS[8];q_of=Pc([0,.20,.42,SR,1],[0,.16,.40,_qs,1.])
def surf(s,t,rail=1.):
    """Point of the starboard skin: s from keel 0 to gunwale 1, t from transom 0 to stem 1."""
    s,t=np.broadcast_arrays(np.asarray(s,float),np.asarray(t,float));x=np.interp(s,GS,X0[:,0]);z=np.interp(s,GS,X0[:,1]);e=np.interp(s,GS,X0[:,2])*rail;S=stem(q_of(s))
    a=np.clip((s-.3)/.7,0,1);tm=.38;w0=.93-.06*a;p=1.55+.75*a
    f=np.where(t<tm,1-(1-w0)*(np.clip(tm-t,0,1)/tm)**2,1-(np.clip(t-tm,0,1)/(1-tm))**p)
    kz=2.9-.7*a;zz=z+(S[...,1]-z)*t**kz-.018*a*np.clip(tm-t,0,1)/tm;y0=YA+(.53-zz)*TILT;cut=np.clip((.957-t)/.008,0,1)*np.clip(f*14,0,1)
    return np.stack([x*f+e*cut,y0+(S[...,0]-y0)*t,zz],-1)
def normal(s,t):
    h=1e-3;a=surf(np.minimum(s+h,1),t)-surf(np.maximum(s-h,0),t);b=surf(s,np.minimum(t+h,1))-surf(s,np.maximum(t-h,0));n=np.cross(b,a);n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-9);return n*np.where(n[...,:1]*1.+0<-1e-9,-1,1) if 0 else n
_ss,_tt=np.meshgrid(np.linspace(0,1,70),np.linspace(0,.985,120));_P=surf(_ss,_tt,0.).reshape(-1,3)
_side=_ss.ravel()>.33;_w=LN(_P[_side][:,1:],_P[_side][:,0]);_bt=_ss.ravel()<.62;_b=LN(_P[_bt][:,:2],_P[_bt][:,2])
def wid(y,z):
    """Inner half breadth at a place along the boat and a height; without the pressed rail."""
    v=float(_w(y,z));return max(.0,(v if v==v else 0)-.007)
def floor(x,y):
    v=float(_b(abs(x),y));return (v if v==v else .1)+.003
def rail_t(t):return surf(np.ones_like(np.asarray(t,float)),t)
RIBS=[-1.62,-1.12,-.62,-.12,.38,.86,1.28]
def rivet_rows():
    """Rivets of one side as (s,t): stem band (two staggered rows), lap seam in the fore part (two rows), ribs, transom edge."""
    st=[];q=.022/1.1
    for i in range(62):
        s=.07+i*.0148
        if s<.985:st.append((s,1,.0040 if i%2 else .0092))
    seam=[]
    for i in range(40):
        t=.735+i*.0054;b=SR+.085+.37*np.clip((t-.78)/.17,0,1)**1.4
        seam+=[(b,t),(b+.030,t+.0039)] if b+.03<.97 else []
    rb=[(s,(y-YA)/LEN) for y in RIBS for s in np.linspace(.04,.40,11)];tr=[(s,.006) for s in np.linspace(.03,.97,30)];ch=[(q,t) for q in(SR+.075,SR-.10) for t in np.linspace(.01,.68 if q>SR else .93,110)]
    return dict(stem=st,seam=seam,rib=rb,transom=tr,chine=ch)
def hull(k):
    k.part='hull';L=k.lod;J=list(range(len(SEC))) if not L else LOD_J[L];T=T0 if not L else LOD_T[L];s=GS[J];m=len(J);n=len(T);full=2*m-1;V=[];UV=[]
    S,Q=np.meshgrid(s,T);A=surf(S,Q);NN=normal(S,np.minimum(Q,.985));tk=(TK,TK,.014)[L];B=A-NN*tk;B[-1]=A[-1]+[0,(-.007,-.007,-.07)[L],(0,0,.02)[L]];B[...,0]=np.maximum(B[...,0],0);B[:,0,0]=0;B[0,:,1]=A[0,:,1]+tk
    idx={};vid=lambda lay,i,c:(lay,i,c)
    def add(key,p):
        # both halves of the stem share one row of points
        if key[2]!=0 and key[1]==n-1:key=(key[0],key[1],abs(key[2]))
        if key not in idx:idx[key]=len(V);V.append(p)
        return idx[key]
    get=lambda lay,i,c:add((lay,i,c),(A if lay==0 else B)[i,abs(c)]*(1 if c>=0 else -1,1,1))
    F=[];W=[];cols=range(-(m-1),m-1);yn=lambda p:(p[1]-YA)/LEN
    def tri(a,b,c,reg,uvs):F.append((a,b,c));W.append([TX.uv(reg,*q) for q in uvs])
    for lay in(0,1):
        for i in range(n-1):
            for c in cols:
                q=[(i,c),(i+1,c),(i+1,c+1),(i,c+1)];ix=[get(lay,a,b) for a,b in q];sd=c>=0;reg=('hullS' if sd else 'hullP') if lay==0 else 'inner';u=[(yn(V[a]) if (sd or lay) else 1-yn(V[a]),s[abs(b)]) for a,(_,b) in zip(ix,q)]
                for t in(((0,1,3),(1,2,3)) if sd else ((0,1,2),(0,2,3))):
                    t=t if lay==0 else t[::-1];tri(*[ix[a] for a in t],reg,[u[a] for a in t])
    # transom: skin of the end with the low place for the motor, outside and inside
    zt=float(A[0,-1,2]);yt=lambda z:YA+(.53-z)*TILT;top=[(.44,zt-.004),(.33,zt-.012),(.262,NOTCH),(-.262,NOTCH),(-.33,zt-.012),(-.44,zt-.004)] if L<2 else [(.30,zt-.012),(.262,NOTCH),(-.262,NOTCH),(-.30,zt-.012)]
    tp=[[add(('t',lay,a),np.array([x,yt(z)+(tk if lay else 0),z])) for a,(x,z) in enumerate(top)] for lay in(0,1)]
    for lay in(0,1):
        ring=[get(lay,0,c) for c in range(-(m-1),m)]+tp[lay];P=np.array([[V[a][0],V[a][2]] for a in ring]);pg=Polygon(P)
        for t in shapely.constrained_delaunay_triangles(pg).geoms:
            c=np.array(shapely.geometry.polygon.orient(t).exterior.coords)[:3];ids=[ring[int(np.argmin(((P-p)**2).sum(1)))] for p in c];ids=ids if lay==0 else ids[::-1];tri(*ids,'hullS' if lay==0 else 'inner',[(.02+.18*(V[a][0]+.7)/1.4+.10,(.43+.21*V[a][2]) if lay else (.58+.25*V[a][2])) for a in ids])
    ro,ri=[[get(l,i,m-1) for i in range(n)]+[get(l,i,-(m-1)) for i in range(n-2,-1,-1)]+tp[l][::-1] for l in(0,1)]
    for a in range(len(ro)):b=(a+1)%len(ro);w=[(.5,.99)]*3;tri(ro[a],ri[b],ri[a],'inner',w);tri(ro[a],ro[b],ri[b],'inner',w)
    p=k.raw(np.array(V),F,'alu',WHITE,uv=np.array(W),smooth=38 if not L else 50,name='hull skin');return p
NOTCH=.386
def rivet(k,p,n,r=.0052,h=.0028,c='#d3d4d2'):k.lathe([(r,-.0005),(r*.72,h*.8),(0,h)],p,n,'alu',c,n=5,closed=False,smooth=80,name='rivet')
def fittings(k):
    k.part='hull';L=k.lod
    # gunwale: rounded extrusion on the edge, both sides, meeting under the bow casting
    t=np.array(T0[1:-2] if not L else LOD_T[L][:-1]);t[0]=.004;t=np.r_[t,.985] if L==2 else t;G=rail_t(t);G=G+[.0035,0,0]
    for s in(1,-1):
        if L:
            k.grid([[g*(s,1,1)+[s*a,0,b] for a,b in((.012,-.012),(.004,.015),(-.014,-.004))] for g in G],'alu',ALU,smooth=70,name='gunwale');continue
        k.tube(G*(s,1,1),.0155 if L<2 else .02,'alu',ALU,n=9 if not L else 5 if L==1 else 3,lim=.8,name='gunwale',flat=.9)
        if not L:
            k.tube(rail_t(t)*(s,1,1)+[s*.006,0,-.020],.0055,'alu','#b9bbb9',n=4,lim=2,name='gunwale lip')
    if L==2:
        k.grid([[(-.045,YB-.26,.70),(.17,YB-.26,.70),(.17,YB-.26,.715),(-.17,YB-.26,.715)],[(-.01,YB+.004,.745),(.01,YB+.004,.745),(.01,YB+.004,.76),(-.01,YB+.004,.76)]],'cast','#a8a494',name='bow cap') if 0 else None;return
    # keel and two strips along the bottom
    ks=np.linspace(.015,1,16 if not L else 5);K=np.vstack([surf(0.*ks,ks),surf(np.linspace(.02,.97,22 if not L else 6),np.ones(22 if not L else 6))]);K[:16 if not L else 5,2]-=.004;K[16 if not L else 5:]+=[0,.003,0];k.tube(K,.0085,'alu','#b9bbb8',n=6 if not L else 4,lim=1.5,name='keel and stem bar')
    if not L:
        for s in(1,-1):
            q=np.linspace(.02,.80,9);k.tube(surf(np.full(9,.16),q)*(s,1,1)-[0,0,.003],.006,'alu','#b4b6b3',n=4,lim=1,name='bottom strip')
    # bow casting: three-cornered plate with a hand hole and turned-down edges
    y0,y1=YB-.285,YB+.012;gy=np.linspace(y0,y1-.03,6 if not L else 3);tt=lambda y:np.interp(y,rail_t(np.linspace(.8,1,60))[:,1],np.linspace(.8,1,60));o=[(float(rail_t(tt(y))[0])+.023,y) for y in gy]+[(.022,y1-.010),(.010,y1)]
    out=[(a,b) for a,b in o]+[(-a,b) for a,b in o[::-1]];rear=[(-o[0][0]+.045,y0-.002),(-.055,y0+.085),(-.02,y0+.10),(.02,y0+.10),(.055,y0+.085),(o[0][0]-.045,y0-.002)] if not L else [(0,y0+.09)]
    from shapely.geometry import LineString;g=Polygon(out+rear)
    if not L:g=g.difference(LineString([(-.055,y0+.128),(.055,y0+.128)]).buffer(.011,quad_segs=2))
    zc=lambda y:float(np.interp(y,rail_t(np.linspace(.7,1,60))[:,1],rail_t(np.linspace(.7,1,60))[:,2]));p=k.plate(g,.010,.020,lambda a,b,h:V3(a,b,zc(b)+h),'cast',WHITE,bevel=.004 if not L else 0,smooth=35,name='bow casting');castuv(p)
    if not L:
        for s in(1,-1):
            p=k.grid([[(s*(a+d),b,zc(b)+h) for d,h in((-.001,.016),(.003,.012),(.003,-.030),(-.001,-.030))] for a,b in o],'cast',WHITE,smooth=35,name='bow casting edge');castuv(p)
            for i in(1,3):a,b=o[i];rivet(k,V3(s*(a+.003),b,zc(b)-.012),(s,.25,0),.006,.003,'#8d8b80')
    # corner castings at the transom
    for s in(1,-1):
        q=rail_t(np.array([.003,.045]))*(s,1,1);x,y,z=q[0];p=k.plate([(x+s*.016,y-.018),(x+s*.018,y+.150),(x-s*.022,y+.155),(x-s*.045,y+.030),(x-s*.21,y+.026),(x-s*.215,y-.018)],.004,.018,lambda a,b,h:V3(a,b,z+h-.06*max(0,abs(x)-abs(a))),'cast','#d8d6cc',bevel=.004 if not L else 0,name='corner casting');castuv(p)
    # bow eye
    e=stem(.62);k.lathe([(.010,-.006),(.010,.010),(.006,.012),(.006,.022)],(0,e[0],e[1]),(0,1,-.1),'steel','#a7a08c',n=8,name='bow eye stud')
    if not L:k.tube([(0,e[0]+.040+.018*np.cos(a),e[1]-.004+.018*np.sin(a)) for a in np.linspace(0,2*np.pi,13)],.0052,'steel','#a7a08c',n=6,lim=5,name='bow eye')
    # benches: painted boxes that follow the skin; the middle one has a plank on top
    for y0,y1,z1,zb,nm in((-1.66,-1.36,.345,.10,'stern bench'),(-.135,.155,.350,.075,'middle bench')):
        O=[]
        for y in(y0,y1):
            zz=[z1,.30,.255,.18,zb] if not L else [z1,.24,zb];h=[(max(.2,min(wid(y,z),wid(y,z1)+(z-z1)*.02 if z>.17 else 9)),z) for z in zz];h=[(w*(.92 if L and z==zb else 1),z) for w,z in h];h=[(w,max(z,floor(w,y))) for w,z in h];O.append([(w,y,z) for w,z in h]+[(-w,y,z) for w,z in h[::-1]])
        p=k.grid(O,'bench',WHITE,smooth=20,name=nm);bx(p,'bench')
        if not L:
            for sy in(y0+.012,y1-.012):[rivet(k,V3(x,sy,z1),(0,0,1),.0045,.002,'#9aa09f') for x in(-.55,-.35,-.12,.12,.35,.55)] if nm[0]=='s' else None
    w=min(wid(-.155,.352),wid(.165,.352))-.012;O=[[(x,y,.352+.010*(1-(x/w)**2)+h) for y,h in((-.155,0),(.165,0),(.165,.024),(-.155,.024))] for x in w*np.linspace(-1,1,7 if not L else 3)]
    p=k.grid(O,'bench','#f2f4f2',smooth=25,name='plank');bx(p,'bench')
    ya,yb=1.02,1.70;O=[]
    for h in(0,.022):O.append([(s*wid(y,.415+h)*.995,y,.405+h) for s,ys in((1,(ya,ya+.2,ya+.42,yb)),(-1,(yb,ya+.42,ya+.2,ya))) for y in ys])
    p=k.grid(O,'bench','#e9ebe8',smooth=25,name='bow seat');bx(p,'bench');q=wid(ya+.03,.36);k.box((0,ya+.03,.30),(q*1.55,.012,.215),'bench',WHITE,name='bow seat front');bx(k.P[-1],'bench')
    # transom board, bolts, drain plug
    yt=lambda z:YA+(.53-z)*TILT;P=[(-.50,.265),(.50,.265),(.535,.350),(.545,.497),(.345,.503),(.268,NOTCH+.003),(-.268,NOTCH+.003),(-.345,.503),(-.545,.497),(-.535,.350)];p=k.plate(P,.004,.030,lambda a,b,h:V3(a,yt(b)+h,b),'wood',WHITE,bevel=.003 if not L else 0,smooth=20,name='transom board');setuv(p,'wood',lambda V:((V[:,0]+.55)/1.1,(V[:,2]-.26)/.25))
    k.plate([(-.262,NOTCH-.005),(.262,NOTCH-.005),(.262,NOTCH-.110),(-.262,NOTCH-.110)],-.003,-.0002,lambda a,b,h:V3(a,yt(b)+h,b),'alu','#b5b7b4',name='motor plate')
    if not L:
        for x,z in((-.42,.33),(-.42,.355),(.42,.33),(.42,.355),(-.47,.47),(.47,.47),(-.38,.485),(.38,.485)):k.bolt((x,yt(z)+.030,z),(0,1,TILT),.0065,.004,color='#b9b7ae')
        k.lathe([(.014,0),(.014,.005),(.008,.007),(.008,.016),(0,.017)],(.12,yt(.085)-.001,.085),(0,-1,-.2),'steel','#9c8f66',n=9,name='drain plug')
        for y in RIBS:
            w=wid(y,floor(.5,y)+.012) if y<1 else .75*wid(y,floor(.25,y)+.03);X=np.linspace(-w*.90,w*.90,9);k.grid([[(x,y+a,floor(x,y)+h) for a,h in((-.022,.0035),(-.013,.018),(.013,.018),(.022,.0035))] for x in X],'alu','#a3a5a2',smooth=25,name='rib')
        # rivets that stand out: stem band, seam in the fore part, upper edge of the transom
        rv=rivet_rows()
        for s in(1,-1):
            for a,_,d in rv['stem']:
                P0=stem(q_of(a));tt_=1-d;p=surf(a,tt_);n=normal(np.array(a),np.array(min(tt_,.985)));rivet(k,p*(s,1,1),n*(s,1,1))
            for a,b in rv['seam']:p=surf(a,b);n=normal(np.array(a),np.array(b));rivet(k,p*(s,1,1),n*(s,1,1))
            for z in np.linspace(.12,.48,9):
                x=wid(YA+.06,z)*.985;rivet(k,V3(s*(x-.018),yt(z)-.0002,z),(0,-1,-TILT))
    # oarlock sockets on the gunwale, two pairs of brackets; one folded lever as in the picture
    for s in(1,-1):
        G=rail_t(np.array([(LOCK-YA)/LEN]))[0]*(s,1,1);k.box(G+[-s*.016,0,-.012],(.030,.085,.040),'cast','#6d6e6a',bevel=.005,name='oarlock socket');k.lathe([(.013,0),(.013,.012),(.0085,.012),(.0085,.003),(0,.003)],G+[-s*.014,0,.008],(0,0,1),'steel','#8c8d89',n=9,name='oarlock tube')
        if not L:
            G=rail_t(np.array([(-.72-YA)/LEN]))[0]*(s,1,1);k.box(G+[-s*.012,0,-.024],(.016,.055,.034),'black','#1f2021',bevel=.003,name='rod clip');k.box(G+[-s*.024,.012,-.020],(.012,.012,.026),'black','#1f2021',name='rod clip')
    if not L:
        G=rail_t(np.array([(.02-YA)/LEN]))[0]*(-1,1,1);k.box(G+[.10,.02,-.165],(.19,.022,.004),'steel','#b2b0a4',R=rotm((0,1,0),.12)@rotm((0,0,1),.35),name='folded bracket')
        k.tube(spline([(.05,YB-.17,.735),(.035,YB-.16,.755),(-.01,YB-.165,.758),(-.035,YB-.175,.742),(-.06,YB-.21,.700),(-.09,YB-.30,.63),(-.05,YB-.40,.46),(.06,YB-.46,.443)],4),.0052,'rope','#1f8a5c',n=6,lim=6,name='bow line');ropeuv(k.P[-1])
        k.tube(spline([(-.400,yt(.49)-.045,.36),(-.402,yt(.49)-.034,.47),(-.405,yt(.50)+.012,.512),(-.408,yt(.48)+.040,.475),(-.402,yt(.40)+.042,.39),(-.415,yt(.3)+.045,.29),(-.400,yt(.2)+.05,.19),(-.370,yt(.1)+.09,.095),(-.30,yt(.1)+.16,.075)],4),.0065,'rope','#9b8462',n=6,lim=6,name='stern line');ropeuv(k.P[-1])
        c=V3(-.42,.62,floor(.42,.62)+.004);k.raw([c+[a,b,h] for a,b,h in((0,0,0),(.022,.012,.010),(.040,.002,.004),(.026,-.014,.011),(.055,.0,.012))],[(0,3,2),(0,2,1),(3,4,2),(2,4,1),(0,2,3),(0,1,2),(3,2,4),(2,1,4)],'bench','#7a4a22',closed=False,smooth=5,name='dry leaf')
LOCK=-.36
def castuv(p):
    V=p['V'][p['F']];n=np.abs(np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0])).argmax(1)[:,None];x,y,z=V[...,0]+.72,V[...,1]-V[...,1].min(),V[...,2]-V[...,2].min();a=np.where(n==1,x,y);b=np.where(n==2,x*.5,z+.3);p['uv']=np.stack(TX.uv('cast',np.clip(a/.75,0,1),np.clip(b/.75,0,1)),-1)
def bx(p,reg):
    """Flat paint projected from the main direction of each face, a metre and a half along the bench."""
    V=p['V'][p['F']];n=np.abs(np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]));up=n.argmax(1)==2;b=np.where(up[:,None],V[...,1]-V[...,1].min(),V[...,2]-V[...,2].min());b=b/max(b.max(),.3);a=(V[...,0]+.75)/1.5;p['uv']=np.stack(TX.uv(reg,a,.02+b*.96),-1)
def ropeuv(p):
    V=p['V'];s=np.linspace(0,1,2);d=V-V.mean(0);e=np.linalg.svd(d,full_matrices=False)[2][0];L=(V-V[0])@e;setuv(p,'rope',lambda Q:(((Q-V[0])@e-L.min())/(L.max()-L.min()+1e-6),(Q[:,2]*40)%1))
def setuv(p,name,f):
    V=p['V'][p['F']].reshape(-1,3);u,v=TX.uv(name,*f(V));p['uv']=np.stack([u,v],-1).reshape(-1,3,2);return p
