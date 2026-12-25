"""Grace Episcopal Church, Boltwood Avenue (toa-9413).
KNOWN: Henry Dudley of New York, "13th century English" Gothic; grey gneiss (Leverett; one account Pelham);
consecrated 1866, tower 1868, with clock and bell (search summaries, not checked against a photograph).
MEASURED: footprint ring; the 2015 USGS lidar already in .cache/roof-scan (sampled with out/tmp/common_east/scan.py):
nave ridge about 16 m running east-west at y=-8.6 with steep slopes and low aisle roofs; square flat-topped tower
about 22 m at the SOUTH-WEST corner; small north-south gable at the south-east of the nave; parish rooms
north-west at 9-10 m; low link east; flat hall 6 m with a north-south gable 10 m.
INFERRED: west porch from the ring bump at the nave axis.
INVENTED: every window, buttress, door and bay count, slate and stone colours, parapet and pinnacles, clock faces,
everything on the parish wing and east hall, basement windows, steps. No photograph was seen.
SLOPE: Boltwood Avenue lies west and about 4 m above the east end (game terrain). SEAT puts the floor at the west door;
the link and east hall step 2.2 m down and the downhill walls show a basement storey."""
import math,os,sys
from mesh import Mesh
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common_east_parts import *

NAME='common_east_church';IDS=['toa-9413']
SEAT={'toa-9413':1.7};FOOT=-3.4          # walls run below the lowest ground (-3.0 once seated)
EAST=-2.2
_dz=[0]
STONE=['#8a8b86','#81837f','#918f86','#86827a','#858889','#8c8b85','#7c7b75'];DRESS='#b0aa9b';DRESS2='#9d978a';SLATE='#444950';SLATE2='#4c5158'
GLASS='#263039';LEAD='#15181b';OAK='#5a3a2a';IRON='#26282a';COPPER='#4f6f66';MEMB='#5f5e5a'
T=tones(STONE,11)

