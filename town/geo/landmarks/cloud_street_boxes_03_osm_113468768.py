"""Hampton Court. Also provides masonry opening routines for the batch.
MEASURED 2024 terraces at 12.4 and 15.03, east lift head.
FOUND brick, grey base, Juliet rails and dark red awnings, city assessor
https://hosting.tighebond.com/northamptonma_public/
INFERRED repetition around court. MADE UP service elevations and hardware.
"""
from math import atan2, hypot, radians, sin, cos, pi
from mesh import Mesh

NAME = 'cloud_street_boxes_03_osm_113468768'
IDS = ['osm-113468768']
IRON = '#343333'
PALE = '#dbd7c9'
GLASS = ['#39484d', '#536064', '#344344', '#51595a']


def wall(m, a, b, draw):
    part = Mesh()
    x, y = b[0]-a[0], b[1]-a[1]
    draw(part, hypot(x, y))
    m.add(part, (*a, 0), atan2(y, x))


def panel(m, l, r, z, h, slot, colour, y=0):
    if r-l > .001 and h-z > .001:
        m.poly([(l,y,z),(r,y,z),(r,y,h),(l,y,h)], slot, colour)


def opening(m, lod, l, r, z, h, x, w, bottom, top, material, trim=PALE,
            bars=1, rows=2, arch=False, door=False, sill=True, shade=0):
    """Cut a bay from l to r. top is spring height for an arch."""
    a, b = x-w/2, x+w/2
    if lod:
        panel(m,l,r,z,h,*material,.025)
        panel(m,a,b,bottom,top+w*.32*arch,'glass',GLASS[shade%4])
        return
    for L,R,Z,H in [(l,a,z,h),(b,r,z,h),(a,b,z,bottom)]:
        panel(m,L,R,Z,H,*material)
    depth = .32 if door else .18
    path = [(a,bottom),(b,bottom),(b,top)]
    if arch:
        path.extend((x+w*.5*cos(k*pi/14),top+w*.5*sin(k*pi/14)) for k in range(1,14))
    path.append((a,top))
    for (u,v),(s,t) in zip(path,path[1:]+path[:1]):
        m.poly([(u,0,v),(s,0,t),(s,depth,t),(u,depth,v)],'stone',trim)
        if u>s:
            m.poly([(u,0,v),(u,0,h),(s,0,h),(s,0,t)],*material)
        if arch and v>=top and t>=top:
            m.tube((u,.07,v),(s,.07,t),.065,n=6,slot='stone',color=trim)
    m.poly([(u,depth,v) for u,v in path],'glass',GLASS[shade%4])
    def frame(p,q,f,g,c=trim):
        y = depth-(.075 if q-p<.12 else .09)
        if bottom>3 or c==IRON:
            panel(m,p,q,f,g,'metal',c,y)
        else:
            m.box(p,q,y,y+.055,f,g,'metal',c,skip='b')
    for i in range(bars+1):
        u=a+w*i/bars
        d=.047 if door or i in (0,bars) else .022
        frame(max(a,u-d),min(b,u+d),bottom,top+(max(0,(w/2)**2-(u-x)**2)**.5 if arch else 0))
    for j in range(rows+1):
        v=bottom+(top-bottom)*j/rows
        frame(a+.047,b-.047,v-.024,v+.024)
    if sill and not door:
        m.box(a-.08,b+.08,-.085,.16,bottom-.105,bottom-.006,'stone',trim)
    if door:
        panel(m,a,b,bottom,bottom+.29,'metal',IRON,.21)
        m.box(a+.05,b-.05,.19,.22,bottom+2.06,bottom+2.14,'metal',trim)
        for u in ([x-.14,x+.14] if bars==2 else [b-.16]):
            m.box(u-.021,u+.021,.115,.225,.89,1.42,'metal','#b69b67')
        m.box(a+.13,a+.43,.17,.235,2,2.11,'metal',IRON)
        m.box(a-.13,b+.13,-.38,.31,0,bottom-.006,'concrete','#a29b8e')


