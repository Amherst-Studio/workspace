"""Mountain Farms on Route 9, Hadley (ma-113143_900839): the open-air row of shops with Whole Foods and Walmart.
Replaces mountain_farms.py. Every main feature with its source: records/facts/route9-mountain-farms.json.

MEASURED  state laser scan of spring 2024 (tiles 18TYM700690 and 700692), heights above the middle of the ground round the building:
          the roof planes (7.25 west, 5.9 falling to 5.5 grocer, 7.1 falling to 6.4, 5.7 and 6.35 middle, 6.6 falling to 6.0 Walmart),
          every parapet and entrance piece along the front, the grocer's green roof (ridge 9.8, 20 m wide), arches and gables,
          Walmart's sloping porch roofs 4.6 to 8.5 with small gablets, the raised block 9.45, ground along the front -0.3 to +0.7.
SEEN      owner's page, two pictures of the real fronts. Grocer: green ribbed roof, tan boards with battens, white trim, diamond window,
          green porch on white square posts with stone feet, cream clapboards over red brick with green awnings, green letters with
          white edges. Corner shops: tan plaster over brown split-face block, thick pale cornice, arched parapet with a dark green
          field, striped awning, big planters, link with a round-headed upright and its disc, white window frames.
          State aerials 2014 to 2025: white roofs of the grocer and Walmart, dark roofs elsewhere, dark shingles of the porches, roof units.
          Two pictures of 2007 (Wikimedia Commons). Barnes & Noble: bowed caramel front, pale stepped cornices, lighter flanks with a dark
          square, brick piers with lanterns, two round columns, flat-arched windows. Gabled unit: cream, stepped gable, two small dark
          windows, square posts, pale ribbed roof. Famous Footwear: brown field under a bowed white cornice. White cornice of the Ulta unit.
          Newspaper picture of August 2021. Walmart: tan peaked front with a blue field, split-face piers with a green diamond in a white
          square, terracotta fascia, shingled porches with plastered dormers, doors in the side of the entrance block.
          Every one of these shapes agrees with the scan of 2024, apart from Old Navy: its glass arch is gone, the front is flat at 9.9 m.
READ      which shop stands where: the centre's own directory map; which are open: its shop list (25 Dec 2026).
INFERRED  HomeGoods in the large unit without a name on the map, its letters in the place of the older shop's; plaster over block on the
          fronts no picture shows; Walmart's side walls, second pair of doors, Pickup and Subway signs (small in the picture).
GUESSED   Marshalls, Michaels, today's front of Old Navy, Ulta's letters, back doors. Two small units with no known shop today have
          blank walls. A pickup canopy approved for Walmart in 2026 is left out: whether it stands is not known.
"""
import math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import *
from letters import sign,width
NAME='cloud_mountain_farms';IDS=['ma-113143_900839'];A=17.04;B=60.5

TAN='#cbc0aa';TAN2='#b9a78b';PALE='#dcd7c9';BLK='#8d7a68';BLK2='#776753';WHT='#ebe8df';CREAM='#ddd5bd';BRK='#98594a';BRD='#bba27e'
GRN='#86a894';GRN2='#3f6b57';AWN='#17593f';FIELD='#475c3b';GLS='#2f3a3a';STL='#dadbd6';DK='#3b3d3e';SHG='#5d5751';DARK='#565a5d';MEM='#e4e3dd';FOOT=-1.7
CRM='#cfc5b1';TBL='#a28d78';CARA='#a6876c';FLNK='#b6a083';COR='#d6cdb9'         # as on the two pictures of 2007
WTN='#b2916a';WBL='#97705d';FAS='#8b5d4b';BLU='#2f74c0';SPK='#e3a12d';GDI='#4d8872'   # as on the picture of 2021
JT=4.0                                                                         # joint between block and plaster
sg=lambda t,x,z,h,c='#f1ede2',s='sans':dict(t=t,x=x,z=z,h=h,c=c,s=s)

def glass(c,w,z0,z1,n=2,h=0,**k):return W(c,w,z0,z1,bars=(n-1,h),head=None,sill=False,frame=STL,glass=GLS,depth=k.pop('depth',.14),**k)
def leaves(f,x,g,n=2,h=2.2,d=-.08):
    """Frames of glass doors, drawn in front of the glass."""
    for i in range(n):
        a=x-n*.5+i
        for b,c in ((a+.03,a+.13),(a+.87,a+.97)):q(f,b,c,g+.03,g+h,d,STL,'metal')
        q(f,a+.13,a+.87,g+.03,g+.28,d,STL,'metal');q(f,a+.13,a+.87,g+1.0,g+1.08,d,STL,'metal')
    q(f,x-n*.5,x+n*.5,g+h,g+h+.12,d,STL,'metal')
def stamp(f,s,d,lod):sign(f,s['t'],s['x'],-d,s['z'],s['h'],0,.13,'paint',s['c'],s['s'],lod)
def awning(f,a,b,z0,z1,out,color=AWN,lod=0,stripes=None):
    f.poly([(a,-out,z0),(b,-out,z0),(b,-.03,z1),(a,-.03,z1)],'paint',color);f.poly([(b,-out,z0),(b,-.03,z0),(b,-.03,z1)],'paint',color);f.poly([(a,-.03,z0),(a,-out,z0),(a,-.03,z1)],'paint',color)
    q(f,a,b,z0-.22,z0,out,color,'paint')
    if lod:return
    f.poly([(a,-.03,z0),(b,-.03,z0),(b,-out,z0),(a,-out,z0)],'paint',shade(color,.6))
    for x0,x1,c in stripes or ():
        n=.02 if c!='#6f9a80' else .035;f.poly([(x0,-out-n,z0-.22),(x1,-out-n,z0-.22),(x1,-out-n,z0),(x0,-out-n,z0)],'paint',c);f.poly([(x0,-out-n,z0),(x1,-out-n,z0),(x1,-.03-n,z1),(x0,-.03-n,z1)],'paint',c)
def cornice_(f,L,top,h=.85):
    bx(f,0,L,0,.12,top-h,top-.32,PALE,'stucco','b');bx(f,0,L,0,.3,top-.32,top,WHT,'stucco','')
def shop(m,p0,p1,top,g,lod,ops=(),extra=None,signs=(),up=TAN,low=BLK,cor=.85,panels=(),jt=JT,slot='stucco',foot=FOOT,lowslot='block'):
    """A front as on the pictures: split-face block below, plaster above, thick pale cornice. g = ground at its foot."""
    def fn(f,L):
        j=g+jt;O=[dict(o,z0=o['z0']+g,z1=o['z1']+g) for o in ops]
        if j<top:wall(f,L,foot,j,low,O,lod,lowslot);q(f,0,L,j,top,0,up,slot)
        else:wall(f,L,foot,top,low,O,lod,lowslot)
        for s in signs:stamp(f,s,s.get('d',.02),lod)
        if lod:return
        if j<top:bx(f,0,L,0,.07,j-.02,j+.13,PALE,'stucco','')
        if cor:cornice_(f,L,top,cor)
        for a,b,z0,z1 in panels:bx(f,a,b,0,.035,z0,z1,PALE,'stucco','b')
        if extra:extra(f,L)
    face(m,p0,p1,fn)
def store(c,w,door=2,hi=2.95):
    """Shop window of width w centred at c, doors in its middle: openings and the leaves."""
    k=door*1.0+.3;s=(w-k)/2;n=max(1,round(s/1.6))
    O=[W(c,k,.02,hi,bars=(0,0),head=None,sill=False,frame=STL,glass=GLS,depth=.12)]
    if s>.8:O+=[glass(c-k/2-s/2-.06,s-.12,.65,hi,n,1),glass(c+k/2+s/2+.06,s-.12,.65,hi,n,1)]
    return O
def capped(m,p0,p1,zt,zr,t,back='#c9c5ba',top=WHT):
    """Inner face and top of a parapet t metres thick; the wall runs p0 to p1 with the outline."""
    (a,b),(c,d)=p0,p1;L=math.dist(p0,p1);n=((b-d)/L*t,(c-a)/L*t)
    m.poly([(c+n[0],d+n[1],zr-.05),(a+n[0],b+n[1],zr-.05),(a+n[0],b+n[1],zt),(c+n[0],d+n[1],zt)],'roof_membrane',back);m.poly([(a,b,zt),(c,d,zt),(c+n[0],d+n[1],zt),(a+n[0],b+n[1],zt)],'metal',top)
    k=.02/L;p0,p1=(a+(c-a)*k,b+(d-b)*k),(c-(c-a)*k,d-(d-b)*k)
    for e,s in ((p0,1),(p1,-1)):
        P=[(e[0],e[1],zr-.05),(e[0],e[1],zt),(e[0]+n[0],e[1]+n[1],zt),(e[0]+n[0],e[1]+n[1],zr-.05)];m.poly(P[::s],'stucco',TAN2)
def plain(m,P,top,lod,color=TAN2,slot='block',foot=FOOT,skip=(),coping=True):
    """Plain walls along an open line of points."""
    for k,(a,b) in enumerate(zip(P,P[1:])):
        if k in skip:continue
        t=top[k] if isinstance(top,(list,tuple)) else top
        face(m,a,b,lambda f,L:(q(f,0,L,foot,t,0,color,slot),None if lod or not coping else bx(f,0,L,0,.05,t-.18,t,PALE,'metal','b')))
def roof(m,P,z,color,slot='roof_membrane'):m.poly([(u,v,z(u,v) if callable(z) else z) for u,v in P],slot,color)
def back(f,x,z,dock=False):
    if dock:
        q(f,x-1.3,x+1.3,z+1.1,z+3.6,.03,'#b9bab3','metal_panel')
        for s in (-1,1):bx(f,x+s*1.5-.2,x+s*1.5+.2,0,.3,z+.8,z+3.6,'#2a2c2b','metal','bd')
        bx(f,x-1.7,x+1.7,0,.3,z+3.6,z+4.0,'#2a2c2b','metal','b')
    else:bx(f,x-.6,x+.6,0,.055,z,z+2.22,'#6f7371','metal','bd');q(f,x-.5,x+.5,z+.04,z+2.12,.065,'#9b9d97','metal');bx(f,x-.25,x+.25,0,.2,z+2.65,z+2.87,DK,'metal','b')
