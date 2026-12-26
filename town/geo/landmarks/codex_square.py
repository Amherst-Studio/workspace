"""North Square, Mill District, eastern group.
MEASURED Western MA B24 ridge profiles, stepped southern end and mechanical link.
FOUND https://themilldistrictna.com/wp-content/uploads/2025/06/The-Mill-District-Aerial-View.jpg
paired dark gables, light shop base, red rear wing.
INFERRED entrances from canopies. MADE UP blind bays, hardware, rear servicing.
"""
import math
from mesh import Mesh
from letters import sign

NAME='codex_square'
IDS=['ma-115243_907553']
DETAIL=True
PALE,INK,RED,TRIM='#d2cfc9','#455064','#a32c19','#ecece9'
SLATE,CHARCOAL='#a8c4c4','#506e81'


def opening(f, x, w, z, h, door, detail):
    a, b, t = x-w/2, x+w/2, z+h
    dark, trim = '#34393a', '#272733'
    def box(l,r,y,Y,d,u,c=trim,slot='metal_panel'):
        f.box(l,r,y,Y,d,u,slot,c,skip='b')
    # Fold the jambs back into the opening
    for l in (a,b-.075):
        box(l,l+.075,-.045,.19,z,t)
    box(a+.075,b-.075,-.04,.19,t-.085,t)
    box(a+.075,b-.075,-.09,.19,z,z+.065,dark)
    box(a+.075,b-.075,.15,.2,z+.065,t-.085,'#293443','glass')
    if door:
        box(a+.075,b-.075,.12,.15,z+.065,z+.32,dark)
    if not door and w>1.4:
        box(x-.034,x+.034,.09,.15,z+.065,t-.085,dark)
        box(a+.075,b-.075,.065,.09,z+h*.48,z+h*.48+.046,dark)
    if not detail:
        return
    if not door:
        box(a-.045,b+.045,-.145,.1,z-.08,z,'#afafa8','concrete')
        return
    box(a-.14,b+.14,-.92,.1,-.23,z,'#a8a59a','concrete')
    box(a+.08,b-.19,.076,.12,z+.92,z+1.01,dark)
    box(b-.19,b-.08,.066,.15,z+.07,t-.09,dark)
    box(b-.27,b-.12,.012,.066,z+.88,z+1.09,'#818585')
    box(b-.34,b-.15,-.035,.012,z+.96,z+.99)
    box(a+.1,a+.37,.015,.145,t-.19,t-.09,dark)
    box(a+.12,a+.5,-.015,.015,t-.135,t-.11)
    box(b+.16,b+.31,-.085,0,1.19,1.42,dark)
    for i in range(4):
        box(b+.18,b+.28,-.098,-.085,1.22+.045*i,1.24+.045*i)
    box(x-.19,x+.19,-.21,0,t+.21,t+.35,dark)
    box(x-.16,x+.16,-.19,-.03,t+.17,t+.21,'#ffeac4','lit_glass')

def wall(m, p, q, height, color, ops, lod, detail, slot='metal_panel'):
    dx, dy = q[0]-p[0], q[1]-p[1]
    L = math.hypot(dx,dy)
    f = Mesh()
    def face(a,b,z,t,c,s=slot,y=0):
        if b-a>.001 and t-z>.001:
            f.poly([(a,y,z),(b,y,z),(b,y,t),(a,y,t)],s,c)
    face(0,L,-1.2,.05,'#918e87','concrete')
    if lod:
        face(0,L,.05,height,color)
        for x,w,z,h,door in ops:
            face(x-w/2,x+w/2,z,z+h,'#45565a','glass',-.03)
    else:
        cuts = sorted({.05,height,*[v for x,w,z,h,d in ops for v in (z,z+h)]})
        for low,high in zip(cuts,cuts[1:]):
            start = 0
            for x,w,z,h,door in sorted(ops):
                if z<=low and high<=z+h:
                    face(start,x-w/2,low,high,color)
                    start = x+w/2
            face(start,L,low,high,color)
        for x,w,z,h,door in ops:
            opening(f,x,w,z,h,door,detail and z<4)
    m.add(f,(*p,0),math.atan2(dy,dx))

def facade(m,p,q,n,lod,color,doors=(),height=10.35):
    length=math.dist(p,q)
    ops=[]
    for j in range(n):
        x=length*(j+.5)/n
        if j in doors:
            ops.append((x,1.08,.08,2.1,True))
        else:
            ops.append((x,1.75,.86,1.68,False))
        for z in (4.55,7.64):
            if z+1.53<height:
                ops.append((x,1.82 if j%5!=3 else 1.18,z,1.53,False))
    wall(m,p,q,height,color,ops,lod,DETAIL,'clapboard')
    f=Mesh()
    f.box(0,length,-.12,.03,height-.18,height,'paint',TRIM,skip='b')
    if not lod:
        f.box(0,length,-.07,0,3.48,3.62,'paint',TRIM,skip='b')
        for j in doors:
            x=length*(j+.5)/n
            f.box(x-1.52,x+1.52,-1.48,.01,2.67,2.89,'metal_panel',INK)
    m.add(f,(*p,0),math.atan2(q[1]-p[1],q[0]-p[0]))


