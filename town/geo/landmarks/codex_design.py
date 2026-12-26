"""UMass Design Building.
MEASURED record perimeter and USGS Western MA B24 roof profiles registered to the courtyard.
FOUND https://www.lwa-architects.com/project/integrated-design-building/
copper-coloured anodized panels, vertical slots, glazed west ends, court skylight.
INFERRED panel pitch and west entrance setback. MADE UP south bays and service details.
"""
import math
from mesh import Mesh

NAME='codex_design'
IDS=['ma-115723_904678']
DETAIL=True
COPPER='#a07562'
FOLD='#815648'
SEAM='#694836'
GLASS='#3a5058'
FRAME='#352e2c'
CAP='#e3e1d9'
STONE='#b4a699'


def plane(f,a,b,z,t,y,c,slot='metal_panel'):
    f.poly([(a,y,z),(b,y,z),(b,y,t),(a,y,t)],slot,c)


def beam(f,a,b,z,t,y,c=FRAME):
    f.box(a,b,y,y+.072,z,t,'metal_panel',c,skip='b')


def screen(f,L,z,h,n,lod,y=0,brace=False):
    # Storey-high curtain wall with a recessed spandrel
    plane(f,0,L,z,h,y+.08,GLASS,'glass')
    beam(f,0,L,h-.57,h,y,FOLD)
    if lod:
        return
    for k in range(n+1):
        x=.055+k*(L-.11)/n
        beam(f,x-.046,x+.046,z,h-.57,y+.004)
    for t in (z+.18,h-1.42):
        beam(f,0,L,t,t+.068,y-.014)
    if brace:
        for a,b in ((.2,L*.5),(L-.2,L*.5)):
            f.tube((a,y-.09,z+.12),(b,y-.09,h-.56),.126,n=6,slot='metal',color='#5f544b')


def folded(f,L,rows,n,lod,shift):
    # Narrow standing joints, staggered vertical lights. Indices count half panels.
    step=L/n
    for j,(z,t) in enumerate(zip(rows,rows[1:])):
        xs=[]
        for k in range(n):
            if shift==9 and k<2:
                continue
            u=(k+.5+(.16,-.12,.06,-.17,.12)[(k+2*j+shift)%5])*step
            w=1.1 if (k+j)%6 else 1.52
            xs.append((u-w/2,u+w/2))
        if lod:
            plane(f,0,L,z,t,0,COPPER)
            for a,b in xs:
                plane(f,a,b,z+.21,t-.6,-.04,GLASS,'glass')
            continue
        plane(f,0,L,z,z+.18,0,FOLD)
        plane(f,0,L,t-.56,t,0,COPPER)
        start=0
        for a,b in xs+[(L,L)]:
            plane(f,start,a,z+.18,t-.56,0,COPPER)
            count=max(1,round((a-start)/.62))
            for k in range(1,count):
                u=start+k*(a-start)/count
                plane(f,u,u+.024,z+.18,t-.56,-.014,SEAM)
            if b==L:
                break
            low,high=z+.18,t-.56
            plane(f,a,b,low,high,.205,GLASS,'glass')
            for x in (a,b):
                pts=[(x,0,low),(x,.21,low),(x,.21,high),(x,0,high)]
                f.poly(pts if x==a else pts[::-1],'metal_panel',FOLD)
            for v in (low,high):
                pts=[(a,0,v),(b,0,v),(b,.21,v),(a,.21,v)]
                f.poly(pts if v==low else pts[::-1],'metal_panel',FOLD)
            beam(f,a+.066 if DETAIL and z<4 else a,b-.066 if DETAIL and z<4 else b,low+1.09,low+1.16,.126)
            if DETAIL and z<4:
                for x in (a,b-.063):
                    beam(f,x,x+.063,low,high,.115)
                beam(f,a-.04,b+.04,low-.09,low,-.11,FOLD)
                beam(f,a+.066,b-.066,high-.085,high,.105)
            start=b


def entrance(f,L,z,h,lod,y):
    mid=L/2
    screen(f,L,z,h,6,lod,y)
    if lod:
        return
    for s in (-1,1):
        a=mid-1.04 if s<0 else mid
        for u in (a,a+.966):
            beam(f,u,u+.074,z,z+2.12,y-.1)
        beam(f,a+.074,a+.966,z,z+.2,y-.1)
        beam(f,a+.074,a+.966,z+2,z+2.12,y-.1)
        if DETAIL:
            c=mid+s*.17
            beam(f,a+.074,a+.966,z+.89,z+.98,y-.082)
            beam(f,a+.14,a+.43,z+1.89,z+2,y-.18)
            for v in (.82,1.36):
                f.tube((c,y-.22,z+v),(c,y+.06,z+v),.02,n=8,slot='metal',color=CAP)
            f.tube((c,y-.22,z+.73),(c,y-.22,z+1.46),.023,n=8,slot='metal',color=CAP)
    if DETAIL:
        f.box(mid-1.18,mid+1.18,y-.34,y+.1,z-.05,z,'metal',CAP)
        beam(f,mid+1.15,mid+1.32,z+1,z+1.31,y-.11)
        beam(f,mid+1.19,mid+1.28,z+1.19,z+1.26,y-.13,CAP)