def opening(f,o):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];cx=(x0+x1)/2;w=x1-x0;kind=o.get('kind','win')
    dp=o.get('dp',.42 if kind=='door' else .28)
    reveals(f,o,dp,DRESS2,'stone',OAK if kind=='door' else o.get('glass',GLASS),'wood' if kind=='door' else 'glass')
    y=dp-.025
    if o['shape']=='round':
        cz=(z0+z1)/2;r=w/2;P=outline(o);O=[(cx+(x-cx)*(1+.28/r),cz+(z-cz)*(1+.28/r)) for x,z in P]
        for i in range(20):
            j=(i+1)%20
            f.poly([(P[i][0],-.07,P[i][1]),(O[i][0],-.07,O[i][1]),(O[j][0],-.07,O[j][1]),(P[j][0],-.07,P[j][1])],'stone',DRESS)
            f.poly([(O[i][0],-.07,O[i][1]),(O[i][0],0,O[i][1]),(O[j][0],0,O[j][1]),(O[j][0],-.07,O[j][1])],'stone',DRESS2)
        ring=lambda rr,n:[(cx+rr*math.cos(2*math.pi*i/n),cz+rr*math.sin(2*math.pi*i/n)) for i in range(n)]
        for a,b in zip(ring(r-.06,20),ring(r-.06,20)[1:]+ring(r-.06,20)[:1]):bar(f,a,b,.13,y,DRESS,'stone')
        C=ring(r*.3,10)
        for a,b in zip(C,C[1:]+C[:1]):bar(f,a,b,.09,y-.012,DRESS,'stone')
        for i in range(8):
            t=math.pi*i/4+.001
            bar(f,(cx+r*.3*math.cos(t),cz+r*.3*math.sin(t)),(cx+(r-.08)*math.cos(t),cz+(r-.08)*math.sin(t)),.08,y-.006,DRESS,'stone')
        return
    if o['shape']=='lancet':
        zs=o['spring'];A=arch_pts(o);B=arch_pts(o,grow=o.get('hood',.22))
        strip(f,A,B,.07,DRESS,'stone',DRESS2)                                   # hood mould
        for x,s in (((x0,-1),(x1,1)) if o.get('quoin',True) else ()):              # jamb quoins
            z=z0;k=0
            while z<zs-.05:
                h=min(.34,zs-z);ww=.34 if k%2 else .2
                q(f,*sorted((x,x+s*ww)),z,z+h-.02,.018,DRESS if k%2 else DRESS2,'stone');z+=h;k+=1
    else:
        bx(f,x0-.14,x1+.14,0,.06,z1,z1+.26,DRESS,'stone')
    if kind=='door':
        for i in range(1,int(w/.22)):
            x=x0+i*w/int(w/.22);q(f,x-.008,x+.008,z0,o.get('spring',z1),-dp+.008,'#3c261b','wood')
        bar(f,(cx,z0),(cx,z1-.06),.05,dp-.03,IRON,'metal')
        for z in (z0+.45,z0+1.75):
            for a,b in ((x0+.05,cx-.14),(cx+.14,x1-.05)):bar(f,(a,z),(b,z),.07,dp-.04,IRON,'metal')
        for x in (cx-.14,cx+.14):bx(f,x-.035,x+.035,-dp,-dp+.08,z0+1.0,z0+1.12,'#8a7a4a','metal')
        return
    bx(f,x0-.12,x1+.12,0,.11,z0-.16,z0,DRESS,'stone')                           # sill
    if o['shape']=='lancet':
        zs=o['spring'];A=arch_pts(o)
        if w>1.3:                                                               # two lights and an eye
            bar(f,(cx,z0),(cx,zs+w*.28),.11,y,DRESS,'stone')
            for a,b in ((x0,cx),(cx,x1)):
                s=dict(x0=a+.02,x1=b-.02,spring=zs-.25);P=arch_pts(s,3)
                for u,v in zip(P,P[1:]):bar(f,u,v,.07,y-.012,DRESS,'stone')
            E=[(cx+w*.14*math.cos(2*math.pi*i/8),zs+w*.5+w*.14*math.sin(2*math.pi*i/8)) for i in range(8)]
            for a,b in zip(E,E[1:]+E[:1]):bar(f,a,b,.07,y-.006,DRESS,'stone')
        else:bar(f,(cx,z0),(cx,z1-.05),.035,y,LEAD,'metal')
        z=z0+.55
        while z<zs-.1:bar(f,(x0,z),(x1,z),.035,y-.003,LEAD,'metal');z+=.6
        for u,v in zip(A,A[1:]):
            bar(f,(cx+(u[0]-cx)*.9,zs+(u[1]-zs)*.93),(cx+(v[0]-cx)*.9,zs+(v[1]-zs)*.93),.07,y-.009,'#6d6a62','wood')
    else:
        bar(f,(cx,z0),(cx,z1),.07,y,DRESS,'stone');bar(f,(x0,z0+(z1-z0)*.6),(x1,z0+(z1-z0)*.6),.06,y-.008,DRESS,'stone')

def W(m,p0,p1,z0,z1,ops=(),lod=0,plinth=True,base=()):
    """base: (s,w) of the basement windows, along the wall from p0, where the ground falls away."""
    if z0==-1.2:z0=FOOT-_dz[0]
    def fn(f,L):
        o=list(ops(L)) if callable(ops) else list(ops)
        low=[rect(s,w,-1.45,-.65) for s,w in (base(L) if callable(base) else base)]
        wall(f,L,z0,z1,T,o+low,lod,'stone',opening,course=None if lod else .72,block=None if lod else 2.1)
        if not lod and plinth and z0<0:
            a=0
            for g0,g1 in sorted((w['x0']-.25,w['x1']+.25) for w in o if w['z0']<.9)+[(L,L)]:
                if g0-a>.05:bx(f,a,g0,0,.07,-.06,.75,DRESS2,'stone','b')
                a=max(a,g1)
            a=0
            for g0,g1 in sorted((w['x0']-.14,w['x1']+.14) for w in low)+[(L,L)]:
                if g0-a>.05:bx(f,a,g0,0,.11,z0,-.14,STONE[6],'stone','bd')
                a=max(a,g1)
            for w in low:bx(f,w['x0']-.14,w['x1']+.14,0,.11,z0,w['z0']-.16,STONE[6],'stone','bd')
    face(m,p0,p1,fn)