def rtu(m,u,v,z,lod,s=1.0,h=1.5,turn=0):
    t=Mesh();w,d=1.05*s,1.35*s;t.box(-w,w,-d,d,z-.1,z+h,'metal_panel','#b1b4af','d')
    if not lod:
        t.box(-w*.9,w*.9,-d-.6*s,-d,z+.4,z+h-.2,'metal','#8b908d','b')
        for a in (-.45,.45):t.tube((a*s,.5*s,z+h),(a*s,.5*s,z+h+.12),.36*s,n=8,slot='metal',color='#4f5452')
    m.add(t,at=(u,v,0),yaw=turn)
def planter(m,u,v,z,r=.75):
    m.poly([(u-r,v-r,z+.95),(u+r,v-r,z+.95),(u+r,v+r,z+.95),(u-r,v+r,z+.95)],'wood','#4a3c30')
    for k in range(4):
        c=[(-1,-1),(1,-1),(1,1),(-1,1)];a,b=c[k],c[(k+1)%4];m.poly([(u+a[0]*r*.75,v+a[1]*r*.75,z-.1),(u+b[0]*r*.75,v+b[1]*r*.75,z-.1),(u+b[0]*r,v+b[1]*r,z+.95),(u+a[0]*r,v+a[1]*r,z+.95)],'concrete','#a99c88')
    m.tube((u,v,z+.95),(u,v,z+2.1),.5,.08,n=7,slot='wood',color='#3f5a34',caps=False)

def rows(f,x0,x1,top,steps):
    """Stepped cornice: (height, how far it stands out) from the top down."""
    z=top
    for h,d in steps:bx(f,x0-d,x1+d,0,d,z-h,z,COR,'stucco','b');z-=h
def segment(f,c,w,z0,zs,rise,glass_=GLS,wallc=BRK,bars=2):
    """Window with a flat arch: the opening is square, the brick corners and the pale arch lie before its head."""
    n=8;X=[c-w/2+w*i/n for i in range(n+1)];Z=[zs+rise*(1-((x-c)/(w/2))**2) for x in X];zt=zs+rise
    for i in range(n):
        if max(zt-Z[i],zt-Z[i+1])>.02:f.poly([(X[i],.0,Z[i]),(X[i+1],.0,Z[i+1])]+([(X[i+1],.0,zt)] if zt-Z[i+1]>.01 else [])+([(X[i],.0,zt)] if zt-Z[i]>.01 else []),'brick',wallc)
        k=lambda x,z,g_:(c+(x-c)*(1+g_/(w/2)),-.05,z+g_);f.poly([k(X[i],Z[i],0),k(X[i+1],Z[i+1],0),k(X[i+1],Z[i+1],.24),k(X[i],Z[i],.24)],'stucco',COR)
    for i in range(1,bars+1):q(f,c-w/2+w*i/(bars+1)-.03,c-w/2+w*i/(bars+1)+.03,z0,zs+rise*.6,-.085,DK,'metal')
def lantern(f,x,z,d):
    f.tube((x,-d-.16,z),(x,-d-.16,z+.62),.13,n=8,slot='metal',color='#24433a');f.tube((x,-d-.16,z+.62),(x,-d-.16,z+.74),.14,n=8,slot='lit_glass',color='#e9e2c4');f.tube((x,-d-.16,z-.1),(x,-d-.16,z),.14,n=8,slot='lit_glass',color='#e9e2c4')
def marks(f,L,z,seed,color,step=1.3,x0=0):
    """Rain marks under a coping."""
    import random
    r=random.Random(seed);x=x0+r.random()
    while x<L-.3:
        w=.05+r.random()*.16;h=.3+r.random()**2*1.2;q(f,x,x+w,z-h,z,.019,shade(color,.92+r.random()*.05),'stucco');x+=w+step*(.25+r.random()*1.5)

# ------------------------------------------------------------------ west part, frame of the grocer's front
F=.9
zW=7.22;zG=lambda u,v:5.9+.0095*v;zP=lambda u,v:6.33+.0105*v;zC=lambda u,v:7.1+.0108*v
def west(m,lod):
    # Marshalls and Michaels
    g=-.25;x=lambda u:-196.8-u
    roof(m,[(-271.6,-69),(-232.4,-69),(-232.4,-50.2),(-196.8,-50.2),(-196.8,F),(-271.6,F)],zW,DARK)
    def side(f,L):
        for t in (17,49):back(f,t,-.3)
        for t in (8,30,60):bx(f,t-.3,t+.3,0,.25,5.2,5.45,DK,'metal','b')
    plain(m,[(-271.6,F),(-271.6,-69),(-232.4,-69),(-232.4,-50.2),(-196.8,-50.2),(-196.8,F)],7.42,lod)
    if not lod:
        face(m,(-271.6,F),(-271.6,-69),side);face(m,(-271.6,-69),(-232.4,-69),lambda f,L:[back(f,t,-.35) for t in (6,24)])
        face(m,(-232.4,-69),(-232.4,-56.6),lambda f,L:[back(f,t,-1.4,True) for t in (3.4,8)]);face(m,(-226.3,-50.2),(-196.8,-50.2),lambda f,L:[back(f,4,-1.0,True),back(f,9,-.9),back(f,20,-.8)])
    m.box(-232.4,-226.3,-56.5,-50.2,FOOT,3.0,'block',BLK,'dbr');P=[(-232.4,-56.5),(-226.3,-56.5),(-226.3,-50.2),(-232.4,-50.2)];roof(m,P,3.02,DARK)
    shop(m,(-196.8,F),(-271.6,F),7.42,g,lod,[glass(x(u),w,.65,2.95,n,1) for u,w,n in ((-227,5.2,3),(-233.5,5.2,3),(-239,3.2,2),(-264.5,4.2,2))],cor=.6)
    # arched entrance of Marshalls
    z0,z1=7.05,8.85;c=-251.9;h=8.7;N=6 if lod else 12;fv=4.4
    X=[c+h-2*h*i/N for i in range(N+1)];Z=[z0+(z1-z0)*(1-((t-c)/h)**2) for t in X]
    shop(m,(c+h,fv),(c-h,fv),z0-.02,g,lod,[*store(h,7.6,4,3.1)],cor=0,signs=[sg('MARSHALLS',h,5.35,1.25,'#20406e')],extra=lambda f,L:leaves(f,h,g,4))
    for a,b,p,r in zip(X,X[1:],Z,Z[1:]):
        m.poly([(a,fv,z0-.02),(b,fv,z0-.02),(b,fv,r),(a,fv,p)],'stucco',TAN);m.poly([(b,F-.4,r),(b,fv,r),(a,fv,p),(a,F-.4,p)],'metal',WHT);m.poly([(b,F-.4,6.9),(a,F-.4,6.9),(a,F-.4,p),(b,F-.4,r)],'stucco',TAN2)
        if not lod:m.poly([(a,fv+.16,p-.55),(b,fv+.16,r-.55),(b,fv+.16,r),(a,fv+.16,p)],'stucco',WHT);m.poly([(a,fv,p-.55),(b,fv,r-.55),(b,fv+.16,r-.55),(a,fv+.16,p-.55)],'stucco',PALE);m.poly([(b,fv,r),(b,fv+.16,r),(a,fv+.16,p),(a,fv,p)],'metal',WHT)
    plain(m,[(c+h,F),(c+h,fv)],z0,lod,TAN,'stucco',coping=False);plain(m,[(c-h,fv),(c-h,F)],z0,lod,TAN,'stucco',coping=False)
    # Michaels: a box 8.5 high with a taller piece in its middle
    a,b=-197.2,-221.9;fv=4.3
    plain(m,[(a,F),(a,fv)],8.5,lod,TAN,'stucco');plain(m,[(b,fv),(b,F)],8.5,lod,TAN,'stucco');m.poly([(b,F-.02,7.2),(a,F-.02,7.2),(a,F-.02,8.5),(b,F-.02,8.5)],'stucco',TAN2);roof(m,[(b,F),(a,F),(a,fv),(b,fv)],8.48,DARK)
    L_=a-b;shop(m,(a,fv),(b,fv),8.5,g,lod,[*store(L_/2,8,4,3.1),glass(3.9,3.6,.65,2.95,2,1),glass(L_-3.9,3.6,.65,2.95,2,1)],extra=lambda f,L:leaves(f,L/2,g,4))
    m.box(-217.3,-202.6,fv-.75,fv+.32,4.6,10.1,'stucco',TAN2,'')
    face(m,(-202.6,fv+.32),(-217.3,fv+.32),lambda f,L:(stamp(f,sg('MICHAELS',L/2,6.1,1.5,'#a02430'),.02,lod),None if lod else cornice_(f,L,10.1)))
    # grocer and the small shop beside it
    roof(m,[(-196.8,-44.7),(-190.3,-44.7),(-190.3,F),(-196.8,F)],lambda u,v:zG(u,v)-.02,DARK);roof(m,[(-190.3,-44.7),(-136.9,-44.7),(-136.9,F),(-190.3,F)],zG,MEM)
    roof(m,[(-136.9,-44.7),(-131.7,-44.7),(-130,-51.2),(-121.8,-48.2),(-121.8,-44.7),(-102,-44.7),(-102,F),(-136.9,F)],zP,DARK)
    m.box(-172.9,-148,-44.7,-39,5.4,6.9,'block',TAN2,'du');roof(m,[(-172.9,-44.7),(-148,-44.7),(-148,-39),(-172.9,-39)],6.9,MEM)
    plain(m,[(-196.8,-44.7),(-136.9,-44.7)],5.52,lod);plain(m,[(-136.9,-44.7),(-131.7,-44.7),(-130,-51.2),(-121.8,-48.2),(-121.8,-44.7),(-102,-44.7)],[5.95,6.45,6.45,6.45,5.95],lod)
    roof(m,[(-131.7,-44.7),(-130,-51.2),(-121.8,-48.2),(-121.8,-44.7)],6.4,DARK)
    if not lod:face(m,(-196.8,-44.7),(-136.9,-44.7),lambda f,L:[back(f,t,-.8,d) for t,d in ((6,0),(16,1),(20.5,1),(33,0),(48,0))]);face(m,(-130,-51.2),(-121.8,-48.2),lambda f,L:[back(f,t,-1.3,True) for t in (2.4,6.2)])
    # clapboards over brick with green awnings
    def side_(p,q_,top,g,aw,win,sg_=None,plainx=()):
        def fn(f,L):
            O=[glass(c_,w,g+.75,g+2.75,n,1) for c_,w,n in win];wall(f,L,FOOT,g+2.45,BRK,[dict(o,z1=min(o['z1'],g+2.45)) for o in O],lod,'brick');q(f,0,L,g+2.45,top,0,CREAM,'clapboard')
            for a,b in aw:awning(f,a,b,g+2.55,g+4.75,1.35,lod=lod)
            if lod:return
            bx(f,0,L,0,.06,top-.3,top,WHT,'wood','b');bx(f,0,L,0,.05,g+2.45,g+2.6,WHT,'wood','')
            for a in plainx:back(f,a,g)
        face(m,p,q_,fn)
    side_((-102.3,F),(-117,F),6.35,-.05,[(3.4,9.4)],[(6.4,5.2,3)],plainx=(12.5,))
    side_((-136.9,F),(-179.5,F),6.02,-.15,[(3.2,9.2),(13.5,19.5),(24,30),(34.5,40.5)],[(6.2,5.2,3),(16.5,5.2,3),(27,5.2,3),(37.5,5.2,3)])
    def small(f,L):
        O=[dict(o,z0=o['z0']-.2,z1=min(o['z1']-.2,2.25)) for o in store(L/2,11,2,2.6)];wall(f,L,FOOT,2.25,BRK,O,lod,'brick');q(f,0,L,2.25,6.02,0,CREAM,'clapboard')
        if not lod:leaves(f,L/2,-.2,2,2.1);bx(f,0,L,0,.06,5.72,6.02,WHT,'wood','b');bx(f,L/2-4,L/2+4,0,.09,3.3,4.6,WHT,'metal','b');bx(f,0,L,0,.05,2.25,2.4,WHT,'wood','')
    face(m,(-179.5,F),(-196.8,F),small)
    grocer(m,lod)
    # parapet between the grocer and the next shop, then the row to the corner
    x=lambda u:7.6-u;g=.08
    OUT=[(-102,F),(-102,-71.2),(-90.9,-71.2),(-90.9,-64.6),(-58,-64.6),(-58,-72.2),(-55,-72.2),(-55,-80.7),(-38.1,-80.7),(-38.1,-64.6),(7.6,-64.6),(7.6,F)]
    roof(m,OUT,zC,DARK)
    plain(m,OUT[:3],[8.0,6.45,6.5][:2],lod);plain(m,OUT[2:-1],6.5,lod);plain(m,[(7.6,-64.6),(7.6,-8.7)],7.1,lod);capped(m,(-102,F),(-102,-44.7),8.0,6.4,.4)
    if not lod:
        face(m,(-90.9,-64.6),(-58,-64.6),lambda f,L:[back(f,t,-.5,d) for t,d in ((5,1),(12,0),(24,1),(29,0))]);face(m,(-38.1,-64.6),(7.6,-64.6),lambda f,L:[back(f,t,-1,d) for t,d in ((6,1),(15,0),(27,0),(35,1),(41,0))]);face(m,(-55,-80.7),(-38.1,-80.7),lambda f,L:[back(f,t,-1.1,d) for t,d in ((4,1),(9,1),(14.5,0))])
        for k in (-96.5,):face(m,(-102,-71.2),(-90.9,-71.2),lambda f,L:back(f,5.5,-.9,True))
    O=[];lv=[]
    for c_,w in ((-1,11),(-73.5,13),(-92,13)):O+=store(x(c_),w);lv.append(x(c_))
    O+=[glass(x(u),w,.65,2.95,n,1) for u,w,n in ((-33.5,6,4),(-42,5,3))]
    S=[sg('The Paper Store',x(-.6),5.15,1.0,'#2c4a3c','serif'),sg('J.CREW FACTORY',x(-92.3),5.3,.95,'#2b3442')]
    def row(f,L):
        for t in lv:leaves(f,t,g)
        for u in (-64.75,-82.7,-101.2):                                        # flat uprights that stand above the parapet
            bx(f,x(u)-.42,x(u)+.42,0,.3,FOOT,9.0,CRM,'stucco','bd');bx(f,x(u)-.5,x(u)+.5,-.3,.38,9.0,9.14,WHT,'metal','')
        marks(f,L,7.62,3,CRM)
    shop(m,(7.6,F),(-102,F),8.5,g,lod,O,signs=S,extra=row,up=CRM,low=TBL,jt=3.25,cor=.7)
    shop(m,(7.6,-8.6),(7.6,F),8.5,.12,lod,panels=[(1.2,8.2,5.2,7.0)]);capped(m,(7.6,-8.6),(7.6,F),8.5,7,.5);capped(m,(7.1,F),(-101.6,F),8.5,7.1,.8)
    gabled(m,g,lod)
    # Old Navy: a plain high front on the wall. The glass arch of the picture of 2007 is gone: flat at 9.9 m in the scan of 2024, straight shadow in the aerials since 2019
    a,b,fv=-7.2,-28.5,4.2;L_=a-b
    shop(m,(a,fv),(b,fv),9.9,g,lod,up=CRM,low=TBL,ops=[*store(L_/2,8,4,3.1),glass(3.6,4,.65,2.95,3,1),glass(L_-3.6,4,.65,2.95,3,1)],signs=[sg('OLD NAVY',L_/2,6.1,1.6,'#1f3a63')],extra=lambda f,L:leaves(f,L/2,g,4))
    capped(m,(a,fv),(b,fv),9.9,7.1,.9);roof(m,[(b,F),(a,F),(a,fv-.9),(b,fv-.9)],7.16,DARK)
    plain(m,[(a,F),(a,fv)],9.9,lod,CRM,'stucco');plain(m,[(b,fv),(b,F)],9.9,lod,CRM,'stucco')

