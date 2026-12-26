"""Cowls Building Supply yard sheds.
MEASURED record plan and USGS Western MA B24 lidar.
FOUND https://themilldistrictna.com/wp-content/uploads/2025/06/The-Mill-District-Aerial-View.jpg
and Esri World Imagery. Green twin roofs, PV, pale cross wing.
INFERRED yard access and overhead doors. MADE UP hardware, blind elevations and drainage.
"""
import math
from mesh import Mesh

NAME = 'codex_yard_sheds'
IDS = ['toa-5576']
DETAIL = True
GREEN, WHITE, DARK = '#9dc39a', '#e0e2e6', '#675559'


def shutter(f, x, w, h, detail):
    a,b = x-w/2,x+w/2
    f.box(a,b,.17,.23,.05,h,'metal_panel','#717575',skip='b')
    for l in (a,b-.14):
        f.box(l,l+.14,-.08,.17,.05,h,'metal','#363634',skip='b')
    f.box(a,b,-.16,.17,h,h+.24,'metal_panel','#454947',skip='b')
    if not detail:
        return
    for j in range(1,9):
        z = h*j/9
        f.box(a+.14,b-.14,.146,.17,z,z+.03,'metal','#414848',skip='b')
    for side in (-1,1):
        c=x+side*(w/2+.26)
        f.box(c-.11,c+.11,-.14,0,.12,.89,'metal','#222629',skip='b')
        f.tube((c,-.62,-.25),(c,-.62,1.08),.088,n=8,slot='metal_panel',color='#d8a135')
        f.tube((c,-.62,.76),(c,-.62,.88),.093,n=8,color='#323435',caps=False)
    for j in range(4):
        c=x+(j-1.5)*.89
        f.box(c-.37,c+.37,.12,.17,1.54,1.84,'metal','#c8c4bc',skip='b')
        f.box(c-.32,c+.32,.108,.12,1.58,1.8,'glass','#354346',skip='b')


def solar(m, x, y, end, z, slope, width, lod):
    def panel(l,r,a,b,d,c):
        m.poly([(x+u,v,z+slope*u+d) for u,v in [(l,a),(r,a),(r,b),(l,b)]],'glass' if d==.11 else 'metal_panel',c)
    panel(0,width,y,end,.11,'#092e06')
    if lod:
        return
    for j in range(8):
        u=j*width/7
        panel(u,u+.044,y,end,.13,'#536557')
    for j in range(29):
        v=y+j*(end-y)/28
        panel(0,width,v,v+.036,.14,'#47594d')

def opening(f, x, w, z, h, door, detail):
    if door == 2:
        return shutter(f,x,w,z+h,detail)
    a, b, t = x-w/2, x+w/2, z+h
    dark, trim = '#34393a', '#c7c6bc'
    def box(l,r,y,Y,d,u,c=trim,slot='metal_panel'):
        f.box(l,r,y,Y,d,u,slot,c,skip='b')
    # Fold the jambs back into the opening
    for l in (a,b-.075):
        box(l,l+.075,-.045,.19,z,t)
    box(a+.075,b-.075,-.04,.19,t-.085,t)
    box(a+.075,b-.075,-.09,.19,z,z+.065,dark)
    box(a+.075,b-.075,.15,.2,z+.065,t-.085,'#475c62','glass')
    if door:
        box(a+.075,b-.075,.12,.15,z+.065,z+.32,dark)
    if not detail:
        return
    if not door:
        box(a-.045,b+.045,-.145,.1,z-.08,z,'#afafa8','concrete')
        box(x-.025,x+.025,.082,.15,z+.065,t-.085)
        box(a+.075,b-.075,.068,.082,t-.48,t-.43)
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