def pitch(m,l,r,s,n,e,h,color,hip=0):
    mid=(l+r)/2
    a,b=(mid,s+hip,h),(mid,n-hip,h)
    A,B,C,D=(l,s,e),(r,s,e),(r,n,e),(l,n,e)
    for face in ([A,a,b,D],[a,B,C,b]):
        m.poly(face,'roof_asphalt',color)
    for u,v,w in ((A,B,a),(C,D,b)):
        m.poly([u,v,w],'roof_asphalt' if hip else 'clapboard',color if hip else PALE)


def gable(m,x,y,w,depth,color,roof,lod):
    # Local front faces south. Pitched return dies into main roof.
    l,r=x-w/2,x+w/2
    h=10.35+w*(.455 if w>6 else .415)
    a,b,c=(l,y,10.35),(r,y,10.35),(x,y,h)
    m.poly([a,b,c],'clapboard',color)
    for p,q in ((a,c),(c,b)):
        m.poly([p,q,(q[0],y+depth,q[2]),(p[0],y+depth,p[2])],'roof_asphalt',roof)
        m.poly([p,q,(q[0],y,q[2]+.19),(p[0],y,p[2]+.19)],'paint',TRIM)
    if not lod:
        m.box(x-.075,x+.075,y-.04,y,10.35,h,'paint',TRIM)


def shops(m,lod):
    # Street elevation, measured from the eastern corner looking south.
    f=Mesh()
    for a,b,n,color in [(0,10.8,3,PALE),(10.8,18,2,INK),(18,33.4,5,PALE),
                        (33.4,40.6,2,INK),(40.6,50.2,3,PALE)]:
        ops=[]
        for j in range(n):
            x=a+(j+.5)*(b-a)/n
            for z in (4.56,7.71):
                ops.append((x-a,1.98 if j!=2 else 1.18,z,1.57,False))
        wall(f,(a,0),(b,0),10.35,color,ops,lod,DETAIL,'clapboard')
        if color==INK:
            gable(f,(a+b)/2,-.18,b-a+.28,7,INK,SLATE,lod)
            for x in (a,b):
                f.box(x-.12,x+.12,-.16,-.01,3.52,10.35,'paint',TRIM)
        # Recessed shopfronts in the projecting white podium
        ops=[]
        for j in range(n):
            x=(j+.5)*(b-a)/n
            entry=(j==0 and a>0)
            if a==0:
                continue
            ops.append((x,1.12 if entry else 2.43,.08 if entry else .34,2.1 if entry else 2.5,entry))
        wall(f,(a,-.42),(b,-.42),3.55,TRIM,ops,lod,DETAIL,'paint')
        if a:
            f.box(a+.04,b-.04,-.72,-.42,3.09,3.48,'metal_panel',INK)
        if color==INK:
            f.box(a-.13,b+.13,-2.18,-.42,2.87,3.08,'metal_panel',INK)
    for x in (26.3,46.3):
        gable(f,x,-.14,5.5,5,'#697687',SLATE,lod)
    f.box(0,50.2,-.26,0,10.15,10.33,'paint',TRIM)
    f.box(0,50.2,-.53,0,3.55,3.74,'paint',TRIM)
    for x in (0,50.2):
        f.box(x-.04,x+.04,-.44,0,-1,3.55,'paint',TRIM)
    sign(f,"NORTH SQUARE",14.4,-.05,6.56,.43,lod=lod)
    # Entrance hardware and canopy returns
    if DETAIL and not lod:
        # Suspended storefront hoods, frieze and recessed pairs of side lights
        for a in (10.8,33.4):
            for x in (a+.35,a+3.6,a+6.85):
                f.tube((x,-.44,3.97),(x,-2.09,3.09),.029,n=6,slot='metal',color='#444950')
            for x in (a+.2,a+3.42,a+6.98):
                f.box(x-.07,x+.07,-.58,-.42,.05,2.87,'metal_panel',INK)
                f.box(x-.13,x+.13,-.64,-.42,-.12,.33,'concrete','#878381',skip='b')
            for x in (a+.76,a+2.83):
                f.box(x-.34,x+.34,-.46,-.42,.29,2.22,'metal_panel',INK)
                f.box(x-.26,x+.26,-.47,-.46,.38,2.12,'glass','#273642')
            for j in range(7):
                x=a+.58+j
                f.box(x-.035,x+.035,-2.14,-.45,2.81,2.87,'metal','#6b6c72')
        for x in (1,9,19,32,42,49):
            f.box(x-.07,x+.07,-.61,-.43,.2,3.54,'metal_panel','#aeafab')
            f.box(x-.12,x+.12,-.66,-.42,.14,.52,'metal','#505253')
    m.add(f,(18.6,37.1,0),math.pi)


