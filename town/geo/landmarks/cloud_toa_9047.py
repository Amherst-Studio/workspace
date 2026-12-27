"""Amherst College police building. West entrance between three-bay groups.
MEASURED 2024 3DEP, membrane falls east, three high parapets and screened plant.
FOUND https://amherststudent.com/content/images/2022/04/Campo-Building001.jpg
INFERRED bay dimensions and grade. Invented east service elevation and fittings.
"""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from old_campus_common import face,wall,W,bx,turned

NAME='East Drive campus police'
IDS=['toa-9047']
brick='#995d4b'
trim='#e0ddd5'
sand='#bfa78b'
bronze='#413931'

def entrance(f,x,lod):
    for side in [-1,1]:
        a=x+side*1.13
        bx(f,a-.21,a+.21,0,.24,.41,3.31,sand)
        bx(f,a-.25,a+.25,0,.27,.16,.41,'#a59077')
        if not lod:
            a=x+side*1.55
            bx(f,a-.085,a+.085,0,.2,1.88,2.29,bronze,'metal')
            bx(f,a-.066,a+.066,.2,.236,1.96,2.21,'#f6dfb7','glass')
    if not lod:
        bx(f,x-.042,x+.042,-.273,-.239,.17,2.48,bronze,'metal',skip='')
        bx(f,x-.82,x-.45,-.288,-.205,2.33,2.405,'#847561','metal',skip='')
    bx(f,x-1.34,x+1.34,0,.24,3.31,3.85,sand)
    bx(f,x-1.51,x+1.51,0,.38,3.85,3.98,bronze,'metal')
    # West approach, edge 2, flush to sloping lane.
    def slab(a,b,h,k):
        l,r=x-1.44,x+1.44
        A,B,C,D=(l,-a,h[0]),(r,-a,h[1]),(r,-b,k[1]),(l,-b,k[0])
        f.poly([A,D,C],'concrete',sand);f.poly([A,C,B],'concrete',sand)
        for p,q in [(A,D),(D,C),(C,B)]:
            f.poly([p,p[:2]+(-.22,),q[:2]+(-.22,),q],'concrete',sand)
    slab(0,1.58,(.16,.16),(.054,.097))

def elevation(f,L,lod,side):
    long=side in 'WE'
    bays=[1.77,4.06,6.35,9.55,13.05,16.55,19.75,22.04,24.33] if long else [1.95,5,8.2,11.25]
    ops=[]
    for j,x in enumerate(bays):
        if long and j==4:
            z=.16 if side=='W' else -1.19
            ops.append(W(x,1.84,z,3.31 if side=='W' else 1.42,door=True,leaf=bronze,frame=bronze,depth=.32))
            if side=='W':
                entrance(f,x,lod)
                for dx,w in [(-1.05,.36),(0,1.11),(1.05,.36)]:
                    ops.append(W(x+dx,w,4.65,7.11,bars=(2 if not dx else 0,3),head=None,frame=trim))
            else:
                ops.append(W(x,1.54,4.65,7.11,bars=(3,3),head=None))
                bx(f,x-1.15,x+1.15,0,.29,-1.46,-1.19,'#a7a096','concrete',skip='')
            continue
        w=1.58 if long else 1.8
        for bot,top in [(1.09,3.47),(4.68,7.12)]:
            ops.append(W(x,w,bot,top,bars=(3,5),head=None,sill=False,depth=.17,frame=trim,glass='#47474a'))
            bx(f,x-w/2-.06,x+w/2+.06,0,.096,bot-.11,bot,trim)
        bx(f,x-w/2,x+w/2,0,.026,3.47,4.57,trim if not long and j in (1,2) else sand)
        if not long and j in (1,2):
            for a in [x-w/2-.15,x+w/2+.15]:
                bx(f,a-.08,a+.08,0,.051,1.02,7.22,trim,'wood')
        if not lod:
            for a in (x-w/2,x+w/2):
                bx(f,a-.04,a+.04,0,.065,1.09,7.14,trim,'wood')
            if side=='E' or (side=='W' and j<3):
                ops.append(W(x,w,-.85 if side=='E' else .1,.64,bars=(3,1),head=None,sill=False))
    wall(f,L,-1.49,7.44,brick,ops,lod)
    for j in ([.58,7.95,18.15,L-.58] if long else [.58,L-.58]):
        bx(f,j-.43,j+.43,0,.12,.72,7.34,brick,'brick')
        bx(f,j-.46,j+.46,0,.145,7.34,7.5,sand)
    for a,b in ([(0,12.1),(14,L)] if long else [(0,L)]):
        bx(f,a,b,0,.045,.64,.79,sand)
    for z,t,d,col in [(7.44,7.64,.19,trim),(7.64,8.23,.13,trim),(8.23,8.39,.33,trim),(8.39,8.56,.43,trim),(8.56,8.64,.45,bronze)]:
        outline=[(-d,-d),(L+d,-d),(L-.46,.46),(.46,.46)]
        for k in [0,2]:
            a,b=outline[k:k+2]
            f.poly([(*a,z),(*b,z),(*b,t),(*a,t)],'metal',col)
        f.poly([(*a,t) for a in outline],'metal',col)
        f.poly([(*a,z) for a in reversed(outline)],'metal',col)
    if side!='E':
        bx(f,(.4 if side=="S" else 0),L-(.4 if side=="N" else 0),-.4,0,8.64,8.89,'#655e58','metal',skip='')
        bx(f,(.4 if side=="S" else 0),L-(.4 if side=="N" else 0),-.4,0,8.89,8.97,'#484848','metal',skip='')

def draw(m,b,lod,pieces):
    pts=[(-6.6,-13.05),(6.6,-13.05),(6.6,13.05),(-6.6,13.05)]
    for j,s in enumerate('SENW'):
        face(m,pts[j],pts[(j+1)%4],lambda f,L:elevation(f,L,lod,s))
    m.poly([(x,y,8.31-.01*x) for x,y in pts],'roof_membrane','#e4e2da')
    for x,y,w,h,z in [(-4,4.74,1.42,2.32,9.24),(-.59,2.25,1.7,1.66,9.16),
                      (3.32,-3.35,1,1.13,9.31),(3.44,-6.5,1,1,9.09),(-.22,-4.2,.88,1.26,9.23)]:
        m.box(x-w/2,x+w/2,y-h/2,y+h/2,8.2,z,'metal_panel','#adafa8')
        m.box(x-.33,x+.33,y-.31,y+.31,z,z+.055,'metal','#525557')
        if not lod:
            for i in range(5):
                m.box(x-w/2-.04,x-w/2,y-h*.35,y+h*.35,z-.42+i*.073,z-.39+i*.073,'metal','#555957')
    for y in [-8,-6.5,-1]:
        m.box(.08,.3,y,y+.21,8.2,8.94,'metal',bronze)
    for y in [3.64,5.66]:
        m.box(-5,-4.93,y,y+.08,8.32,10.71,'metal','#888986')
    for i in range(1 if lod else 18):
        y=3.66+i*.116
        m.box(-5.06,-5,y,y+(2 if lod else .048),9.03,10.71,'metal','#929597')
    m.box(-5.08,-4.91,3.6,5.78,10.71,10.8,'metal',bronze)

draw.angle=-1.142
build=turned(draw)