def plant(m,lod,x,y,z,w,d,h):
    m.box(x-w/2,x+w/2,y-d/2,y+d/2,z-.1,z+h,'metal_panel','#969795')
    if not lod:
        m.box(x-w*.52,x+w*.52,y-d*.52,y+d*.52,z+h,z+h+.06,'metal','#c4c3b8')
        m.tube((x,y,z+h+.05),(x,y,z+h+.11),min(w,d)*.38,n=12,slot='metal',color=IRON)
        for j in range(5):
            panel(m,x-w*.36,x+w*.36,z+h*(.25+.1*j),z+h*(.31+.1*j),'metal',IRON,y-d/2-.01)


def rotate(b,degrees):
    a=radians(degrees)
    return [(x*cos(a)+y*sin(a),y*cos(a)-x*sin(a)) for x,y in b['ring']]


def build(b,lod,m,pieces):
    R=rotate(b,-37.5)
    M=Mesh()
    A=(R[0][0]+(R[1][0]-R[0][0])*(-4.55-R[0][1])/(R[1][1]-R[0][1]),-4.55)
    B=(-9.7,-4.55)
    low=[R[0],A,B,*R[7:]]
    high=[A,*R[1:8],B]
    brick=('brick','#c29061')
    for P,H,N,counts in [(low,12.4,3,[9,0,0,8,0,0,2]),(high,15.03,4,[4,16,1,0,3,3,11,0,0])]:
        M.poly([(*p,H) for p in P],'roof_membrane','#918b81')
        for i,(a,b2,count) in enumerate(zip(P,P[1:]+P[:1],counts)):
            join=(N==3 and i in (1,2)) or (N==4 and i>=7)
            if join and N==3:
                continue
            def side(f,L):
                if not lod:
                    f.box(.06,L-.06,.009,.16,H,H+.48,'stone','#a9917e')
                if not count:
                    panel(f,0,L,12.4 if join else -1.2,H+.42,*brick)
                    return
                floor=3.48
                for j in range(count):
                    l,r=L*j/count,L*(j+1)/count
                    x=(l+r)/2
                    wide=j%3==1
                    if j%3==0 and count>3:
                        opening(f,lod,l,r,-1.2,floor,x,1.1,.1,2.21,('block','#bebf94'),'#782f2a',door=True)
                    elif wide or count<4:
                        opening(f,lod,l,r,-1.2,floor,x,min(2.45,r-l-.35),.55,2.7,('block','#bebf94'),IRON,3,1)
                        if not lod:
                            f.extrude([(.02,3.18),(-1,2.8),(-1,2.56),(.02,2.92)],l+.08,r-.08,'paint','#955f4e')
                    else:
                        panel(f,l,r,-1.2,floor,'block','#bebf94')
                    for k in range(N):
                        z=floor+(H-floor-.25)*k/N
                        t=floor+(H-floor-.25)*(k+1)/N
                        w=min(2.05,r-l-.4) if wide else .94
                        opening(f,lod,l,r,z,t,x,w,z+(.27 if wide else .6),t-.36,brick,PALE,3 if wide else 1,2,shade=j+k)
                        if wide and not lod:
                            for v in (.33,1.18):
                                f.box(x-w/2,x+w/2,.005,.05,z+v,z+v+.035,'metal',IRON)
                            for q in range(10):
                                u=x-w/2+w*q/9
                                f.box(u-.014,u+.014,.057,.08,z+.33,z+1.2,'metal',IRON)
                    panel(f,l,r,H-.25,H+.42,'brick','#885445')
            wall(M,a,b2,side)
    M.box(22.3,28.55,-5.45,-.48,15,17.3,*brick)
    M.box(22.17,28.68,-5.58,-.35,17.3,17.49,'metal',IRON)
    plant(M,lod,23.7,-4,17.49,1.5,2,.84)
    plant(M,lod,12.77,-8.7,15.03,2.1,3.9,1.59)
    for x,y in [(-9.5,-11),(2,-6),(7,-11),(16,-4),(-15,14)]:
        plant(M,lod,x,y,12.4 if y>0 else 15.03,.72,.76,.65)
    m.add(M,yaw=radians(-37.5))
