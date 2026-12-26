"""East Street Studios, the big barn with the old water tower, East Street, Hadley (ma-110790_900102), 1920.

MEASURED  Footprint ring and the 2015 laser scan, in a frame turned 18.25 degrees: east hall with a gambrel roof (ridge 14.4,
          breaks near 12, eaves 8) running east-west; long west hall (ridge 10, eaves 6.9); shed extension on the south; low link
          (ridge 7.85) and north wing (ridge 8.05); flat-topped dormer block on the north slope; the water tower (tank about 3 m
          in radius, top 33.4) just north-east.
FOUND     Looked at only, no pixel used: a sales-listing picture from East Street (grey gable end with rows of small windows, a
          flag, pale metal roof, red wing, brick chimney); pictures of the bookshop door (red clapboards over grey panels with
          black frames, "USED BOOKS" sign); a local blog's picture of the water tower (grey tank with battens, railed balcony,
          bowl bottom, riser pipe, braced legs); the bookshop's own directions (East Street Studios sign, tower beside a red
          building). MassGIS aerials 2021 and 2025.
INFERRED  The east gable is the face the street knows; the shop and studio doors are on the side of the dirt lot.
MADE UP   Where windows and doors sit on all sides but the east gable, the exact place of the chimney and of the bookshop door.
"""
import math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_route9_middle_safety import turned,face,q,bx,gwall,windows,holes_of,doorway,slab,band,downpipe_,gable_roof,casing,lamp
from letters import sign

NAME='cloud_hadley_route9_middle_studios';IDS=['ma-110790_900102']
RED='#823a34';GREY='#9a9c97';STUCCO='#96958a';TRIM='#c9c8c0';BLACK='#292b2c';ASPH='#5e5f61';METAL='#b2b4b1';RIB='#a7a9a6';CONC='#9a978e'
BRICK='#80483a';TANK='#8d908c';STEEL='#55595a';CONE='#75483f'

def wall(m,p0,p1,top,wins,lod,doors=(),color=RED,extra=None,foot=-1.0,corners=BLACK):
    """doors: (x, width, floor, head, leaves). top: height or [(x, z)] from the far end back to the start."""
    def fn(f,L):
        out=top(L) if callable(top) else [(L,top),(0,top)]
        gwall(f,[(0,foot),(L,foot),*out],color,holes_of(wins)+[(x-w/2,x+w/2,z0,z1) for x,w,z0,z1,n in doors])
        windows(f,color,wins,lod,trim=TRIM,frame=TRIM,depth=.14)
        for x,w,z0,z1,n in doors:
            doorway(f,x,w,z0,z1,lod,.18,frame=TRIM,leaves=n,trim=TRIM,color=color)
            if lod or z0!=-.65:continue
            for i in range(n):                               # the shop's white doors: a pane above, panels below
                a,b=x-w/2+i*w/n+.02,x-w/2+(i+1)*w/n-.02
                bx(f,a,b,-.13,-.1,z0+.04,z0+1.15,'#c6c6c0','paint','b')
                for s0,s1 in ((a,a+.17),(b-.17,b)):bx(f,s0,s1,-.13,-.1,z0+1.15,z0+2.0,'#c6c6c0','paint','b')
                bx(f,a+.17,b-.17,-.13,-.1,z0+2.0,z0+2.12,'#c6c6c0','paint','b')
                for s0,s1 in ((a+.14,(a+b)/2-.05),((a+b)/2+.05,b-.14)):bx(f,s0,s1,-.1,-.085,z0+.25,z0+.95,'#b4b4ae','paint','b')
        if extra:extra(f,L)
        if lod or not corners:return
        bx(f,0,.16,0,.045,foot,out[-1][1]-.03,corners,'wood','b');bx(f,L-.16,L,0,.045,foot,out[0][1]-.03,corners,'wood','b')
    face(m,p0,p1,fn)

def row(xs,z0,z1,w=.9,m=1,n=1):return [(x,w,z0,z1,m,n) for x in xs]
def every(a,b,step):
    n=max(1,int((b-a)/step)+1);return [a+(b-a)*(i+.5)/n for i in range(n)]