def build(b,lod,m,pieces):
    R=b['ring']
    def U(p):
        return .95534*p[0]+.29552*p[1]
    def height(p):
        return max(14.5,16.76-.126*U(p))
    # Split the rising plane from the flat south return
    def cut(a,b):
        k=(17.9365-U(a))/(U(b)-U(a))
        return tuple(x+(y-x)*k for x,y in zip(a,b))
    # Extend the interior crease across the north bar to the parapet.
    a=cut(R[2],R[3])
    c=cut(R[9],R[10])
    m.poly([(x,y,16.76-.126*U((x,y))) for x,y in [*R[:3],a,c,R[10]]],'roof_membrane',CAP)
    m.poly([(x,y,14.5) for x,y in [a,R[3],*R[4:10],c]],'roof_membrane',CAP)
    def edge(p,q):
        return math.dist(p,q),math.atan2(q[1]-p[1],q[0]-p[0])
    for i,p in enumerate(R):
        q=R[(i+1)%len(R)]
        L,angle=edge(p,q)
        f=Mesh()
        if i in (0,10):
            screen(f,L,0,4.85,round(L/1.43),lod,1.62)
            plane(f,0,L,-1.2,0,1.62,STONE,'concrete')
            f.box(0,L,0,1.59,4.69,4.85,'wood','#b08a60',skip='u')
            if i==10:
                folded(f,L,[4.85,9.75,14.65,19.54],11,lod,i)
            else:
                for z,t in [(4.85,9.75),(9.75,14.65),(14.65,17.87)]:
                    screen(f,L,z,t,12,lod)
        if i in (1,2,3,4):
            top=(16.96 if i==1 else 14.4)
            if i==1:
                screen(f,L,9.96,13.7,7,lod)
                screen(f,L,13.7,top,7,lod)
            elif i==2:
                screen(f,L,9.96,top,16,lod)
            else:
                folded(f,L,[9.96,top],max(2,round(L/3.15)),lod,i)
        if i==5:
            plane(f,0,L,-1.2,2.4,0,STONE,'concrete')
            for j in range(3):
                screen(f,L,2.4+j*4,6.4+j*4,13,lod,.18,j>0)
            for x in (0,L-.34):
                f.box(x,x+.34,-.028,.32,2.39,14.42,'metal_panel',COPPER,skip='l' if x==0 else 'r')
            top=14.4
        if i==6:
            plane(f,0,L,-1.2,1.65,0,STONE,'concrete')
            folded(f,L,[1.65,5.85,10.1,14.4],15,lod,i)
            top=14.4
        if i==7:
            plane(f,0,L,-1.2,1.58,2.28,STONE,'concrete')
            plane(f,0,L-8,1.58,5.85,2.28,COPPER)
            door=Mesh()
            entrance(door,8,1.58,5.85,lod,2.28)
            f.add(door,(L-8,0,0))
            f.box(0,L,0,2.24,5.66,5.85,'wood','#b88e60',skip='u')
            folded(f,L,[5.85,10.1,14.4],10,lod,i)
            top=14.4
        if i==8:
            plane(f,0,L,-1.2,14.4,0,COPPER)
            top=14.4
        if i==9:
            plane(f,0,L,-1.2,1.65,0,STONE,'concrete')
            folded(f,L,[1.65,5.85,10.1,14.4],18,lod,i)
            top=14.4
        if i in (0,10):
            top=17.87 if i==0 else 19.54
        if i in (4,5,6,7,8):
            plane(f,0,L,top,14.5,-.01,FOLD)
        elif i==9:
            k=math.dist(p,c)
            plane(f,0,k,top,14.5,0,FOLD)
            f.poly([(k,0,top),(L,0,top),(L,0,height(q)),(k,0,14.5)],'metal_panel',COPPER)
        else:
            f.poly([(0,0,top),(L,0,top),(L,0,height(q)),(0,0,height(p))],'metal_panel',COPPER)
        m.add(f,(*p,0),angle)
    # Recessed west lobby below a glazed bridge to the studios
    p,q=(-20.3,-15.65),(-14.7,-22.51)
    L,angle=edge(p,q)
    f=Mesh()
    entrance(f,L,.08,4.85,lod,0)
    screen(f,L,4.85,9.94,6,lod)
    m.add(f,(*p,0),angle)
    court=[p,q,R[4],R[3],R[2],R[1]]
    m.poly([(x,y,9.96) for x,y in court],'roof_membrane','#858078')
    m.box(-9,-5,3,6,17.1,19.35,'metal_panel','#c1bab1')
    m.box(-9.14,-4.86,2.9,6.1,19.35,19.5,'metal',CAP)
    for x,y in [(16,16),(-27,5),(25,-7),(-8,-28)]:
        z=height((x,y)) if y>0 else 14.5
        m.tube((x,y,z-.3),(x,y,z+.74),.19,n=8,slot='metal',color='#999b9a')
    # Studio link and the roof garden above the glazed commons
    link=Mesh()
    screen(link,L,9.94,14.15,6,lod)
    m.add(link,(*p,0),angle)
    dx,dy=-math.sin(angle),math.cos(angle)
    A,B=[(x+dx*2.1,y+dy*2.1) for x,y in (p,q)]
    m.poly([(x,y,14.17) for x,y in (p,q,B,A)],'roof_membrane',CAP)
    P=(p[0]-.02,p[1]+.024)
    Q=(q[0]+.02,q[1]-.024)
    for r,s in ((A,P),(Q,B),(B,A)):
        m.poly([(*r,9.96),(*s,9.96),(*s,14.17),(*r,14.17)],'glass',GLASS)
    # Long triangular roof light with dark edges
    light=Mesh()
    for side in (-1,1):
        x=1.4*side
        pts=[(x,0,0),(0,0,1.38),(0,9,1.38),(x,9,0)]
        light.poly(pts[:: -side],'glass','#657780')
        light.poly([(x,0,0),(0,0,0),(0,0,1.38)][:: -side],'glass',GLASS)
        light.poly([(x,9,0),(0,9,1.38),(0,9,0)][:: -side],'glass',GLASS)
        if not lod:
            for y in range(10):
                light.tube((x,y,0),(0,y,1.38),.058,n=6,slot='metal',color=FRAME)
    light.box(-1.5,1.5,-.1,9.1,-.17,0,'metal_panel',FRAME)
    m.add(light,(4,-7,10.12),1.86)
    # Glazed returns close the inset base at the west and east soffits.
    for r,s,h in [(R[10],(-31.17,11.0),4.77),
                  ((-31.17,11.0),(-31.62,12.59),4.77),
                  ((-21.38,-14.3),p,4.8),
                  (R[0],(-21.38,-14.3),4.8),
                  (q,R[5],9.96),
                  (R[7],(29.74,-8.64),5.83),
                  ((18,21),R[8],5.83)]:
        m.poly([(*r,-1),(*s,-1),(*s,h),(*r,h)],'metal_panel',FOLD)
    if DETAIL and not lod:
        # Threshold, recessed reader, intercom and jamb lights
        f=Mesh()
        center=L*.5
        f.box(0,L,-1.21,.08,-.42,.062,'concrete',STONE)
        for x in (center-1.33,center+1.33):
            beam(f,x-.105,x+.105,.08,4.28,-.107)
            beam(f,x-.072,x+.072,2.36,3.25,-.15,'#eadfc8')
        for x in (center-.51,center+.51):
            beam(f,x-.39,x+.39,2.13,2.25,-.094,FOLD)
        f.box(center-1.7,center-1.43,-.13,.08,1,1.51,'metal_panel',FRAME)
        for j in range(6):
            beam(f,center-1.66,center-1.47,1.04+.04*j,1.06+.04*j,-.153,CAP)
        m.add(f,(*p,0),angle)
        # West end bike hoops on individual mounting plates
        f=Mesh()
        for j in range(6):
            x=6.2+j*1.06
            for y in (-.98,-1.67):
                f.box(x-.1,x+.1,y-.12,y+.12,-.14,.06,'metal',FRAME)
                f.tube((x,y,.06),(x,y,.77),.034,n=8,slot='metal',color=FRAME)
            for k in range(8):
                def hoop(v):
                    return (x,-1.325+.345*math.cos(v),.77+.345*math.sin(v))
                f.tube(hoop(k*math.pi/8),hoop((k+1)*math.pi/8),.034,n=8,slot='metal',color=FRAME,caps=False)
        for x in (1.2,4.9,8.8,12.4):
            beam(f,x-.22,x+.22,2.13,2.26,-.14)
            beam(f,x-.16,x+.16,2.06,2.13,-.12,'#e7d2a6')
        m.add(f,(*R[5],0),edge(R[5],R[6])[1])
        for j in range(10):
            x,y=R[10]
            a=edge(R[10],R[0])[1]
            def at(d,z):
                return (x+d*math.cos(a)-.82*math.sin(a),y+d*math.sin(a)+.82*math.cos(a),z)
            m.tube(at(1.65+j*3,4.65),at(1.65+j*3,4.69),.18,n=10,slot='lit_glass',color='#f4deb4')
        # Raised east threshold and the concrete return beneath the overhang.
        f=Mesh()
        width,yaw=edge(R[7],R[8])
        f.box(width-8,width,.19,2.31,-1,1.57,'concrete',STONE)
        for j in range(3):
            f.box(width-6,width-2,-.14-.32*j,.18-.32*j,-1,1.42-.15*j,'concrete',STONE)
        for x in (width-5.91,width-2.09):
            for y,z in ((-.73,2.08),(.49,2.5),(1.68,2.5)):
                f.tube((x,y,z-1.04),(x,y,z),.035,n=8,slot='metal',color=FRAME)
            f.tube((x,-.73,2.08),(x,.49,2.5),.039,n=8,slot='metal',color=FRAME)
            f.tube((x,.49,2.5),(x,1.68,2.5),.039,n=8,slot='metal',color=FRAME)
        m.add(f,(*R[7],0),yaw)
