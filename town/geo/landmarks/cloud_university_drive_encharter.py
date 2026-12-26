"""The Encharter Insurance building on University Drive at Amity Street (toa-9110), 2004, Amherst: one-storey
grey-blue clapboard offices with dark shingle gables, a low white roof behind, a gabled entrance porch to the drive
and the agency's sign and tall lettered window on the east gable.

MEASURED  Outline from records/buildings.json (frame turned -5.5 degrees). Laser scan: long roof ridge 8.45 at
          y 6.15 with slopes 0.66-0.68; south wing ridge 7.2, its end 6.35; north cross gable 6.35; small west gable
          5.45; porch gable 5.5; low roof slopes 0.263 down to eaves near 2.85; rooftop units. From the sign photo:
          clapboard, white band, four lights across under a low arched head, sign board with a lamp bar above,
          the sizes of window and board (about), blue and green lettered panes.
FOUND     Sign photo of this building's gable and the Amherst office: https://encharter.com/contact/
          Building opened 2004 as an insurance headquarters, one storey, other tenants too:
          https://gazettenet.com/2024/02/14/mixed-use-project-contemplated-at-edge-of-university-of-massachusetts-campus-in-amherst-54019815/
          Planned replacement by a new building (not built when modelled, as far as these pages say):
          the designers' own project page (link left out, it holds the street number)
          Roof colours, white low roof, porch and walk on the east side: public aerial (Esri World Imagery).
INFERRED  The photographed gable is the east end, facing University Drive (sky behind its rake; other gables are
          too narrow or face the lawn). Heights of window and sign on it.
MADE UP   All other windows and doors, the porch posts and door, the lower part of the gable window and the ground
          floor under it, louvres, lamps, downspouts, meters, condensers, the units' detail.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_common import turned
from common_east_parts import face,q,bx,rect,reveals,outline
from letters import sign,width

NAME='cloud_university_drive_encharter';IDS=['toa-9110']
SID='#c0c2c1';SID2='#b9bbba';TRIM='#ecebe6';ASH='#55524e';ASH2='#5e5a54';MEMB='#d3d5d4';GLASS='#2c3840'
CONC='#a9a69d';BASE='#8d8a83';IRON='#2e3032';ALU='#b4b8b9';UNIT='#a9adab';BLUE='#00519e';GREEN='#7bba6b';NAVY='#1d5470'
BOARD='#eceeea';DOORC='#e6e5df'
FOOT=-.55

# ------------------------------------------------------------ roof planes
def zl_n(x,y):return 8.45-.68*(y-6.15)
def zl_s(x,y):return 8.45-.66*(6.15-y)
def zs_e(x,y):return 14.66-.66*x                       # south wing, east slope (one plane to its end)
def zs_w(x,y):return 7.2-.66*(11.3-x)
def z2_w(x,y):return 6.35-.66*(12.62-x)
def zw_s(x,y):return 5.45-.263*(1.6-y)
def zw_w(x,y):return 5.45-.263*(8.6-x)
def zn(x,y):return 6.35-.67*abs(x+2.85)
def zwg(x,y):return 5.48-.6*abs(x+19.3)
def zp(x,y):return 5.5-.66*abs(y+9.94)

def up(P):
    a=sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P)))
    return P if a>0 else P[::-1]

def plane(m,fz,pts,color,slot='roof_asphalt',lod=0):
    P=up(pts);T=[(x,y,fz(x,y)) for x,y in P]
    m.poly(T,slot,color)
    if not lod:m.poly([(x,y,z-.09) for x,y,z in T][::-1],'paint',TRIM)

def board_edge(m,a,b,h=.2,t=.05,color=TRIM,slot='paint'):
    """Fascia or rake board hanging under the roof edge from a to b (3D), seen from both sides."""
    dx,dy=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dy);nx,ny=dy/L*t,-dx/L*t
    A=[(a[0]+s*nx,a[1]+s*ny,a[2]+.015) for s in (-.5,.5)];B=[(b[0]+s*nx,b[1]+s*ny,b[2]+.015) for s in (-.5,.5)]
    d=lambda p:(p[0],p[1],p[2]-h)
    m.poly([d(A[1]),d(B[1]),B[1],A[1]],slot,color);m.poly([d(B[0]),d(A[0]),A[0],B[0]],slot,color)
    m.poly([d(A[0]),d(B[0]),d(B[1]),d(A[1])],slot,color);m.poly([A[1],B[1],B[0],A[0]],slot,color)

def edge(m,fz,a,b,**k):board_edge(m,(a[0],a[1],fz(*a)),(b[0],b[1],fz(*b)),**k)
def gutter(m,fz,a,b):
    za=fz(*a);zb=fz(*b)
    m.tube((a[0],a[1],za-.1),(b[0],b[1],zb-.1),.07,n=5,slot='metal',color='#d9dad6')

def roofs(m,lod):
    plane(m,zl_n,[(-26.82,6.15),(21.65,6.15),(21.65,12.6),(15.9,12.6),(15.9,14.6),(-21.3,14.6),(-21.3,12.58),(-26.82,12.58)],ASH,lod=lod)
    plane(m,zl_s,[(-26.82,-.8),(-21,-.8),(-21,1.6),(8.6,1.6),(11.3,4.26),(16.34,-.8),(21.65,-.8),(21.65,6.15),(-26.82,6.15)],ASH2,lod=lod)
    plane(m,zs_e,[(11.3,-15.55),(12.62,-15.55),(12.62,-23.05),(18.1,-23.05),(18.1,-12.94),(17.74,-12.94),(17.74,-6.94),(18.1,-6.94),(18.1,-.5),(16.06,-.5),(11.3,4.26)],ASH2,lod=lod)
    plane(m,z2_w,[(7.12,-23.05),(12.62,-23.05),(12.62,-15.55),(7.12,-15.55)],ASH,lod=lod)
    plane(m,zs_w,[(8.6,-15.85),(11.3,-15.85),(11.3,4.26),(8.6,1.6)],ASH,lod=lod)
    plane(m,zw_s,[(-21,-8.8),(-1.8,-8.8),(8.6,1.6),(-21,1.6)],MEMB,'roof_membrane',lod)
    plane(m,zw_s,[(-1.8,-8.8),(-1.4,-8.8),(-1.4,-8.4)],MEMB,'roof_membrane',lod)
    plane(m,zw_w,[(-1.4,-15.85),(8.6,-15.85),(8.6,1.6),(-1.4,-8.4)],MEMB,'roof_membrane',lod)
    # north cross gable
    plane(m,zn,[(-6.55,14.6),(-6.55,12.88),(-2.85,9.24),(-2.85,14.6)],ASH,lod=lod)
    plane(m,zn,[(-2.85,14.6),(-2.85,9.24),(.85,12.88),(.85,14.6)],ASH,lod=lod)
    # small west gable over the low roof
    plane(m,zwg,[(-21.3,-6.5),(-19.3,-6.5),(-19.3,1.6),(-21.3,-3.0)],ASH,lod=lod)
    plane(m,zwg,[(-19.3,-6.5),(-17.6,-6.5),(-17.6,-2.2),(-19.3,1.6)],ASH,lod=lod)
    # porch gable
    plane(m,zp,[(16.89,-12.94),(20.3,-12.94),(20.3,-9.94),(13.88,-9.94)],ASH,lod=lod)
    plane(m,zp,[(13.88,-9.94),(20.3,-9.94),(20.3,-6.94),(16.89,-6.94)],ASH,lod=lod)
    if lod:return
    # rakes
    for x in (-26.82,21.65):
        edge(m,zl_s,(x,-.8),(x,6.15));edge(m,zl_n,(x,6.15),(x,12.6))
    edge(m,zs_e,(12.62,-23.05),(18.1,-23.05));edge(m,z2_w,(7.12,-23.05),(12.62,-23.05))
    edge(m,zs_w,(8.6,-15.85),(11.3,-15.85));edge(m,lambda x,y:14.66-.66*x,(11.3,-15.85),(12.62,-15.85))
    for a,b in ((-6.55,-2.85),(-2.85,.85)):edge(m,zn,(a,14.6),(b,14.6))
    for a,b in ((-21.3,-19.3),(-19.3,-17.6)):edge(m,zwg,(a,-6.5),(b,-6.5))
    for a,b in ((-12.94,-9.94),(-9.94,-6.94)):edge(m,zp,(20.3,a),(20.3,b))
    # eaves: fascia and gutter
    E=[(zl_n,(21.65,12.6),(15.9,12.6)),(zl_n,(15.9,14.6),(.85,14.6)),(zl_n,(-6.55,14.6),(-21.3,14.6)),(zl_n,(-21.3,12.58),(-26.82,12.58)),
       (zl_s,(-26.82,-.8),(-21,-.8)),(zl_s,(16.34,-.8),(21.65,-.8)),(zw_s,(-21,-8.8),(-1.8,-8.8)),(zw_w,(-1.4,-8.4),(-1.4,-15.85)),
       (z2_w,(7.12,-15.85),(7.12,-23.05)),(zs_e,(18.1,-23.05),(18.1,-12.94)),(zs_e,(18.1,-6.94),(18.1,-.8))]
    for fz,a,b in E:edge(m,fz,a,b,h=.18);gutter(m,fz,a,b)
    for fz,a,b in ((zn,(-6.55,12.88),(-6.55,14.6)),(zn,(.85,14.6),(.85,12.88)),(zwg,(-21.3,-3.0),(-21.3,-6.5)),
                   (zwg,(-17.6,-6.5),(-17.6,-2.2)),(zp,(16.89,-12.94),(20.3,-12.94)),(zp,(20.3,-6.94),(16.89,-6.94))):edge(m,fz,a,b,h=.16)
    # ridge caps
    for a,b,z in (((-26.82,6.15),(21.65,6.15),8.45),((11.3,-15.85),(11.3,4.26),7.2),((12.62,-23.05),(12.62,-15.55),6.35),
                  ((-2.85,9.24),(-2.85,14.6),6.35),((-19.3,-6.5),(-19.3,1.6),5.48),((13.88,-9.94),(20.3,-9.94),5.5)):
        m.tube((*a,z-.01),(*b,z-.01),.07,n=5,slot='roof_asphalt',color='#46433f')
    for x,y in ((-3.4,3.4),(7.0,3.4)):
        z=zl_s(x,y);m.tube((x,y,z-.1),(x,y,z+.45),.11,n=8,slot='metal',color=ALU);m.tube((x,y,z+.45),(x,y,z+.55),.18,n=8,slot='metal',color=ALU)
    for k in range(1,6):                                # seams on the white roof
        x=-21+k*3.3
        a,b=-8.75,min(1.55,x-7 if x>-1.8 else 1.55)
        if b-a>.5 and x<-1.8:m.poly(up([(x,a),(x+.07,a),(x+.07,b),(x,b)]) and [(x,a,zw_s(x,a)+.006),(x+.07,a,zw_s(x,a)+.006),(x+.07,b,zw_s(x,b)+.006),(x,b,zw_s(x,b)+.006)],'roof_membrane','#bfc2c1')

def units(m,lod):
    for x,y,w,d,h in ((.5,-7.55,1.0,.9,1.2),(2.2,-7.55,1.3,1.0,1.4),(4.2,-7.55,1.3,1.0,1.3),(4.9,-9.4,1.0,1.4,1.25),(4.9,-11.7,1.1,1.5,1.2)):
        fz=zw_s if y>x-7 else zw_w
        z=fz(x,y);x0,x1,y0,y1=x-w/2,x+w/2,y-d/2,y+d/2
        m.box(x0,x1,y0,y1,z+.1,z+h,'metal_panel',UNIT,'d')
        if lod:continue
        m.box(x0+.08,x1-.08,y0+.08,y1-.08,z-.25,z+.1,'metal',IRON,'du')
        m.tube((x,y,z+h),(x,y,z+h+.03),min(w,d)*.3,n=10,slot='metal',color='#55595b')
        for i in range(4):
            a=z+.25+i*.14;m.box(x0+.12,x1-.12,y0-.012,y0,a,a+.05,'metal','#6d7275','b')

# ------------------------------------------------------------ walls
def wall(f,L,top,brk,ops,lod,tone=SID):
    """Wall up to the piecewise linear profile top(x) with breakpoints brk, holes cut for ops."""
    cuts=sorted({0,L,*[b for b in brk if 0<b<L],*[o['x0'] for o in ops],*[o['x1'] for o in ops]})
    for a,b in zip(cuts,cuts[1:]):
        if b-a<.003:continue
        ta,tb=top(a),top(b);z=FOOT
        for o in sorted((o for o in ops if o['x0']<a+.001 and o['x1']>b-.001),key=lambda o:o['z0']):
            q(f,a,b,z,o['z0'],0,tone,'clapboard');z=o['z1']
        f.poly([(a,0,z),(b,0,z),(b,0,tb),(a,0,ta)],'clapboard',tone)

def window(f,o,lod,n=2,rows=2,frame=TRIM,glass=GLASS):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']
    reveals(f,o,.12,frame,'paint',glass)
    for a,b in ((x0-.09,x0+.04),(x1-.04,x1+.09)):bx(f,a,b,0,.05,z0,z1,frame,'paint')
    bx(f,x0-.13,x1+.13,0,.08,z1,z1+.13,frame,'paint');bx(f,x0-.13,x1+.13,0,.11,z0-.09,z0+.02,frame,'paint')
    for i in range(1,n):x=x0+(x1-x0)*i/n;bx(f,x-.045,x+.045,-.12,-.03,z0+.02,z1,frame,'paint')
    for i in range(1,rows):z=z0+(z1-z0)*i/rows;bx(f,x0+.04,x1-.04,-.12,-.05,z-.035,z+.035,frame,'paint')
    for i in range(2*n):x=x0+(x1-x0)*(i+.5)/(2*n);q(f,x-.012,x+.012,z0+.02,z1,-.1,frame,'paint')

def door(f,o,lod,glazed=True):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];double=x1-x0>1.5
    reveals(f,o,.12,TRIM,'paint',DOORC,'paint')
    for a,b in ((x0-.11,x0+.03),(x1-.03,x1+.11)):bx(f,a,b,0,.05,z0,z1,TRIM,'paint')
    bx(f,x0-.14,x1+.14,0,.07,z1,z1+.15,TRIM,'paint');bx(f,x0,x1,-.12,.06,z0-.03,z0+.02,ALU,'metal')
    leaves=((x0,(x0+x1)/2),((x0+x1)/2,x1)) if double else ((x0,x1),)
    for a,b in leaves:
        if glazed:
            q(f,a+.13,b-.13,z0+.3,z1-.16,-.11,GLASS,'glass')
            bx(f,a+.13,b-.13,-.11,-.095,z0+1.02,z0+1.07,ALU,'metal')
        bx(f,a,a+.015,-.12,-.1,z0,z1,IRON,'metal')
        hx=b-.14 if (not double or a==x0) else a+.09
        bx(f,hx,hx+.05,-.12,-.06,z0+.92,z0+1.22,'#c9cbc8','metal')
    if not glazed:bx(f,x0+.3,x0+.55,-.12,-.105,z0+1.5,z0+1.6,ALU,'metal')

def lamp(f,x,z):
    bx(f,x-.07,x+.07,0,.04,z-.05,z+.3,IRON,'metal');bx(f,x-.1,x+.1,.04,.2,z,z+.24,IRON,'metal')
    bx(f,x-.075,x+.075,.06,.215,z+.04,z+.19,'#e8ddb4','lit_glass')
def spout(f,x,z1):
    f.tube((x,-.1,-.2),(x,-.1,z1),.05,n=6,slot='metal',color='#dcddd8',caps=False)
    f.tube((x,-.1,-.2),(x,-.35,-.27),.05,n=6,slot='metal',color='#dcddd8',caps=False)
def corner(f,x,z1):bx(f,x-.08,x+.08,-.02,.05,FOOT+.03,z1,TRIM,'paint','bd')

def side(m,p0,p1,top,lod,ops=(),brk=(),extra=None,tone=SID,corners=True,base=True):
    ops=list(ops)
    def fn(f,L):
        t=top if callable(top) else (lambda x:top)
        for o in ops:o.setdefault('kind','win')
        if lod:
            wall(f,L,t,brk,[],lod,tone)
            for o in ops:q(f,o['x0'],o['x1'],o['z0'],o['z1'],.03,o.get('far',GLASS),'glass')
            return
        wall(f,L,t,brk,ops,lod,tone)
        for o in ops:
            if o['kind']=='door':door(f,o,lod,o.get('glazed',True))
            elif o['kind']=='win':window(f,o,lod,o.get('n',2),o.get('rows',2))
        if base:
            gaps=sorted((o['x0']-.14,o['x1']+.14) for o in ops if o['kind']=='door');prev=0
            for a,b in gaps+[(L,L)]:
                if a>prev:bx(f,prev,a,0,.04,FOOT,.22,BASE,'concrete','bd')
                prev=max(prev,b)
        if corners:corner(f,.06,t(0));corner(f,L-.06,t(L))
        if extra:extra(f,L)
    face(m,p0,p1,fn)

def W(x,ww=1.7,z0=.9,h=1.5,**k):return dict(rect(x,ww,z0,z0+h),kind='win',**k)
def D(x,ww=1.0,z0=0,h=2.1,**k):return dict(rect(x,ww,z0,z0+h),kind='door',**k)
def step(f,x,ww=1.6,d=1.2):bx(f,x-ww/2,x+ww/2,0,d,FOOT,-.02,CONC,'concrete')
def louvre(f,x,z,w=.7,h=.7):
    bx(f,x-w/2-.07,x+w/2+.07,0,.05,z-.07,z+h+.07,TRIM,'paint')
    q(f,x-w/2,x+w/2,z,z+h,.056,'#c9cac5','paint')
    for i in range(6):bx(f,x-w/2,x+w/2,.05,.075,z+.04+i*h/6,z+.085+i*h/6,'#8b8e8c','metal')

# ------------------------------------------------------------ the east gable: sign and lettered window
def gable_front(m,lod):
    """East end of the long roof, wall from y=-0.51 to 12.26."""
    yc=6.15+.5;L=12.77;c=yc                             # middle of the sign, measured along the wall
    def top(x):y=x-.51;return (zl_s(0,y) if y<6.15 else zl_n(0,y))-.06
    big=dict(rect(c,2.8,2.95,4.98),kind='big',far='#3f6a8a')
    low=[W(2.3,1.8),W(c,2.8,.75,1.65,n=4),W(10.9,1.8)]
    def extra(f,L):
        x0,x1=big['x0'],big['x1']
        if lod:
            bx(f,c-1.45,c+1.45,0,.06,5.45,6.75,BOARD,'paint');q(f,c-1.35,c+1.35,5.55,5.85,.062,GREEN,'paint')
            q(f,c-1.1,c+1.1,6.05,6.5,.062,NAVY,'paint');return
        reveals(f,big,.1,TRIM,'paint',GLASS)
        for a,b in ((1.12,x0-.1),(x1+.1,12.05)):bx(f,a,b,0,.06,4.5,4.76,TRIM,'paint')
        # low arched head
        P=[(x0-.14+(x1-x0+.28)*i/12,5.02+.2*math.sin(math.pi*i/12)) for i in range(13)]
        for (ax,az),(bx_,bz) in zip(P,P[1:]):
            f.poly([(ax,-.07,4.93),(bx_,-.07,4.93),(bx_,-.07,bz),(ax,-.07,az)],'paint',TRIM)
            f.poly([(ax,-.07,az),(bx_,-.07,bz),(bx_,0,bz),(ax,0,az)],'paint',TRIM)
        for a,b in ((x0-.14,x0+.05),(x1-.05,x1+.14)):bx(f,a,b,0,.07,2.85,4.93,TRIM,'paint')
        bx(f,x0-.18,x1+.18,0,.12,2.82,2.97,TRIM,'paint')
        w=(x1-x0)/4
        for i,word in enumerate(('HOME','AUTO','BUSINESS','CYBER')):
            a=x0+i*w
            q(f,a+.06,a+w-.06,4.34,4.92,-.085,BLUE,'paint');q(f,a+.06,a+w-.06,3.65,4.25,-.085,GREEN,'paint')
            h=min(.13,(w-.2)/width(word,1))
            sign(f,word,a+w/2,.084,3.89,h,0,.006,'paint','#ffffff')
        for i in range(1,4):x=x0+i*w;bx(f,x-.045,x+.045,-.1,-.02,2.97,4.93,TRIM,'paint')
        for z in (3.58,4.3):bx(f,x0,x1,-.1,-.03,z-.04,z+.04,TRIM,'paint')
        # sign board and its lamp bar
        bx(f,c-1.47,c+1.47,0,.07,5.42,6.78,TRIM,'paint')
        q(f,c-1.34,c+1.34,5.52,6.68,.072,BOARD,'paint');q(f,c-1.34,c+1.34,5.52,5.82,.076,GREEN,'paint')
        sign(f,'Encharter',c,-.078,6.27,min(.33,2.2/width('Encharter',1)),0,.012,'paint',NAVY)
        sign(f,'Insurance',c,-.078,5.93,min(.26,2.0/width('Insurance',1)),0,.012,'paint','#3c7288')
        t='HOME - AUTO - BUSINESS - MORE'
        sign(f,t,c,-.08,5.615,min(.12,2.45/width(t,1)),0,.006,'paint','#ffffff')
        for x in (c-1.2,c+1.2):
            f.tube((x,-.06,6.74),(x,-.34,6.97),.022,n=5,slot='metal',color=ALU,caps=False)
        f.tube((c-1.3,-.34,6.97),(c+1.3,-.34,6.97),.06,n=8,slot='metal',color='#d8dad8')
        for x in (.3,L-.3):spout(f,x,top(x)-.15)
        lamp(f,4.3,1.75);lamp(f,L-4.3,1.75)
    ops=low+[big]
    side(m,(21.35,-.51),(21.34,12.26),top,lod,ops,brk=[6.66],extra=extra)

# ------------------------------------------------------------ entrance porch
def porch(m,lod):
    x0,x1,y0,y1,yc=17.7,20.02,-12.64,-7.24,-9.94
    def fn(f,L):
        ops=[D(L/2,1.9,.08,2.1),W(L/2-1.65,.55,.25,1.9,n=1,rows=4),W(L/2+1.65,.55,.25,1.9,n=1,rows=4),
             dict(rect(L/2,1.9,2.4,2.85),kind='win',n=4,rows=1)]
        if lod:
            wall(f,L,lambda x:3.5,[],[],lod)
            for o in ops:q(f,o['x0'],o['x1'],o['z0'],o['z1'],.03,GLASS,'glass')
            return
        wall(f,L,lambda x:3.5,[],ops,lod)
        door(f,ops[0],lod)
        for o in ops[1:]:window(f,o,lod,o['n'],o['rows'])
        lamp(f,.25,1.7);lamp(f,L-.25,1.7)
    face(m,(x0,y0),(x0,y1),fn)
    m.box(x0,x1+.25,y0-.05,y1+.05,FOOT,.08,'concrete',CONC,'d')
    # beam, ceiling and pediment
    if not lod:
        m.poly([(x0,y0,3.09),(x0,y1,3.09),(x1,y1,3.09),(x1,y0,3.09)],'paint','#dddcd5')
        m.box(x1-.28,x1,y0,y1,3.05,3.5,'paint',TRIM,'')
        for a in (y0,y1-.24):m.box(x0,x1-.28,a,a+.24,3.05,3.5,'paint',TRIM,'l')
        m.box(x1-.05,x1+.06,y0-.06,y1+.06,3.45,3.56,'paint',TRIM,'')
    else:m.box(x0,x1,y0,y1,3.05,3.5,'paint',TRIM,'l')
    m.poly([(x1,y0,3.5),(x1,y1,3.5),(x1,y1,zp(0,y1)),(x1,yc,5.46),(x1,y0,zp(0,y0))],'clapboard',SID2)
    for a in (y0,y1):
        P=[(17.7,a,3.5),(x1,a,3.5),(x1,a,zp(0,a)),(17.7,a,zp(0,a))]
        m.poly(P if a<yc else P[::-1],'clapboard',SID)
    if lod:
        for y in (y0+.2,y1-.2):m.box(x1-.26,x1-.04,y-.11,y+.11,-.02,3.05,'paint',TRIM,'du')
        return
    def vent(f,L):louvre(f,L/2,4.0,.6,.55)
    face(m,(x1+.001,y0),(x1+.001,y1),vent)
    for y in (y0+.2,y0+1.45,y1-1.45,y1-.2):
        x=x1-.16
        m.box(x-.16,x+.16,y-.16,y+.16,.08,.26,'paint',TRIM,'d')
        m.tube((x,y,.26),(x,y,2.95),.12,.1,n=12,slot='paint',color=TRIM,caps=False)
        m.box(x-.15,x+.15,y-.15,y+.15,2.92,3.05,'paint',TRIM,'')
    # walk to the lot, bench and ash urn
    m.box(x1+.25,x1+1.7,y0-.9,y1+.9,FOOT,.03,'concrete','#b3b0a8','d')
    for k in range(3):m.box(17.8,17.86,-12.35,-11.55,.6+k*.14,.7+k*.14,'wood','#6e5439','')
    m.box(17.86,18.25,-12.35,-11.55,.4,.46,'wood','#6e5439','')
    for y in (-12.28,-11.62):m.box(17.86,18.2,y-.03,y+.03,-.02,.4,'metal',IRON,'d')
    m.lathe([(.16,-.02),(.18,.7),(.22,.76),(.05,.8)],n=10,center=(18.1,-7.6),slot='metal',color='#4a5250')

def walls(m,lod):
    gable_front(m,lod);porch(m,lod)
    # north notch at the west end
    side(m,(-21,12.23),(-26.52,12.23),zl_n(0,12.23)-.05,lod,[W(2.75,2.4,n=3)],extra=lambda f,L:spout(f,L-.25,4.15))
    def topw(x):y=12.23-x;return (zl_s(0,y) if y<6.15 else zl_n(0,y))-.06
    def ew(f,L):louvre(f,L-6.09,5.9);spout(f,.3,4.1);spout(f,L-.3,3.9);lamp(f,7.9,2.35)
    side(m,(-26.52,12.23),(-26.53,-.44),topw,lod,[W(2.4),W(5.2),D(8.9,1.0),W(11.0,1.2)],brk=[6.08],extra=None if lod else lambda f,L:(ew(f,L),step(f,8.9)))
    side(m,(-26.53,-.44),(-21,-.45),zl_s(0,-.44)-.05,lod,[W(2.7,2.4,n=3)])
    # west wall under the small gable, with the west entrance
    def t3(x):y=-.45-x;return (max(zwg(-21,0),zw_s(0,y)) if y>-6.2 else zw_s(0,y))-.05
    def e3(f,L):
        step(f,4.2,2.6,1.5);lamp(f,3.05,1.7);spout(f,L-.25,4.15)
        bx(f,3.3,5.1,0,1.0,2.48,2.6,TRIM,'paint','');bx(f,3.35,5.05,0,.95,2.6,2.66,ASH,'roof_asphalt','b')
        for a in (3.4,4.95):f.tube((a,0,3.05),(a,-.9,2.62),.025,n=4,slot='metal',color=IRON,caps=False)
    side(m,(-21,-.45),(-21,-8.48),t3,lod,[W(1.5,1.3),D(4.2,1.5,.0,2.15),W(6.6,1.3)],brk=[1.71,5.749,5.75],extra=e3)
    # south wall of the low roof
    def e4(f,L):
        spout(f,3.55,2.6);spout(f,L-.25,2.6);lamp(f,3.0,1.9)
        for x in (6.0,6.5):f.box(x,x+.3,-.16,0,.8,1.3,'metal_panel','#8d9294','b')
    side(m,(-21,-8.48),(-17.6,-8.48),zw_s(0,-8.48)-.04,lod,[W(1.7,1.8)])
    # the small gable over the west entrance, standing on the low roof
    z0=zw_s(0,-6.2)
    def fg(f,L):
        f.poly([(0,0,z0),(L,0,z0),(L,0,zwg(-17.6,0)-.05),(1.7,0,5.42),(0,0,zwg(-21,0)-.05)],'clapboard',SID)
        if not lod:louvre(f,1.7,4.15,.5,.45)
    face(m,(-21,-6.2),(-17.6,-6.2),fg)
    def cheek(f,L):f.poly([(0,0,z0),(L,0,zw_s(0,-2.2)-.02),(0,0,zwg(-17.6,0)-.03)],'clapboard',SID)
    face(m,(-17.6,-6.2),(-17.6,-2.2),cheek)
    side(m,(-17.6,-8.48),(-1.1,-8.48),zw_s(0,-8.48)-.04,lod,[W(x,1.7) for x in (1.9,5.0,8.1,14.6)]+[D(11.9,1.0,-.05,glazed=False)],
         extra=None if lod else lambda f,L:(spout(f,L-.25,2.6),lamp(f,11.0,1.9),step(f,11.9),
                [f.box(x,x+.3,-.16,0,.8,1.3,'metal_panel','#8d9294','b') for x in (9.7,10.1)]),corners=True)
    side(m,(-1.1,-8.48),(-1.1,-15.55),zw_w(-1.1,0)-.05,lod,[W(2.2,1.3),W(5.0,1.3)])
    side(m,(-1.1,-15.55),(7.43,-15.55),lambda x:zw_w(-1.1+x,0)-.06,lod,[W(2.0),W(5.6,2.4,n=3)],
         extra=None if lod else lambda f,L:(spout(f,.25,2.7),louvre(f,7.3,3.4,.55,.55)))
    side(m,(7.43,-15.55),(7.43,-22.75),z2_w(7.43,0)-.04,lod,[W(1.9,1.2),D(4.9,1.0,-.12,glazed=True)],
         extra=None if lod else lambda f,L:(step(f,4.9),lamp(f,5.8,1.8),spout(f,L-.25,2.7)))
    def t8(x):X=7.43+x;return (z2_w(X,0) if X<12.62 else zs_e(X,0))-.06
    side(m,(7.43,-22.75),(17.81,-22.76),t8,lod,[W(2.3),W(5.19,1.7),W(8.1),dict(rect(5.19,1.3,3.45,4.55),kind='win',n=2,rows=1)],brk=[5.19])
    side(m,(17.81,-22.76),(17.81,-12.64),zs_e(17.81,0)-.04,lod,[W(1.9),W(4.9),W(8.0)],
         extra=None if lod else lambda f,L:(spout(f,.25,2.7),spout(f,L-.25,2.7)))
    side(m,(17.62,-7.24),(17.62,-.5),zs_e(17.62,0)-.04,lod,[W(1.8),W(4.8)],
         extra=None if lod else lambda f,L:spout(f,L-.25,2.8))
    side(m,(17.62,-.5),(21.35,-.51),zl_s(0,-.5)-.05,lod,[W(1.87,1.8)])
    # north side
    side(m,(21.34,12.26),(15.62,12.26),zl_n(0,12.26)-.05,lod,[W(1.6,1.6),W(4.1,1.6)],
         extra=None if lod else lambda f,L:spout(f,.25,4.1))
    side(m,(15.62,12.26),(15.62,14.23),lambda x:zl_n(0,12.26+x)-.05,lod,[],corners=False)
    if not lod:m.box(15.59,15.7,14.18,14.3,FOOT+.02,2.85,'paint',TRIM,'d')
    def t18(x):
        X=15.62-x
        return (max(zn(X,0),4.0) if -6.25<=X<=.55 else zl_n(0,14.24))-.06
    brk=[15.62-v for v in (.55,.5499,-2.85,-6.25,-6.2501)]
    cg=15.62+2.85
    ops=[W(x,1.7) for x in (2.3,5.9,9.5,13.2,24.0,27.6,31.2,34.6)]+[W(cg-1.75,1.3,.75,1.75),D(cg,1.6,-.02,2.15),W(cg+1.75,1.3,.75,1.75),
         dict(rect(cg,2.2,3.1,4.4),kind='win',n=3,rows=2)]
    def e18(f,L):
        step(f,cg,2.6,1.3);lamp(f,cg-.98,1.7);lamp(f,cg+.98,1.7);louvre(f,cg,5.0,.55,.55)
        for x in (.3,cg-3.6,cg+3.6,L-.3):spout(f,x,2.7)
        for k in range(4):
            a=20.6+k*.42;bx(f,a,a+.3,0,.14,.9,1.35,'#8b9094','metal')
            f.tube((a+.15,-.07,-.2),(a+.15,-.07,.9),.03,n=5,slot='metal',color=ALU,caps=False)
    side(m,(15.62,14.23),(-21,14.24),t18,lod,ops,brk=brk,extra=e18)
    side(m,(-21,14.24),(-21,12.23),lambda x:zl_n(0,14.24-x)-.05,lod,[],corners=False)
    if not lod:m.box(-21.07,-20.96,14.18,14.3,FOOT+.02,2.85,'paint',TRIM,'d')
    # the south wing's inner gable above its lower end
    def t_in(x):X=8.6+x;return zs_w(X,0)-.05 if X<11.3 else zs_e(X,0)-.05
    def sg(f,L):
        X=7.43;z=lambda x:z2_w(x,0)-.05
        f.poly([(0,0,z(X)),(8.6-X,0,z(8.6)),(8.6-X,0,zw_w(8.6,0)-.05),(0,0,zw_w(X,0)-.05)],'clapboard',SID2)
        f.poly([(8.6-X,0,z(8.6)),(11.3-X,0,z(11.3)),(11.3-X,0,7.14),(8.6-X,0,zw_w(8.6,0)-.05)],'clapboard',SID2)
        f.poly([(11.3-X,0,z(11.3)),(12.62-X,0,6.31),(11.3-X,0,7.14)],'clapboard',SID2)
    face(m,(7.43,-15.55),(12.62,-15.55),sg)
    # the end of the long roof stands above the lower south wing roof
    m.poly([(16.06,-.5,zs_e(16.06,0)-.02),(17.62,-.5,zs_e(17.62,0)-.05),(17.62,-.5,zl_s(0,-.5)-.05)],'clapboard',SID)
    # west edge of the white roof above the steeper long roof beside it
    m.poly([(-21,1.6,5.43),(-21,-.45,zl_s(0,-.45)-.05),(-21,-.45,zw_s(0,-.45)-.02)],'clapboard',SID)
    # condensers on a pad by the south wall
    if not lod:
        m.box(-9.8,-7.2,-9.9,-8.8,FOOT,-.08,'concrete',CONC,'d')
        for x in (-9.6,-8.3):
            m.box(x,x+.9,-9.7,-8.95,-.08,.75,'metal_panel',UNIT,'d')
            m.tube((x+.45,-9.32,.75),(x+.45,-9.32,.78),.3,n=10,slot='metal',color='#55595b')
            for i in range(5):m.box(x+.08,x+.82,-9.712,-9.7,.05+i*.12,.1+i*.12,'metal','#6d7275','b')

def draw(m,b,lod,pieces):
    roofs(m,lod);units(m,lod);walls(m,lod)
draw.angle=-5.5
build=turned(draw)