# east hall: gambrel section (v, z)
EG=[(-14.8,8.1),(-10.8,12.0),(-6.5,14.4),(-2.4,12.1),(1.8,8.1)]
def egz(v):
    for (a,za),(b,zb) in zip(EG,EG[1:]):
        if a<=v<=b:return za+(zb-za)*(v-a)/(b-a)
    return 8.1

def east_hall(m,lod):
    u0,u1=4.0,23.8
    # the street gable: three rows of small windows, the hay door with its little hood, the flag
    def top(L):return [(v-EG[0][0],z-.06) for v,z in EG[::-1]]
    wins=row([2.2,5.0,11.6,14.4],.9,2.3)+row([2.2,5.0,8.3,11.6,14.4],3.9,5.3)+row([3.9,6.6,10.0,12.7],6.9,8.3,.8)+row([5.6,11.0],9.9,11.0,.75)
    def ex(f,L):
        c=8.3
        q(f,c-.75,c+.75,9.7,11.7,.015,'#26282a','wood')
        slab(f,[(c-1.0,-.6,11.85),(c+1.0,-.6,11.85),(c+1.0,0,12.25),(c-1.0,0,12.25)],'roof_asphalt',BLACK,.08,BLACK,lod)
        if lod:return
        casing(f,c-.75,c+.75,9.7,11.7,TRIM,sill=True)
        # flag on an angled staff
        f.tube((13.2,0,5.9),(13.2,-1.5,7.0),.035,n=5,slot='metal',color='#b7b8b6',caps=False)
        for i in range(7):
            z=6.95-i*.12;f.poly([(13.2,-.45,z-1.0),(13.2,-1.45,z-.26),(13.2,-1.45,z-.14),(13.2,-.45,z-.88)],'paint','#8c3236' if i%2==0 else '#cfccc4')
        for s in (-.004,.004):
            P=[(13.2+s,-.93,6.28),(13.2+s,-1.45,6.66),(13.2+s,-1.45,7.03),(13.2+s,-.93,6.65)]
            f.poly(P if s>0 else P[::-1],'paint','#2b3658')
    wall(m,(u1,EG[0][0]),(u1,EG[-1][0]),top,wins,lod,doors=[(8.3,1.8,0,2.4,2)],color=GREY,extra=ex,foot=-.6,corners=TRIM)
    # long sides
    wall(m,(10.6,-14.8),(u1,-14.8),8.06,row(every(.6,12.6,2.6),.9,2.3)+row(every(.6,12.6,2.6),3.9,5.3)+row(every(.6,12.6,2.6),6.2,7.3),lod,color=GREY,foot=-.6,corners=TRIM)
    wall(m,(u1,1.8),(u0,1.8),8.06,row(every(1.0,8.0,2.8),6.0,7.2),lod,color=RED,foot=-1.0,corners=BLACK)
    # west gable above the lower hall
    def wg(f,L):gwall(f,[(0,6.0),(L,6.0),*[(EG[-1][0]-v,z-.06) for v,z in EG]],RED)
    face(m,(u0,EG[-1][0]),(u0,EG[0][0]),wg)
    # roof
    a0,a1=u0-.25,u1+.4
    pts=[(-15.15,7.76)]+EG[1:-1]+[(2.15,7.76)]
    for (va,za),(vb,zb) in zip(pts,pts[1:]):
        slab(m,[(a0,va,za),(a1,va,za),(a1,vb,zb),(a0,vb,zb)],'roof_seam',METAL,.13,TRIM,lod)
        band(m,(a1,va,za),(a1,vb,zb),.24);band(m,(a0,vb,zb),(a0,va,za),.24)
        if not lod:
            for k in range(1,int((a1-a0)/.75)):
                u=a0+k*.75;m.poly([(u-.025,va,za+.03),(u+.025,va,za+.03),(u+.025,vb,zb+.03),(u-.025,vb,zb+.03)],'metal',RIB)
    band(m,(a0,-15.15,7.76),(a1,-15.15,7.76),.2);band(m,(a1,2.15,7.76),(a0,2.15,7.76),.2)
    if not lod:m.box(a0,a1,-6.6,-6.4,14.36,14.46,'metal',RIB,'d')