def gabled(m,g,lod):
    """The unit with the gable (HomeGoods today): cream front with two small dark windows, stepped gable on square posts, pale ribbed metal roof, glass set back."""
    a,b,fv=-45.0,-64.0,4.4;c=-54.5;h=6.8;ze=7.75;zr=10.35;s=(zr-ze)/h;j=4.35;SEAM='#c9c4b8';o=.35
    z=lambda x:zr-s*abs(x-9.5)
    def front(f,L):
        q(f,0,L,j,ze,0,CRM,'stucco');f.poly([(9.5-h,0,ze),(9.5+h,0,ze),(9.5,0,zr)],'stucco',CRM)
        stamp(f,sg('HomeGoods',9.5,5.0,1.35,'#8c2433','serif'),.03,lod)
        if lod:return
        for x in (1.45,17.55):bx(f,x-.72,x+.72,0,.05,5.3,6.55,DK,'metal','b');[q(f,x+p,x+p+.6,5.36+r,5.9+r,.056,GLS,'glass') for p in (-.66,.06) for r in (0,.6)]
        for x0,x1 in ((0,9.5-h),(9.5+h,L)):bx(f,x0,x1,0,.22,ze-.3,ze,COR,'stucco','lr');bx(f,x0,x1,0,.1,ze-.62,ze-.3,COR,'stucco','ulr')
        for w,p,d,r in ((h+.3,.0,.42,.42),(h-.35,.42,.26,.3),(h-1.0,.95,.1,.22)):                 # three steps of the raking cornice
            for e in (-1,1):
                x0=9.5+e*w;P=[(x0,z(x0)-p-r),(9.5,zr-p-r),(9.5,zr-p),(x0,z(x0)-p)];P=P if e<0 else P[::-1];f.poly([(t,-d,y) for t,y in P],'stucco',COR)
                E=[(x0,-.0,z(x0)-p-r),(9.5,-.0,zr-p-r),(9.5,-d,zr-p-r),(x0,-d,z(x0)-p-r)];f.poly(E if e<0 else E[::-1],'stucco',shade(COR,.82))
                E=[(x0,0,z(x0)-p-r),(x0,-d,z(x0)-p-r),(x0,-d,z(x0)-p),(x0,0,z(x0)-p)];f.poly(E if e<0 else E[::-1],'stucco',COR)
        bx(f,4.2,14.8,0,.06,j+.02,j+.2,COR,'stucco','b');marks(f,2.4,ze-.66,5,CRM);marks(f,L-.2,ze-.66,6,CRM,x0=16.6)
    face(m,(a,fv),(b,fv),front)
    U=lambda x:a-x;w0=fv-2.6                                                    # the glass stands 2.6 m back
    for x0,x1,co,sl in ((.03,1.0,CRM,'stucco'),(4.5,5.5,CRM,'stucco'),(8.6,9.6,CRM,'stucco'),(12.7,13.7,CRM,'stucco'),(18.0,18.97,CRM,'stucco'),(13.7,18.0,TBL,'block')):
        d=.02 if sl=='block' else 0;m.box(U(x1),U(x0),fv-(.5 if sl=='block' else .95),fv-d,FOOT,j,sl,co,'du')
        if sl!='block' and not lod:m.box(U(x1)-.05,U(x0)+.05,fv-1.0,fv+.05,g-.6,g+.55,'block',TBL,'d')
    face(m,(U(1.0),w0),(U(13.7),w0),lambda f,L:(wall(f,L,FOOT,j,CRM,[W(L/2+t,3.7,g+.05,j-.35,bars=(2,2),head=None,sill=False,frame=STL,glass=GLS,depth=.1) for t in (-4.1,0,4.1)],lod,'stucco'),None if lod else [leaves(f,L/2+t,g+.03,2,2.25,-.06) for t in (-4.1,0)]))
    m.poly([(b,F,j),(a,F,j),(a,fv,j),(b,fv,j)][::-1],'stucco',shade(CRM,.9))
    for p,r in (((a,F),(a,fv)),((b,fv),(b,F))):plain(m,[p,r],ze,lod,CRM,'stucco',coping=False)
    for u0,u1 in ((c+h,a),(b,c-h)):roof(m,[(u0,F-.1,),(u1,F-.1),(u1,fv,),(u0,fv)],ze+.003,WHT,'metal')
    m.poly([(c-h,F-.4,7.0),(c+h,F-.4,7.0),(c+h,F-.4,ze),(c,F-.4,zr),(c-h,F-.4,ze)][::-1],'stucco',TAN2)
    for e in (1,-1):
        P=[(c,F-.4,zr+.06),(c+e*(h+o),F-.4,ze-s*o+.06),(c+e*(h+o),fv+.44,ze-s*o+.06),(c,fv+.44,zr+.06)];m.poly(P[::-1] if e>0 else P,'metal_panel',SEAM)
        if lod:continue
        for i in range(1,14):x=c+e*(h+o)*i/14;zz=zr-s*abs(x-c)+.06;m.poly([(x-.025,F-.38,zz+.04),(x+.025,F-.38,zz+.04),(x+.025,fv+.42,zz+.04),(x-.025,fv+.42,zz+.04)],'metal',shade(SEAM,1.05 if i%2 else .93))
        x=c+e*(h+o);E=[(x,F-.4,ze-s*o-.1),(x,fv+.44,ze-s*o-.1),(x,fv+.44,ze-s*o+.06),(x,F-.4,ze-s*o+.06)];m.poly(E[::-1] if e>0 else E,'metal',WHT)