def build(b,lod,mesh,pieces):
    m=Mesh()
    shops(m,lod)
    facade(m,(-31.6,37.1),(-31.6,16.75),5,lod,PALE,(2,))
    facade(m,(-31.6,16.75),(-2.4,16.75),8,lod,PALE,(4,))
    facade(m,(-2.4,16.75),(-2.4,-7.97),6,lod,PALE,(2,))
    facade(m,(18.6,-7.97),(18.6,37.1),11,lod,PALE,(3,9))
    head=Mesh()
    pitch(head,16.75,37.1,-18.6,31.6,10.35,15.79,SLATE)
    m.add(head,yaw=math.pi/2)
    pitch(m,-2.4,18.6,-7.97,26.5,10.35,15.79,SLATE)
    for y in (-3.4,5.7):
        side=Mesh()
        gable(side,-y,-2.6,7.45,7,PALE,SLATE,lod)
        m.add(side,yaw=-math.pi/2)
    east=Mesh()
    gable(east,3.7,-18.74,7.3,7.5,PALE,SLATE,lod)
    m.add(east,yaw=math.pi/2)
    gable(m,-21.5,16.6,7.3,7.5,PALE,SLATE,lod)
    m.box(-12.79,8.29,-47.01,-46.9,7.95,10.35,"clapboard",RED)
    m.box(-2.38,18.58,-7.97,-7.8,7.48,10.35,"clapboard",PALE)
    m.box(-2.37,8.3,-15.1,-15,-.99,10.35,"clapboard",RED)
    # Low mechanical bridge and screened bank
    m.box(-2.39,10,-17,-7.97,-1,10.83,'metal_panel',TRIM)
    m.box(10,18.4,-17,-7.97,-1,7.48,'metal_panel',PALE,skip='l')
    for j in range(3):
        y=(-16.4,-13.9,-10.95)[j]
        m.box(10.25 if j==2 else 12.1,17.4,y,y+(2.7 if j==2 else 1.52),7.48,9.4,'metal_panel','#888e8d')
        if not lod:
            for x in (12,14,16):
                m.tube((x,y+.6,9.4),(x,y+.6,9.48),.43,n=10,slot='metal',color=INK)
    for x,y,w,h in [(-1.2,-14,3.3,2.6),(2.2,-15.8,3.8,6.35),(6.1,-12,1.18,3.84)]:
        m.box(x,x+w,y,y+h,10.83,13.11,'metal_panel','#999a96')
    m.box(7.6,9.95,-16.8,-8.08,10.83,11.87,"metal_panel",TRIM)
    m.box(-2.38,-1.7,-16.8,-8.08,10.83,11.84,"metal_panel",TRIM)
    # Red wing and lower hipped end
    for p,q,n,ds in [((-12.8,-15),(-12.8,-47),8,(3,)),((8.3,-47),(8.3,-17),8,(1,)),
                     ((-2.4,-15),(-12.8,-15),3,())]:
        facade(m,p,q,n,lod,RED,ds)
    pitch(m,-12.8,8.3,-48,-15,10.51,15.77,CHARCOAL,10.4)
    for side in (-1,1):
        f=Mesh()
        for y in ((-25.7,-38.8) if side<0 else (-24.6,-35.6)):
            gable(f,side*y,-(8.45 if side>0 else 12.95),7.5,7.8,RED,CHARCOAL,lod)
        m.add(f,yaw=side*math.pi/2)
    facade(m,(-12.8,-47),(-12.8,-55.6),2,lod,RED,(),7.95)
    facade(m,(8.3,-55.6),(8.3,-47),2,lod,RED,(),7.95)
    facade(m,(-12.8,-55.6),(8.3,-55.6),6,lod,RED,(3,),7.95)
    end=Mesh()
    pitch(end,-55.6,-40,-8.3,12.8,7.95,11.44,CHARCOAL,7)
    m.add(end,yaw=math.pi/2)
    for x,y in [(-28,26),(-15,21),(-2,22),(9,30)]:
        z=15.7-abs(y-26.5)*.5
        m.box(x-1,x+1,y-.8,y+.8,z-.55,z+.84,'metal_panel',TRIM)
        for dx in (-.52,.52):
            m.tube((x+dx,y,z+.84),(x+dx,y,z+1.4),.21,n=8,slot='metal',color=PALE)
    m.box(18.6,21.4,25,37,-1,4.18,"metal_panel",TRIM,skip="l")
    m.box(18.61,20.85,29.1,36.9,4.18,10.22,"clapboard",PALE,skip="l")
    m.box(-12.8,8.3,-47,-15,10.34,10.51,"paint",TRIM,skip="du")
    mesh.add(m,yaw=-.31)