def south_shed(m,lod):
    """Two-storey red extension under the catslide roof, with the chimney."""
    ze,zj,vj=8.35,10.75,-12.1
    wall(m,(4.0,-17.0),(10.6,-17.0),ze-.06,row([1.4,3.4,5.3],.9,2.3)+row([1.4,3.4,5.3],3.9,5.3)+row([1.4,3.4,5.3],6.3,7.4),lod,foot=-.6)
    zsh=lambda v:ze-.1+(v+17.4)/(vj+17.4)*(zj+.13-ze)-.14
    def side(pts):
        def fn(f,L):gwall(f,pts(L),RED,[])
        return fn
    face(m,(10.6,-17.0),(10.6,-14.8),side(lambda L:[(0,-.6),(L,-.6),(L,zsh(-14.8)),(0,ze-.06)]))
    face(m,(10.6,-14.8),(10.6,vj),side(lambda L:[(0,egz(-14.8)-.05),(L,zj-.08),(0,zsh(-14.8))]))
    face(m,(4.0,-14.8),(4.0,-17.0),side(lambda L:[(0,-.6),(L,-.6),(L,ze-.06),(0,zsh(-14.8))]))
    face(m,(4.0,vj),(4.0,-14.8),side(lambda L:[(0,egz(vj)-.1),(L,egz(-14.8)-.05),(L,zsh(-14.8)),(0,zj-.08)]))
    slab(m,[(3.8,-17.4,ze-.1),(10.85,-17.4,ze-.1),(10.85,vj,zj+.03),(3.8,vj,zj+.03)],'roof_seam',METAL,.13,TRIM,lod)
    band(m,(3.8,-17.4,ze-.1),(10.85,-17.4,ze-.1),.22);band(m,(10.85,-17.4,ze-.1),(10.85,vj,zj+.03),.22)
    m.box(4.6,5.5,-15.9,-15.0,8.3,11.6,'brick',BRICK,'d')
    if not lod:m.box(4.52,5.58,-15.98,-14.92,11.6,11.75,'stone','#77726a','')

WR,WZ,WK=-7.4,10.0,.32
def wz(v):return WZ-WK*abs(v-WR)