def grocer(m,lod):
    """Green gable roof along the front, porch below it: as on the owner's picture."""
    a,b=-116.6,-136.9;g=-.1;r=-2.0;e=1.45;k=-5.6;zr=9.8;ze=7.75;zk=7.5;w=F+.05
    s=(zr-ze)/(e-r);sb=(zr-zk)/(r-k)
    o=.35
    m.poly([(b-o,e,ze),(b-o,r,zr),(a+o,r,zr),(a+o,e,ze)],'metal_panel',GRN);m.poly([(a+o,k,zk),(a+o,r,zr),(b-o,r,zr),(b-o,k,zk)],'metal_panel',GRN)
    zf=zr-s*(w-r)
    face(m,(a,w),(b,w),lambda f,L:(q(f,0,L,4.2+g,zf,0,BRD,'board_batten'),wall(f,L,FOOT,4.2+g,BRD,[dict(o_,z0=o_['z0']+g,z1=o_['z1']+g) for o_ in (W(12.6,6.4,.02,3.0,bars=(3,1),head=None,sill=False,frame=WHT,glass=GLS,depth=.16),glass(3.6,3,.8,2.9,3,2),glass(7.6,2.4,.8,2.9,2,2),glass(17.6,2.6,.8,2.9,2,2))],lod,'board_batten'),
        stamp(f,sg('WHOLE FOODS MARKET',L/2+.05,5.1+g,1.2,'#f4f3ee','serif'),0,lod),stamp(f,sg('WHOLE FOODS MARKET',L/2,5.15+g,1.18,'#14603f','serif'),.1,lod) if not lod else None,
        None if lod else (leaves(f,12.6,g,4,2.2,-.1),[bx(f,x0,x1,0,.12,FOOT,g+.95,'#b5a27f','stone','bd') for x0,x1 in ((0,2.05),(5.15,6.35),(8.85,9.35),(15.85,16.25),(18.95,L))])))
    m.poly([(a,k+.3,5.9),(a,w,5.9),(a,w,zf),(a,r,zr-.05),(a,k+.3,zk+.1)],'board_batten',BRD);m.poly([(b,w,5.4),(b,k+.3,5.4),(b,k+.3,zk+.1),(b,r,zr-.05),(b,w,zf)],'board_batten',BRD);m.poly([(b,k+.3,5.4),(a,k+.3,5.4),(a,k+.3,zk+.15),(b,k+.3,zk+.15)],'board_batten',BRD)
    for u,d in ((a,1),(b,-1)):                                                 # white raking boards, diamond window
        for v0,z0 in ((e,ze),(k,zk)):
            x1=u+d*o;P=[(x1,v0,z0-.42),(x1,r,zr-.42),(x1,r,zr+.01),(x1,v0,z0+.01)];n=(v0>r)==(d>0);m.poly(P[::-1] if n else P,'wood',WHT)
        if not lod:
            c=(r,8.35);x1=u+d*.05;Q=[(x1,c[0],c[1]-.85),(x1,c[0]+.55,c[1]),(x1,c[0],c[1]+.85),(x1,c[0]-.55,c[1])];m.poly(Q if d>0 else Q[::-1],'wood',WHT)
            for sy in (-1,1):
                for sz in (-1,1):
                    y,z=c[0]+sy*.2,c[1]+sz*.31;Q=[(x1+d*.02,y,z-.27),(x1+d*.02,y+.17,z),(x1+d*.02,y,z+.27),(x1+d*.02,y-.17,z)];m.poly(Q if d>0 else Q[::-1],'glass',GLS)
    m.box(b-o+.02,a+o-.02,e-.08,e+.02,ze-.45,ze-.02,'wood',WHT,'')
    # porch
    pf,p0,p1=4.0,3.12+g,4.15+g
    m.poly([(b-.1,pf,p0),(b-.1,w,p1),(a+.1,w,p1),(a+.1,pf,p0)],'metal_panel',GRN);m.box(b-.1,a+.1,pf-.35,pf,p0-.42,p0-.02,'wood',WHT,'u');m.box(b-.1,a+.1,pf,pf+.05,p0-.1,p0+.02,'metal',GRN2,'b')
    for u,d in ((a+.1,1),(b-.1,-1)):P=[(u,w,p0-.42),(u,pf-.35,p0-.42),(u,pf-.35,p0+.1),(u,w,p1)];m.poly(P[::-1] if d>0 else P,'board_batten',BRD)
    m.poly([(b-.1,w,p0-.42),(a+.1,w,p0-.42),(a+.1,pf-.35,p0-.42),(b-.1,pf-.35,p0-.42)][::-1],'wood',WHT)
    if not lod:
        n=30
        for i in range(1,n):
            u=b+(a-b)*i/n
            for (v0,z0,v1,z1) in ((e,ze,r,zr),(pf,p0,w,p1)):m.poly([(u-.03,v0,z0+.05),(u-.03,v1,z1+.05),(u+.03,v1,z1+.05),(u+.03,v0,z0+.05)],'metal',shade(GRN,1.12))
        m.box(b-o,a+o,r-.12,r+.12,zr-.03,zr+.06,'metal',GRN2,'d')
    for i,u in enumerate((-135.9,-132.4,-128.9,-123.3,-120,-117.0)):
        m.box(u-.21,u+.21,pf-.5,pf-.08,g+.9,p0-.42,'wood',WHT,'ud');m.box(u-.33,u+.33,pf-.62,pf+.04,-.6,g+.95,'stone','#b5a27f','d')
        if not lod:m.box(u-.29,u+.29,pf-.58,pf,p0-.6,p0-.42,'wood',WHT,'u')
    if not lod:
        C=('#5b7a45','#4d6a3e','#6f8a4e')
        for i,(u0,u1) in enumerate(((-135.3,-133),(-131.8,-129.5),(-122.7,-120.6))):   # shelves of plants between the posts
            m.box(u0,u1,pf-.75,pf+.35,-.25,.35,'wood','#8a7a62','d')
            for j in range(3):t=u0+(u1-u0)*(j+.5)/3;m.box(t-.33,t+.33,pf-.6,pf+.2,.35,.8+.25*((i+j)%3),'wood',C[(i+j)%3],'d')

