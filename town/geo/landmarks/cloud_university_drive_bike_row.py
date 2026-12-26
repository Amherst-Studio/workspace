"""The shop row on University Drive with Athena's Pizza, Hampshire Bicycle Exchange and the Army National Guard
(toa-8998), 1967, Amherst. Grey brick piers, recessed glass shop fronts under a pale blue-grey sign fascia and a dark
blue roof edge, the bike shop's bicycles outside; behind the row a taller flat hall.

MEASURED  Outline from records/buildings.json (frame turned -5.1 degrees). Laser scan: east hall roof 4.7, front edge
          about 4.95; west hall 5.8 to 6.0 with a very low middle ridge; north-west annex 4.6; the roof units.
          From one photo of the bike shop's front, scaled by its doors: bay 9.35 m, piers, soffit 2.78 above the walk,
          fascia to 3.9, roof edge to 4.17, pier heads 4.42, sign boards, window sill and door heights.
          SEAT -0.5: the scan's own ground is 0.76 m east and -0.42 m west of the building, the game's ground there
          is 0.25 and -0.9 (scan/ground file); both differ by 0.5 m.
FOUND     Front photo, both bike shop sign boards, bicycles hung on the brick: https://www.hampshirebicycleexchange.com/
          Tenants Athena's Pizza, Hampshire Bicycle Exchange, Massachusetts Army National Guard, year 1967: web search
          summaries of commercial lease listings for this building (web addresses hold the street number, left out).
          Positions of the pizza shop, bike shop and a career center along the front: OpenStreetMap.
INFERRED  Front = east side (University Drive, parking). Order south to north: pizza, bikes (two bays), guard.
MADE UP   The pizza and guard fronts and their lettering style; the whole south, west and north sides and the taller
          hall's walls: windows, doors, loading door, meters, condensers, lamps, downspouts.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_common import turned
from common_east_parts import face,q,bx,rect,wall,reveals
from letters import sign,width

NAME='cloud_university_drive_bike_row';IDS=['toa-8998'];SEAT={'toa-8998':-.5}
BRICK='#a79d90';BRICK2='#9a9083';BRICK3='#ada497';MORT='#b7b0a4';CAP='#c4c2bb';FASC='#9ca8b6';NAVY='#2f3e57'
GLASS='#2b353c';ALU='#aeb2b4';CONC='#a7a49c';MEMB='#55575a';MEMB2='#8a8a86';UNIT='#b4b7b5';IRON='#2c2e30';BOARD='#dfe0dd'
INK='#1b1d1f';SOFF='#b9b6ae';DOOR='#6d6a64';SEAM='#70737a'
FOOT=-.65;FL=.78                              # walk in front of the shops
XF=24.85;XFA=24.65;XS=23.72                   # pier face, fascia face, shop glass
YS,YN=-19.2,18.9;XM=5.1                       # east hall
E=4.7;ET=4.95                                 # east roof and its edge
PY=(-9.55,-.25,9.05)                          # inner pier centres
SOF=FL+2.78;FT=FL+3.91;CT=FL+4.17;PT=FL+4.42

def pipe(m,a,b,r,color,n=5,slot='metal'):m.tube(a,b,r,n=n,slot=slot,color=color,caps=False)

# ------------------------------------------------------------ roofs
def roofs(m,lod):
    m.poly([(XM,YS,E),(XFA,YS,E),(XFA,YN,E),(XM,YN,E)],'roof_membrane',MEMB2)
    # west hall: two very flat slopes
    w,e,s,n,r,zs,zn,zr=-27.27,XM,-14.66,14.3,-1.0,5.86,5.8,6.0
    m.poly([(w,s,zs),(e,s,zs),(e,r,zr),(w,r,zr)],'roof_membrane',MEMB)
    m.poly([(w,r,zr),(e,r,zr),(e,n,zn),(w,n,zn)],'roof_membrane',MEMB)
    # end triangles of those slopes
    m.poly([(w,n,5.8),(w,s,5.8),(w,s,zs),(w,r,zr)],'brick',BRICK)
    m.poly([(e,s,5.8),(e,n,5.8),(e,r,zr),(e,s,zs)],'brick',BRICK)
    m.poly([(-30.63,5.12,4.6),(w,5.12,4.6),(w,14.3,4.6),(-30.63,14.3,4.6)],'roof_membrane',MEMB)
    if lod:return
    for k in range(1,7):
        x=w+(e-w)*k/7
        for a,za,b,zb in ((s,zs,r,zr),(r,zr,n,zn)):
            m.poly([(x,a,za+.006),(x+.09,a,za+.006),(x+.09,b,zb+.006),(x,b,zb+.006)],'roof_membrane',SEAM)
    for k in range(1,6):
        y=YS+(YN-YS)*k/6
        m.poly([(XM+.1,y,E+.006),(XFA-.3,y,E+.006),(XFA-.3,y+.09,E+.006),(XM+.1,y+.09,E+.006)],'roof_membrane','#7a7b78')

def coping(m,a,b,za,zb=None,w=.14,h=.1):
    """Metal edge cap along a roof edge from a to b (outside on the right)."""
    zb=za if zb is None else zb;L=math.dist(a,b);nx,ny=(b[1]-a[1])/L,-(b[0]-a[0])/L
    def p(pt,d,z):return (pt[0]+nx*d,pt[1]+ny*d,z)
    o,i=.07,-w
    m.poly([p(a,o,za+h),p(b,o,zb+h),p(b,i,zb+h),p(a,i,za+h)][::-1],'metal',NAVY)
    m.poly([p(a,o,za-.06),p(b,o,zb-.06),p(b,o,zb+h),p(a,o,za+h)],'metal',NAVY)
    m.poly([p(b,i,zb-.02),p(a,i,za-.02),p(a,i,za+h),p(b,i,zb+h)],'metal',NAVY)

def units(m,lod):
    for x,y,w,d,base,top in ((-22.75,1.0,4.4,2.8,5.96,7.57),(1.4,-1.5,3.6,2.9,5.96,7.56),(7.8,-4.2,2.2,2.3,E,5.78),(7.8,7.7,2.2,3.2,E,5.73),
                             (8.0,-14.5,1.8,1.9,E,6.06),(8.0,13.5,1.8,2.7,E,5.75),(10.5,-7.5,1.8,1.9,E,6.07),(11.2,6.2,1.3,1.4,E,5.3),
                             (11.7,-17.4,1.4,.9,E,5.52),(13.0,-11.7,1.7,5.0,E,5.34),(21.7,15.5,2.3,.9,E,5.12)):
        x0,x1,y0,y1=x-w/2,x+w/2,y-d/2,y+d/2
        m.box(x0,x1,y0,y1,base+.1,top,'metal_panel',UNIT,'d')
        if lod:continue
        m.box(x0+.1,x1-.1,y0+.1,y1-.1,base-.02,base+.1,'metal',IRON,'du')
        if top-base>.7:
            m.tube((x,y,top),(x,y,top+.02),min(w,d)*.3,n=10,slot='metal',color='#54595b')
            for i in range(4):
                z=base+.3+i*.13;m.box(x0+.15,x0+w*.55,y0-.02,y0,z,z+.055,'metal','#70757a','b')
    if lod:return
    for x,y,z in ((-15,-8,5.9),(-9,6,5.9),(-3,9,5.87),(16,3,E),(18,-4,E),(15,12,E)):
        pipe(m,(x,y,z),(x,y,z+.5),.09,ALU,8);m.lathe([(.17,z+.46),(.17,z+.54),(.02,z+.62)],n=8,center=(x,y),slot='metal',color=ALU)

# ------------------------------------------------------------ the shop front
def piers(m,lod):
    def pier(y0,y1,x1=XF,top=PT):
        m.box(XS-.25,x1,y0,y1,FOOT,top,'brick',BRICK,'dul' if y0 else 'du')
        m.box(XS-.3,x1+.05,y0-.05,y1+.05,top,top+.09,'concrete',CAP,'d')
    pier(YS,YS+.75);pier(YN-.75,YN)
    for c in PY:
        pier(c-.9,c-.4);pier(c+.4,c+.9)
        m.box(XS-.25,XF-.16,c-.4,c+.4,FOOT,PT-.3,'brick',BRICK2,'du')
        m.box(XS-.3,XF-.11,c-.4,c+.4,PT-.3,PT-.22,'concrete',CAP,'')

def bays():
    edges=[YS+.75]+[v for c in PY for v in (c-.9,c+.9)]+[YN-.75]
    return list(zip(edges[::2],edges[1::2]))        # south to north

def shopwin(f,o,lod_=0):
    """Glass wall with a middle double door and a transom, aluminium frames set back."""
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];c=(x0+x1)/2;d0,d1=c-.86,c+.86;dt=FL+2.05
    # brick under the side windows
    for a,b in ((x0,d0),(d1,x1)):
        q(f,a,b,FL,FL+.37,0,BRICK,'brick');bx(f,a,b,0,.05,FL+.37,FL+.44,CAP,'stone')
        f.box(a,b,0,.09,FL+.42,FL+.44,'metal',ALU,'d')
        q(f,a,b,FL+.44,z1,-.09,GLASS,'glass')
        for u,v in ((a,a+.06),(b-.06,b)):bx(f,u,v,-.09,-.03,FL+.44,z1,ALU,'metal')
        bx(f,a+.06,b-.06,-.09,-.03,z1-.06,z1,ALU,'metal')
        if a==x0:f.poly([(a,0,FL+.44),(a,.09,FL+.44),(a,.09,z1),(a,0,z1)],'metal',ALU)
        else:f.poly([(b,.09,FL+.44),(b,0,FL+.44),(b,0,z1),(b,.09,z1)],'metal',ALU)
    # door leaves and transom
    q(f,d0,d1,FL,z1,-.12,GLASS,'glass')
    for u,v in ((d0,d0+.09),(c-.085,c-.008),(c+.008,c+.085),(d1-.09,d1)):bx(f,u,v,-.12,-.05,FL+.02,dt,ALU,'metal')
    for u,v in ((d0+.09,c-.085),(c+.085,d1-.09)):
        bx(f,u,v,-.12,-.05,FL+.03,FL+.16,ALU,'metal');bx(f,u,v,-.12,-.05,dt-.09,dt,ALU,'metal')
    bx(f,d0,d1,-.12,-.03,dt,dt+.08,ALU,'metal');bx(f,d0+.06,d1-.06,-.12,-.03,z1-.06,z1,ALU,'metal')
    for u,v in ((d0,d0+.06),(d1-.06,d1)):bx(f,u,v,-.12,-.02,dt+.08,z1,ALU,'metal')
    for s in (-1,1):
        bx(f,c+s*.14-.02,c+s*.14+.02,-.05,0,FL+.85,FL+1.35,'#d0d2d0','metal','')
        bx(f,min(c+s*.12,c+s*.76),max(c+s*.12,c+s*.76),-.1,-.075,FL+1.0,FL+1.04,'#d0d2d0','metal')
    bx(f,d0,d1,-.12,.03,FL-.02,FL+.02,'#8d9092','metal')

def front(m,lod):
    B=bays()
    for i,(a,b) in enumerate(B):
        c=(a+b)/2
        def fn(f,L):
            o=rect(L/2,5.66,FL,FL+2.66)
            if lod:
                q(f,0,L,FOOT,SOF,0,BRICK,'brick');q(f,o['x0'],o['x1'],FL+.4,o['z1'],.02,GLASS,'glass');return
            wall(f,L,FOOT,SOF+.02,lambda x,z:BRICK if x<L/2 else BRICK2,[o],0,'brick',shopwin)
        face(m,(XS,a),(XS,b),fn)
        # soffit, fascia and roof edge
        m.poly([(XS,a,SOF),(XS,b,SOF),(XFA,b,SOF),(XFA,a,SOF)][::-1],'paint',SOFF)
        m.box(XFA-.12,XFA,a,b,SOF,FT,'paint',FASC,'ldu')
        m.box(XFA-.3,XFA+.1,a,b,FT,CT-.12,'metal','#44546e','u')
        m.box(XFA-.3,XFA+.15,a,b,CT-.12,CT,'metal',NAVY,'')
        if lod:continue
        for y in (c-2.2,c+2.2):
            m.box(XS+.3,XS+.56,y-.13,y+.13,SOF-.015,SOF,'lit_glass','#e8dfc0','u')
        for y in (a+1.0,c,b-1.0):
            pipe(m,(XFA+.1,y,FT+.1),(XFA+.3,y,FT+.08),.018,IRON)
            m.box(XFA+.25,XFA+.37,y-.05,y+.05,FT+.02,FT+.1,'metal',IRON,'')
    # strip lights seen high up inside the shops
    if not lod:
        for a,b in B:
            c=(a+b)/2
            for s_ in (-1,1):
                for k,(dy,z) in enumerate(((1.35,2.48),(1.9,2.3),(2.4,2.12))):
                    m.box(XS-.088,XS-.084,c+s_*dy-.3+k*.04,c+s_*dy+.3-k*.04,FL+z,FL+z+.035,'lit_glass','#d9cfa8','l')
    # walk and kerb
    m.box(XS-.1,26.15,YS+.03,YN-.03,FOOT,FL,'concrete',CONC,'dl')
    if not lod:
        for y in range(-17,19,3):m.box(XS-.05,26.14,y,y+.02,FL,FL+.004,'concrete','#85827b','d')
        for (a,b) in B:pipe(m,(XFA-.55,a+.1,SOF-.1),(XFA-.55,a+.1,SOF),.04,ALU)

def board(m,text,cy,lod,w=5.4,z0=FL+3.08,z1=FL+3.82,cap=.34,color=INK):
    m.box(XFA,XFA+.04,cy-w/2-.05,cy+w/2+.05,z0-.05,z1+.05,'paint',IRON,'l')
    m.box(XFA,XFA+.06,cy-w/2,cy+w/2,z0,z1,'paint',BOARD,'l')
    h=min(cap,(w-.4)/width(text,1))
    sign(m,text,XFA+.06,cy,(z0+z1)/2-h*.42,h,math.pi/2,.012,'paint',color,lod=lod)

def signs(m,lod):
    B=bays();c=[(a+b)/2 for a,b in B]
    board(m,"Athena's Pizza",c[0],lod,color='#7a1f1c',cap=.42)
    board(m,'Hampshire Bicycle Exchange',c[1],lod)
    # "new & used" reversed out of a black block, then BICYCLES
    y=c[2];z0,z1=FL+3.08,FL+3.82
    m.box(XFA,XFA+.04,y-2.75,y+2.75,z0-.05,z1+.05,'paint',IRON,'l')
    m.box(XFA,XFA+.06,y-2.7,y+2.7,z0,z1,'paint',BOARD,'l')
    m.box(XFA+.05,XFA+.065,y-2.55,y-.45,z0+.12,z1-.12,'paint',INK,'l')
    sign(m,'new & used',XFA+.065,y-1.5,FL+3.36,.2,math.pi/2,.01,'paint',BOARD,lod=lod)
    h=min(.42,2.8/width('BICYCLES',1))
    sign(m,'BICYCLES',XFA+.06,y+1.08,FL+3.45-h/2,h,math.pi/2,.012,'paint',INK,lod=lod)
    board(m,'ARMY NATIONAL GUARD',c[3],lod,color='#232a1c')

# ------------------------------------------------------------ things on the walk
def ring(m,c,u,v,r,t,color,n=12):
    """Tyre as a flat four-sided torus in the plane of the unit vectors u, v."""
    nrm=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
    def P(a,rr,d):return tuple(c[k]+(u[k]*math.cos(a)+v[k]*math.sin(a))*rr+nrm[k]*d for k in range(3))
    for i in range(n):
        a,b=2*math.pi*i/n,2*math.pi*(i+1)/n
        for s in (1,-1):
            p=[P(a,r,s*t/2),P(b,r,s*t/2),P(b,r-t,s*t/2),P(a,r-t,s*t/2)]
            m.poly(p if s<0 else p[::-1],'paint',color)
        m.poly([P(a,r,-t/2),P(b,r,-t/2),P(b,r,t/2),P(a,r,t/2)],'paint',color)

def bike(m,o,u,v,color):
    """o: point under the middle of the bike; u: forward, v: up (unit vectors)."""
    def P(a,h):return tuple(o[k]+u[k]*a+v[k]*h for k in range(3))
    for a in (-.53,.53):ring(m,P(a,.34),u,v,.34,.05,'#17181a')
    rear,front_,bb,seat,head,low=P(-.53,.34),P(.53,.34),P(-.08,.3),P(-.24,.82),P(.32,.82),P(.37,.68)
    for a,b in ((rear,bb),(bb,seat),(seat,rear),(seat,head),(bb,low),(low,front_),(head,low)):m.tube(a,b,.022,n=4,slot='paint',color=color,caps=False)
    pipe(m,head,P(.28,.98),.014,ALU,4);pipe(m,seat,P(-.27,.92),.014,ALU,4)
    for a,h,l in ((.28,.99,.09),(-.28,.93,.11)):m.tube(P(a-l,h),P(a+l,h),.028,n=4,slot='paint',color=IRON)
    pipe(m,P(-.14,.3),P(-.02,.3),.075,IRON,6)

def outside(m,lod):
    if lod:return
    B=bays();up=(0,0,1)
    # bicycles hung nose up on the brick beside the windows
    for i,side,col in ((1,1,'#c9cbc8'),(2,0,'#b5302b'),(2,1,'#2f96a6')):
        a,b=B[i];y=b-.01 if side else a+.01
        bike(m,(XS+.09,y,FL+1.86),up,(0,-1 if side else 1,0),col)
    cols=('#2453a0','#1f3f7c','#202326','#8a8f93','#d8b21d','#24262a','#35685a','#3a3d42','#722f70','#22262b','#2f8c46','#d5387a')
    spots=[B[1][1]-.55-k*.62 for k in range(4)]+[B[2][0]+.55+k*.82 for k in range(8)]
    for k,(y,col) in enumerate(zip(spots,cols)):
        an=math.radians(55 if k%3 else 60)
        bike(m,(25.3+.08*(k%2),y,FL),(math.cos(an),math.sin(an),0),up,col)
    # A-board, bucket, post, planter and rack
    y=(B[1][0]+B[1][1])/2-1.5
    for x0,x1 in ((25.0,24.82),(24.55,24.73)):
        m.poly([(x0,y-.36,FL),(x0,y+.36,FL),(x1,y+.36,FL+1.1),(x1,y-.36,FL+1.1)] if x0>x1 else [(x0,y+.36,FL),(x0,y-.36,FL),(x1,y-.36,FL+1.1),(x1,y+.36,FL+1.1)],'wood','#1f2321')
    for t,z,col in (('HBE',FL+.86,'#d98a93'),('BIKES',FL+.66,'#cfd4d6'),('OPEN',FL+.48,'#cfd4d6')):
        sign(m,t,25.006-(z-FL)*.163,y,z,.11,math.pi/2,.004,'paint',col)
    m.lathe([(.14,FL),(.17,FL+.36),(.19,FL+.37),(.02,FL+.37)],n=8,center=(24.9,y-.75),slot='paint',color='#c65a20')
    yc=(B[1][0]+B[1][1])/2+1.15
    m.lathe([(.19,FL),(.26,FL+.36),(.29,FL+.4),(.02,FL+.4)],n=10,center=(24.1,yc),slot='stone',color='#8a5a40')
    for k in range(7):                                     # leaves and flower heads
        a=k*.9;r=.15 if k else 0;z=FL+.4+(.12 if not k else .02*(k%3))
        px,py=24.1+r*math.cos(a),yc+r*math.sin(a)
        m.lathe([(.02,z),(.085,z+.07),(.02,z+.15)],n=6,center=(px,py),slot='paint',color='#4f6b38' if k%2 else '#d77f93')
    for k in range(4):
        y=PY[1]-.35+k*.23
        for x in (25.0,25.5):pipe(m,(x,y,FL),(x,y,FL+.75),.018,IRON,4)
        pipe(m,(25.0,y,FL+.75),(25.5,y,FL+.75),.018,IRON,4)
    for x in (25.0,25.5):pipe(m,(x,PY[1]-.35,FL+.12),(x,PY[1]+.34,FL+.12),.018,IRON,4)
    # banner in the bike shop window, a menu card for the pizza, posters for the guard, a bench by the pizza door
    cy=(B[1][0]+B[1][1])/2
    m.box(XS-.06,XS-.04,cy+1.15,cy+2.55,FL+1.85,FL+2.4,'paint','#8d2a25','l')
    sign(m,'SALE',XS-.04,cy+1.85,FL+1.97,.3,math.pi/2,.006,'paint','#f1e3c8')
    cy=(B[0][0]+B[0][1])/2
    m.box(XS-.06,XS-.04,cy-2.4,cy-1.4,FL+1.3,FL+1.95,'paint','#e8e2cf','l')
    for t,z,h in (('PIZZA',1.72,.16),('GRINDERS',1.52,.11),('SALADS',1.36,.11)):sign(m,t,XS-.04,cy-1.9,FL+z,h,math.pi/2,.006,'paint','#7a1f1c')
    y=cy+2.2
    m.box(24.05,24.45,y-.7,y+.7,FL+.42,FL+.48,'wood','#7a5b3c','')
    for k in range(3):m.box(24.0,24.05,y-.7,y+.7,FL+.6+k*.14,FL+.7+k*.14,'wood','#7a5b3c','')
    for dy in (-.6,.6):
        m.box(24.02,24.08,y+dy-.03,y+dy+.03,FL,FL+1.0,'metal',IRON,'d');m.box(24.38,24.44,y+dy-.03,y+dy+.03,FL,FL+.42,'metal',IRON,'d')
    m.lathe([(.25,FL),(.27,FL+.85),(.3,FL+.9),(.18,FL+1.0),(.02,FL+1.0)],n=10,center=(24.3,cy-2.9),slot='metal',color='#3d4a40')
    cy=(B[3][0]+B[3][1])/2
    for dy,col in ((-1.9,'#3f4a2c'),(1.9,'#8c7b52')):
        m.box(XS-.06,XS-.04,cy+dy-.45,cy+dy+.45,FL+1.0,FL+2.25,'paint',col,'l')
    sign(m,'CAREER',XS-.04,cy-1.9,FL+1.8,.15,math.pi/2,.006,'paint','#efe6c4')
    sign(m,'CENTER',XS-.04,cy-1.9,FL+1.55,.15,math.pi/2,.006,'paint','#efe6c4')
    pipe(m,(25.9,cy+2.6,FL),(25.9,cy+2.6,FL+1.55),.035,ALU,6)
    m.box(25.88,25.92,cy+2.38,cy+2.82,FL+1.55,FL+2.1,'paint','#2a5ca0','')
    sign(m,'PARKING',25.92,cy+2.6,FL+1.7,.075,math.pi/2,.004,'paint',BOARD)

# ------------------------------------------------------------ the other walls (invented)
def opening(f,o,lod_=0):
    x0,x1,z0,z1,k=o['x0'],o['x1'],o['z0'],o['z1'],o.get('kind','win')
    if k in ('door','roll'):
        col=o.get('leaf',DOOR)
        reveals(f,o,.12,MORT,'brick',col,'metal')
        for a,b in ((x0,x0+.06),(x1-.06,x1)):bx(f,a,b,-.12,.02,z0,z1,IRON,'metal')
        bx(f,x0+.06,x1-.06,-.12,.02,z1-.06,z1,IRON,'metal');bx(f,x0-.12,x1+.12,0,.04,z1,z1+.2,CAP,'concrete')
        if k=='door':
            bx(f,x1-.24,x1-.13,-.12,-.07,z0+1.0,z0+1.07,ALU,'metal');bx(f,x0+.1,x1-.1,-.12,-.105,z0+.02,z0+.28,ALU,'metal')
            bx(f,x0-.2,x1+.2,0,.6,FOOT,z0,CONC,'concrete')
            bx(f,(x0+x1)/2-.1,(x0+x1)/2+.1,0,.14,z1+.3,z1+.46,IRON,'metal');bx(f,(x0+x1)/2-.07,(x0+x1)/2+.07,.14,.17,z1+.32,z1+.43,'#d8d2b4','glass')
        else:
            z=z0+.3
            while z<z1-.1:bx(f,x0+.06,x1-.06,-.12,-.1,z,z+.02,'#8d8a82','metal');z+=.3
            for a in (x0+.2,x1-.45):bx(f,a,a+.25,0,.18,z0-.3,z0-.02,IRON,'metal')
            bx(f,x0-.1,x1+.1,0,.12,z0-.02,z0+.03,'#8d9092','metal')
        return
    reveals(f,o,.14,MORT,'brick',GLASS)
    for a,b in ((x0,x0+.06),(x1-.06,x1)):bx(f,a,b,-.13,-.08,z0,z1,ALU,'metal')
    for a,b in ((z0,z0+.06),(z1-.06,z1)):bx(f,x0+.06,x1-.06,-.13,-.08,a,b,ALU,'metal')
    n=max(2,round((x1-x0)/.75))
    for i in range(1,n):x=x0+(x1-x0)*i/n;q(f,x-.022,x+.022,z0+.06,z1-.06,-.09,ALU,'metal')
    bx(f,x0-.08,x1+.08,0,.08,z0-.1,z0,CAP,'stone');bx(f,x0-.08,x1+.08,0,.02,z1,z1+.2,BRICK2,'brick')

def side(m,p0,p1,top,ops,lod,extra=None,tone=BRICK,base=True):
    def fn(f,L):
        wall(f,L,FOOT,top,lambda x,z:BRICK3 if int((x+1.3)//6.2)%3==1 else tone,ops,lod,'brick',opening)
        if lod:return
        if base:
            gaps=sorted((o['x0']-.2,o['x1']+.2) for o in ops if o.get('kind') in ('door','roll'));prev=0
            for a,b in gaps+[(L,L)]:
                if a>prev:bx(f,prev,a,0,.035,FOOT,.62,'#8a8278','concrete')
                prev=max(prev,b)
        if extra:extra(f,L)
    face(m,p0,p1,fn)

def spout(f,x,top):
    f.box(x-.12,x+.12,-.2,0,top-.35,top-.1,'metal',IRON,'b')
    f.tube((x,-.09,-.3),(x,-.09,top-.33),.05,n=6,slot='metal',color='#8f9496',caps=False)

def meters(f,x,z0):
    for k in range(3):
        a=x+k*.42;bx(f,a,a+.3,0,.14,z0+1.0,z0+1.45,'#8b9094','metal');q(f,a+.08,a+.22,z0+1.22,z0+1.37,.145,GLASS,'glass')
        f.tube((a+.15,-.07,z0-.1),(a+.15,-.07,z0+1.0),.03,n=5,slot='metal',color=ALU,caps=False)

def cond(f,x,z0):
    bx(f,x,x+.95,.12,.75,z0,z0+.75,UNIT,'metal_panel','')
    for i in range(5):bx(f,x+.1,x+.85,.75,.76,z0+.12+i*.11,z0+.16+i*.11,'#63686b','metal')
    f.tube((x+.95,-.1,z0+.4),(x+.95,-.1,z0+2.2),.025,n=4,slot='metal',color=IRON,caps=False)

def walls(m,lod):
    w_=-27.27
    d=lambda x,z0,**k:dict(rect(x,1.0,z0,z0+2.1),kind='door',**k)
    w=lambda x,z0=1.45,ww=1.8,h=1.35:rect(x,ww,z0,z0+h)
    top=E+.05
    # east hall south: toward the pharmacy lot
    def s1(f,L):spout(f,.3,E);spout(f,L-1.5,E);meters(f,1.1,.15)
    side(m,(4.96,YS),(XS-.25,YS),top,[w(5.0),w(8.2),d(11.6,.45),w(14.8),w(17.6,1.45,1.2)],lod,s1)
    def s0(f,L):cond(f,.6,.25)
    side(m,(4.96,-14.66),(4.96,YS),top,[w(2.6,1.45,1.4)],lod,s0)
    # east hall north
    def n1(f,L):spout(f,.3,E);spout(f,L-.35,E);cond(f,L-3.4,.3)
    side(m,(XS-.25,YN),(5.14,YN),top,[w(2.6),d(6.0,.55),w(9.4),w(12.6,1.45,1.2),d(15.4,.3)],lod,n1)
    side(m,(5.14,YN),(5.14,14.3),top,[],lod)
    # taller hall: north, west, south and the strip above the east roof
    def nw(f,L):
        for x in (.3,11.5,23.6,L-.3):spout(f,x,5.8)
        meters(f,17.0,-.3)
    side(m,(5.14,14.3),(-27.27,14.3),5.8,[w(3.2,1.7,2.2,1.5),w(8.0,1.7,2.2,1.5),d(13.6,.15),w(20.0,1.7,2.2,1.5),w(26.0,1.7,2.2,1.5),d(29.8,-.3)],lod,nw)
    def ww(f,L):
        spout(f,.3,5.8);spout(f,L-.3,5.8);cond(f,13.2,-.25);cond(f,14.7,-.25)
    side(m,(-27.25,5.12),(-27.27,-14.66),5.82,[d(2.2,-.25),dict(rect(7.2,3.0,.55,3.55),kind='roll'),d(11.6,-.25),w(17.6,1.6,1.6,1.1)],lod,ww)
    def ss(f,L):
        for x in (.3,10.8,21.3,L-.3):spout(f,x,5.86)
    side(m,(-27.27,-14.66),(4.96,-14.66),5.86,[w(3.0),w(7.6),d(12.2,-.05),w(16.6),w(21.2),w(25.8),d(29.4,.22)],lod,ss)
    def upper(f,L):
        q(f,0,L,E,5.8,0,BRICK2,'brick')
    face(m,(XM,-14.66),(XM,14.3),upper)
    # the hall's west wall above the annex roof
    face(m,(w_,14.3),(w_,5.12),lambda f,L:q(f,0,L,4.55,5.8,0,BRICK,'brick'))
    # north-west annex
    def a0(f,L):spout(f,.3,4.6)
    side(m,(-27.27,14.3),(-30.63,14.3),4.62,[w(1.7,1.4,1.2,1.2)],lod,a0)
    side(m,(-30.63,14.3),(-30.63,5.12),4.62,[w(1.8,1.4,1.2,1.2),d(5.0,-.3),w(7.5,1.4,1.0,1.2)],lod)
    side(m,(-30.63,5.12),(-27.25,5.12),4.62,[d(1.7,-.25)],lod)

def edges(m,lod):
    if lod:return
    coping(m,(4.96,YS),(XS-.25,YS),E+.08);coping(m,(4.96,-14.66),(4.96,YS),E+.08)
    coping(m,(XS-.25,YN),(5.14,YN),E+.08);coping(m,(5.14,YN),(5.14,14.3),E+.08)
    coping(m,(5.14,14.3),(-27.27,14.3),5.8);coping(m,(-27.27,-14.66),(4.96,-14.66),5.86)
    coping(m,(-27.27,-1.0),(-27.27,-14.66),6.0,5.86);coping(m,(-27.27,5.12),(-27.27,-1.0),5.91,6.0)
    coping(m,(-27.27,14.3),(-27.27,5.12),5.8,5.91)
    coping(m,(XM,-14.66),(XM,-1.0),5.86,6.0);coping(m,(XM,-1.0),(XM,14.3),6.0,5.8)
    coping(m,(-27.27,14.3),(-30.63,14.3),4.6);coping(m,(-30.63,14.3),(-30.63,5.12),4.6);coping(m,(-30.63,5.12),(-27.27,5.12),4.6)

def draw(m,b,lod,pieces):
    roofs(m,lod);edges(m,lod);units(m,lod);piers(m,lod);front(m,lod);signs(m,lod);outside(m,lod);walls(m,lod)
draw.angle=-5.1
build=turned(draw)