def buttress(m,p,n,z_top,w=.6,d=.36,lod=0):
    """Stepped buttress on wall point p with outward normal n."""
    f=Mesh()
    z1=z_top*.55
    if lod:bx(f,-w/2,w/2,0,d*.8,FOOT,z_top,STONE[1],'stone','bd')
    else:
        for a,b,za,zb in ((0,d,FOOT,z1),(0,d*.62,z1,z_top-.35)):
            bx(f,-w/2,w/2,a,b,za,zb,STONE[1],'stone','bdu')
        for dd0,dd1,zz,h in ((d,d*.62,z1,.4),(d*.62,0,z_top-.35,.45)):           # sloped weatherings
            f.poly([(-w/2-.03,-dd0,zz),(w/2+.03,-dd0,zz),(w/2+.03,-dd1,zz+h),(-w/2-.03,-dd1,zz+h)],'stone',DRESS)
            for s in (-1,1):
                t=[(s*w/2,-dd0,zz),(s*w/2,-dd1,zz),(s*w/2,-dd1,zz+h)]
                f.poly(t if s>0 else t[::-1],'stone',DRESS2)
    m.add(f,at=(p[0],p[1],0),yaw=math.atan2(n[0],-n[1]))

def coping(m,pa,apex,pb,lod=0,t=.34,up=.28):
    """Raised stone coping up one rake and down the other; pa, apex, pb = (x,y,z) on the gable wall."""
    ax=(1,0,0) if abs(pa[1]-pb[1])>abs(pa[0]-pb[0]) else (0,1,0)
    for a,b in ((pa,apex),(apex,pb)):
        o=[(a[0]+ax[0]*s,a[1]+ax[1]*s,a[2]) for s in (-t/2,t/2)];e=[(b[0]+ax[0]*s,b[1]+ax[1]*s,b[2]) for s in (-t/2,t/2)]
        U=lambda p:(p[0],p[1],p[2]+up)
        fs=[[U(o[0]),U(o[1]),U(e[1]),U(e[0])],[o[0],U(o[0]),U(e[0]),e[0]],[o[1],e[1],U(e[1]),U(o[1])]]
        for P in fs:
            u=[P[1][i]-P[0][i] for i in range(3)];v=[P[2][i]-P[0][i] for i in range(3)]
            nrm=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
            c=[sum(p[i] for p in P)/4-(o[0][i]+o[1][i]+e[0][i]+e[1][i])/4-(up/2 if i==2 else 0) for i in range(3)]
            if sum(nrm[i]*c[i] for i in range(3))<0:P=P[::-1]
            m.poly(P,'stone',DRESS)
    if not lod:
        for p in (pa,pb):m.box(p[0]-.27,p[0]+.27,p[1]-.27,p[1]+.27,p[2]-.25,p[2]+up+.14,'stone',DRESS,'')

def cross(m,x,y,z,axis='x'):
    m.box(x-.07,x+.07,y-.07,y+.07,z,z+1.0,'stone',DRESS,'d')
    if axis=='x':m.box(x-.06,x+.06,y-.32,y+.32,z+.55,z+.68,'stone',DRESS,'')
    else:m.box(x-.32,x+.32,y-.06,y+.06,z+.55,z+.68,'stone',DRESS,'')

def lean(m,x0,x1,y_eave,y_wall,z_eave,z_wall,lod=0,over=.25):
    """Aisle roof from the low eave up to the nave wall."""
    s=1 if y_eave>y_wall else -1;ye=y_eave+s*over;ze=z_eave-over*(z_wall-z_eave)/abs(y_wall-y_eave)
    P=[(x0,ye,ze),(x1,ye,ze),(x1,y_wall,z_wall),(x0,y_wall,z_wall)]
    m.poly(P if s<0 else P[::-1],'roof_slate',SLATE2)
    if not lod:
        m.poly([(p[0],p[1],p[2]-.13) for p in (P[::-1] if s<0 else P)],'wood',DRESS2)
        E=[(x0,ye,ze-.13),(x1,ye,ze-.13),(x1,ye,ze),(x0,ye,ze)]
        m.poly(E if s<0 else E[::-1],'metal',COPPER)