# ------------------------------------------------------------------ middle and Walmart, frame of Walmart's front
def middle(m,Q,lod):
    zL,zH=5.72,6.36
    sp=lambda k:Q[k]
    # line between the lower and the higher roof
    t=math.radians(A-B);tr=lambda u,v:(u*math.cos(t)-v*math.sin(t),u*math.sin(t)+v*math.cos(t))
    S0,S1=tr(64,31.6),tr(94,-33.1);W0,W1=tr(7.6,-8.6),tr(7.6,-64.6)
    e21=lambda f_:(Q[21][0]+(Q[22][0]-Q[21][0])*f_,Q[21][1]+(Q[22][1]-Q[21][1])*f_)
    S0=e21(.15)
    roof(m,[W1,Q[73],Q[74],S1,S0,Q[22],Q[23],Q[24],Q[25],Q[26],Q[27],Q[28],Q[29],Q[30],Q[31],W0],zL,DARK)
    roof(m,[S1,Q[75],Q[76],Q[77],Q[78],(102.7,-102.2),(102.7,-27),Q[14],Q[15],Q[16],Q[17],Q[18],Q[19],Q[20],Q[21],S0],zH,DARK)
    L=math.dist(S0,S1);m.poly([(*S1,zL-.05),(*S0,zL-.05),(*S0,zH),(*S1,zH)][::1],'stucco',TAN2)
    plain(m,[W1,Q[73],Q[74],S1],6.25,lod);plain(m,[S1,Q[75],Q[76],Q[77],Q[78],(102.7,-102.2)],6.72,lod)
    if not lod:
        face(m,Q[74],Q[75],lambda f,L:[back(f,t,-.2,d) for t,d in ((8,0),(20,1),(25,0),(38,0),(50,1),(62,0),(75,0))]);face(m,Q[76],Q[77],lambda f,L:[back(f,t,.05,d) for t,d in ((5,0),(16,0))]);face(m,Q[78],(102.7,-102.2),lambda f,L:[back(f,t,.5,d) for t,d in ((7,0),(22,0),(30,1))])
    books(m,zH,lod)
    # Ulta: wing 8.1 and the higher front beside it
    g=.45;Q[21]=(71.05,Q[21][1]);L=math.dist(Q[21],Q[22])
    shop(m,Q[21],Q[22],8.1,g,lod,[W(c_,3.2,.5,3.0,bars=(0,1),head=None,sill=False,frame=DK,glass=GLS,depth=.14) for c_ in (2.6,6.7,10.2)],up=FLNK,low=BRK,lowslot='brick',jt=3.5,cor=1.1,
         extra=lambda f,L:([segment(f,c_,3.2,g+.5,g+2.45,.55) for c_ in (2.6,6.7,10.2)],bx(f,0,L,.07,.1,g+3.5,g+4.0,COR,'stucco','b'),bx(f,L-1.3,L-.1,0,.45,FOOT,3.55,BRK,'brick','bdu'),[bx(f,L-1.3-d,L-.1+d*0,0,.45+d,z0,z1,COR,'stucco','b') for z0,z1,d in ((3.55,4.15,.05),(4.15,4.5,.18),(4.5,4.85,.32))],lantern(f,L-.7,2.35,.45),marks(f,L-1.5,7.0,9,FLNK)));capped(m,Q[21],Q[22],8.1,zL,.7);plain(m,[Q[22],Q[23]],9,lod,TAN,'stucco')
    p,r=Q[23],Q[24];L=math.dist(p,r);c=6.2
    shop(m,p,r,7.35,.2,lod,store(c,9.5,2),cor=0,extra=lambda f,L:leaves(f,c,.2));capped(m,p,r,7.35,zL,.5)
    face(m,p,r,lambda f,L:(f.box(0,12.3,-.45,.7,4.3,9.0,'stucco',TAN,''),stamp(f,sg('ULTA BEAUTY',c,6.0,1.15,'#cf5a28'),.47,lod),None if lod else (bx(f,0,12.3,.45,.52,7.75,8.25,WHT,'stucco','b'),bx(f,0,12.3,.45,.64,8.25,8.7,WHT,'stucco','b'),bx(f,-.1,12.4,.45,.85,8.7,9.02,WHT,'stucco',''))))
    plain(m,[Q[24],Q[25]],7.35,lod,TAN,'stucco')
    # Famous Footwear
    p,r=Q[25],Q[26];L=math.dist(p,r);c=L/2+.5
    shop(m,p,r,7.3,.1,lod,store(c,10,2),cor=0,extra=lambda f,L:leaves(f,c,.1));capped(m,p,r,7.3,zL,.5)
    def bowed(f,L):
        """Famous Footwear: brown field under a bowed white cornice, white letters (picture of 2007; the bow is in the scan of 2024)."""
        x0,x1=1.6,L-.9;N=6 if lod else 12;X=[x0+(x1-x0)*i/N for i in range(N+1)];top=lambda x:8.35+.8*(1-((x-(x0+x1)/2)/(x1-x0)*2)**2);BR='#8d7560'
        for a,b in zip(X,X[1:]):
            f.poly([(a,-.6,4.1),(b,-.6,4.1),(b,-.6,top(b)),(a,-.6,top(a))],'stucco',BR);f.poly([(b,.7,5.6),(a,.7,5.6),(a,.7,top(a)),(b,.7,top(b))],'stucco',TAN2);f.poly([(a,-.6,top(a)),(b,-.6,top(b)),(b,.7,top(b)),(a,.7,top(a))],'metal',WHT)
            if lod:continue
            for z0,z1,d in ((-.85,-.32,.72),(-.32,0,.92)):
                f.poly([(a,-d,top(a)+z0),(b,-d,top(b)+z0),(b,-d,top(b)+z1),(a,-d,top(a)+z1)],'stucco',WHT);f.poly([(a,-.6,top(a)+z0),(b,-.6,top(b)+z0),(b,-d,top(b)+z0),(a,-d,top(a)+z0)],'stucco',shade(WHT,.85));f.poly([(a,-d,top(a)+z1),(b,-d,top(b)+z1),(b,-.6,top(b)+z1),(a,-.6,top(a)+z1)],'stucco',WHT) if z1<0 else f.poly([(a,-d,top(a)),(b,-d,top(b)),(b,-.6,top(b)),(a,-.6,top(a))],'metal',WHT)
        f.poly([(x0,0,4.1),(x1,0,4.1),(x1,-.6,4.1),(x0,-.6,4.1)],'stucco',shade(BR,.8))
        for x,e in ((x0,-1),(x1,1)):P=[(x,.7,5.6),(x,0,5.6),(x,0,4.1),(x,-.6,4.1),(x,-.6,top(x)),(x,.7,top(x))];f.poly(P if e<0 else P[::-1],'stucco',BR)
        stamp(f,sg('Famous Footwear',c-.1,5.75,1.05,'#f0ece0'),.62,lod)
    face(m,p,r,bowed)
    shop(m,Q[26],Q[27],7.2,.1,lod);capped(m,Q[26],Q[27],7.2,zL,.5)
    panera(m,Q,lod,zL);corner(m,Q,lod,zL)

def books(m,zH,lod):
    """Barnes & Noble as on the picture of 2007: bowed caramel front with pale stepped cornice, lighter flanks, a beam on brick piers and two round
    columns, brick wall with flat-arched windows 2.2 m behind."""
    g=.55;P=[(100.9,-24.6),(95.6,-23.5),(93,-22.7),(90.4,-21.7),(87.6,-20.9),(84.9,-20.45),(82.2,-20.2),(79.5,-20.15),(76.8,-20.1),(71,-19.1)];zb,zc=3.95,4.65;bow=lambda u:10.35+.7*(1-((u-86.2)/9.4)**2)
    I=[(p[0],p[1]-4.3) for p in P];n=len(P)-1
    def out(k,d):
        """Point k of the front moved d metres outward, square to both walls that meet there."""
        N=[]
        for a,b in ((P[max(k-1,0)],P[max(k,1)]),(P[min(k,n-1)],P[min(k+1,n)])):L=math.dist(a,b);N.append(((b[1]-a[1])/L*-1,(b[0]-a[0])/L))
        x,y=-(N[0][0]+N[1][0]),-(N[0][1]+N[1][1]);t=2*d/(x*x+y*y);return (P[k][0]+x*t,P[k][1]+y*t)
    for k,(p,r) in enumerate(zip(P,P[1:])):
        arch=0<k<8;ta,tb=(bow(p[0]),bow(r[0])) if arch else (9.15,9.15);co=CARA if arch else FLNK
        m.poly([(*p,zb),(*r,zb),(*r,tb),(*p,ta)],'stucco',co)
        J=lambda i,arch=arch:(I[i][0],I[i][1]+(3.4 if arch else 3.6))
        m.poly([(*J(k+1),zH-.05),(*J(k),zH-.05),(*J(k),ta),(*J(k+1),tb)],'stucco',TAN2);m.poly([(*J(k+1),tb),(*r,tb),(*p,ta),(*J(k),ta)],'metal',COR)
        for z0,z1,d in () if lod else ((zb,zc,.07),(-1.25,-.72,.06),(-.72,-.3,.2),(-.3,0,.4)) if arch else ((zb,zc,.07),(-1.45,-.85,.08),(-.85,-.32,.2),(-.32,0,.38)):
            q0,q1=out(k,d),out(k+1,d);a0,a1,b0,b1=(z0,z1,z0,z1) if z0>0 else (ta+z0,ta+z1,tb+z0,tb+z1)
            m.poly([(*q0,a0),(*q1,b0),(*q1,b1),(*q0,a1)],'stucco',COR);m.poly([(*p,a0),(*r,b0),(*q1,b0),(*q0,a0)],'stucco',shade(COR,.85));m.poly([(*r,b1),(*q1,b1),(*q0,a1),(*p,a1)][::-1] if 0 else [(*q0,a1),(*q1,b1),(*r,b1),(*p,a1)],'stucco',COR)
        m.poly([(*p,zb),(*r,zb),(r[0],r[1]-2.6,zb),(p[0],p[1]-2.6,zb)][::-1],'stucco',shade(COR,.8))
    for k,s in ((1,1),(8,-1)):                                                 # ends of the bow over the flanks
        p=P[k];z=bow(p[0]);E=[(*p,9.0),(p[0],p[1]-.9,9.0),(p[0],p[1]-.9,z),(*p,z)];m.poly(E[::-1] if s>0 else E,'stucco',CARA)
        if not lod:
            for z0,z1,d in ((-1.25,-.72,.06),(-.72,-.3,.2),(-.3,0,.4)):x,y=out(k,d);E=[(*p,z+z0),(x,y,z+z0),(x,y,z+z1),(*p,z+z1)];m.poly(E if s>0 else E[::-1],'stucco',COR)
    roof(m,[I[0],P[0],P[1],I[1]][::-1] if 0 else [I[1],P[1],P[0],I[0]],9.0,DARK);roof(m,[I[9],P[9],P[8],I[8]],9.0,DARK)
    plain(m,[I[0],P[0]],9.15,lod,FLNK,'stucco',foot=zb);plain(m,[P[-1],I[-1]],9.15,lod,FLNK,'stucco',foot=zb)
    # brick wall behind the piers
    B_=[(p[0],p[1]-2.2) for p in (P[0],P[1],P[3],P[6],P[8],P[9])]
    for k,(p,r) in enumerate(zip(B_,B_[1:])):
        def back_(f,L):
            C=[(L/2,3.3)] if k!=2 else [(1.12,1.4),(L/2,3.5),(L-1.12,1.4)];zs,ri=g+2.45,.55
            wall(f,L,FOOT,zb,BRK,[W(c,w,g+(.02 if k==2 and i==1 else .5),zs+ri,bars=(0,1),head=None,sill=False,frame=DK,glass=GLS,depth=.14) for i,(c,w) in enumerate(C)],lod,'brick')
            if lod:return
            for c,w in C:segment(f,c,w,g+.5,zs,ri,bars=1 if w<3 else 2)
            if k==2:leaves(f,L/2,g,2,2.2,-.05)
        face(m,p,r,back_)
    for p,r in ((I[0],P[0]),(P[9],I[9])):plain(m,[p,r],zb,lod,BRK,'brick',coping=False)
    for i,k in enumerate((0,1,8,9)):
        a,b=P[max(k-1,0)],P[min(k+1,n)];yaw=math.atan2(b[1]-a[1],b[0]-a[0]);t=Mesh();h=.72;y=.62 if k in(0,9) else 0
        t.box(-h+y*(1 if k==0 else -1),h+y*(1 if k==0 else -1),-.16,.95,FOOT,3.62,'brick',BRK,'du')
        if not lod:
            x=y*(1 if k==0 else -1)
            for z0,z1,d in ((3.62,4.25,.06),(4.25,4.6,.2),(4.6,4.95,.36)):t.box(x-h-d,x+h+d,-.16-d,.3,z0,z1,'stucco',COR,'b')
            t.box(x-h-.04,x+h+.04,-.2,.99,FOOT,g+.3,'concrete','#a79a86','d');lantern(t,x,2.35,.16)
        m.add(t,at=(*P[k],0),yaw=yaw)
    for u in (89.4,82.6):
        v=-20.2-.35-(.8 if u>85 else 0);m.tube((u,v-.35,FOOT),(u,v-.35,zb),.36,n=8 if lod else 14,slot='stucco',color=COR)
        if not lod:m.tube((u,v-.35,g-.3),(u,v-.35,g+.3),.46,n=14,slot='stucco',color=COR);m.tube((u,v-.35,zb-.22),(u,v-.35,zb-.01),.46,n=14,slot='stucco',color=COR)
    yaw=math.atan2(-20.2+20.9,82.2-87.6);c=(85.9,-20.42);nrm=(-math.sin(yaw),math.cos(yaw))
    w=lambda d:(c[0]-0*nrm[0],c[1]+d)
    sign(m,'BARNES & NOBLE',c[0],c[1]+.12,6.95,1.3,yaw,.14,'paint','#f0ece0','sans',lod);sign(m,'BOOKSELLERS',c[0],c[1]+.12,5.85,.72,yaw,.12,'paint','#f0ece0','serif',lod)
    if lod:return
    t=Mesh();t.box(-2.3,2.3,.24,.6,zc-.01,5.1,'stucco',COR,'bd');m.add(t,at=(c[0],c[1],0),yaw=yaw)       # raised middle of the beam
    for k in (0,8):face(m,P[k],P[k+1],lambda f,L:(bx(f,L/2-.7,L/2+.7,0,.03,5.75,7.15,'#8f7355','stucco','b'),marks(f,L,7.65,k+2,FLNK)))
    for k in range(1,8):face(m,P[k],P[k+1],lambda f,L:marks(f,L,9.0,k+20,CARA))

