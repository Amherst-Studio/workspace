"""Jewish Community of Amherst, the former Second Congregational Church of East Amherst, on Main Street (toa-9676).
Sanctuary of 1839 with its steeple in the south-east, the parish house of 1859 west of it, a low link between them,
and the long addition of 2001 to the north.

MEASURED  Outline from records/buildings.json (frame u along the Main Street front, turned 9.4 degrees); ground from
          scan/ground-east-amherst.txt. Laser scan: sanctuary eaves 7.9 m and ridge 11.3 m, stepped front parapet
          to 11.3, square tower base to 15.5 m, spire to 25.2 m, rear wing 6.7-7.1 and 3.6; parish house ridge 8.2,
          flat front part 6.7, west wing falling 5.9 to 3.5; north wing ridges 6.9 and 9.35, eaves about 3.7-4.4.
          Widths and heights of the front (doors, window, parapet steps, belfry louvres, lamps, star) scaled from
          a photo of the front.
FOUND     Name, history, architect, stepped parapet, two-stage steeple with recessed panels, square
          base, octagonal spire and acorn, granite front of a high basement, brick sides, addition with white
          clapboards, corner pilasters, gable roofs, divided double-hung windows:
          https://amherstma.gov/DocumentCenter/View/37216/21-HP-Steeple-Proposal-11-19-2016-B---JCA (with photos)
          https://www.digitalamherst.org/items/show/9 (postcard about 1910: tall windows and pilasters on the side)
          https://www.amherstindy.org/2024/11/29/historic-commission-approves-stained-glass-window-restoration-at-jca/
          Gazette photo of the addition's glazed entrance, blue sign and brick chimneys, and the steeple's restoration:
          https://gazettenet.com/2019/02/18/jcc-steeple-hg-021919-23477873/
          Roof plan and colour: MassGIS 2025 aerial imagery.
INFERRED  The entrance in the Gazette photo is the west bay of the addition; three tall windows on each long side.
MADE UP   Parish house front and all its windows, the link, the rear wing, the north, east and most west walls of the
          addition, basement windows, gutters, meters, vents, railings, ramp, the exact glazing bars.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_common import uv,square,turned,face,slope
import common_east_parts as P
from common_east_parts import rect,bx,q
from mesh import Mesh
from letters import sign

NAME='cloud_east_amherst_synagogue';IDS=['toa-9676'];A=9.4;FOOT=-1.0
WH='#e3e6e6';WH2='#dadedf';TRIM='#eef0ee';PANEL='#d3d7d8';ROOF='#5a6062';ROOF2='#61686a';MEMB='#77787a'
BRICK='#8d5848';GRAN='#9a978f';GRAN2='#87847d';GLASS='#323c44';LEAD='#6f747a';GOLD='#a88a3c';IRON='#2c2e30'
SPIRE='#9ea5a9';BLUE='#2f6f8f';DOOR='#e0e3e2';LOUV='#2d3032';METAL='#80868a'
G0={0:[-.54,-.45],1:[-.45,-.45],2:[-.45,-.45],3:[-.45,-.27],4:[-.27,-.54,-.43],5:[-.43,-.41],6:[-.41,-.39],7:[-.39,-.39],
 8:[-.39,-.45,-.44,-.07,-.01,.03,.12],9:[.12,-.01,.10,-.11],10:[-.11,.01],11:[.01,-.15],12:[-.15,-.07,-.12],13:[-.12,-.03],
 14:[-.03,-.05],15:[-.05,.0,.04,.06],16:[.06,.07],17:[.07,.01],18:[.01,.01],19:[.01,-.03],20:[-.03,.01,.05,-.01],21:[-.01,.17],
 22:[.17,.10],23:[.10,-.12],24:[-.12,-.30],25:[-.30,-.11],26:[-.11,-.27],27:[-.27,-.47],28:[-.47,-.47],29:[-.47,-.38],
 30:[-.38,-.52],31:[-.52,-.54],32:[-.54,-.70],33:[-.70,-.42,-.27],34:[-.27,-.24],35:[-.24,-.13],36:[-.13,-.18],
 37:[-.18,.01,-.12,-.80],38:[-.80,-.86,-1.02,-1.00,-.88],39:[-.88,-.54]}

# ------------------------------------------------------------ openings and walls (wall frame: x along, -y out)
def frame(f,x0,x1,z0,z1,d0,d1,t,color,slot='wood'):
    """Raised rectangular moulding whose four pieces do not overlap."""
    bx(f,x0,x1,d0,d1,z0,z0+t,color,slot);bx(f,x0,x1,d0,d1,z1-t,z1,color,slot)
    bx(f,x0,x0+t,d0,d1,z0+t,z1-t,color,slot,'bud');bx(f,x1-t,x1,d0,d1,z0+t,z1-t,color,slot,'bud')
def window(f,o):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];k=o.get('kind','sash');dp=.16
    P.reveals(f,o,dp,TRIM,'wood',o.get('glass',GLASS))
    for a,b,c,d in ((x0-.13,x0,z0,z1),(x1,x1+.13,z0,z1),(x0-.16,x1+.16,z1,z1+.2)):bx(f,a,b,0,.06,c,d,TRIM,'wood')
    bx(f,x0-.18,x1+.18,0,.11,z0-.11,z0,TRIM,'wood')
    y=-dp+.035
    for a,b in ((x0,x0+.07),(x1-.07,x1)):q(f,a,b,z0,z1,y,WH,'wood')
    for c,d in ((z0,z0+.09),(z1-.07,z1)):q(f,x0+.07,x1-.07,c,d,y,WH,'wood')
    if k=='stain':                                                  # tall leaded window of the sanctuary
        for i in (1,2,3):q(f,x0+.07,x1-.07,z0+(z1-z0)*i/4-.045,z0+(z1-z0)*i/4+.045,y+.006,WH,'wood')
        for x in (x0+.24,x1-.24):P.bar(f,(x,z0+.09),(x,z1-.07),.03,-y-.02,LEAD,'metal')
        w=(x1-x0-.5)/2;h=.3
        for n,cx in enumerate((x0+.25+w/2,x1-.25-w/2)):              # diamond leading in two columns
            z=z0+.14
            while z<z1-.1-h:
                for s in (-1,1):P.bar(f,(cx-s*w/2,z),(cx+s*w/2,z+h),.018,y+.004+.002*s+.004*n,LEAD,'metal')
                z+=h
    else:                                                           # six over six
        zm=(z0+z1)/2;q(f,x0+.07,x1-.07,zm-.04,zm+.04,y+.012,TRIM,'wood')
        for i in (1,2):
            x=x0+(x1-x0)*i/3;q(f,x-.014,x+.014,z0+.09,z1-.07,y+.006,TRIM,'wood')
        for z in ((z0+zm)/2,(z1+zm)/2):q(f,x0+.07,x1-.07,z-.014,z+.014,y+.008,TRIM,'wood')

def doorway(f,o,leaf=DOOR,n=2,glazed=False,dp=.22):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];w=(x1-x0)/n
    P.reveals(f,o,dp,TRIM,'wood',GLASS if glazed else leaf,'glass' if glazed else 'wood')
    y=-dp+.02
    for i in range(n):
        a,b=x0+i*w,x0+(i+1)*w;h=b-.12 if i%2==0 else a+.08
        if glazed:
            for c,d in ((a+.02,a+.09),(b-.09,b-.02)):q(f,c,d,z0,z1,y,'#d9dcdc','metal')
            for c,d in ((z0,z0+.18),(z1-.09,z1)):q(f,a+.09,b-.09,c,d,y,'#d9dcdc','metal')
            bx(f,h,h+.04,-dp+.04,-dp+.1,z0+.85,z0+1.25,METAL,'metal')
        else:
            q(f,a+.02,b-.02,z0,z1,y,leaf,'wood')
            for c,d in ((z0+.18,z0+.85),(z0+1.1,z1-.16)):frame(f,a+.12,b-.12,c,d,-dp+.02,-dp+.05,.04,PANEL)
            bx(f,h,h+.05,-dp+.02,-dp+.09,z0+.98,z0+1.1,IRON,'metal')
    bx(f,x0-.05,x1+.05,0,.08,z0-.06,z0,GRAN,'concrete')

def opening(f,o):
    if o.get('kind')=='door':doorway(f,o,o.get('leaf',DOOR),o.get('n',2),o.get('glazed',False))
    elif o.get('kind')!='blank':window(f,o)

def lamp(f,x,z):
    bx(f,x-.09,x+.09,0,.05,z-.05,z+.3,IRON,'metal');bx(f,x-.11,x+.11,.08,.3,z,z+.3,'#4c4a40','glass');bx(f,x-.14,x+.14,.05,.33,z+.3,z+.37,IRON,'metal','')
    bx(f,x-.03,x+.03,0,.14,z+.14,z+.18,IRON,'metal')

def wall(m,p0,p1,top,ops,lod,color=WH,slot='clapboard',low=FOOT,base=None,corner=True,extra=None):
    """Clapboard wall with openings; base: (height, colour, slot) of the basement band."""
    def fn(f,L):
        lo=low
        if base:
            h,c,s=base;P.wall(f,L,low,h,lambda x,z:c,[o for o in ops if o['z1']<=h],lod,s,opening);lo=h
        P.wall(f,L,lo,top,lambda x,z:color,ops,lod,slot,opening)
        if lod:return
        e=.2 if corner and L>1.5 else 0
        if base:bx(f,e,L-e,0,.07,base[0]-.02,base[0]+.12,TRIM,'wood')
        if corner and L>1.5:
            for a,b in ((0,.2),(L-.2,L)):bx(f,a,b,0,.045,lo,top-.02,TRIM,'wood')
        if extra:extra(f,L)
    face(m,p0,p1,fn)

def plane(m,pts,color=ROOF,slot='roof_asphalt',lod=0,edge=(),th=.16):
    """Roof plane, corners counter-clockwise from above; edge: indices i of the eaves/rakes i->i+1 that get a fascia."""
    m.poly(pts,slot,color)
    if lod:return
    m.poly([(x,y,z-th) for x,y,z in pts][::-1],'wood',TRIM)
    for i in edge:
        a,b=pts[i],pts[(i+1)%len(pts)]
        m.poly([(a[0],a[1],a[2]-th),(b[0],b[1],b[2]-th),b,a],'wood',TRIM)

def pipe(m,a,b,r=.05,color=TRIM):m.tube(a,b,r,n=6,slot='metal',color=color,caps=False)

def chimney(m,u,v,z0,z1,lod):
    m.box(u-.38,u+.38,v-.32,v+.32,z0,z1,'brick','#8a4a39','d')
    if not lod:
        m.box(u-.46,u+.46,v-.4,v+.4,z1,z1+.12,'brick','#74402f','');m.box(u-.2,u+.2,v-.18,v+.18,z1+.12,z1+.3,'metal',IRON,'d')

# ------------------------------------------------------------ the steeple
CU,CV=10.15,-24.8
def octa(r,z):return [(CU+r*math.cos(math.pi/8+i*math.pi/4),CV+r*math.sin(math.pi/8+i*math.pi/4),z) for i in range(8)]
def square_ring(hw,z0,z1,m,color,slot='wood',skip='d'):m.box(CU-hw,CU+hw,CV-hw,CV+hw,z0,z1,slot,color,skip)

def steeple(m,lod):
    # plinth on the parapet, belfry shaft, cornice
    square_ring(2.22,11.2,12.0,m,WH,'clapboard')
    if not lod:square_ring(2.34,11.98,12.16,m,TRIM,skip='')
    H=2.06
    K=[(CU-H,CV-H),(CU+H,CV-H),(CU+H,CV+H),(CU-H,CV+H)]
    for i in range(4):
        a,b=K[i],K[(i+1)%4]
        def fn(f,L):
            q(f,0,L,12.1,15.2,0,WH,'wood')
            c=L/2
            if lod:q(f,c-.55,c+.55,12.55,14.75,.03,LOUV,'wood');return
            q(f,c-.53,c+.53,12.55,14.75,.02,'#17191a','wood')
            z=12.6
            while z<14.7:
                f.poly([(c-.5,-.12,z),(c+.5,-.12,z),(c+.5,-.03,z+.1),(c-.5,-.03,z+.1)],'wood','#4a4e50')
                f.poly([(c-.5,-.12,z),(c-.5,-.03,z+.1),(c+.5,-.03,z+.1),(c+.5,-.12,z)],'wood','#33373a');z+=.19
            for x0,x1 in ((c-.68,c-.53),(c+.53,c+.68)):bx(f,x0,x1,0,.13,12.45,14.85,TRIM,'wood')
            bx(f,c-.72,c+.72,0,.16,14.75,14.92,TRIM,'wood');bx(f,c-.72,c+.72,0,.16,12.38,12.55,TRIM,'wood')
            for x0,x1 in ((0,.34),(.62,.9),(L-.9,L-.62),(L-.34,L)):
                bx(f,x0,x1,0,.11,12.2,14.8,TRIM,'wood');bx(f,x0-.03,x1+.03,0,.15,14.8,14.95,TRIM,'wood')
            bx(f,0,L,0,.09,15.0,15.2,TRIM,'wood')
        face(m,a,b,fn)
    square_ring(2.26,15.18,15.34,m,TRIM,skip='')
    square_ring(2.42,15.34,15.52,m,TRIM,skip='')
    # octagonal spire, two stages of boards
    R=[(1.55,15.5),(1.4,15.9),(1.34,16.0),(.74,20.1),(.2,24.05)]
    for (r0,z0),(r1,z1) in zip(R,R[1:]):
        a,b=octa(r0,z0),octa(r1,z1)
        for i in range(8):
            j=(i+1)%8;m.poly([a[i],a[j],b[j],b[i]],'paint',SPIRE if i%2 else '#969da1')
    if not lod:
        for r,z in ((.8,20.05),(1.42,15.9)):
            a,b=octa(r,z),octa(r-.03,z+.14)
            for i in range(8):j=(i+1)%8;m.poly([a[i],a[j],b[j],b[i]],'wood',TRIM)
        for i in range(8):                                        # seams of the facets
            for (r0,z0),(r1,z1) in zip(R[2:],R[3:]):
                pipe(m,octa(r0+.005,z0)[i],octa(r1+.005,z1)[i],.018,'#b4babd')
    # acorn and rod
    m.lathe([(.2,24.0),(.3,24.12),(.26,24.22),(.14,24.3),(.24,24.42),(.29,24.55),(.25,24.72),(.14,24.88),(.03,25.05)],n=10 if not lod else 6,center=(CU,CV),slot='wood',color=SPIRE)
    if not lod:m.tube((CU,CV,25.0),(CU,CV,25.75),.025,n=5,slot='metal',color=IRON)

# ------------------------------------------------------------ sanctuary
S0,S1,SV0,SV1=2.6,17.7,-28.1,-7.1;FL=.4;EAVE=7.9

def star(f,x,z,r,d):
    for a0 in (90,270):
        p=[(x+r*math.cos(math.radians(a0+k*120)),z+r*math.sin(math.radians(a0+k*120))) for k in range(3)]
        for k in range(3):P.bar(f,p[k],p[(k+1)%3],r*.2,-d-.004*(a0>100),GOLD,'metal')

def panel(f,x0,x1,z0,z1,d=0):
    """Recessed panel read as a raised frame round a darker field."""
    q(f,x0,x1,z0,z1,d+.008,PANEL,'wood')
    frame(f,x0,x1,z0,z1,d,d+.05,.07,TRIM)

def front(m,lod):
    L=S1-S0;c=CU-S0
    def fn(f,L):
        doors=[rect(c+s*3.55,1.6,FL,3.05,kind='door') for s in (-1,1)]
        win=rect(c,1.45,1.55,5.65,kind='stain')
        P.wall(f,L,FOOT,FL,lambda x,z:GRAN if (int(x/1.6)+int((z+9)/.45))%2 else GRAN2,[],lod,'stone',opening,course=.45,block=1.6)
        P.wall(f,L,FL,7.9,lambda x,z:WH,doors+[win],lod,'clapboard',opening)
        if lod:q(f,0,L,7.55,7.95,.3,TRIM,'wood');return
        bx(f,0,L,0,.14,FL-.12,FL+.04,GRAN,'concrete')
        for s in (-1,1):                                        # the tall doorcases: panel above each pair of doors
            x=c+s*3.55
            panel(f,x-.82,x+.82,3.4,5.6)
            bx(f,x-.92,x+.92,0,.1,3.12,3.38,TRIM,'wood');bx(f,x-.95,x+.95,0,.16,5.68,5.9,TRIM,'wood')
            for a in (x-1.0,x+.84):bx(f,a,a+.16,0,.07,FL,5.68,TRIM,'wood')
            panel(f,x-.62,x-.1,3.55,5.45,.01);panel(f,x+.1,x+.62,3.55,5.45,.01)
            lamp(f,c+s*1.62,2.75)
        for x,w in ((-7.3,.5),(-5.15,.42),(-2.25,.42),(2.25,.42),(5.15,.42),(7.3,.5)):
            x+=c
            bx(f,x-w/2,x+w/2,0,.1,FL+.3,6.55,TRIM,'wood');bx(f,x-w/2-.06,x+w/2+.06,0,.15,FL,FL+.3,TRIM,'wood')
            bx(f,x-w/2-.07,x+w/2+.07,0,.15,6.55,6.75,TRIM,'wood');q(f,x-.08,x+.08,FL+.55,6.3,.108,PANEL,'wood')
        bx(f,-.1,L+.1,0,.09,6.75,7.05,TRIM,'wood');bx(f,-.05,L+.05,0,.06,7.05,7.5,WH2,'wood')
        x=.15
        while x<L-.15:bx(f,x,x+.11,.06,.14,7.36,7.5,TRIM,'wood');x+=.25
        bx(f,-.2,L+.2,0,.2,7.5,7.66,TRIM,'wood');bx(f,-.4,L+.4,0,.42,7.66,7.84,TRIM,'wood');bx(f,-.46,L+.46,0,.5,7.84,7.98,TRIM,'wood','')
    face(m,(S0,SV0),(S1,SV0),fn)
    # stepped parapet in place of a pediment: outer, middle and the tower's base
    for x0,x1,top,back in ((-7.55,-4.4,9.0,-27.55),(4.4,7.55,9.0,-27.55),(-4.4,-2.3,10.2,-27.5),(2.3,4.4,10.2,-27.5),(-2.3,2.3,11.3,-22.55)):
        m.box(CU+x0,CU+x1,SV0+.02,back,7.9,top,'clapboard',WH,'d')
        if not lod:
            m.box(CU+x0-.1,CU+x1+.1,SV0-.12,back+.08,top,top+.09,'wood',TRIM,'');m.box(CU+x0-.16,CU+x1+.16,SV0-.18,back+.1,top+.09,top+.17,'wood',TRIM,'')
    def pf(f,L):
        for x0,x1,z0,z1 in ((-6.7,-5.2,8.25,8.7),(5.2,6.7,8.25,8.7),(-3.9,-2.75,8.55,9.85),(2.75,3.9,8.55,9.85),(-1.55,1.55,8.55,10.95)):panel(f,c+x0,c+x1,z0,z1,-.01)
        for x0 in (-7.45,-4.95,4.45,7.0):bx(f,c+x0,c+x0+.45,0,.08,8.05,8.95,TRIM,'wood')
        bx(f,c-7.6,c+7.6,0,.08,7.98,8.12,TRIM,'wood')
        star(f,c,9.75,.48,.07)
    if not lod:face(m,(S0,SV0+.02),(S1,SV0+.02),pf)
    else:face(m,(S0,SV0),(S1,SV0),lambda f,L:q(f,c-.35,c+.35,9.4,10.1,.03,GOLD,'metal'))

def side_windows(length,vs,v_of):
    return [rect(v_of(v),1.35,1.7,5.95,kind='stain') for v in vs]

def sanctuary(m,lod):
    base=(.4,BRICK,'brick')
    front(m,lod)
    L=SV1-SV0
    # east: three tall windows between pilasters, little windows in the brick basement
    ops=[rect(v-SV0,1.35,1.7,5.95,kind='stain') for v in (-23.4,-17.6,-11.8)]+[rect(v-SV0,.9,-.3,.22) for v in (-23.4,-17.6,-11.8)]
    def pil(vs,v_of):
        def ex(f,L):
            for v in vs:
                x=v_of(v);bx(f,x-.24,x+.24,0,.09,.5,7.3,TRIM,'wood');bx(f,x-.3,x+.3,0,.13,7.15,7.35,TRIM,'wood')
            bx(f,0,L,0,.08,7.35,7.75,TRIM,'wood')
        return ex
    wall(m,(S1,SV0),(S1,SV1),EAVE,ops,lod,base=base,extra=pil((-26.3,-20.5,-14.7,-9.0),lambda v:v-SV0))
    ops=[rect(SV1-v,1.35,1.7,5.95,kind='stain') for v in (-17.6,-11.8)]
    wall(m,(S0,SV1),(S0,SV0),EAVE,ops,lod,base=base,extra=pil((-20.5,-14.7,-9.0),lambda v:SV1-v))
    wall(m,(S1,SV1),(S0,SV1),EAVE,[rect(2.3,1.0,4.2,5.9),rect(2.3,1.0,1.4,3.0)],lod,base=base)
    # rear gable
    m.poly([(S1,SV1,EAVE),(S0,SV1,EAVE),(CU,SV1,11.2)],'clapboard',WH)
    t=(11.3-EAVE)/7.55;a,b,o=S0-.42,S1+.42,.42
    plane(m,[(b,SV0+.5,EAVE-o*t+.04),(b,SV1+.3,EAVE-o*t+.04),(CU,SV1+.3,11.34),(CU,SV0+.5,11.34)],ROOF,lod=lod,edge=(0,1))
    plane(m,[(a,SV1+.3,EAVE-o*t+.04),(a,SV0+.5,EAVE-o*t+.04),(CU,SV0+.5,11.34),(CU,SV1+.3,11.34)],ROOF2,lod=lod,edge=(0,3))
    if not lod:
        m.box(CU-.09,CU+.09,-22.5,SV1+.3,11.3,11.4,'metal','#3a3d41','d')
        for u in (S0-.45,S1+.45):m.box(u-.08,u+.08,SV0+.4,SV1+.3,7.6,7.74,'metal',TRIM,'')
        for u,v in ((S1+.06,SV1-.15),(S0-.06,SV1-.15),(S1+.06,SV0+.35)):pipe(m,(u,v,7.6),(u,v,-.55),.055)
    # rear wing: shed behind the sanctuary and the low egress porch
    wall(m,(12.9,SV1),(12.9,-4.3),6.6,[rect(1.4,.9,1.5,2.9),rect(1.4,.9,4.0,5.4)],lod,base=base)
    wall(m,(12.9,-4.3),(2.6,-4.3),6.6,[rect(1.6,.9,4.0,5.4),rect(4.5,.9,4.0,5.4),rect(7.4,.9,4.0,5.4),rect(1.5,.9,1.3,2.8),
        rect(5.6,1.15,FL,2.55,kind='door',n=1),rect(8.6,.9,1.3,2.8)],lod,base=base)
    wall(m,(2.61,-4.3),(2.61,SV1),6.6,[rect(1.4,.9,4.0,5.4)],lod,base=base,corner=False)
    m.poly([(12.9,-7.1,6.6),(12.9,-4.3,6.6),(12.9,-7.1,7.1)],'clapboard',WH);m.poly([(2.6,-4.3,6.6),(2.6,-7.1,6.6),(2.6,-7.1,7.1)],'clapboard',WH)
    plane(m,[(2.35,-7.1,7.14),(2.35,-4.0,6.58),(13.15,-4.0,6.58),(13.15,-7.1,7.14)],ROOF,lod=lod,edge=(0,1,2))
    plane(m,[(2.5,-4.3,3.75),(2.5,-2.9,3.45),(10.0,-2.9,3.45),(10.0,-4.3,3.75)],ROOF2,lod=lod,edge=(0,1,2))
    for u in (2.75,6.2,9.75):m.box(u-.07,u+.07,-3.14,-3.0,FOOT,3.35,'wood',TRIM,'d')
    m.box(2.6,9.9,-4.3,-3.0,FOOT,FL-.02,'wood','#8d8478','d')
    if not lod:
        for i in range(5):                                       # ramp down from the egress landing to the east
            z=FL-.02-i*.2;m.box(9.9+i*.6,10.5+i*.6,-4.25,-3.05,FOOT,z-.2,'wood','#8d8478','d')
        for z in (1.0,1.35):pipe(m,(2.7,-3.05,z),(9.9,-3.05,z),.03,IRON);pipe(m,(9.9,-3.05,z),(12.9,-3.05,z-1.0),.03,IRON)
        for u in (2.7,4.5,6.2,8.0,9.9):pipe(m,(u,-3.05,FL-.05),(u,-3.05,1.38),.03,IRON)

# ------------------------------------------------------------ parish house, link
PC=-6.6
def parish(m,lod,g):
    fr=(.35,BRICK,'brick')
    # front: a door in the middle, two tall windows each side, pilasters and a stepped parapet (invented)
    x=lambda u:u+13
    ops=[rect(x(u),1.15,1.35,4.25) for u in (-11.3,-9.0,-4.2,-1.9)]+[rect(x(PC),1.7,FL,2.6,kind='door')]
    def ex(f,L):
        c=x(PC)
        for a in (.02,3.0,c-1.55,c+1.15,L-3.2,L-.42):bx(f,a,a+.4,0,.08,.45,5.6,TRIM,'wood');bx(f,a-.05,a+.45,0,.12,5.6,5.75,TRIM,'wood')
        panel(f,c-.85,c+.85,2.95,4.3);bx(f,c-1.1,c+1.1,0,.45,4.45,4.62,TRIM,'wood','')
        lamp(f,c-1.05,2.0)
        bx(f,-.05,L+.05,0,.1,5.75,6.05,TRIM,'wood');bx(f,-.15,L+.15,0,.3,6.05,6.22,TRIM,'wood')
    wall(m,(-13,-27.7),(-.1,-27.7),6.75,ops,lod,base=fr,corner=False,extra=ex)
    for x0,x1,z0,z1 in ((-3.4,3.4,6.7,7.7),(-1.9,1.9,7.7,8.45)):
        m.box(PC+x0,PC+x1,-27.68,-27.3,z0,z1,'clapboard',WH,'d')
        if not lod:m.box(PC+x0-.12,PC+x1+.12,-27.8,-27.22,z1,z1+.14,'wood',TRIM,'')
    if not lod:
        for a,b in ((-13.0,-10.0),(-3.2,-.1)):m.box(a-.06,b,-27.8,-27.3,6.75,6.9,'wood',TRIM,'')
        face(m,(-13,-27.7),(-.1,-27.7),lambda f,L:panel(f,x(PC)-1.1,x(PC)+1.1,7.0,7.95,.012))
    wall(m,(-13,-20.1),(-13,-27.7),6.75,[rect(a,1.0,1.35,3.5) for a in (1.9,5.6)]+[rect(a,1.0,4.3,5.9) for a in (1.9,5.6)],lod,base=fr)
    wall(m,(-11.3,-20.1),(-13,-20.1),6.75,[],lod,base=fr)
    wall(m,(-11.3,-11.8),(-11.3,-20.1),5.75,[rect(a,.95,1.3,3.0) for a in (1.6,4.2,6.7)]+[rect(a,.95,3.7,5.1) for a in (1.6,4.2,6.7)],lod,base=fr)
    wall(m,(-.1,-27.7),(-.1,-27.0),6.75,[],lod,corner=False)
    wall(m,(-.6,-27.0),(-.6,-20.1),6.75,[],lod,corner=False,low=4.2)
    m.poly([(-13,-27.45,6.72),(-.3,-27.45,6.72),(-.3,-20.1,6.72),(-13,-20.1,6.72)],'roof_membrane',MEMB)
    if not lod:
        m.box(-13.08,-12.88,-27.7,-20.0,6.7,6.86,'wood',TRIM,'');m.box(-.35,-.05,-27.7,-20.0,6.7,7.15,'wood',TRIM,'d')
        m.box(-12.88,-11.2,-20.2,-20.0,6.7,6.86,'wood',TRIM,'')
    wall(m,(-1.8,-18.3),(-1.8,-4.4),5.7,[rect(a,.95,1.3,3.0) for a in (2.0,5.0,8.0,11.0)]+[rect(a,.95,3.7,5.1) for a in (2.0,5.0,8.0,11.0)],lod,base=fr)
    wall(m,(-1.8,-20.1),(-1.8,-18.3),5.7,[],lod,corner=False,low=4.2)
    # main gable
    e,r=5.75,8.25
    plane(m,[(-1.5,-27.35,e-.12),(-1.5,-4.3,e-.12),(PC,-4.3,r),(PC,-27.35,r)],ROOF,lod=lod,edge=(0,))
    plane(m,[(-11.65,-4.3,e-.12),(-11.65,-27.35,e-.12),(PC,-27.35,r),(PC,-4.3,r)],ROOF2,lod=lod,edge=(0,))
    m.poly([(-11.65,-27.35,5.63),(-1.5,-27.35,5.63),(PC,-27.35,r)],'clapboard',WH)
    m.poly([(-1.8,-4.4,e),(-11.3,-4.4,e),(PC,-4.4,r-.08)],'clapboard',WH)
    m.poly([(-1.8,-4.4,3.7),(-11.3,-4.4,4.2),(-11.3,-4.4,e),(-1.8,-4.4,e)],'clapboard',WH)
    # west cross wing: one slope falling away from the main roof
    def w_wall(p0,p1,ops,z0,z1):
        L=math.dist(p0,p1)
        wall(m,p0,p1,min(z0,z1),ops,lod,base=fr)
        face(m,p0,p1,lambda f,L:f.poly([(0,0,min(z0,z1)),(L,0,min(z0,z1)),(L,0,z1) if z1>z0 else (0,0,z0)],'clapboard',WH))
    w_wall((-18.1,-11.8),(-11.3,-11.8),[rect(1.7,.95,1.2,2.8),rect(4.6,.95,1.2,2.8)],3.45,5.75)
    w_wall((-11.3,-4.4),(-18.1,-4.4),[rect(3.0,1.0,FL,2.5,kind='door',n=1),rect(5.4,.95,1.2,2.8)],5.75,3.45)
    wall(m,(-18.1,-4.4),(-18.1,-11.8),3.45,[rect(a,.95,1.2,2.8) for a in (1.6,3.7,5.8)],lod,base=fr)
    plane(m,[(-18.45,-4.1,3.4),(-18.45,-12.1,3.4),(-11.0,-12.1,5.95),(-11.0,-4.1,5.95)],ROOF2,lod=lod,edge=(0,1,3))
    chimney(m,-10.6,-6.4,5.0,9.6,lod);chimney(m,-10.6,-2.6,3.6,8.6,lod)
    # steps and rail at the front door
    zg=g(PC,-27.7)
    steps(m,PC,3.0,-27.7,FL,zg,lod)
    # the low link to the sanctuary (the 1980s ramp passage)
    wall(m,(-.1,-27.0),(2.4,-27.0),4.2,[rect(1.25,1.0,1.2,2.8)],lod,corner=False)
    wall(m,(2.4,-17.2),(-1.8,-17.2),4.2,[rect(2.0,1.1,FL,2.55,kind='door',n=1)],lod,base=fr)
    wall(m,(2.4,-27.0),(2.4,-17.2),4.2,[],lod,corner=False)
    plane(m,[(-1.8,-27.2,4.32),(2.55,-27.2,4.32),(2.55,-17.0,4.32),(-1.8,-17.0,4.32)],MEMB,'roof_membrane',lod,edge=(0,1,2))

def steps(m,u,w,v,z0,zg,lod,rail=True):
    n=max(1,math.ceil((z0-zg)/.17));h=(z0-zg)/n
    for i in range(n):m.box(u-w/2,u+w/2,v-.34*(i+1),v-.34*i,FOOT,z0-h*(i+1)+h*.9 if i else z0-.03,'concrete',GRAN if i%2 else GRAN2,'d')
    if rail and not lod:
        for x in (u-w/2+.1,u+w/2-.1):
            a,b=(x,v-.12,z0+.92),(x,v-.34*n+.1,zg+h+.92)
            pipe(m,a,b,.03,IRON);pipe(m,(x,a[1],z0-.1),a,.028,IRON);pipe(m,(x,b[1],zg-.1),b,.028,IRON)

# ------------------------------------------------------------ the addition of 2001
def addition(m,lod):
    fr=(.3,GRAN2,'concrete');E=4.4
    w=lambda p0,p1,n,top=E,**k:wall(m,p0,p1,top,[rect((i+.5)*math.dist(p0,p1)/n,1.0,1.05,2.75) for i in range(n)]+k.pop('ops',[]),lod,base=fr,**k)
    # connector, between the parish house and the wing
    w((-1.8,-4.4),(-1.8,12.5),5,top=3.75)
    w((-12,3.6),(-12,-4.4),3,top=4.25)
    w((-12,12.4),(-12,9.4),1,top=4.25)
    plane(m,[(-1.45,-4.4,3.58),(-1.45,16.8,3.58),(-7.2,16.8,6.95),(-7.2,-4.4,6.95)],ROOF,lod=lod,edge=(0,))
    plane(m,[(-12.35,16.8,4.15),(-12.35,-4.4,4.15),(-7.2,-4.4,6.95),(-7.2,16.8,6.95)],ROOF2,lod=lod,edge=(0,))
    m.poly([(-12,-4.4,4.25),(-1.8,-4.4,3.75),(-7.2,-4.4,6.9)],'clapboard',WH)
    # west entrance: a glazed bay under a gable with the blue name board
    def entry(f,L):
        ops=[rect(L/2,1.9,.05,2.45,kind='door',glazed=True,n=2)]+[rect(x,.95,.45,2.45,kind='door',glazed=True,n=1) for x in (.85,L-.85)]+[rect(L/2,1.9,2.6,3.0),rect(.85,.95,2.6,3.0),rect(L-.85,.95,2.6,3.0)]
        P.wall(f,L,FOOT,3.4,lambda x,z:TRIM,ops,lod,'wood',lambda f,o:doorway(f,o,glazed=True,n=o.get('n',1)) if o.get('kind')=='door' else P.reveals(f,o,.14,TRIM,'wood',GLASS))
        f.poly([(0,0,3.4),(L,0,3.4),(L/2,0,4.9)],'clapboard',WH)
        if lod:q(f,L/2-1.2,L/2+1.2,3.45,4.05,.03,BLUE,'paint');return
        bx(f,-.05,L+.05,0,.14,3.28,3.46,TRIM,'wood')
        bx(f,L/2-1.75,L/2+1.75,0,.07,3.48,4.06,BLUE,'paint')
        f.poly([(L/2-.5,-.07,4.06),(L/2+.5,-.07,4.06),(L/2,-.07,4.5)],'paint',BLUE)
        sign(f,'JEWISH COMMUNITY',L/2,-.07,3.8,.2,0,.02,'paint','#f0dc8c')
        sign(f,'OF AMHERST',L/2,-.07,3.54,.2,0,.02,'paint','#f0dc8c')
        star(f,L/2,4.22,.15,.085)
        bx(f,-.6,.0,.0,.25,1.0,1.45,'#4b4f52','metal','')
    face(m,(-14,9.4),(-14,3.6),entry)
    m.poly([(-12,9.4,2.9),(-12,3.6,2.9),(-12,3.6,4.3),(-12,9.4,4.3)],'clapboard',WH)   # wall above the entrance bay
    w((-14,3.6),(-12,3.6),0,top=3.4);wall(m,(-12,9.4),(-14,9.4),3.4,[],lod,base=fr)
    plane(m,[(-14.35,3.3,3.25),(-9.5,3.3,3.25),(-9.5,6.5,5.02),(-14.35,6.5,5.02)],ROOF2,lod=lod,edge=(0,3))
    plane(m,[(-9.5,9.7,3.25),(-14.35,9.7,3.25),(-14.35,6.5,5.02),(-9.5,6.5,5.02)],ROOF,lod=lod,edge=(0,1))
    # north wing walls
    w((-14.7,12.4),(-12,12.4),1)
    w((-1.8,12.5),(14.2,12.5),5,ops=[])
    wall(m,(14.2,12.5),(14.2,15.2),E,[],lod,base=fr)
    w((14.2,15.2),(16.8,15.2),1)
    w((16.8,15.2),(16.8,25.5),3)
    w((16.8,25.5),(14.2,25.5),1)
    wall(m,(14.2,25.5),(14.2,28.1),E,[],lod,base=fr)
    w((14.2,28.1),(-5.4,28.1),6)
    wall(m,(-5.4,28.1),(-5.4,30.7),E,[],lod,base=fr)
    w((-5.4,30.7),(-12.5,30.7),2)
    wall(m,(-12.5,30.7),(-12.5,28.1),E,[],lod,base=fr)
    w((-12.5,28.1),(-14.7,28.1),1)
    wall(m,(-14.7,28.1),(-14.7,12.4),E,[rect(a,1.0,1.05,2.75) for a in (2.2,5.0,11.0,13.6)]+[rect(8.0,1.1,FL-.3,2.4,kind='door',n=1)],lod,base=fr)
    # main roof: gable to the east, hip to the west
    R=9.35;mv=20.3;s=(R-E)/7.8;o=.35;ze=E-o*s
    plane(m,[(-15.05,12.15,ze),(11.9,12.15,ze),(11.9,mv,R),(-6.9,mv,R)],ROOF,lod=lod,edge=(0,1))
    plane(m,[(11.9,28.45,ze),(-15.05,28.45,ze),(-6.9,mv,R),(11.9,mv,R)],ROOF2,lod=lod,edge=(0,3))
    plane(m,[(-15.05,28.45,ze),(-15.05,12.15,ze),(-6.9,mv,R)],ROOF2,lod=lod,edge=(0,))
    m.poly([(11.6,12.5,E),(11.6,28.1,E),(11.6,mv,R-.1)],'clapboard',WH)
    m.poly([(11.6,28.1,E),(11.6,12.5,E),(11.6,mv,R-.1)],'clapboard',WH)
    # lower east end, ridge 7.6
    t=(7.55-E)/5.15
    plane(m,[(11.6,14.85,E-.35*t),(17.15,14.85,E-.35*t),(17.15,mv,7.55),(11.6,mv,7.55)],ROOF,lod=lod,edge=(0,1))
    plane(m,[(17.15,25.85,E-.35*t),(11.6,25.85,E-.35*t),(11.6,mv,7.55),(17.15,mv,7.55)],ROOF2,lod=lod,edge=(0,3))
    m.poly([(16.8,15.2,E),(16.8,25.5,E),(16.8,mv,7.45)],'clapboard',WH)
    # the two little corner bays beside the lower east end: low lean-to roofs
    for v0,v1,top_v,low_v in ((12.5,15.25,15.25,12.15),(25.35,28.1,25.35,28.45)):
        pts=[(11.6,low_v,4.22),(14.55,low_v,4.22),(14.55,top_v,4.95),(11.6,top_v,4.95)]
        plane(m,pts if low_v<top_v else pts[::-1],ROOF if low_v<top_v else ROOF2,lod=lod,edge=(0,1) if low_v<top_v else (1,2))
    m.poly([(14.2,12.5,E),(14.2,15.25,E),(14.2,15.25,4.85)],'clapboard',WH)
    m.poly([(14.2,25.35,E),(14.2,28.1,E),(14.2,25.35,4.85)],'clapboard',WH)
    m.poly([(14.2,15.25,4.2),(11.6,15.25,4.2),(11.6,15.25,4.95),(14.2,15.25,4.95)],'clapboard',WH)
    m.poly([(11.6,25.35,4.2),(14.2,25.35,4.2),(14.2,25.35,4.95),(11.6,25.35,4.95)],'clapboard',WH)
    # north-west bay and west gable
    plane(m,[(-12.85,31.05,4.2),(-12.85,22.0,4.2),(-9.0,22.0,6.75),(-9.0,31.05,6.75)],ROOF2,lod=lod,edge=(0,3))
    plane(m,[(-5.05,22.0,4.2),(-5.05,31.05,4.2),(-9.0,31.05,6.75),(-9.0,22.0,6.75)],ROOF,lod=lod,edge=(0,1))
    m.poly([(-5.4,30.7,E),(-12.5,30.7,E),(-9.0,30.7,6.65)],'clapboard',WH)
    plane(m,[(-15.05,16.0,4.3),(-10.0,16.0,4.3),(-10.0,20.3,6.7),(-15.05,20.3,6.7)],ROOF,lod=lod,edge=(0,3))
    plane(m,[(-10.0,24.6,4.3),(-15.05,24.6,4.3),(-15.05,20.3,6.7),(-10.0,20.3,6.7)],ROOF2,lod=lod,edge=(0,1))
    m.poly([(-14.7,24.3,E),(-14.7,16.3,E),(-14.7,20.3,6.55)],'clapboard',WH)
    if not lod:
        for u,v,z in ((-8.6,22.0,8.0),(-7.9,21.5,8.4),(-7.3,21.3,8.6),(-8.0,19.2,8.4)):
            m.tube((u,v,z-.3),(u,v,z+.45),.17,n=8,slot='metal',color='#d0d3d4')
        for u,v in ((14.1,28.2),(-5.3,28.2),(14.1,12.4),(-1.7,12.4),(-1.7,.0),(-12.6,28.2)):pipe(m,(u,v,4.1),(u,v,-.2),.05)
        def meters(f,L):
            for i in range(3):bx(f,1.0+i*.45,1.3+i*.45,0,.14,1.0,1.45,METAL,'metal')
            pipe(f,(1.6,-.08,.0),(1.6,-.08,1.0),.03,METAL);bx(f,5.0,5.9,0,.45,.05,.75,'#a9adae','metal')
        face(m,(16.8,15.2),(16.8,25.5),meters)

def walk(m,lod,g):
    """Granite steps across the front (the record's stair), rail, name board on two posts, lamp posts by the entry."""
    zg=min(g(6.5,SV0),g(14,SV0))
    n=max(1,math.ceil((FL+.02-zg)/.19));h=(FL-zg)/n
    for i in range(n):m.box(5.6-.12*i,14.7+.12*i,SV0-.38*(i+1),SV0-.38*i,FOOT,FL-.04-h*i,'stone',GRAN if i%2 else GRAN2,'d')
    if lod:return
    for u in (12.6,14.6):
        a,b=(u,SV0-.1,FL+.9),(u,SV0-.38*n+.1,zg+h+.9)
        pipe(m,a,b,.03,IRON);pipe(m,(u,a[1],FL-.1),a,.028,IRON);pipe(m,(u,b[1],zg-.2),b,.028,IRON)
    y=SV0-1.75
    for u in (14.7,16.5):m.box(u-.06,u+.06,y-.06,y+.06,FOOT,1.35,'wood',TRIM,'d')
    m.box(14.76,16.44,y-.04,y+.04,.25,1.2,'wood',TRIM,'');m.box(14.84,16.36,y-.05,y-.04,.33,1.12,'paint','#1f2a33','b')
    for t,z,sz in (('JEWISH COMMUNITY',.94,.11),('OF AMHERST',.76,.11),('WELCOME',.5,.1)):sign(m,t,15.6,y-.05,z,sz,0,.01,'paint','#e8e8e2')
    for u,v in ((-16.6,2.2),(-16.6,11.0)):
        m.tube((u,v,FOOT),(u,v,3.6),.06,n=6,slot='metal',color=IRON);m.tube((u,v,3.6),(u+.5,v,3.7),.04,n=5,slot='metal',color=IRON)
        m.lathe([(.04,3.72),(.26,3.45),(.1,3.4)],n=8,center=(u+.55,v),slot='metal',color=IRON)

def draw(m,b,lod,pieces):
    ring=uv(b['ring'],A);g=slope(ring,G0)
    sanctuary(m,lod);steeple(m,lod);parish(m,lod,g);addition(m,lod);walk(m,lod,g)
draw.angle=A
build=turned(draw)