def west_hall(m,lod):
    u0,u1,v0,v1=-36.0,4.0,-16.7,2.2
    # south side, along the rail trail
    wall(m,(u0,v0),(u1,v0),wz(v0)-.05,row(every(.8,39.2,2.7),.9,2.3)+row(every(.8,39.2,2.7),3.9,5.3),lod,foot=-1.0)
    # north side, on the dirt lot: grey panels below, red above; the bookshop door
    du=-13.0;dx=u1-du
    up=row(every(1.0,39.0,2.6),3.5,4.8)+row(every(1.0,39.0,2.6),5.4,6.4,.8)
    low=row([x for x in every(1.0,39.0,3.4) if abs(x-dx)>2.6],.5,1.7,1.1,2,1)
    def ex(f,L):
        for a,b in ((1.0,dx-2.0),(dx+2.0,L-1.0)):
            n=max(1,int((b-a)/3.4));w=(b-a)/n
            for i in range(n):
                p0,p1=a+i*w+.18,a+(i+1)*w-.18
                cut=sorted({p0,p1,*[x for wx,ww,*_ in low for x in (wx-ww/2,wx+ww/2) if p0<x<p1]})
                for s0,s1 in zip(cut,cut[1:]):                       # the panel leaves the windows open
                    hit=[w for w in low if abs((s0+s1)/2-w[0])<w[1]/2]
                    for z0,z1 in ([(-1.0,hit[0][2]),(hit[0][3],2.25)] if hit else [(-1.0,2.25)]):q(f,s0,s1,z0,z1,.006 if lod else .012,STUCCO,'concrete')
                if lod:continue
                bx(f,p0,p1,.012,.035,-1.3,-.25,'#3a3b3b','concrete','b')
                for s in (p0-.1,p1):bx(f,s,s+.1,0,.05,-1.3,2.25,BLACK,'wood','b')
                bx(f,p0-.1,p1+.1,0,.06,2.25,2.37,BLACK,'wood','b')
        if lod:return
        z0,z1=-.65,2.0
        for s in (dx-1.28,dx+1.14):bx(f,s,s+.14,0,.22,z0-.6,z1+.2,BLACK,'wood','b')
        bx(f,dx-1.28,dx+1.28,0,.26,z1+.2,z1+.36,BLACK,'wood','b')
        # the upright white sign beside the door
        bx(f,dx+1.45,dx+1.85,.05,.11,-.4,1.85,'#d8d6cc','paint','')
        for i,ch in enumerate('USED BOOKS'):
            if ch!=' ':sign(f,ch,dx+1.65,-.115,1.6-i*.215,.17,0,.008,'paint','#232527')
        lamp(f,dx,2.05)
        bx(f,dx-.75,dx+.75,0,.05,2.62,2.74,BLACK,'wood','b')
        for s0,s1,z0_,z1_ in ((dx+1.43,dx+1.45,-.42,1.87),(dx+1.85,dx+1.87,-.42,1.87)):bx(f,s0,s1,.05,.115,z0_,z1_,BLACK,'paint','b')
        bx(f,dx-1.2,dx+1.2,0,1.5,-1.4,-.66,CONC,'concrete','bd')
    wall(m,(u1,v1),(u0,v1),wz(v1)-.05,up+low,lod,doors=[(dx,1.9,-.65,1.75,2)],extra=ex,foot=-1.45)
    # west gable
    def wg(L):return [(L,wz(v0)-.05),(v1-WR,WZ-.05),(0,wz(v1)-.05)]
    wall(m,(u0,v1),(u0,v0),wg,row([2.6,6.0,13.0,16.4],.9,2.3)+row([2.6,6.0,13.0,16.4],3.9,5.3)+row([8.3,10.7],6.9,8.0),lod,doors=[(9.5,1.5,0,2.3,2)],foot=-1.0)
    def eg(f,L):gwall(f,[(0,6.0),(L,6.0),(L,wz(v1)-.05),(WR-v0,WZ-.05),(0,wz(v0)-.05)],RED)
    face(m,(u1,v0),(u1,v1),eg)
    gable_roof(m,'u',u0-.35,u1,WR,(wz(-17.25),wz(2.65)),WZ,WR+17.25,2.65-WR,lod,ASPH,ASPH,0,'roof_asphalt',(True,False))
    # flat-topped dormer block on the north slope
    a,b,va,vb,zt=-6.0,-1.0,-3.0,2.0,8.45
    for p0,p1 in (((b,vb),(a,vb)),((a,vb),(a,va)),((b,va),(b,vb))):
        L=math.dist(p0,p1)
        def fn(f,L,p0=p0,p1=p1):
            zz=lambda t:wz(p0[1]+(p1[1]-p0[1])*t/L)-.05
            gwall(f,[(0,zz(0)),(L,zz(L)),(L,zt),(0,zt)],RED,[])
            if not lod and p0[1]==p1[1]:
                for x in (1.4,3.6):
                    q(f,x-.45,x+.45,7.2,8.1,.012,'#2c3940','glass');casing(f,x-.45,x+.45,7.2,8.1,TRIM,.08,.04)
        face(m,p0,p1,fn)
    slab(m,[(a-.2,va,zt),(b+.2,va,zt),(b+.2,vb+.2,zt),(a-.2,vb+.2,zt)],'roof_membrane','#57585a',.14,TRIM,lod)
    # small entry at the far end
    wall(m,(-36.0,-4.8),(-38.5,-4.8),3.0,[],lod,foot=-.5)
    wall(m,(-38.5,-4.8),(-38.5,-8.5),3.0,[],lod,doors=[(1.85,1.0,0,2.2,1)],foot=-.5)
    wall(m,(-38.5,-8.5),(-36.0,-8.5),3.0,[],lod,foot=-.5)
    m.poly([(-38.7,-8.7,3.02),(-36.0,-8.7,3.02),(-36.0,-4.6,3.02),(-38.7,-4.6,3.02)],'roof_membrane','#57585a')