def panera(m,Q,lod,zL):
    p,r=Q[27],Q[28];L=math.dist(p,r);g=.1;c=L/2;h=4.6;sh=8.55;zt=9.85
    top=lambda x:sh if abs(x-c)>=h else sh+(zt-sh)*(1-((x-c)/h)**2)
    ST=[];x=c-4.9;pal=('#d9a45c','#4a3558')
    for i in range(9):ST.append((x,x+1.09,pal[(i+1)%2]));ST+=[(x+1.0,x+1.12,'#6f9a80')] if i<8 and i%2==0 else [];x+=1.09
    N=6 if lod else 10;X=[0]+[c-h+2*h*i/N for i in range(N+1)]+[L]
    def fn(f,L_):
        O=[dict(o,z0=o['z0']+g,z1=o['z1']+g) for o in store(c,10,2,2.9)];wall(f,L,FOOT,g+3.95,BLK,O,lod,'block');q(f,0,L,g+3.95,sh-1,0,FIELD,'stucco')
        for a,b in zip(X,X[1:]):
            f.poly([(a,0,sh-1),(b,0,sh-1),(b,0,top(b)),(a,0,top(a))],'stucco',FIELD if not lod else PALE);f.poly([(a,0,top(a)),(b,0,top(b)),(b,.6,top(b)),(a,.6,top(a))],'metal',WHT);f.poly([(b,.6,zL-.05),(a,.6,zL-.05),(a,.6,top(a)),(b,.6,top(b))],'stucco',TAN2)
            if not lod:
                for d,z0,z1,cc in ((.14,1.05,.38,PALE),(.32,.38,0,WHT)):
                    f.poly([(a,-d,top(a)-z0),(b,-d,top(b)-z0),(b,-d,top(b)-z1),(a,-d,top(a)-z1)],'stucco',cc);f.poly([(b,0,top(b)-z0),(b,-d,top(b)-z0),(a,-d,top(a)-z0),(a,0,top(a)-z0)][::-1],'stucco',cc)
                f.poly([(a,-.32,top(a)),(b,-.32,top(b)),(b,0,top(b)),(a,0,top(a))],'metal',WHT)
        stamp(f,sg('Panera',c+.1,6.75,1.0,'#f4f1e6','serif'),.02,lod);stamp(f,sg('BREAD',c+.1,4.95,.62,'#f4f1e6'),.02,lod)
        awning(f,c-4.92,c+4.92,g+2.45,g+3.75,1.25,'#d9a45c',lod,[s for s in ST if s[2]!='#d9a45c'])
        if lod:return
        leaves(f,c,g);bx(f,0,L,0,.09,g+3.95,g+4.15,shade(FIELD,.8),'stucco','')
        t=Mesh();t.tube((c+.1,-.06,6.2),(c+.1,-.14,6.2),.42,n=12,slot='paint',color='#f0dfc0');f.add(t)
    face(m,p,r,fn)
    shop(m,Q[28],Q[29],sh,g+.05,lod);capped(m,Q[28],Q[29],sh,zL,.5)
    if lod:return
    # terrace before it
    ux,uy=(r[0]-p[0])/L,(r[1]-p[1])/L;nx,ny=uy,-ux
    at=lambda s,d:(p[0]+ux*s+nx*d,p[1]+uy*s+ny*d)
    for s,d in ((-.2,5.9),(5.1,5.9),(10.4,5.9)):planter(m,*at(s,d),.0)
    for s,d,cc in ((1.6,3.6,'#e3cf9f'),(6.2,3.4,'#e3cf9f'),(10.6,3.4,'#c9764a')):
        u,v=at(s,d);m.tube((u,v,.0),(u,v,2.35),.03,n=5,slot='metal',color='#d9d8d2');m.tube((u,v,2.05),(u,v,2.6),1.25,.03,n=8,slot='paint',color=cc,caps=False);m.tube((u,v,2.05),(u,v,2.03),1.25,.02,n=8,slot='paint',color=shade(cc,.7),caps=False);m.tube((u,v,.72),(u,v,.76),.48,n=10,slot='metal',color='#3a3734')
        for a in (0,2.1,4.2):x,y=u+.85*math.cos(a),v+.85*math.sin(a);m.box(x-.2,x+.2,y-.2,y+.2,.42,.46,'metal','#3a3734','');m.box(x+.2*math.cos(a)-.03,x+.2*math.cos(a)+.03,y-.2,y+.2,.05,.85,'metal','#3a3734','d')

def corner(m,Q,lod,zL):
    """Link with the round-headed upright, and the two walls of the outdoor shop in the corner."""
    g=.12;p,r=Q[29],Q[30];L=math.dist(p,r)
    shop(m,p,r,zL+.12,g,lod,[W(L/2,2.0,.02,2.9,bars=(1,0),head=None,sill=False,frame=STL,glass=GLS,depth=.1)],cor=0,extra=lambda f,L:(leaves(f,L/2,g),bx(f,0,L,0,.1,zL-.2,zL+.12,WHT,'stucco','')))
    c=L/2;R=.92;N=5 if lod else 9;z=6.75
    def up(f,L):
        X=[(c-R*math.cos(math.pi*i/N),z+R*math.sin(math.pi*i/N)) for i in range(N+1)]
        f.poly([(c-R,-.22,4.3),(c+R,-.22,4.3)]+[(a,-.22,b) for a,b in X[::-1]],'stucco',TAN);f.poly([(c+R,.3,4.3),(c-R,.3,4.3)]+[(a,.3,b) for a,b in X],'stucco',TAN)
        for (a,b),(d,e) in zip(X,X[1:]):f.poly([(a,-.22,b),(d,-.22,e),(d,.3,e),(a,.3,b)],'stucco',TAN2)
        for x,s in ((c-R,1),(c+R,-1)):f.poly([(x,.3,4.3),(x,-.22,4.3),(x,-.22,z),(x,.3,z)][::s],'stucco',TAN2)
        if lod:return
        f.poly([(c-R,.3,4.3),(c+R,.3,4.3),(c+R,-.22,4.3),(c-R,-.22,4.3)],'stucco',TAN2);f.poly([(c+.68*math.cos(2*math.pi*i/14),-.24,z-.02+.68*math.sin(2*math.pi*i/14)) for i in range(14)],'stucco',WHT)
        q(f,c-.03,c+.03,z-.68,z+.64,.25,'#cfcabc','stucco');q(f,c-.66,c+.66,z-.05,z+.01,.252,'#cfcabc','stucco')
    face(m,p,r,up)
    L1=math.dist(Q[30],Q[31]);L2=math.dist(Q[31],(-.45,-11.4))
    shop(m,Q[30],Q[31],8.1,g,lod,[glass(4.2,6.6,.65,2.95,5,1)],panels=[(.7,L1-.5,4.7,6.5)]);capped(m,Q[30],Q[31],8.1,zL,.5)
    O=store(L2/2+.2,8.8,2);shop(m,Q[31],Q[32],8.1,g,lod,O,panels=[(.7,L2-.6,4.7,6.5)],extra=lambda f,L:leaves(f,L2/2+.2,g));capped(m,Q[31],Q[32],8.1,zL,.5)
    face(m,Q[31],Q[32],lambda f,L:(stamp(f,sg('EMS',L2/2+.4,5.5,.95,'#2f8a3c'),.05,lod),None if lod else (bx(f,L2/2-2.4,L2/2+2.7,.04,.12,4.85,5.25,'#22302a','paint','b'),stamp(f,sg('EASTERN MOUNTAIN SPORTS',L2/2+.15,4.93,.25,'#4fae55'),.12,lod))))

def diamond(f,x,z,d,r=.31):
    """White square with a green diamond, on the head of every pier."""
    q(f,x-r,x+r,z-r,z+r,d+.02,WHT,'paint');f.poly([(x,-d-.045,z-r*.86),(x+r*.68,-d-.045,z),(x,-d-.045,z+r*.86),(x-r*.68,-d-.045,z)],'paint',GDI)
