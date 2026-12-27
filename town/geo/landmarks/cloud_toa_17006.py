"""Northampton yellow porch. Card 2124 shows the south entry, east
return and white rails. USGS cross ridges, stack and rear shed. Other
sides, dormer lights and utility details inferred."""
from mesh import Mesh
from math import radians,pi
NAME='cloud_toa_17006'
IDS=['toa-17006']

def build(b,lod,m,pieces):
    g=Mesh()
    roof='#83898e'
    yellow='#c7bd53'
    white='#f3f2e8'
    box=g.box
    def ridge(x,start,end,rise,span,pitch,bed,side=False,end_inset=.19):
        q=Mesh()
        h=rise-span*pitch
        q.extrude([(-span,h),(0,rise),(span,h),(span,h-.15),(0,rise-.15),(-span,h-.15)],
                  start,end,'roof_asphalt',roof)
        for d in (-span,span):
            q.box(start+.03,end-.03,d-.045,d+.045,h-.21,h-.049,'wood',white)
        # Close the underside of the projecting gables. Continuous cheeks
        # run into the parent roof, with 10 mm lap along both rakes.
        inset=.16
        shoulder=h+inset*pitch-.14
        u=span-inset
        q.extrude([(-u,bed),(u,bed),(u,shoulder),(0,rise-.14),(-u,shoulder)],
                  start+.19,end-end_inset,'clapboard',yellow)
        if side:g.add(q,(0,x,0))
        else:g.add(q,(x,0,0),pi/2)
    ridge(-.91,-6.13,3.52,10.37,4.38,.81,6.64,end_inset=.08)
    ridge(1.42,-5.47,-1.05,10.14,1.96,.53,6.79,True)
    ridge(-2.71,-4.88,-1.67,9.36,1.49,.81,7.08,True)
    ridge(.47,1.04,5.03,9.13,2.94,.81,6.59,True)
    ridge(-.34,3.25,8.09,8.46,3.6,.82,5.36)
    # Continuous hipped porch turning east.
    A=(-5.45,-7.98,3.74)
    B=(5.12,-7.98,3.74)
    C=(5.12,-2.21,3.74)
    D=(3.15,-2.21,4.42)
    E=(3.15,-5.59,4.42)
    F=(-3.07,-5.59,4.42)
    H=(-5.45,-5.59,3.74)
    for p in [(A,B,E,F),(B,C,D,E),(A,F,H)]:
        g.poly(p,'roof_asphalt',roof)
        g.poly([(x,y,z-.095) for x,y,z in reversed(p)],'wood',white)
    for a,b1 in [(A,B),(B,C),(C,D),(D,E),(E,F),(F,H),(H,A)]:
        g.poly([(*a[:2],a[2]-.095),(*b1[:2],b1[2]-.095),b1,a],'wood',white)
    # Fascia is outside the bearing lines. Headers bear directly on
    # the posts and enter the lined roof along both porch runs.
    box(-4.53,4.64,-7.38,-7.18,3.59,3.889,'wood',white)
    box(4.435,4.625,-7.19,-2.24,3.604,3.903,'wood',white)
    box(-5.46,5.14,-8.01,-7.91,3.55,3.75,'wood',white)
    box(5.04,5.15,-7.92,-2.22,3.56,3.746,'wood',white)
    box(-5.49,-5.41,-7.97,-5.605,3.55,3.74,'wood',white)
    lean=Mesh()
    lean.extrude([(-4.99,3.63),(-3.02,4.11),(-3.02,3.96),(-4.99,3.45)],3.24,8.03,'roof_asphalt',roof)
    g.add(lean,yaw=pi/2)
    box(-1.38,-.55,-1.23,-.25,9.38,11.06,'brick','#8a5947')
    box(-1.45,-.48,-1.29,-.19,11.06,11.19,'concrete','#928275')

    def clapboards(x,y,degrees,width,eave,at,door=None,lower=False):
        q=Mesh()
        base=.79 if not lower else .39
        q.poly([(0,0,-1.49),(width,0,-1.49),(width,0,base),(0,0,base)],'brick','#8d5747')
        def wall(l,r,z,t):
            if l<r and z<t:
                q.poly([(l,0,z),(r,0,z),(r,0,t),(l,0,t)],'clapboard',yellow)
        previous=0
        for u in at:
            l=u-.47
            r=u+.47
            wall(previous,l,base,eave)
            previous=r
            last=base
            for row in range(2):
                isdoor=row==0 and u==door
                z=(.86 if isdoor else 1.16) if row==0 else 4.66
                if lower:z-=.55
                t=z+(2.17 if isdoor else 1.68 if not lower else 1.35)
                if t>eave:continue
                wall(l,r,last,z)
                d=0 if lod else .135
                q.poly([(l,d,z),(r,d,z),(r,d,t),(l,d,t)],'glass','#2e4142')
                if not lod:
                    for a in (l,r):
                        q.box(a-.061,a+.061,-.048,.14,z,t,'wood',white)
                    for a in (z,t):
                        q.box(l-.084,r+.084,-.084,.15,a-.05,a+.05,'wood',white)
                    q.box(l-.098,r+.098,-.133,.139,z-.085,z-.047,'wood','#d8ceac')
                    q.box(l,r,.055,.12,z+.82,z+.87,'wood',white)
                    if isdoor:
                        q.box(l+.066,r-.066,.006,.118,z+.045,z+.807,'wood','#35504e')
                        q.box(l+.095,l+.15,-.093,.13,z+.9,z+1.04,'metal','#dac299')
                    else:
                        q.box(u-.016,u+.016,.105,.144,z+.87,t,'wood','#d8d3bc')
                last=t
            wall(l,r,last,eave)
        wall(previous,width,base,eave)
        for a in (.072,width-.072):
            q.box(a-.06,a+.06,-.055,.01,base,eave,'wood',white,skip='du')
        g.add(q,(x,y,0),radians(degrees))
    clapboards(-5.26,-5.65,0,8.47,6.86,[1.38,4.21,7.16],4.21)
    clapboards(3.21,-5.65,90,3.42,6.91,[1.51])
    clapboards(3.21,-2.23,0,1.56,6.9,[.79])
    clapboards(4.77,-2.23,90,5.62,6.90,[1.3,4.17])
    clapboards(4.77,3.39,180,10.04,6.87,[.83,8.95])
    clapboards(-5.27,3.39,-90,9.04,6.87,[1.44,4.86,7.53])
    clapboards(-3.88,7.83,-90,4.44,5.59,[1.22,3.19],lower=True)
    clapboards(3.03,7.83,180,6.91,5.58,[1.59,4.81],lower=True)
    clapboards(3.03,3.39,90,4.44,5.58,[2.02],lower=True)
    clapboards(4.76,5.51,90,2.32,3.55,[],lower=True)
    clapboards(4.76,7.83,180,1.73,3.55,[.92],lower=True)
    clapboards(3.03,5.51,0,1.73,3.55,[.84],lower=True)
    for y in (5.51,7.83):
        edge=[(3.03,y,3.55),(4.76,y,3.55),(4.76,y,3.56),(3.03,y,3.976)]
        g.poly(edge if y<6 else edge[::-1],'clapboard',yellow)
    box(3.08,4.78,3.33,5.53,.23,.45,'wood','#918269')
    box(4.61,4.74,3.44,3.57,-1.49,3.71,'wood',white)
    # Attic lights sit on the two west dormer faces.
    for y,peak,w,x in [(1.42,10.14,1.96,-5.28),(-2.71,9.36,1.49,-4.69)]:
        bottom=peak-w*(.53 if y>0 else .81)-.2
        for c in ([y-.64,y+.64] if y>0 else [y]):
            box(x-.099,x+.012,c-.43,c+.43,bottom-.85,bottom+.36,'wood',white)
            box(x-.115,x-.071,c-.345,c+.345,bottom-.78,bottom+.28,'glass','#394847')
    if not lod:
        for x in (-4.42,4.53):
            g.tube((x,-7.4,-.27),(x,-7.4,3.53),.046,n=8,color=white)
            g.tube((x,-7.4,3.53),(x,-7.97,3.62),.046,n=8,color=white)
        for x in (-1.96,.04):
            for side in (-1,1):
                g.tube((x,-7.28,3.27),(x+.366*side,-7.28,3.65),.056,n=6,color=white)
        box(-1.61,-.51,-5.84,-5.58,.849,.89,'wood','#bbb8a5')
    for x in (-1.46,-.34):
        box(x-.424,x+.424,-6.016,-5.87,7.33,8.78,'wood',white)
        box(x-.338,x+.338,-6.035,-5.99,7.42,8.68,'glass','#3c4c4d')
        if not lod:box(x-.34,x+.34,-6.066,-6.012,8.015,8.062,'wood',white)
    # Open front gallery returns to the east drive.
    box(-4.6,4.76,-7.344,-5.61,.638,.85,'wood','#9c8e76')
    box(3.25,4.75,-5.62,-2.2,.64,.849,'wood','#95866f')
    for l,r in [(-4.62,-1.9),(-.025,4.8)]:
        box(l,r,-7.55,-7.34,.626,.848,'paint',white)
    for x,y in [(-4.41,-7.28),(-1.96,-7.28),(.04,-7.28),(4.53,-7.28),(4.53,-4.97),(4.53,-2.42)]:
        box(x-.079,x+.079,y-.079,y+.079,-.38,3.86,'wood',white)
        if not lod:
            for z in (.85,3.39,3.53):
                box(x-.129,x+.129,y-.129,y+.129,z,z+.111,'wood','#e2dfcd')
    for l,r in [(-4.4,-1.96),(.04,4.53)]:
        for z in (.98,1.64):
            box(l,r,-7.343,-7.211,z,z+.078,'wood',white)
        if not lod:
            for j in range(1,int((r-l)/.151)):
                u=l+.151*j
                box(u-.022,u+.022,-7.305,-7.242,1,1.65,'wood',white)
    for z in (.98,1.64):
        box(4.48,4.58,-7.29,-2.29,z,z+.074,'wood',white)
    if not lod:
        for j in range(30):
            y=-7.12+j*.155
            box(4.51,4.56,y,y+.047,.997,1.659,'wood',white)
        for y in (5.49,7.7):
            g.tube((-3.98,y,-1.31),(-3.98,y,5.39),.057,n=8,color=white)
        box(-.29,-.09,-5.85,-5.61,2.55,2.9,'lit_glass','#ffedbe')
        box(-3.99,-3.86,6.38,6.75,.3,.95,'metal','#737777')
    # Four 270 mm runs from the surveyed toe. Reduce the crossfall
    # progressively, finishing level at the porch. Each shared edge is
    # drawn once, including the riser up to the front of the deck.
    left,right=-1.9,-.025
    ys=[-8.424,-8.154,-7.884,-7.614,-7.344]
    levels=[(.248,.334),(.401,.463),(.553,.592),(.704,.721)]
    def tread(pts):
        g.poly(pts,'wood','#b5a891')
    previous=(-.11,-.11)
    for j,(zl,zr) in enumerate(levels):
        y,back=ys[j:j+2]
        tread([(left,y,previous[0]),(right,y,previous[1]),(right,y,zr),(left,y,zl)])
        tread([(left,y,zl),(right,y,zr),(right,back,zr),(left,back,zl)])
        for x,z in ((left,zl),(right,zr)):
            cheek=[(x,y,-.11),(x,back,-.11),(x,back,z),(x,y,z)]
            tread(cheek if x==right else cheek[::-1])
        previous=zl,zr
    tread([(left,ys[-1],-.11),(left,ys[-1],.642),(right,ys[-1],.642),(right,ys[-1],-.11)])
    tread([(left,ys[0],-.11),(left,ys[-1],-.11),(right,ys[-1],-.11),(right,ys[0],-.11)])
    for side,x in enumerate((-1.89,-.038)):
        rail=levels[0][side]+.908
        box(x-.067,x+.067,-8.46,-8.33,-.16,rail+.025,'wood',white)
        g.tube((x,-8.4,rail),(x,-7.28,1.76),.06,n=6,color=white)
        if not lod:
            for j in range(6):
                y=-8.284+.146*j
                z=levels[min(3,int((y-ys[0])/.27))][side]
                top=rail+(1.76-rail)*(y+8.4)/1.12
                box(x-.026,x+.026,y,y+.053,z-.045,top+.01,'wood',white)
    m.add(g,yaw=radians(24))