def flat(m,x0,x1,y0,y1,top,lod=0):
    """Deck and coping of a flat roof inside walls that reach `top`."""
    if lod:m.poly([(x0,y0,top-.1),(x1,y0,top-.1),(x1,y1,top-.1),(x0,y1,top-.1)],'roof_membrane',MEMB);return
    z=top-.45;i=.3
    m.poly([(x0+i,y0+i,z),(x1-i,y0+i,z),(x1-i,y1-i,z),(x0+i,y1-i,z)],'roof_membrane',MEMB)
    R=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)];I=[(x0+i,y0+i),(x1-i,y0+i),(x1-i,y1-i),(x0+i,y1-i)]
    for k in range(4):
        j=(k+1)%4
        m.poly([(*R[k],top),(*R[j],top),(*I[j],top),(*I[k],top)],'stone',DRESS)
        m.poly([(*I[j],z),(*I[k],z),(*I[k],top),(*I[j],top)],'stone',DRESS2)

def row(n,a,b,fn):
    return [fn(a+(b-a)*(i+.5)/n) for i in range(n)]

# ------------------------------------------------------------ tower
TX0,TX1,TY0,TY1=-26.75,-22.65,-19.1,-14.75
def tower(m,lod):
    C=[(TX0,TY0),(TX1,TY0),(TX1,TY1),(TX0,TY1)]
    for i in range(4):
        a,b=C[i],C[(i+1)%4];L=math.dist(a,b);c=L/2;vis=i in (0,3)      # 0 south, 3 west
        def ops(L_,i=i,c=c,vis=vis):
            o=[]
            if vis:
                o.append(lancet(c,1.0,1.7,3.6))
                o.append(lancet(c,.6,7.2,9.2))
            if i in(1,2):o.append(lancet(c,.6,11.0,11.9))
            for dx in (-.62,.62):o.append(lancet(c+dx,.8,15.6,18.0,glass='#17191a',dp=.45,hood=.18,quoin=False))
            return o
        W(m,a,b,-1.2,20.3,ops,lod)
        def trim(f,L_,i=i,c=c,vis=vis):
            if lod:return
            for dx in (-.62,.62):                                          # belfry louvres
                z=15.85
                while z<18.3:
                    f.poly([(c+dx-.4,.06,z),(c+dx+.4,.06,z),(c+dx+.4,.3,z+.2),(c+dx-.4,.3,z+.2)],'wood','#53564f');z+=.34
            if i in (0,3):                                                 # clock
                cz=13.2;r=.82
                P=[(c+r*math.cos(2*math.pi*k/16),cz+r*math.sin(2*math.pi*k/16)) for k in range(16)]
                f.poly([(x,-.05,z) for x,z in P],'paint','#1f2a33')
                for k in range(16):bar(f,P[k],P[(k+1)%16],.16,-.085,DRESS,'stone')
                for k in range(12):
                    t=k*math.pi/6
                    bar(f,(c+.52*math.cos(t),cz+.52*math.sin(t)),(c+.68*math.cos(t),cz+.68*math.sin(t)),.05,-.07,'#cfb86a','metal')
                bar(f,(c,cz),(c-.33,cz+.2),.07,-.09,'#cfb86a','metal');bar(f,(c,cz),(c+.1,cz+.6),.05,-.1,'#cfb86a','metal')
        face(m,a,b,trim)
    # string courses, parapet, merlons, pinnacles
    for z0,z1,p in ((6.2,6.45,.1),(11.0,11.0,0),(15.2,15.45,.1),(19.9,20.3,.2)):
        if z1>z0:
            if not lod:m.box(TX0-p,TX1+p,TY0-p,TY1+p,z0,z1,'stone',DRESS,'')
    X0,X1,Y0,Y1=TX0-.1,TX1+.1,TY0-.1,TY1+.1
    if lod:
        m.box(X0,X1,Y0,Y1,20.3,21.4,'stone',STONE[0],'d')
    else:
        m.poly([(X0+.3,Y0+.3,20.45),(X1-.3,Y0+.3,20.45),(X1-.3,Y1-.3,20.45),(X0+.3,Y1-.3,20.45)],'roof_membrane',MEMB)
        for bxx in ((X0,X1,Y0,Y0+.3),(X0,X1,Y1-.3,Y1),(X0,X0+.3,Y0+.3,Y1-.3),(X1-.3,X1,Y0+.3,Y1-.3)):
            m.box(*bxx,20.3,21.0,'stone',STONE[2],'d')
        n=3
        for k in range(n):
            u=X0+.75+k*(X1-X0-1.5-.6)/(n-1)
            for yy in (Y0,Y1-.3):
                m.box(u,u+.6,yy,yy+.3,21.0,21.55,'stone',STONE[2],'d');m.box(u-.04,u+.64,yy-.04,yy+.34,21.55,21.65,'stone',DRESS,'')
            v=Y0+.75+k*(Y1-Y0-1.5-.6)/(n-1)
            for xx in (X0,X1-.3):
                m.box(xx,xx+.3,v,v+.6,21.0,21.55,'stone',STONE[2],'d');m.box(xx-.04,xx+.34,v-.04,v+.64,21.55,21.65,'stone',DRESS,'')
    for x in (TX0+.12,TX1-.12):
        for y in (TY0+.12,TY1-.12):
            m.box(x-.24,x+.24,y-.24,y+.24,20.3,21.9,'stone',DRESS,'d')
            if not lod:m.lathe([(.34,21.9),(.3,22.05),(0,22.9)],4,(x,y),'stone',DRESS,False)
    # angle buttresses
    for p,n in (((TX0+.35,TY0),(0,-1)),((TX0,TY0+.35),(-1,0)),((TX1-.35,TY0),(0,-1)),((TX1,TY0+.35),(1,0)),
                ((TX0,TY1-.35),(-1,0))):
        buttress(m,p,n,14.6,.62,.38,lod)