def pier(m,u0,u1,v0,v1,z1,lod,g=.68):
    """Square pier of split-face block with a wider foot; its front looks to +v."""
    m.box(u0,u1,v0,v1,-.4,z1,'block',WBL,'du')
    if not lod:m.box(u0-.1,u1+.1,v0-.1,v1+.1,-.4,g+.32,'block',shade(WBL,.93),'d');face(m,(u1,v1),(u0,v1),lambda f,L:diamond(f,L/2,z1-.55,0))

def spark(t,x,z,d,r):
    """Six yellow rays round a point; r is their outer reach."""
    for i in range(6):
        a=math.pi/2+i*math.pi/3;c,s=math.cos(a),math.sin(a);w0,w1=r*.1,r*.15;P=[(r*.38,w0),(r*.38,-w0),(r*.93,-w1),(r,0),(r*.93,w1)]
        Q_=[(x+c*p-s*y,z+s*p+c*y) for p,y in P];t.poly([(u,-d-.1,v) for u,v in Q_],'paint',SPK)
        for (u0,z0),(u1,z1) in zip(Q_,Q_[1:]+Q_[:1]):t.poly([(u0,-d,z0),(u1,-d,z1),(u1,-d-.1,z1),(u0,-d-.1,z0)],'paint',shade(SPK,.8))

def porch(m,u0,u1,lod,ends=(1,1),dormer=None,vf=-23.5,vw=-27.9,ze=4.62,zw=7.35,g=.68,first=0,last=0,peak=7.05,fb=1.0):
    """Porch before Walmart's wall: shingled slope, terracotta fascia, block piers, plastered dormer with a white gridded window."""
    m.poly([(u1,vf,ze),(u0,vf,ze),(u0,vw,zw),(u1,vw,zw)],'roof_asphalt',SHG);m.box(u0,u1,vf-.55,vf-.03,ze-fb,ze-.02,'stucco',FAS,'u'+('' if ends[0] else 'l')+('' if ends[1] else 'r'))
    if not lod:m.box(u0-.05*ends[0],u1+.05*ends[1],vf-.03,vf+.1,ze-.14,ze+.01,'metal',shade(FAS,1.15),'b'+('' if ends[0] else 'l')+('' if ends[1] else 'r'))
    for u,s in ((u0,-1),(u1,1)):
        if ends[s>0]:P=[(u,vw,ze-fb),(u,vf-.55,ze-fb),(u,vf-.55,ze+.55*(zw-ze)/(vf-vw)-.01),(u,vw,zw)];m.poly(P[::-1] if s>0 else P,'stucco',WTN)
    m.poly([(u0,vw,ze-.3),(u0,vf-.55,ze-.3),(u1,vf-.55,ze-.3),(u1,vw,ze-.3)][::-1],'stucco','#6d655c')
    if dormer is not None:
        k=(zw-ze)/(vf-vw);h=1.25;f0=vf-1.2;zt=peak-.72;zr=lambda v:ze+k*(vf-v);bk=lambda z:vf-(z-ze)/k;z0=zr(f0);W_=shade(WTN,1.06)
        m.poly([(dormer+h,f0,z0),(dormer-h,f0,z0),(dormer-h,f0,zt),(dormer,f0,peak),(dormer+h,f0,zt)],'stucco',W_)
        for s in (1,-1):
            x=dormer+s*h;P=[(x,bk(zt),zt),(x,f0,z0),(x,f0,zt)];m.poly(P if s>0 else P[::-1],'stucco',WTN)
            a,b=.72/h,.18;P=[(dormer,max(vw,bk(peak)),peak+.03),(dormer,f0+b,peak+.03),(x+s*b,f0+b,zt-a*b+.03),(x+s*b,bk(zt-a*b),zt-a*b+.03)];m.poly(P if s<0 else P[::-1],'roof_asphalt',SHG)
            if not lod:P=[(dormer,f0+b,peak-.14),(dormer,f0+b,peak+.03),(x+s*b,f0+b,zt-a*b+.03),(x+s*b,f0+b,zt-a*b-.14)];m.poly(P[::-1] if s<0 else P,'stucco',W_)
        if not lod:
            def win(f,L):
                c=L/2;b,t=z0+.28,zt-.02;w=.5;bx(f,c-w-.1,c+w+.1,0,.05,b-.1,t+.1,shade(WTN,1.12),'stucco','b');q(f,c-w,c+w,b,t,.056,'#3b474c','glass')
                for i in range(4):q(f,c-w+2*w*i/3-.02,c-w+2*w*i/3+.02,b,t,.07,WHT,'wood')
                for i in range(5):q(f,c-w,c+w,b+(t-b)*i/4-.02,b+(t-b)*i/4+.02,.08,WHT,'wood')
            face(m,(dormer+h,f0),(dormer-h,f0),win)
    n=max(1,round((u1-u0)/4.7))
    for i in range(first,n+1-last):u=u0+.5+(u1-u0-1.0)*i/n;pier(m,u-.45,u+.45,vf-.98,vf-.06,ze-fb,lod,g)

