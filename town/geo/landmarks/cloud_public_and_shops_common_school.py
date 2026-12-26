"""The Common School, main building, South Pleasant Street, Amherst (toa-16335): an old brown-shingled house with its later classroom wing.

READ (text only): the school's own history page: founded 1967 elsewhere, later moved to its present place on Larch Hill. The record: private school, 1914.
SEEN (the school's own web site, pictures looked at only): east gable of the old house (brown wood shingles, dark brown trim, white sash windows, paired
 attic window with a louvre over it, eave board across the gable, fieldstone foot, brown cellar hatch, two brick chimneys); south front in an old
 black-and-white picture (two gabled dormers, cross-braced rail between them and on the flat porch roof at the west); shingled walls with a sliding door,
 a window air unit and a green door (which walls those are is inferred). Public aerial, MassGIS 2025: dark shingle roofs, white flat top, five skylights.
MEASURED (2015 public laser scan): house ridge 10.85 m, slopes .83; link ridge 8.95 m with a hipped north end; dormer tops 10.0; porch and south bay
 roofs 4.0; wing roof with eaves 2.9 to 3.0 and flat top 5.25; low rear house ridge 5.6, slopes .48 and .49; three chimneys.
INFERRED: two floors and an attic in the house, one floor in the wing and the rear house.
INVENTED: most openings on the north and west sides and on the wing and rear house, doors, steps, lamps, meter, downpipes, colours of the unseen walls.
SEAT: the game ground is .50 m lower than the ground of the scan.
"""
import os,sys,re,math,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_center_common import *

NAME='cloud_public_and_shops_common_school';IDS=['toa-16335'];A=2.8;SEAT={'toa-16335':-.50}
SH='#92694e';SHW='#8b654c';SHR='#765541';TR='#4b372c';SASH='#dcdbd3';RF='#5c5e60';RF2='#545759';MEM='#d3d3ce';STN='#8d877b';BRK='#8d4a38';GRN='#2f4b3e';CON='#9a978e'
GL=('#2b383f','#3d4b50','#26323a','#44504f','#59605a');SL='wall_shingle'

def gnd(ring,seat):
    p=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'scan','ground-public-and-shops.txt');s=open(p).read().split(f'## {IDS[0]}\n')[1].split('## ')[0]
    up=float(re.search(r'raised (-?[\d.]+)',s).group(1))
    return slope(ring,{int(k):(lambda h:h if len(h)>1 else h*2)([float(x)+up for x in r.split()]) for k,r in re.findall(r'edge (\d+) .*?: (.*)',s)},seat)

def cobbles(f,o,seed,top):
    """Field stones of the old foundation."""
    r=random.Random(seed);a,b=f.ends
    for row in range(3):
        x=a+.05+r.random()*.2
        while x<b-.2:
            w=.18+r.random()*.22;z=f.g(min(x+w/2,b))-.04+row*.19+r.random()*.03;z1=min(z+.12+r.random()*.07,top-.02)
            if z1-z>.06 and not any(p['x0']-.08<x+w and p['x1']+.08>x and p['z0']<z1 for p in o):
                c=('#a29a8a','#7f786c','#b0a793','#8f8476','#6f6a62')[r.randrange(5)];d=.02+r.random()*.03;m_=min(.05,(z1-z)/3)
                f.poly([(x+m_,-d,z),(x+w-m_,-d,z),(x+w,-d,z+m_),(x+w,-d,z1-m_),(x+w-m_,-d,z1),(x+m_,-d,z1),(x,-d,z1-m_),(x,-d,z+m_)],'stone',c)
            x+=w+.025