def north_parts(m,lod):
    # link
    uc,zr,k=13.8,7.85,.31
    z=lambda u:zr-k*abs(u-uc)
    u0,u1=5.2,24.2
    wall(m,(u1,1.8),(u1,20.5),z(u1)-.05,row(every(.8,18.0,2.7),.9,2.3)+row(every(.8,18.0,2.7),3.1,4.1),lod,foot=-1.0)
    wall(m,(14.6,20.5),(u0,20.5),lambda L:[(L,z(u0)-.05),(14.6-uc,zr-.05),(0,z(14.6)-.05)],row([2.0,4.8,7.4],.9,2.3)+row([4.8,7.4],3.6,4.7),lod,doors=[(2.0,1.1,3.0,5.2,1)] if False else [],foot=-1.45)
    wall(m,(u0,20.5),(u0,1.8),z(u0)-.05,row(every(.8,17.9,3.0),.7,2.1)+row(every(.8,17.9,3.0),3.0,4.2),lod,foot=-1.4)
    for a,b,ze,w in ((4.8,uc,z(4.8),0),(uc,24.6,z(24.6),1)):
        P=[(a,1.8,ze if w==0 else zr),(b,1.8,zr if w==0 else ze),(b,20.6,zr if w==0 else ze),(a,20.6,ze if w==0 else zr)]
        slab(m,P,'roof_asphalt',ASPH,.13,TRIM,lod)
    band(m,(4.8,20.6,z(4.8)),(4.8,1.8,z(4.8)),.2);band(m,(24.6,1.8,z(24.6)),(24.6,20.6,z(24.6)),.2)
    band(m,(uc,20.6,zr),(4.8,20.6,z(4.8)),.2);band(m,(24.6,20.6,z(24.6)),(uc,20.6,zr),.2)
    # north wing, under the tower
    nc,nr,nk=18.8,8.05,.27
    nz=lambda u:nr-nk*abs(u-nc)
    a,b=14.6,23.8
    wall(m,(b,32.6),(a,32.6),lambda L:[(L,nz(a)-.05),(b-nc,nr-.05),(0,nz(b)-.05)],row([2.0,4.6,7.2],.9,2.3)+row([2.0,4.6,7.2],4.0,5.3),lod,foot=-1.45)
    wall(m,(b,20.5),(b,32.6),nz(b)-.05,row(every(.6,11.4,2.6),.9,2.3)+row(every(.6,11.4,2.6),4.0,5.3),lod,foot=-1.0)
    wall(m,(a,32.6),(a,20.5),nz(a)-.05,row([1.8,4.6,9.6],.9,2.3)+row([1.8,4.6,7.2,9.6],4.0,5.3),lod,doors=[(7.2,1.2,-.6,1.75,1)],foot=-1.45,
         extra=lambda f,L:(slab(f,[(6.2,-1.0,2.2),(8.2,-1.0,2.2),(8.2,0,2.6),(6.2,0,2.6)],'roof_asphalt',BLACK,.08,TRIM,lod),bx(f,6.3,8.1,0,1.1,-1.3,-.6,CONC,'concrete','bd')))
    def sg(f,L):gwall(f,[(0,4.0),(L,4.0),(L,nz(b)-.05),(nc-a,nr-.05),(0,nz(a)-.05)],RED)
    face(m,(a,20.5),(b,20.5),sg)
    for x0,x1,z0,z1 in ((14.2,nc,nz(14.2),nr),(nc,24.2,nr,nz(24.2))):
        slab(m,[(x0,20.3,z0),(x1,20.3,z1),(x1,33.0,z1),(x0,33.0,z0)],'roof_asphalt',ASPH,.13,TRIM,lod)
    band(m,(nc,33.0,nr),(14.2,33.0,nz(14.2)),.22);band(m,(24.2,33.0,nz(24.2)),(nc,33.0,nr),.22)
    band(m,(14.2,33.0,nz(14.2)),(14.2,20.3,nz(14.2)),.2);band(m,(24.2,20.3,nz(24.2)),(24.2,33.0,nz(24.2)),.2)

def ring(c,r,z,n,a0=0.0):return [(c[0]+r*math.cos(a0+2*math.pi*i/n),c[1]+r*math.sin(a0+2*math.pi*i/n),z) for i in range(n)]

def loft(m,A,B,slot,color):
    n=len(A)
    for i in range(n):
        j=(i+1)%n;P=[A[i],A[j],B[j],B[i]];m.poly(P,slot,color)