def walmart(m,lod):
    """Walmart. Front as on the newspaper picture of August 2021, heights from the scan of 2024."""
    g=.68;a,b,vf,vb=102.7,224.4,-27.9,-105.8;z=lambda u,v:6.6+.0079*(v+28);CAP='#8d7860'
    P=[(a,vf),(a,-118.4),(111.8,-118.4),(111.8,vb),(209.9,vb),(209.9,-59.3),(b,-59.3),(b,vf)]
    roof(m,P,z,MEM)
    for p,r in zip(P,P[1:]):
        face(m,p,r,lambda f,L:(q(f,0,L,FOOT,3.0,0,WBL,'block'),q(f,0,L,3.0,8.5,0,WTN,'stucco'),None if lod else (bx(f,0,L,0,.06,8.3,8.5,CAP,'metal','b'),marks(f,L,8.28,L,WTN,2.4))));capped(m,p,r,8.5,z((p[0]+r[0])/2,(p[1]+r[1])/2)-.2,.4,top=CAP)
    cx=121.2;e0,e1=113.5,128.9;v0=-21.2;x=lambda u:b-u;zt=lambda u:9.45+1.65*(1-abs(u-cx)/7.7)
    def fn(f,L):
        O=[W(x(u),4.2,g+.02,g+2.9,bars=(3,0),head=None,sill=False,frame=STL,glass=GLS,depth=.2) for u in (216.5,180.8)]
        O+=[glass(x(u),3.4,g+.8,g+2.9,2,0) for u in (109.5,133.3,142.5,151)]
        wall(f,L,FOOT,3.0,WBL,[dict(o,z1=min(o['z1'],3.0)) for o in O],lod,'block');wall(f,L,3.0,8.5,WTN,[dict(o,z0=3.0) for o in O if o['z1']>3.0],lod,'stucco')
        for u,w in ((130.7,4.8),(108.1,10.8)):bx(f,x(u)-w/2,x(u)+w/2,-.4,0,8.5,9.1,WTN,'stucco','bfd');q(f,x(u)-w/2,x(u)+w/2,8.5,9.1,0,WTN,'stucco')
        stamp(f,sg('Pickup',x(164),6.35,.62,'#f3f1ea'),.02,lod)
        if lod:return
        for u in (216.5,180.8):leaves(f,x(u),g,3,2.2,-.12)
        bx(f,0,x(e1),0,.07,8.28,8.5,CAP,'metal','b');marks(f,x(e1),8.26,4,WTN,1.6)
        t=Mesh();spark(t,x(166.6),6.62,.03,.34);f.add(t)
    face(m,(b,vf),(a,vf),fn);capped(m,(b-.4,vf),(a+.4,vf),8.5,6.6,.4,top=CAP)
    # the porches beside the entrance climb steeper than the others
    porch(m,105.1,e0,lod,(1,0),108.8,-21.5,ze=4.35,zw=8.72,last=1,peak=7.45);porch(m,e1,137.6,lod,(0,1),133.9,-21.5,ze=4.35,zw=8.72,first=1,peak=7.55)
    # entrance block: shallow peaked front, closed below
    def front(f,L):
        y=lambda t:e1-t;j=3.95;H=L/2
        O=[W(2.85,3.6,g+1.45,g+3.05,bars=(2,0),head=None,sill=False,frame=STL,glass=GLS,depth=.12),W(6.75,1.35,g+1.45,g+3.05,bars=(0,0),head=None,sill=False,frame=STL,glass=GLS,depth=.12),W(8.05,1.05,g+.02,g+3.05,bars=(0,0),head=None,sill=False,frame=STL,glass=GLS,depth=.12),
           W(9.1,.85,g+1.45,g+3.05,bars=(0,0),head=None,sill=False,frame=STL,glass=GLS,depth=.12),W(12.5,3.7,g+1.45,g+3.05,bars=(2,0),head=None,sill=False,frame=STL,glass=GLS,depth=.12)]
        wall(f,L,FOOT,j,WBL,O,lod,'block');q(f,0,L,j,9.45,0,WTN,'stucco');f.poly([(0,0,9.45),(L,0,9.45),(H,0,11.1)],'stucco',WTN)
        F_=[(.75,-.05,4.6),(L-.75,-.05,4.6),(L-.75,-.05,zt(y(.75))-1.35),(H,-.05,11.1-1.35),(.75,-.05,zt(y(.75))-1.35)];f.poly(F_,'paint',BLU)
        stamp(f,sg('Walmart',5.9,5.75,1.75,'#f3f1ea'),.07,lod);t=Mesh();spark(t,12.0,6.55,.07,1.35);f.add(t)
        if lod:return
        bx(f,7.6,8.5,-.08,-.03,g+2.15,g+2.25,STL,'metal','b');bx(f,8.36,8.41,-.08,.0,g+.95,g+1.3,STL,'metal','b')
        for p,r in ((0,.95),(4.75,6.0),(9.62,10.6),(L-1.0,L)):bx(f,p,r,0,.16,FOOT,j-.02,WBL,'block','bd');diamond(f,(p+r)/2,j-.62,.16)
        x0=0
        for p,r in ((.95,4.75),(6.0,7.5),(8.6,9.62),(10.6,L-1.0)):bx(f,p,r,0,.07,g+1.27,g+1.43,shade(WBL,1.12),'concrete','b');bx(f,p,r,0,.1,FOOT,g+.3,shade(WBL,.93),'block','bd')
        f.poly([(H+.62*math.cos(i*math.pi/8),-.062,8.75+.62*math.sin(i*math.pi/8)) for i in range(16)],'metal','#35506b')
        for i in range(-2,3):w=(.6**2-(i*.2)**2)**.5;q(f,H-w,H+w,8.75+i*.2-.02,8.75+i*.2+.02,.07,'#1f3346','metal')
        for s in (0,1):                                                        # darker coping and a groove below it
            for d0,d1,d,co in ((0,.2,.12,CAP),(.86,.93,.03,shade(WTN,.8))):
                E=[(0,9.45),(H,11.1)] if not s else [(H,11.1),(L,9.45)];(p,zp),(r,zr)=E;f.poly([(p,-d,zp-d1),(r,-d,zr-d1),(r,-d,zr-d0),(p,-d,zp-d0)],'stucco' if d1>.5 else 'metal',co)
                if d1<.5:f.poly([(p,0,zp-d1),(r,0,zr-d1),(r,-d,zr-d1),(p,-d,zp-d1)],'metal',shade(co,.8));f.poly([(p,-d,zp),(r,-d,zr),(r,0,zr),(p,0,zp)],'metal',co)
        marks(f,L,4.58,7,WTN)
    face(m,(e1,v0),(e0,v0),front)
    for p,r in (((e0,v0),(e0,vf)),((e1,vf),(e1,v0))):                           # side walls, with the sliding doors under the porches
        def side_(f,L):
            c=2.75 if p[0]==e0 else L-2.75;O=[W(c,3.6,g+.02,g+2.95,bars=(3,1),head=None,sill=False,frame='#77797a',glass=GLS,depth=.12)]
            wall(f,L,FOOT,3.95,WBL,O,lod,'block');q(f,0,L,3.95,9.4,0,WTN,'stucco')
            if not lod:leaves(f,c,g,2,2.2,-.05);bx(f,0,L,0,.08,9.2,9.4,CAP,'metal','b');q(f,L*.3,L*.3+.03,7,9.2,.006,shade(WTN,.8),'stucco')
        face(m,p,r,side_);capped(m,p,r,9.4,6.65,.35,top=CAP)
    for u0,u1 in ((e0,cx),(cx,e1)):                                             # back and top of the peaked wall
        P=[(u1,v0,zt(u1)),(u0,v0,zt(u0)),(u0,v0-1.0,zt(u0)),(u1,v0-1.0,zt(u1))];m.poly(P,'metal',CAP);m.poly([(u0,v0-1.0,6.6),(u1,v0-1.0,6.6),(u1,v0-1.0,zt(u1)),(u0,v0-1.0,zt(u0))],'stucco',TAN2)
    for u,s in ((e0,-1),(e1,1)):E=[(u,v0-1.0,9.4),(u,v0,9.4),(u,v0,9.45),(u,v0-1.0,9.45)];m.poly(E if s<0 else E[::-1],'stucco',WTN)
    roof(m,[(e0,vf),(e1,vf),(e1,v0-1.0),(e0,v0-1.0)],6.7,MEM)
    porch(m,137.6,156,lod,(0,1),first=1);porch(m,172.1,189.4,lod,(1,1),180.8);porch(m,205.6,b,lod,(1,1),214.3)
    face(m,(137.6,-21.5),(e1,-21.5),lambda f,L:(stamp(f,sg('SUB',L-3.55,3.62,.46,'#f3f1ea'),0,lod),stamp(f,sg('WAY',L-2.25,3.62,.46,'#e8b62c'),0,lod)))
    # flat canopy on the garden side
    m.box(b,228.4,-59.3,-23.5,4.1,4.55,'metal_panel',FAS,'l')
    for v in (-58.7,-50,-41.3,-32.6,-24):m.box(227.7,228.3,v-.3,v+.3,-.4,4.1,'block',WBL,'ud')
    # lower pieces on the north-east side
    m.box(209.9,213.7,vb,-95.3,FOOT,7.8,'block',WTN,'ld');roof(m,[(209.9,vb),(213.7,vb),(213.7,-95.3),(209.9,-95.3)],7.82,MEM)
    m.poly([(213.7,-95.3,4.6),(213.7,-81,4.6),(209.9,-81,6.9),(209.9,-95.3,6.9)],'roof_asphalt',SHG);m.box(209.9,213.5,-95.3,-81.1,FOOT,4.1,'block',WBL,'luf');m.box(213.4,213.7,-95.3,-81,4.1,4.6,'stucco',FAS,'fu');m.poly([(209.9,-81,4.1),(209.9,-81,6.9),(213.7,-81,4.6),(213.7,-81,4.1)],'stucco',WHT)
    h=1.6;f0=213.0;z0=5.02;m.poly([(f0,-88.9-h,z0),(f0,-88.9+h,z0),(f0,-88.9,6.85)],'stucco',WHT)
    for s in (1,-1):P=[(210.0,-88.9,6.85),(f0+.1,-88.9,6.85),(f0+.1,-88.9+s*(h+.1),z0-.05)];m.poly(P if s<0 else P[::-1],'roof_asphalt',SHG)
    if lod:return
    face(m,(111.8,vb),(209.9,vb),lambda f,L:[back(f,t,.35,d) for t,d in ((4,1),(8.5,1),(13,1),(22,0),(40,0),(58,0),(71,1),(85,0))]);face(m,(a,-118.4),(111.8,-118.4),lambda f,L:back(f,4.5,.3,True));face(m,(209.9,-81),(209.9,-59.3),lambda f,L:back(f,8,.6))
    for u in (117.2,125.4):m.tube((u,-20.6,.3),(u,-20.6,1.6),.1,n=8,slot='metal',color='#d8b02a')
    for k in range(9):                                                         # carts between the porches
        for v in (-25.8,-25.0):u=160.4+k*1.0;m.box(u,u+.9,v-.27,v+.27,.98,1.5,'metal','#a9aeac','d');m.box(u+.05,u+.85,v-.22,v+.22,.72,.78,'metal','#a9aeac','')

def block(m,lod):
    """The raised roof in the middle, 9.45 high."""
    P=[(59.6,-45),(56.2,-64.3),(75.5,-67.8),(78.9,-48.5)]
    for p,r in zip(P,P[1:]+P[:1]):face(m,p,r,lambda f,L:(q(f,0,L,6.2,9.45,0,TAN2,'metal_panel'),None if lod else bx(f,0,L,0,.06,9.2,9.45,WHT,'metal','b')))
    roof(m,P,9.45,DARK)

UN=[(-259.8,-52.4,1),(-259.1,-23.8,1.2),(-247.8,-58,.9),(-244.4,-23.6,1.2),(-244.1,-51.9,1),(-236.2,-13.5,.7),(-227.2,-45.8,.9),(-221,-33.5,1),(-220.2,-16.6,1.1),(-210.8,-45.5,.9),(-206.8,-16.6,1.1),(-207.2,-33.7,1),(-191.8,-36.5,.9),
    (-180.7,-15.5,1),(-159.5,-36,1.2),(-145.8,-6.8,.8),(-90.8,-11.8,.7),(-85.9,-9.6,1),(-64.7,-52,1),(-64.6,-28.6,1),(-64.6,-11.7,1),(-60.4,-52.8,1),(-60.5,-30,1),(-59.6,-12.2,.7),(-40.9,-52.9,1),(-41.3,-28.8,1),(-40.3,-12.5,1),
    (-16.9,-29.8,1),(-16.8,-21.3,1),(-16.4,-11.9,1),(-5.1,-42.5,1),(-3.6,-47.4,.7)]
UE=[(16,-34,.8),(16.5,-23,.8),(31.5,-8.3,1),(37.3,-15.9,.9),(43.5,-.6,1),(44.8,-31.8,.8),(52.9,12.6,1.1),(56.2,-17.2,.9),(59.9,1.5,1.1),(65.6,-8.1,1.1),(70.2,14.8,.7),(72.2,-12.8,1),(82.5,32.8,1),(85,24,.8),(96.2,-21.5,.8),(97.4,13.6,1),(104.2,27.4,1),(108.6,-13.5,.9),(111.2,43.7,1),
    (107,64.3,1.1),(149,94.5,.8),(128.1,77.9,.8),(135.8,42,1.3),(148.7,28.7,1.3),(169.8,112.5,1),(181.1,85.1,1.3),(182,33,.9),(188.5,112.3,1),(194,72.6,1),(195.8,51.2,.9),(207.5,62,.9),(212.3,66.7,.9),(155.2,-8.8,.8)]
def plantw(m,lod):
    for u,v,s in UN:rtu(m,u,v,zW if u<-196.8 else zG(u,v) if u<-137 else zC(u,v),lod,s)
    for u0,u1,v0,v1,h in ((-133.4,-123.6,-38.6,-35.6,2.0),(-114.3,-103.2,-41,-37.6,2.8),(-113.8,-105,-35.7,-32.6,2.0)):m.box(u0,u1,v0,v1,zP(0,-37)-.05,zP(0,-37)+h,'metal_panel','#c9cbc6','d')
    m.box(-128.2,-125.4,-19.6,-10.6,6.0,7.95,'metal','#a9aeab','d')                 # duct to the plant, seen in every aerial
    m.box(-175,-128.2,-13.3,-12.5,5.75,6.65,'metal','#a9aeab','')
def plante(m,lod):
    t=math.radians(A-B);c,s=math.cos(t),math.sin(t)
    for u,v,k in UE:
        x,y=u*c-v*s,u*s+v*c;hi=x>102.7;z=6.6+.0079*(y+28) if hi else (5.72 if (u-64)*(-33.1-31.6)-(v-31.6)*(94-64)>0 else 6.36);rtu(m,x,y,z,lod,k,turn=0 if hi else -math.radians(10.5))

def draw(m,b,lod,pieces):
    Q=uv(b['ring'],B);west(m,lod);plantw(m,lod)
    e=Mesh();middle(e,Q,lod);walmart(e,lod);block(e,lod);plante(e,lod);m.add(e,yaw=math.radians(B-A))
draw.angle=A
build=turned(draw)
