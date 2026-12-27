"""Applebee's, Hadley.
MEASURED 2024 USGS 18TYM702692. Main deck falls east, low service addition,
equipment clusters and gable. Coordinates below run from the entry along edge 1.
FOUND https://www.restaurantji.com/ma/hadley/applebees-/photos/
Stone corner, two curved hoods, paired red screens and glazed dining room.
INFERRED screen depth, sash spacing, return lengths and stoop transitions.
MADE UP service openings, pipework and unseen north wall detailing.
"""
from math import atan2, hypot, pi
from mesh import Mesh
from letters import sign

NAME = 'hadley_applebees'
IDS = ['ma-114173_901772']
BRICK = '#945639'
IRON = '#262529'
CAP = '#696864'
STONE = '#e3cca7'
GLASS = '#334045'
RED = '#c6383a'


def entrance(w, c, floor, inner, toe, far):
    # Level door seat, then two crossfalls fitted to the seated walk.
    # Each row runs left to right in wall coordinates on both LODs.
    def row(y, heights):
        return [(c+dx,y,z) for dx,z in zip((-.92,0,.92),heights)]

    rows = [row(-1.14,toe), row(-.24,inner), row(0,[floor]*3), row(.21,[floor]*3)]
    def concrete(*pts):
        w.poly(pts,'concrete','#aaa599')

    for front,back in zip(rows,rows[1:]):
        for j in range(2):
            a,b = front[j:j+2]
            d,e = back[j:j+2]
            # Use the higher diagonal so the slab stays above interpolated grade.
            if a[2]+e[2] >= b[2]+d[2]:
                concrete(a,b,e)
                concrete(a,e,d)
            else:
                concrete(a,b,d)
                concrete(b,e,d)
    rim = rows[0] + [r[2] for r in rows[1:]] + rows[-1][1::-1] + [r[0] for r in rows[-2:0:-1]]
    for a,b in zip(rim,rim[1:]+rim[:1]):
        concrete((*a[:2],-.21),(*b[:2],-.21),b,a)

    # Two leaves, recessed behind a jointed stone reveal.
    w.box(c-.87,c+.87,.12,.17,floor+.01,2.33,'glass',GLASS)
    for x in (c-.83,c,c+.83):
        w.box(x-.045,x+.045,.025,.14,floor,2.27,'metal',IRON)
    for z in (floor+.03,2.28):
        w.box(c-.87,c+.87,.02,.15,z,z+.06,'metal',IRON)
    w.box(c-.89,c+.89,-.07,.01,2.4,2.77,'paint','#332c2a')
    if not far:
        for x in (c-.42,c+.42):
            for dx in (-.2,.2):
                w.box(x+dx-.009,x+dx+.009,.095,.13,floor+.08,2.28,'metal',CAP)
            for z in (.39,.78,1.17,1.56,1.95):
                w.box(x-.38,x+.38,.09,.115,z,z+.016,'metal',CAP)
            w.box(x-.24,x+.24,.01,.08,2.18,2.26,'metal',CAP)
        for x in (c-.11,c+.11):
            w.tube((x,-.07,.97),(x,-.07,1.27),.019,slot='metal',color='#babbb7')
            for z in (.99,1.25):
                w.tube((x,-.07,z),(x,.13,z),.017,slot='metal',color=IRON)
        sign(w,'Welcome Back',c,-.075,2.49,.16,depth=.009)
    # Cambered aluminum hood, with three nested fascia strips.
    for k in range(1 if far else 3):
        a=1.04+.045*k
        pts=[(-a+2*a*j/10,2.88+.085*k+.17*(1-(j/5-1)**2)) for j in range(11)]
        arc=Mesh()
        arc.extrude(pts+[(x,z+(.25 if far else .078)) for x,z in reversed(pts)],
                    -.015,.78+.05*k,'paint',['#b9bec0','#888f93','#dae0e1'][k])
        w.add(arc,(c,0,0),-pi/2)
    if not far:
        for x in (c-.52,c+.52):
            w.tube((x,-.55,2.97),(x,-.55,3.04),.076,slot='lit_glass',color='#ffe7ac')