def shed(m, lod, l,r,s,n,e,h, siding,roof, ops):
    mid=(l+r)/2
    k=(h-e)/(mid-l)
    corners=[(l,s),(r,s),(r,n),(l,n)]
    for i,p in enumerate(corners):
        q=corners[(i+1)%4]
        wall(m,p,q,e,siding,ops.get(i,[]),lod,DETAIL)
        if i%2==0:
            m.poly([(*p,e),(*q,e),(mid,p[1],h)],'metal_panel',siding)
        elif not lod:
            x=p[0]+(.09 if i==1 else -.09)
            m.box(x-.07,x+.07,s,n,e-.13,e+.03,'metal_panel','#686b69')
            if DETAIL:
                for y in (s+.28,n-.28):
                    m.box(x-.06,x+.06,y-.07,y+.07,.22,e-.13,'metal_panel','#717371')
                    m.box(x-.09,x+.09,y-.105,y+.105,.18,.45,'metal','#3e4543')
    for a,b in [(l-.24,mid),(mid,r+.24)]:
        def pt(x,y,d):
            return (x,y,h-k*abs(x-mid)+d)
        P=[pt(x,y,0) for x,y in [(a,s-.23),(b,s-.23),(b,n+.23),(a,n+.23)]]
        m.poly(P,'roof_seam',roof)
        for u,v in zip(P,P[1:]+P[:1]):
            if u[0]==v[0]==mid:
                continue
            m.poly([pt(*u[:2],-.15),pt(*v[:2],-.15),v,u],'metal_panel','#686967')
        m.poly([pt(*u[:2],-.15) for u in reversed(P)],'metal_panel',siding)
    if roof==GREEN:
        solar(m,l+3.6 if l<0 else l+1.3,s+.6,n-.6,e+(3.6 if l<0 else 1.3)*k,k,11.3,lod)
def build(b,lod,mesh,pieces):
    m=Mesh()
    door=lambda x:(x,1.1,.08,2.1,True)
    load=lambda x:(x,4.5,.05,4.25,2)
    high=lambda x:(x,1.2,3.3,.65,False)
    shed(m,lod,-26.5,2.3,-24.5,6.4,5.68,10.97,DARK,GREEN,
         {0:[load(23)],3:[load(8),door(12),load(22)]})
    shed(m,lod,3.7,33.45,-24.6,5.7,6.1,10.89,'#4e3f46',GREEN,
         {0:[door(4),load(10),load(22)],2:[door(5),high(8),high(11)]})
    # Cross wing, ridge east-west
    wing=Mesh()
    shed(wing,lod,9,31.9,-11.3,25.3,5.6,6.72,WHITE,'#adbca2',
         {0:[high(x) for x in (3,7,11,15,20)]+[door(17)],1:[load(6),load(18),door(23),load(30)],
          2:[door(4),high(10)],3:[high(9),high(17)]})
    m.add(wing,yaw=math.pi/2)
    for x in (-21,-12,-3,6):
        m.box(x-.64,x+.64,15.6,16.8,6.42,7.21,'metal_panel','#9ea09c')
        m.box(x-.73,x+.73,15.52,16.88,7.21,7.35,'metal','#797973')
    # Projecting stock bays and low aprons
    for l,r,s,n,z,k in [(33.45,36.75,-23.3,-6.6,5.7,-.32),(-28.8,-25.3,9,24.5,3,.49)]:
        m.poly([(x,y,z+k*(x-l)) for x,y in [(l,s),(r,s),(r,n),(l,n)]],'roof_seam',GREEN if l>0 else '#b6b6b0')
        for y,d in [(s,1),(n,-1)]:
            m.poly([(l,y,-1),(r,y,-1),(r,y,z+k*(r-l)),(l,y,z)][::d],'metal_panel',DARK)
        if l>0:
            wall(m,(r,s),(r,n),z+k*(r-l),DARK,[door(4), (10,4,.05,3.55,2)],lod,DETAIL)
        else:
            wall(m,(l,n),(l,s),z,WHITE,[door(5)],lod,DETAIL)
    m.box(-23,-8.1,-27,-24.5,-1,4.25,'metal_panel',DARK,skip='bu')
    m.poly([(-23,-27,4.25),(-8.1,-27,4.25),(-8.1,-24.5,5.14),(-23,-24.5,5.14)],'roof_seam',GREEN)
    for x in (-23,-8.1):
        pts=[(x,-27,4.25),(x,-24.5,4.25),(x,-24.5,5.14)]
        m.poly(pts if x>-10 else pts[::-1],'metal_panel',DARK)
    if DETAIL and not lod:
        # Hood and paired steel brackets over the east personnel entrance
        m.box(11.3,12.54,24.64,27.36,2.78,2.89,'roof_seam',GREEN)
        for y in (24.82,27.18):
            m.tube((11.33,y,2.15),(12.41,y,2.78),.045,n=6,slot='metal',color='#484947')
            m.box(11.31,12.48,y-.05,y+.05,2.7,2.78,'metal','#535657')
        m.box(11.3,11.52,22.3,22.92,.79,1.69,'metal_panel','#777e79')
        for z in (1.02,1.21,1.4):
            m.box(11.52,11.55,22.39,22.84,z,z+.04,'metal','#323535')
        for y in (22.4,22.7):
            m.tube((11.42,y,.03),(11.42,y,.79),.037,n=8,slot='metal',color='#878783')
    mesh.add(m,yaw=.125)