def xrail(m,a,b,z,h=.9,color='#d8d5ca',bay=1.25):
    """Rail with crossed braces, as on the porch roof and between the dormers in the old picture."""
    L=math.dist(a,b);t=Mesh();n=max(1,round(L/bay))
    t.box(0,L,-.05,.05,z+h-.08,z+h,'wood',color,'');t.box(0,L,-.035,.035,z+.1,z+.17,'wood',color,'')
    for i in range(n+1):x=L*i/n;t.box(x-.06,x+.06,-.06,.06,z,z+h+.07,'wood',color,'d')
    for i in range(n):
        x0,x1=L*i/n+.06,L*(i+1)/n-.06
        for (p,q_),y in (((z+.17,z+h-.08),-.012),((z+h-.08,z+.17),.012)):
            P=[(x0,y,p-.03),(x1,y,q_-.03),(x1,y,q_+.03),(x0,y,p+.03)];t.poly(P,'wood',color);t.poly([(v[0],v[1]-.008,v[2]) for v in P[::-1]],'wood',color)
    m.add(t,at=(a[0],a[1],0),yaw=math.atan2(b[1]-a[1],b[0]-a[0]))

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=gnd(R,-.50)
    H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.2)
    house=Body((-11.4,2.32,-16.75,-6.5),[(0,-.83,10.85-.83*11.4),(0,.83,10.85+.83*11.4)],**H)
    def dormer(c):return Body((c-1.62,c+1.62,-16.3,-12.2),[(.75,0,10.02-.75*c),(-.75,0,10.02+.75*c)],slot='roof_asphalt',color=RF2,trim=TR,thick=.16)
    d1,d2=dormer(-8.2),dormer(-1.0)
    bay=Body((-7.05,-1.65,-18.27,-16.3),[(0,0,4.0)],slot='roof_membrane',color='#77756f',trim=TR,thick=.24)
    porch=Body((-16.05,-10.9,-15.75,-7.55),[(0,0,4.05)],slot='roof_membrane',color='#6f6d68',trim=TR,thick=.26)
    link=Body((-5.0,1.55,-9.6,1.6),[(.83,0,8.95+.83*1.9),(-.83,0,8.95-.83*1.9),(0,-.83,7.45)],**H)
    lean=Body((-7.1,-4.6,-6.95,1.45),[(.42,0,3.35+.42*6.79)],**H)
    con=Body((-8.6,-6.79,-2.93,1.45),[(0,.62,4.3+.62*.7),(0,-.62,4.3-.62*.7)],**H)
    rear=Body([(-19.75,-5.2),(-12.2,-5.2),(-12.2,-2.95),(-8.2,-2.95),(-8.2,-1.0),(-18.6,-1.0),(-18.6,-.25),(-19.75,-.25)],[(0,.49,5.2)],slot='roof_asphalt',color=RF,trim=TR,thick=.2)
    back=Body([(-18.6,-1.05),(-8.2,-1.05),(-8.2,1.5),(-9.05,1.55),(-10.4,2.9),(-9.15,4.2),(-11.65,6.75),(-13.05,5.45),(-18.6,5.45)],[(0,-.48,6.0)],slot='roof_asphalt',color=RF2,trim=TR,thick=.2)
    back.cheek=(SL,SHR)
    cm=Body((-5.65,20.66,.05,13.32),[(0,0,5.25),(.69,0,3.0+.69*5.33),(-.69,0,3.0+.69*20.36),(0,-.66,2.92+.66*13.0),(0,.66,3.0-.66*.35)],**H)
    bump=Body((1.22,13.26,-1.55,4.6),[(0,.48,2.85+.48*1.25),(0,0,5.238)],**H)
    top=Body((-2.07,17.1,3.76,9.57),[(0,0,5.264)],slot='roof_membrane',color=MEM,trim=MEM,thick=0)
    wing=Polygon([(-5.33,1.24),(1.22,1.24),(1.22,-1.25),(12.96,-1.25),(12.96,.35),(20.36,.35),(20.36,13.0),(-5.33,13.0)])
    Z=[('dorm1',(-9.55,-6.85,-16.0,-13.6),0,dict(bodies=[house,d1])),('dorm2',(-2.35,.35,-16.0,-13.6),0,dict(bodies=[house,d2])),
       ('bay',(-6.79,-1.92,-18.3,-16.34),0,dict(bodies=[bay])),('porch',(-15.9,-11.06,-15.6,-7.6),0,dict(bodies=[porch])),
       ('house',(-11.06,2.1,-16.4,-6.75),0,dict(bodies=[house])),('link',(-4.7,1.22,-6.75,1.24),0,dict(bodies=[house,link])),
       ('lean',(-6.85,-4.7,-6.75,1.24),0,dict(bodies=[lean])),('con',(-8.5,-6.85,-2.7,1.3),0,dict(bodies=[con])),
       ('wing',list(wing.exterior.coords),0,dict(bodies=[cm,bump,top]))]
    ZZ=tile(R,Z,('rear',0,dict(bodies=[rear,back])))

    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];o=[];gr=nb is None
        lo,hi=sorted((p0[0],p1[0]) if s in 'NS' else (p0[1],p1[1]))
        def win(t,w,z0,z1,pair=False,h=1,fr=SASH,v=0):
            for tt in ((t-w/2-.16,t+w/2+.16) if pair else (t,)):
                x=X(tt)
                if x-w/2>.16 and x+w/2<L-.16:o.append(shop(x,w,z0,z1,v,h,fr,glass=GL[int(abs(tt*3.7+z0*2))%5],depth=.11))
        def dr(t,z0,w=.98,leaf=GRN,glass=False,hh=2.1,**kw):
            x=X(t)
            if x-w/2>.14 and x+w/2<L-.14:o.append(door(x,z0,w,hh,leaf,SASH,glass,**kw))
        G1=(1.6,3.05);G2=(4.6,6.0)
        if n=='house':
            if s=='E':
                win(-12.7,.72,*G1,pair=True);win(-9.0,.95,*G1);win(-14.8,.8,*G1)
                win(-12.7,.72,*G2,pair=True);win(-8.6,.95,*G2);win(-15.0,.8,*G2)
                win(-11.4,.7,7.55,8.95,pair=True)
            elif s=='S':
                for t in (-9.3,0.2):win(t,.62,*G2,pair=True);win(t,.62,*G1,pair=True)
                for t in (-5.35,-4.35,-3.35):win(t,.7,*G2)
            elif s=='W':
                win(-14.6,.8,*G2);win(-11.4,.8,*G2);win(-9.0,.8,*G2);win(-11.4,.65,7.55,8.85,pair=True)
                if hi>-8 and lo<-16:pass
                win(-15.9,.6,*G1)
            elif s=='N' and L>1.5:
                win((lo+hi)/2,.9,*G1);win((lo+hi)/2,.9,*G2)
        elif n.startswith('dorm'):
            if s=='S':win((lo+hi)/2,.66,7.6,8.75,pair=True)
        elif n=='bay':
            if s=='S':
                for t in (-5.7,-4.35,-3.0):win(t,1.0,1.35,3.2,h=1,v=1)
            elif L>1.2:win((lo+hi)/2,.8,1.45,3.1)
        elif n=='porch':
            if s=='W':
                for t in (-14.4,-9.0):win(t,.85,1.35,3.05,pair=True)
                dr(-12.4,.35,glass=True,hh=2.3)
            elif L>2:
                for t in (-14.4,-12.6):win(t,.62,1.35,3.05,pair=True)
        elif n=='link':
            if s=='E' and gr:
                win(-5.2,.92,*G2);win(-5.7,.92,*G1);win(-2.7,.92,*G2);dr(-2.7,.45,glass=True)
        elif n=='lean':
            if s=='W' and gr and L>2:win((lo+hi)/2,.9,1.3,2.6,pair=True)
            elif s=='S' and gr and L>1.3:win((lo+hi)/2,.7,1.3,2.5)
        elif n=='con':
            if gr and L>1.5:dr((lo+hi)/2,g((p0[0]+p1[0])/2,(p0[1]+p1[1])/2)+.12)
        elif n=='wing':
            def gz(t,v=None):return .12
            if s=='S' and gr:
                if hi<13.5 and lo<2:
                    dr(2.6,.12,1.05,glass=True,hh=2.2)
                    for t in (4.6,6.9,9.2,11.5):win(t,.72,.85,2.4,pair=True)
                elif lo>12:
                    for t in (15.0,18.2):win(t,.66,.95,2.35,pair=True)
            elif s=='N':
                gn=lambda t:g(t,13.3)
                for t in (-.4,2.2,5.0,7.8,10.6,13.4,16.2,18.7):
                    z0=max(.95,gn(t)+.45);win(t,.6,z0,2.62,pair=True)
                dr(-3.3,gn(-3.3)+.04,hh=1.98)
            elif s=='E' and gr and L>2:
                for t in (3.0,6.8,10.6):win(t,.72,.95,2.4,pair=True)
            elif s=='W' and gr and L>3:
                for t in (3.4,6.4,9.4):win(t,.72,.95,2.4,pair=True)
                dr(11.7,.15)
        elif n=='rear' and gr:
            W_z=(.95,2.25)
            if s=='S' and L>2.5:
                k=max(1,int(L/2.6))
                for i in range(k):win(lo+L*(i+.5)/k,.62,*W_z,pair=True)
            elif s=='N' and L>2.5:
                k=max(1,int(L/2.8))
                for i in range(k):win(lo+L*(i+.5)/k,.85,*W_z)
            elif s=='W' and L>2:
                if lo<-2:dr(-1.45,.15);win(-3.4,.85,*W_z)
                else:win(1.0,.72,*W_z,pair=True);win(3.6,.8,*W_z);win(1.0,.6,3.2,4.3,pair=True)
        old=n not in('wing','rear','con')
        col=SHR if n in('rear','con') else SHW if n=='wing' else SH
        def dress(f,L,o):
            if lod or L<.35:return
            for w in o:casing(f,w,SASH if n in('wing','rear','con') and not w.get('door') else TR,.1,.04)
            top_=min(at(f.top,.06),at(f.top,L-.06,False))
            if gr:
                if old:cobbles(f,o,int(abs(p0[0]*7+p0[1]*13)),.55)
                else:splash(f,o,col,SL,.3,.012)
            corner_boards(f,max(.55 if old and gr else g(*p0) if gr else at(f.low,.1),at(f.low,.06)),top_-.04,TR,.14,.035)
            if n=='house' and gr and L>.3:band(f,o,.55,.66,TR,.06,'wood')
            if n in('house','link') and s=='E':
                z=6.62 if n=='house' else 6.3
                zz=z
                if n=='house':
                    a_,b_=.02,L-.02
                    bx(f,a_,b_,0,.2,zz,zz+.1,TR,'wood');bx(f,a_,b_,0,.1,zz-.16,zz-.012,TR,'wood','bu')
                    for i in range(int(L/.62)):bx(f,a_+.2+i*.62,a_+.3+i*.62,0,.17,zz-.3,zz-.172,TR,'wood','bu')
                    louvre(f,X(-11.4),.42,9.45,10.05)
                    for t in (-12.7,):streaks(f,X(t)-.6,X(t)+.6,1.5,SH,SL,3,3)
                    spout(f,L-.2 if L>2 else .2,6.3,TR)
            if n=='link' and s=='E' and L>3:
                for t in (-4.0,):spout(f,X(t),6.0,TR)
            if n=='house' and s=='W' and .6<X(-11.4)<L-.6:streaks(f,X(-11.4)-.5,X(-11.4)+.5,4.45,SH,SL,9,3)
            if n=='wing' and s=='N' and gr and L>10:
                x=X(3.6);bx(f,x-.4,x+.4,0,.34,1.75,2.3,'#cfd0ca','metal_panel');bx(f,x-.32,x+.32,.34,.36,1.82,2.22,'#4f5857','metal','b')
                streaks(f,x-.35,x+.35,1.75,col,SL,7,3);hood(f,X(15.0),2.6)
                for t in (.9,9.4):lamp(f,X(t),2.25)
                spout(f,.3,None,TR);spout(f,L-.3,None,TR)
            if n=='wing' and s=='S' and gr:
                if X(3.6)>0 and X(3.6)<L and lo<2:lamp(f,X(3.55),2.25)
                if lo<2 and L>8:spout(f,X(13-.35) if X(12.65)<L else L-.3,None,TR)
            if n=='wing' and s=='S' and gr and lo<2 and L>8:
                x=X(2.6);bx(f,x-.95,x+.95,0,.75,2.46,2.55,TR,'wood');q(f,x-.95,x+.95,2.555,2.56,.4,RF,'roof_asphalt')
                for dx in (-.85,.85):f.poly([(x+dx-.03,-.02,2.05),(x+dx+.03,-.02,2.05),(x+dx+.03,-.6,2.46),(x+dx-.03,-.6,2.46)],'wood',TR)
            if n=='house' and s=='E' and L>6:
                x=X(-10.85);bx(f,x-.62,x+.62,0,.05,2.05,2.55,'#3d2e26','wood');letters(f,'The Common',x,-.052,2.33,.13,0,.01,'paint',SASH,lod=lod);letters(f,'School',x,-.052,2.12,.13,0,.01,'paint',SASH,lod=lod)
            if n=='wing' and s=='W' and gr and L>3:meter(f,X(1.9),n=2);lamp(f,X(10.85),2.25)
            if n=='wing' and s=='E' and gr and L>5:
                for t in (4.9,8.7):streaks(f,X(t)-.4,X(t)+.4,.9,col,SL,int(t),2)
            if n=='rear' and s=='W' and L>2 and lo<-2:lamp(f,X(-.65),2.2)
            if n=='rear' and s=='N' and L>3:streaks(f,L*.2,L*.8,.9,col,SL,5,4);spout(f,.25,None,TR)
            if n=='porch' and s=='W':lamp(f,X(-11.6),2.3)
        base=((.55,'stone',STN) if old else (g(*p0)+.22,'concrete',CON)) if gr else None
        return dict(color=col,slot=SL,ops=o,base=base,extra=dress)
    B=stand(m,ZZ,lod,-1.2,look,cope=TR,g=g)

    for u,v,z0,z1,w,d in ((-10.45,-10.7,9.0,12.25,.8,.6),(.85,-10.2,9.0,11.8,.7,.55),(-1.1,-1.7,7.8,10.3,.6,.55)):
        stack(m,u,v,z0,z1,w,d,lod,BRK,2 if w>.75 else 1)
    if lod:return
    # ---- rails on the flat roofs and between the dormers
    xrail(m,(-15.9,-7.84),(-15.9,-15.51),4.06);xrail(m,(-15.79,-15.6),(-11.35,-15.6),4.06);xrail(m,(-11.35,-7.75),(-15.79,-7.75),4.06)
    xrail(m,(-6.5,-17.0),(-2.2,-17.0),7.0-.6,1.0)
    m.box(-6.6,-2.1,-17.12,-16.3,6.2,6.4,'wood',TR,'')
    # ---- the strip of windows where the north slope of the rear house stands above the south slope
    def strip(f,L):
        for x in bays(L,5,.3):
            casing(f,shop(x,1.0,5.05,5.85),TR,.08,.04);q(f,x-.5,x+.5,5.05,5.85,.012,GL[1],'glass');bx(f,x-.02,x+.02,.012,.03,5.05,5.85,SASH,'wood')
    face(m,(-17.6,-1.065),(-10.2,-1.065),strip)
    # ---- skylights and roof pipes on the wing
    for u in (4.6,6.35,8.1,9.85,11.6):
        skylight(m,u,1.1,1.05,1.25,lambda x,y:bump.z(x,y),'#c9cbc8')
    for u,v,z in ((1.0,6.4,5.26),(5.5,8.2,5.26),(9.0,6.0,5.26),(13.2,8.0,5.26),(15.8,6.2,5.26)):
        m.tube((u,v,z-.1),(u,v,z+.32),.09,n=8,slot='metal',color='#8f9294')
    for u in (6.0,10.0):m.tube((u,11.4,cm.z(u,11.4)-.15),(u,11.4,cm.z(u,11.4)+.45),.11,n=8,slot='metal',color='#55585a')
    m.tube((-13.5,2.2,back.z(-13.5,2.2)-.15),(-13.5,2.2,back.z(-13.5,2.2)+.45),.07,n=7,slot='metal',color='#55585a')
    # ---- the cellar hatch at the east gable
    u0=1.985;a,c=-10.2,-8.8;g0=g(2.6,-9.5)
    P=[(u0,a,g0+1.05),(u0,c,g0+1.05),(u0+1.05,c,g0+.3),(u0+1.05,a,g0+.3)];m.poly(P[::-1],'wood','#7a5840')
    for y,sg in ((a,-1),(c,1)):
        T=[(u0,y,g0-.3),(u0+1.05,y,g0-.3),(u0+1.05,y,g0+.3),(u0,y,g0+1.05)];m.poly(T if sg<0 else T[::-1],'wood','#70503a')
    m.poly([(u0+1.05,a,g0-.3),(u0+1.05,c,g0-.3),(u0+1.05,c,g0+.3),(u0+1.05,a,g0+.3)],'wood','#70503a')
    for y in (a+.03,(a+c)/2,c-.03):m.poly([(u0+.02,y-.025,g0+1.05),(u0+1.06,y-.025,g0+.31),(u0+1.06,y+.025,g0+.31),(u0+.02,y+.025,g0+1.05)],'wood',TR)
draw.angle=A
build=turned(draw)