def build(b,lod,m,pieces):
    r=b['ring']
    ox,oy=r[1]
    dx,dy=r[2][0]-ox,r[2][1]-oy
    ang=atan2(dy,dx)
    u,v=dx/hypot(dx,dy),dy/hypot(dx,dy)
    ring=[((x-ox)*u+(y-oy)*v,(y-oy)*u-(x-ox)*v) for x,y in r]
    body=Mesh()
    def deck(x):
        return 4.81-.019*x
    # Split the measured polygon at the kitchen end wall.
    t=(ring[7][0]-ring[0][0])/(ring[11][0]-ring[0][0])
    seam=(ring[7][0],ring[0][1]+t*(ring[11][1]-ring[0][1]))
    for loop,plane in [(ring[:8]+[seam],deck),(ring[7:]+[seam],lambda x:3.15)]:
        body.poly([(x,y,plane(x)) for x,y in loop],'roof_membrane','#e4e2da')
    body.box(27.81,27.96,9.08,seam[1],3.1,5.32,'brick',BRICK)
    body.box(27.79,27.99,9.07,seam[1],5.32,5.39,'metal',CAP)
    for i,((x,y),(ex,ey)) in enumerate(zip(ring,ring[1:]+ring[:1])):
        w=Mesh()
        L=hypot(ex-x,ey-y)
        def wall(a,bottom,end,top,slot='brick',color=BRICK):
            w.box(a,end,0,.18,bottom,top,slot,color,'d'+('ru' if end==L else '')+('l' if i==3 else ''))
        def coping(a,end,z):
            w.box(a,end,-.033,.21,z,z+.075,'metal',CAP)
            if not lod:
                w.box(a,end,-.024,.01,z-.25,z-.20,'brick','#794030')
        def pane(a,end,low,high,count):
            w.box(a+.025,end-.025,.135,.16,low+.02,high-.02,'glass',GLASS)
            for j in range(count+1):
                p=a+.04+(end-a-.08)*j/count
                w.box(p-.04,p+.04,.01,.15,low+.07,high-.07,'metal',IRON)
            for z in (low,high-.07):
                w.box(a-.012,end+.012,-.015,.145,z,z+.07,'metal',IRON)
            if not lod:
                w.box(a-.05,end+.05,-.1,.13,low-.09,low-.006,'brick','#a86650')
        def tower(a,end,floor,inner,toe):
            c=(a+end)/2
            wall(a,-.68,c-.87,6,'stone',STONE)
            wall(c+.87,-.68,end,6,'stone',STONE)
            wall(c-.87,2.34,c+.87,6,'stone',STONE)
            entrance(w,c,floor,inner,toe,lod)
            if not lod:
                for row in range(28):
                    z=.04+.212*row
                    p=a
                    while p<end-.01:
                        q=min(end,p+(.22 if p==a and row%2 else .47))
                        if z>2.34 or q<=c-.87 or p>=c+.87:
                            col=['#ead5b2','#d9b382','#e5d9c5','#d3c7b6','#ebddc6'][(row*7+int(p*13))%5]
                            w.box(p+.005,q-.005,-.025,.007,z,z+.201,'stone',col,'b')
                        p=q
        if i==0:
            tower(L-3.1,L,.141,(.128,.127,.122),(.082,.086,.068))
            c=L-1.55
            sign(w,"Applebee's",c,-.045,4.57,.395,style='serif',depth=.055,lod=lod)
            if not lod:
                for a in (c-1.08,c,c+1.08):
                    w.tube((a,0,5.78),(a,-.46,5.67),.023,slot='metal',color=IRON)
                    w.tube((a,-.46,5.67),(a,-.42,5.51),.05,.09,slot='metal',color=IRON)
            last=0
            for c in (4.44,7.53,10.62):
                a,end=c-1.14,c+1.14
                wall(last,-.68,a,5.28)
                wall(a,-.68,end,.28)
                wall(a,3.08,end,5.28)
                pane(a,end,1.02,3.08,1)
                w.box(a+.01,end-.01,.02,.14,.28,.92,'wood','#cb8759')
                if not lod:
                    for j in range(7):
                        w.box(a,end,.005,.035,.29+.09*j,.37+.09*j,'wood','#e9c280')
                    w.box(a-.52,a-.33,-.17,0,2.55,2.85,'metal',IRON)
                    w.box(a-.51,a-.34,-.19,-.06,2.53,2.74,'lit_glass','#ffcb67')
                for p in (c-1.17,c+.045):
                    w.extrude([(-.39,2.01),(-.31,2.01),(-.02,4.39),(-.1,4.39)],p,p+1.125,'paint',RED)
                    if not lod:
                        # Lower wine-coloured sweep across the screen.
                        h=.52 if p<c else 1.08
                        w.poly([(p,-.403,2.01),(p+1.125,-.403,2.01),
                                (p+1.125,-.403+.122*h,2.01+h),(p,-.403+.122*(h-.42),2.01+h-.42)],'paint','#911730')
                for z in (2.42,3.97):
                    f=-.43+.122*(z-2)
                    w.box(c-1.29,c+1.29,f,f+.06,z,z+.065,'metal',IRON)
                    for dx in (-1.2,1.2):
                        w.box(c+dx-.024,c+dx+.024,f+.04,.03,z+.01,z+.055,'metal',IRON)
                last=end
            wall(last,-.68,L-3.1,5.28)
            wall(4.7,5.28,10.5,5.69)
            for a,end,z in [(0,4.7,5.28),(4.7,10.5,5.69),(10.5,L-3.1,5.28)]:
                coping(a,end,z)
        elif i==1:
            tower(0,2.54,.101,(.082,.086,.088),(.023,.038,.054))
            wall(2.54,-.68,18.9,1.05)
            pane(2.54,18.9,1.05,3.26,15 if not lod else 6)
            wall(2.54,3.26,18.9,5.27)
            wall(18.9,-.68,L,5.27)
            coping(2.54,L,5.27)
            w.extrude([(-1.12,3.21),(-1.12,3.43),(0,3.96),(0,3.74)],2.54,19.07,'roof_seam','#484648')
            if not lod:
                for j in range(16):
                    p=2.6+j*1.08
                    w.extrude([(-1.14,3.43),(-1.14,3.49),(0,4.02),(0,3.96)],p,p+.04,'metal',IRON)
                for p in (4,7,10,13,16,18):
                    w.box(p,p+.12,-1.11,-.96,3.13,3.23,'lit_glass','#f6dba9')
        else:
            low=i in (7,8,9,10)
            top=3.17 if low else 5.28
            start=0
            if i==11:
                start=L*(1-t)
                wall(0,-.68,start,3.17,'block','#998e80')
                coping(0,start,3.17)
            if i in (6,9,11):
                c={6:4.3,9:2.1,11:15.7}[i]
                sill={6:-.02,9:-.095,11:-.13}[i]
                wall(start,-.68,c-.62,top)
                wall(c+.62,-.68,L,top)
                wall(c-.62,sill+2.16,c+.62,top)
                w.box(c-.62,c+.62,.04,.17,sill+.01,sill+2.16,'metal_panel','#575655')
                w.box(c-.68,c+.68,-.21,.15,sill-.36,sill,'concrete','#98938c')
                if not lod:
                    w.box(c-.5,c-.41,-.04,.08,sill+.94,sill+1.03,'metal',IRON)
                    w.box(c-.16,c+.16,-.2,.04,2.34,2.52,'lit_glass','#e1d7b0')
                    for a in (c-.61,c+.61):
                        w.box(a-.04,a+.04,-.04,.12,sill+.02,sill+2.19,'metal',IRON)
            else:
                wall(start,-.68,L,top)
            coping(start,L,top)
            if i==3:
                if not lod:
                    w.box(3.43,3.67,-.12,.02,2.49,2.87,'metal',IRON)
                    w.box(3.46,3.64,-.18,.01,2.53,2.76,'lit_glass','#ffcb67')
                for p in (.66,1.84):
                    w.box(p,p+1.09,-.25,0,2.4,4.38,'paint',RED)
            if not lod and i in (6,11):
                for a in ([.6,7.7] if i==6 else [9.2,20,29.7,34.8]):
                    w.box(a,a+.14,-.14,.01,-.57,top-.08,'metal',CAP)
                for j in range(12):
                    w.box(L-3,L-1.6,-.13,.01,2.6+.075*j,2.65+.075*j,'metal','#433f3a')
        body.add(w,(x,y,0),atan2(ey-y,ex-x))
    # Entry gable runs parallel to the long dining wall.
    body.extrude([(0,6),(3.1,6),(1.55,7.08)],-.01,2.55,'stone',STONE)
    body.box(2.39,2.54,.16,3.1,4.68,6,'stone',STONE)
    body.box(.16,2.39,2.96,3.1,4.77,6,'stone',STONE)
    body.extrude([(-.29,5.91),(1.55,6.99),(3.39,5.91),(3.39,6.14),(1.55,7.22),(-.29,6.14)],
                 -.32,2.76,'roof_seam','#762c2d')
    for x,y,a,b,z in [(7.81,7.59,10.58,9.69,5.97),(12.64,10.41,15.14,12.37,5.84),
                      (21.26,9.83,25.82,11.05,5.48),(14.34,3.05,16.22,4.61,5.52),
                      (16.91,1.97,19.21,4.76,5.73),(21.22,7.34,22.08,8.23,5.59),
                      (25.53,6.21,27.06,8.44,5.35),(20.28,2.87,21.83,4.29,5.58)]:
        body.box(x,a,y,b,deck(x)-.13,z,'metal_panel','#aba89c')
        if not lod:
            body.box(x-.04,a+.04,y-.04,b+.04,z,z+.05,'metal','#cac8bc')
            body.tube(((x+a)/2,(y+b)/2,z+.04),((x+a)/2,(y+b)/2,z+.09),min(a-x,b-y)*.32,n=16,slot='metal',color=IRON)
            for j in range(5):
                span=min(a-x,b-y)*.28
                cy=(b+y)/2+.09*(j-2)
                body.box((a+x)/2-span,(a+x)/2+span,cy,cy+.018,z+.09,z+.11,'metal',CAP)
            for j in range(6):
                body.box(x+.1,a-.1,y-.04,y+.01,z-.52+.07*j,z-.48+.07*j,'metal',CAP)
    for x,y in [(20.94,1.95),(21.52,1.95),(26.88,12.14),(26.91,13.23)]:
        z=5.66 if x<22 else 5.15
        body.tube((x,y,deck(x)-.1),(x,y,z),.15,n=8,slot='metal',color=CAP)
        if not lod:
            body.tube((x,y,z-.08),(x,y,z+.05),.26,.19,n=10,slot='metal',color='#aaa89e')
    m.add(body,(ox,oy,0),ang)