def tower(m,lod):
    c=(32.6,24.8);n=8 if lod else 20;d=math.pi/4
    zb,zt,zr=27.6,31.4,33.4
    loft(m,ring(c,.6,25.7,n),ring(c,2.2,26.3,n),'metal',STEEL)
    loft(m,ring(c,2.2,26.3,n),ring(c,3.05,27.45,n),'metal',STEEL)
    loft(m,ring(c,3.05,27.45,n),ring(c,3.05,zt,n),'paint',TANK)
    m.poly(ring(c,3.75,zb,n),'metal','#5f6262');m.poly(ring(c,3.75,zb-.2,n)[::-1],'metal',STEEL)
    loft(m,ring(c,3.75,zb-.2,n),ring(c,3.75,zb,n),'metal',STEEL)
    loft(m,ring(c,3.35,zt-.06,n),ring(c,3.35,zt+.14,n),'metal',STEEL);m.poly(ring(c,3.35,zt-.06,n)[::-1],'metal',STEEL)
    A=ring(c,3.35,zt+.14,n)
    for i in range(n):m.poly([A[i],A[(i+1)%n],(c[0],c[1],zr)],'metal',CONE)
    # riser and legs
    m.tube((c[0],c[1],-1.4),(c[0],c[1],26.0),.55,n=6 if lod else 12,slot='metal',color='#80837f',caps=False)
    leg=lambda i,z:(c[0]+math.cos(d+i*2*d)*(4.6-1.5*z/zb),c[1]+math.sin(d+i*2*d)*(4.6-1.5*z/zb),z)
    for i in range(4):
        m.tube(leg(i,-1.4),leg(i,zb),.17,n=4 if lod else 8,slot='metal',color=STEEL,caps=False)
        if lod:continue
        x,y,_=leg(i,0);m.box(x-.4,x+.4,y-.4,y+.4,-1.45,.15,'concrete',CONC,'d')
        for za,zc in ((.5,9.5),(9.5,18.5),(18.5,26.5)):
            for p,r in ((leg(i,za),leg(i+1,zc)),(leg(i+1,za),leg(i,zc))):m.tube(p,r,.035,n=4,slot='metal',color=STEEL,caps=False)
        for z in (9.5,18.5):m.tube(leg(i,z),leg(i+1,z),.09,n=4,slot='metal',color=STEEL,caps=False)
    if lod:return
    R=ring(c,3.7,zb+1.0,20)
    for i,p in enumerate(R):
        m.tube((p[0],p[1],zb),p,.025,n=4,slot='metal',color=STEEL,caps=False);m.tube(p,R[(i+1)%20],.03,n=4,slot='metal',color=STEEL,caps=False)
    for i in range(10):                                  # battens on the tank
        a=2*math.pi*(i+.5)/10;x,y=c[0]+3.1*math.cos(a),c[1]+3.1*math.sin(a)
        m.tube((x,y,28.8),(x,y,zt-.1),.08,n=4,slot='paint',color='#b4b4aa',caps=False)
    for s in (-.22,.22):m.tube((c[0]+s,c[1]-.7,0),(c[0]+s,c[1]-.7,25.8),.03,n=4,slot='metal',color=STEEL,caps=False)

def yard(m,lod):
    """The sign by East Street."""
    u,v=26.3,-12.5
    for s in (-1.3,1.3):m.box(u-.07,u+.07,v+s-.07,v+s+.07,-.6,2.5,'wood','#c6c5bd','d')
    m.box(u-.04,u+.04,v-1.23,v+1.23,.9,2.35,'paint','#d6d4ca','')
    for text,z in (('EAST STREET STUDIOS',1.95),('GREY MATTER BOOKS',1.55),('USED BOOKS',1.15)):
        sign(m,text,u+.045,v,z,.15,math.pi/2,.008,'paint','#26303a',lod=lod)
        if not lod:sign(m,text,u-.045,v,z,.15,-math.pi/2,.008,'paint','#26303a')

def draw(m,b,lod,pieces):east_hall(m,lod);south_shed(m,lod);west_hall(m,lod);north_parts(m,lod);tower(m,lod);yard(m,lod)
draw.angle=18.25
build=turned(draw)