def build(b,lod,m,pieces):
    tower(m,lod)
    # ---- nave: walls, steep roof, gables
    W(m,(-27.35,-4.6),(-27.35,-12.6),-1.2,10.0,lambda L:[lancet(.95,.62,2.2,4.6),lancet(L-.95,.62,2.2,4.6)],lod)
    # west gable with the round window: a square panel with the hole, then the raking triangle round it
    def gab(f,L):
        r=1.3;cz=11.55;x0,x1=L/2-r,L/2+r;z0,z1=10.0,cz+r
        h=lambda x:10.0+(L/2-abs(x-L/2))*(15.75-10.0)/(L/2)
        if lod:
            f.poly([(0,0,10.0),(L,0,10.0),(L/2,0,15.75)],'stone',STONE[0])
            f.poly([(x,-.03,z) for x,z in outline(rose(L/2,cz,r))],'glass','#333d44');return
        o=rose(L/2,cz,r)
        f.poly([(0,0,10),(x0,0,10),(x0,0,h(x0))],'stone',STONE[0]);f.poly([(x1,0,10),(L,0,10),(x1,0,h(x1))],'stone',STONE[3])
        if o['z0']>10.0:f.poly([(x0,0,10),(x1,0,10),(x1,0,o['z0']),(x0,0,o['z0'])],'stone',STONE[1])
        P=outline(o);cx=L/2
        for k,(px,pz) in enumerate(((x1,z1),(x0,z1),(x0,o['z0']),(x1,o['z0']))):
            arc=[P[(k*5+i)%20] for i in range(6)]
            f.poly([(px,0,pz)]+[(x,0,z) for x,z in reversed(arc)],'stone',STONE[0])
        f.poly([(x0,0,z1),(x1,0,z1),(x1,0,h(x1)),(L/2,0,15.75),(x0,0,h(x0))],'stone',STONE[2])
        opening(f,o)
    face(m,(-27.35,-4.6),(-27.35,-12.6),gab)
    W(m,(2.9,-12.6),(2.9,-4.6),-1.2,10.0,(),lod,False)
    face(m,(2.9,-12.6),(2.9,-4.6),lambda f,L:(f.poly([(0,0,10),(L,0,10),(L/2,0,15.75)],'stone',STONE[1])))
    gable(m,-27.35,2.9,-12.6,-4.6,10.0,15.9,'x',SLATE,lod,over=.22,ov_end=(-.05,-.05),board=DRESS2)
    for x,dx in ((-27.35,0),(2.9,0)):
        coping(m,(x,-12.75,9.75),(x,-8.6,15.95),(x,-4.45,9.75),lod)
    if not lod:cross(m,-27.35,-8.6,16.3);cross(m,2.9,-8.6,16.3)
    # nave wall strip above the aisle roofs
    for a,c in (((-27.35,-12.6),(2.9,-12.6)),((2.9,-4.6),(-27.35,-4.6))):
        W(m,a,c,8.6,10.0,(),lod,False)
    # ---- south aisle, four bays between tower and south-east gable
    def aisle(L):return row(5,.2,L-.2,lambda x:lancet(x,1.45,2.0,4.6))
    W(m,(-22.65,-15.15),(-2.5,-15.15),-1.2,7.6,aisle,lod,base=lambda L:[(x,.85) for x in row(5,.2,L-.2,float)])
    lean(m,-22.65,-2.5,-15.15,-12.6,7.6,9.85,lod)
    W(m,(-27.2,-12.6),(-27.2,-14.75),-1.2,7.8,lambda L:[lancet(L/2,.85,2.2,4.4)],lod)
    face(m,(-27.2,-12.6),(-27.2,-14.75),lambda f,L:f.poly([(0,0,7.8),(L,0,7.8),(0,0,9.75)],'stone',STONE[1]))
    W(m,(-27.2,-14.75),(-26.6,-14.75),-1.2,7.7,(),lod,False)          # closes the slot beside the tower
    W(m,(-27.35,-12.6),(-27.2,-12.6),-1.2,9.7,(),lod,False)
    lean(m,-27.2,-22.65,-15.05,-12.6,7.7,9.9,lod,.1)
    L_=-2.5+22.65-.4
    for k in range(1,5):buttress(m,(-22.45+L_*k/5,-15.15),(0,-1),7.2,.6,.37,lod)
    # ---- north aisle
    W(m,(2.9,-2.05),(-17.4,-2.05),-1.2,7.6,lambda L:row(4,.3,L-.3,lambda x:lancet(x,1.1,2.7,4.7)),lod,False)
    W(m,(2.9,-4.6),(2.9,-2.05),-1.2,7.6,(),lod,False)
    face(m,(2.9,-4.6),(2.9,-2.05),lambda f,L:f.poly([(0,0,7.6),(L,0,7.6),(0,0,9.85)],'stone',STONE[3]))
    lean(m,-27.35,2.9,-2.05,-4.6,7.6,9.85,lod)
    # ---- west porch with the pointed door
    PX=-30.05;y0,y1=-10.8,-7.5;yc=(y0+y1)/2
    W(m,(PX,y1),(PX,y0),-1.2,4.4,lambda L:[lancet(L/2,1.9,.45,2.75,kind='door',far='#4a3024')],lod)
    face(m,(PX,y1),(PX,y0),lambda f,L:f.poly([(0,0,4.4),(L,0,4.4),(L/2,0,6.85)],'stone',STONE[2]))
    W(m,(PX,y0),(-27.35,y0),-1.2,4.4,lambda L:[lancet(L/2,.5,1.7,2.9)],lod)
    W(m,(-27.35,y1),(PX,y1),-1.2,4.4,lambda L:[lancet(L/2,.5,1.7,2.9)],lod)
    gable(m,PX,-27.3,y0,y1,4.4,6.95,'x',SLATE2,lod,over=.2,ov_end=(-.05,0),board=DRESS2)
    coping(m,(PX,y0-.1,4.2),(PX,yc,7.05),(PX,y1+.1,4.2),lod,.3,.22)
    for p,n in (((PX,y0+.3),(-1,0)),((PX,y1-.3),(-1,0))):buttress(m,p,n,4.3,.5,.3,lod)
    if not lod:
        cross(m,PX,yc,7.25)
        face(m,(PX,y1),(PX,y0),lambda f,L:steps(f,L/2,2.5,.45,-.12,DRESS,IRON))
        for y in (y0+.55,y1-.55):                       # lanterns by the door
            m.box(PX-.28,PX-.06,y-.1,y+.1,2.35,2.75,'lit_glass','#e6d7a0','')
            m.box(PX-.32,PX-.02,y-.14,y+.14,2.75,2.83,'metal',IRON,'')
    # buttresses of the west front
    for y in (-12.45,-4.75):buttress(m,(-27.35,y),(-1,0),9.4,.6,.4,lod)
    # ---- south-east gable (vestry)
    W(m,(-2.5,-17.35),(2.6,-17.35),-1.2,9.3,lambda L:[lancet(L/2,2.0,3.0,5.9)],lod,base=lambda L:[(L/2,1.1)])
    W(m,(2.6,-17.35),(2.6,-12.6),-1.2,9.3,lambda L:[lancet(L/2,.8,2.0,3.8),lancet(L/2,.8,6.0,7.6)],lod,base=[(2.4,.9)])
    W(m,(-2.5,-12.6),(-2.5,-17.35),-1.2,9.3,lambda L:[lancet(L/2,.6,6.9,8.0)],lod)
    face(m,(-2.5,-17.35),(2.6,-17.35),lambda f,L:f.poly([(0,0,9.3),(L,0,9.3),(L/2,0,12.45)],'stone',STONE[0]))
    gable(m,-2.5,2.6,-17.35,-8.6,9.3,12.6,'y',SLATE2,lod,over=.2,ov_end=(-.05,0),board=DRESS2)
    coping(m,(-2.6,-17.35,9.1),(.05,-17.35,12.65),(2.7,-17.35,9.1),lod,.3,.24)
    if not lod:cross(m,.05,-17.35,12.85,'y')
    for p,n in (((-2.2,-17.2),(0,-1)),((2.3,-17.2),(0,-1))):buttress(m,p,n,8.4,.55,.3,lod)
    W(m,(2.6,-12.6),(2.9,-12.6),-1.2,9.3,(),lod,False)          # closes the jog between vestry and nave
    # ---- parish rooms north and north-west (modest, flat or low)
    two=lambda n,w=1.0:(lambda L:row(n,.4,L-.4,lambda x:rect(x,w,1.2,3.1))+row(n,.4,L-.4,lambda x:lancet(x,w,4.9,6.5)))
    W(m,(-27.45,5.3),(-27.45,-4.6),-1.2,8.9,lambda L:[lancet(1.6,1.0,4.9,6.3),lancet(4.4,1.3,.65,2.6,kind='door'),
        rect(7.6,1.0,1.2,3.1),lancet(7.6,1.0,4.9,6.3)],lod)
    W(m,(-17.45,-2.05),(-17.45,5.3),-1.2,8.9,(),lod,False)
    flat(m,-27.45,-17.45,-4.55,5.3,8.9,lod)
    W(m,(-12.1,-2.05),(-12.1,11.5),-1.2,7.7,two(4),lod)
    W(m,(-12.1,11.5),(-17.45,11.5),-1.2,7.7,two(1),lod)
    flat(m,-17.45,-12.1,-2.0,11.5,7.7,lod)
    NX0,NX1,NY0,NY1=-34.45,-12.3,5.3,17.55
    W(m,(NX0,NY1),(NX0,NY0),-1.2,9.3,two(4,1.1),lod)
    W(m,(NX0,NY0),(-27.45,NY0),-1.2,9.3,two(2),lod)
    W(m,(-27.45,NY0),(NX1,NY0),7.7,9.3,(),lod,False)
    W(m,(NX1,NY0),(NX1,NY1),-1.2,9.3,two(3),lod,base=lambda L:[(x,.9) for x in row(3,.4,L-.4,float)])
    W(m,(NX1,NY1),(NX0,NY1),-1.2,9.3,two(7),lod)
    gable(m,NX0,NX1,NY0,NY1,9.3,10.5,'x',SLATE2,lod,over=.3,ends=((STONE[0],'stone'),(STONE[1],'stone')),board=DRESS2)
    if not lod:
        for y in (9.0,13.6):
            buttress(m,(NX0,y),(-1,0),7.0,.55,.34,lod)
        m.box(-22.0,-20.8,14.0,15.0,9.6,11.6,'stone',STONE[3],'d');m.box(-22.1,-20.7,13.9,15.1,11.6,11.75,'stone',DRESS,'')
    # ---- link and east hall (later additions, plain), stepped down the slope
    def east(m):
        _dz[0]=EAST
        W(m,(-12.14,1.1),(-17.45,1.1),-1.2,3.8,(),lod,False)
        W(m,(12.4,1.5),(-12.1,1.5),-1.2,3.8,lambda L:row(9,.3,L-.3,lambda x:rect(x,1.6,.9,3.0)),lod)
        W(m,(2.9,-2.3),(16.95,-2.3),-1.2,3.8,lambda L:[rect(2.0,1.5,.25,2.55,kind='door'),*row(4,4.0,L-.4,lambda x:rect(x,1.9,.6,3.0))],lod)
        flat(m,2.9,16.95,-2.3,1.5,3.8,lod);flat(m,-12.1,2.9,-2.0,1.5,3.8,lod)
        hall=lambda n:(lambda L:row(n,.6,L-.6,lambda x:rect(x,1.15,1.1,3.2))+row(n,.6,L-.6,lambda x:rect(x,1.15,3.9,5.0)))
        W(m,(28.5,-1.95),(40.7,-1.75),-1.2,5.9,hall(4),lod)
        W(m,(40.7,-1.75),(40.4,12.55),-1.2,5.9,hall(5),lod)
        W(m,(40.4,12.55),(12.4,11.9),-1.2,5.9,hall(9),lod)
        W(m,(12.4,11.9),(12.4,1.5),-1.2,5.9,hall(3),lod)
        W(m,(12.4,1.5),(16.95,-1.95),3.8,5.9,(),lod,False)
        m.poly([(12.4,11.9,5.7),(12.4,1.5,5.7),(16.95,-1.95,5.7),(40.7,-1.75,5.7),(40.4,12.55,5.7)][::1],'roof_membrane',MEMB)
        if not lod:
            for k,(a,c) in enumerate((((28.5,-1.95),(40.7,-1.75)),((40.7,-1.75),(40.4,12.55)),((40.4,12.55),(12.4,11.9)),((12.4,11.9),(12.4,1.5)))):
                face(m,a,c,lambda f,L:bx(f,0,L,-.25,.09,5.75+k*.012,6.05+k*.012,DRESS,'stone','d'))
            for x,y in ((22,6),(33,4),(36,9)):m.box(x-.8,x+.8,y-.6,y+.6,5.7,6.6,'metal_panel','#8f9290','d')
        # south wing of the hall: north-south gable
        SX0,SX1,SY0=17.0,28.45,-14.7
        W(m,(SX0,SY0),(SX1,SY0),-1.2,7.1,lambda L:[lancet(L/2,2.2,1.6,4.2),lancet(2.1,.9,2.0,3.9),lancet(L-2.1,.9,2.0,3.9),
            ],lod)
        W(m,(SX1,SY0),(SX1,-1.95),-1.2,7.1,lambda L:row(4,.3,L-.3,lambda x:lancet(x,1.05,2.0,3.9)),lod)
        W(m,(SX0,-2.3),(SX0,SY0),-1.2,7.1,lambda L:row(3,3.6,L-.3,lambda x:lancet(x,1.05,2.0,3.9))+[lancet(1.8,1.3,.3,2.4,kind='door')],lod)
        # the roof runs back over the flat hall: close the walls under it
        W(m,(SX1,-1.95),(SX1,2.0),5.7,7.1,(),lod,False);W(m,(SX1,2.0),(SX0,2.0),5.7,7.1,(),lod,False);W(m,(SX0,2.0),(SX0,-2.3),3.8,7.1,(),lod,False)
        face(m,(SX0,SY0),(SX1,SY0),lambda f,L:f.poly([(0,0,7.1),(L,0,7.1),(L/2,0,10.0)],'stone',STONE[2]))
        gable(m,SX0,SX1,SY0,2.0,7.1,10.15,'y',SLATE,lod,over=.3,ov_end=(-.05,.03),ends=(None,(STONE[1],'stone')),board=DRESS2)
        coping(m,(SX0-.05,SY0,6.95),((SX0+SX1)/2,SY0,10.2),(SX1+.05,SY0,6.95),lod,.3,.22)
        if not lod:
            for y in (-10.6,-6.4):
                buttress(m,(SX1,y),(1,0),6.4,.55,.34,lod)
        _dz[0]=0
    group(m,EAST,east)
    if not lod:
        for x,y,z1 in ((-27.6,5.1,7.6),(-12.0,-1.7,7.4),(-2.65,-15.4,7.4)):
            m.tube((x,y,-3.0),(x,y,z1),.06,n=6,slot='metal',color=COPPER,caps=False)
