"""South Sunset, red clapboards and cross garage. Coordinates along the west elevation."""
import math
from mesh import Mesh


def face(mesh,a,b,paint):
    panel=Mesh()
    paint(panel,math.dist(a,b))
    mesh.add(panel,at=(*a,0),yaw=math.atan2(b[1]-a[1],b[0]-a[0]))


def q(f,l,r,z,t,d,c,slot='wood'):
    f.poly([(l,-d,z),(r,-d,z),(r,-d,t),(l,-d,t)],slot,c)


def bx(f,l,r,d,D,z,t,c,slot='wood',skip='b'):
    f.box(l,r,-D,-d,z,t,slot,c,skip)


def W(x,w,z,t,**options):
    return dict(x0=x-w/2,x1=x+w/2,z0=z,z1=t,**options)


def wall(f,length,base,top,color,openings,lod,slot):
    # Divide the siding at each jamb. Leave the reveals open to the recessed sash.
    cuts=sorted({0,length,*[o[k] for o in openings for k in ('x0','x1')]})
    for l,r in zip(cuts,cuts[1:]):
        low=base
        for o in sorted(openings,key=lambda o:o['z0']):
            if o['x0']<=(l+r)/2<=o['x1']:
                if o['z0']>low:q(f,l,r,low,o['z0'],0,color,slot)
                low=o['z1']
        if top>low:q(f,l,r,low,top,0,color,slot)
    for o in openings:
        l,r,z,t=[o[k] for k in ('x0','x1','z0','z1')]
        d=o.get('depth',.15)
        frame=o.get('frame',color)
        door=o.get('door')
        leaf=o.get('leaf',frame)
        for a,b in [((l,z),(r,z)),((r,z),(r,t)),((r,t),(l,t)),((l,t),(l,z))]:
            f.poly([(a[0],0,a[1]),(b[0],0,b[1]),(b[0],d,b[1]),(a[0],d,a[1])],'wood',color)
        q(f,l,r,z,t,-d,leaf if door else '#283943','wood' if door else 'glass')
        if door:
            q(f,l+.21,r-.21,z+.91,t-.29,.024-d,'#253034','glass')
            bx(f,r-.17,r-.13,-d,.075-d,z+.85,z+1.11,'#ac9064','metal')
        else:
            for a in (l,r-.061):q(f,a,a+.061,z,t,.026-d,frame)
            for a in (z,t-.065):q(f,l,r,a,a+.065,.037-d,frame)
            if not lod:
                bx(f,l-.07,r+.07,-d,.1,z-.071,z-.004,frame,'wood','')
                for n,count in enumerate(o.get('bars',(2,3))):
                    for j in range(1,count+1):
                        u=j/(count+1)
                        x=l+u*(r-l)
                        h=z+u*(t-z)
                        if n:q(f,l,r,h-.018,h+.018,.042-d,frame)
                        else:q(f,x-.017,x+.017,z,t,.051-d,frame)


NAME='cloud_toa_9259'
IDS=['toa-9259']
RED='#9b3f38'
BOARD='#a62e32'
TRIM='#8b2c26'
STONE='#716962'
ROOF='#828175'

def draw(m,b,lod,pieces):
    def sash(x,z):
        return W(x,.82,z,z+1.45,bars=(2,3),head=None,depth=.12,frame='#e0dac6')
    def door(x,z):
        return W(x,1.04,z,z+2.13,door=True,leaf=TRIM,depth=.2)
    def side(a,b,h,ops,col=RED):
        def elevation(f,L):
            wall(f,L,-.16,h,col,ops,lod,'clapboard' if col==RED else 'board_batten')
            bx(f,0,L,-.12,.012,-.9,-.16,STONE,'concrete','lr')
            bx(f,0,L,0,.10,h-.17,h,TRIM,'wood','blr')
            if lod:return
            for u in [0,L-.12]:bx(f,u,u+.12,0,.045,-.16,h-.18,TRIM,'wood','blr')
            for o in ops:
                l,r,z,t=[o[k] for k in ('x0','x1','z0','z1')]
                for x in [l-.075,r]:bx(f,x,x+.075,0,.05,z,t,TRIM,'wood')
                if o.get('door'):
                    bx(f,l-.2,r+.2,0,.2,t,t+.14,TRIM,'wood')
                    bx(f,l-.12,r+.12,0,.12,t+.14,t+.19,BOARD,'wood')
                    bx(f,l-.13,l-.05,0,.13,z+1.38,z+1.61,'#393639','metal')
                    for a in [l+.2,l+.56]:bx(f,a,a+.27,-.165,-.14,z+.14,z+.74,BOARD,'wood','')
        face(m,a,b,elevation)
    def gable(f,x,X,y,Y,e,r,col):
        mid=-.50 if x==-5.99 else (y+Y)/2
        for a,d in ([] if x==-5.99 else [(x,-1),(X,1)]):
            p=[(a,y,e),(a,Y,e),(a,mid,r)]
            f.poly(p[::d],'clapboard',col)
        low=e-.23*(r-e)/(mid-y)
        for a,h,c,k in [(y-.23,low,mid,r),(mid,r,Y+.23,low)]:
            if x==-5.99 and c>mid:c,k=3.89,2.95
            start=x-.16 if x!=-5.99 else -5.99
            f.extrude([(a,h-.035),(c,k-.035),(c,k+.09),(a,h+.09)],start,X+.16,'roof_asphalt',ROOF)
            for u in (() if x==-5.99 else (x-.18,X+.16)):
                f.extrude([(a,h-.13),(c,k-.13),(c,k+.03),(a,h+.03)],u,u+.02,'wood',TRIM)
    # Long ridge, central stack and five unevenly spaced bays.
    xs=[1.27,3.45,5.77,8.04,10.04]
    side((.45,-4.65),(10.86,-4.65),5.84,
         [sash(x-.45,3.43) for x in xs]+[sash(x-.45,.61) for x in xs if x!=5.77]+[door(5.32,.008)])
    side((10.86,3.66),(.45,3.66),5.84,[sash(x,z) for z in (.67,3.5) for x in (1.4,4,6.4,9)])
    side((10.86,-4.65),(10.86,3.66),5.84,[sash(x,z) for x in (2,6.25) for z in (.69,3.49)])
    side((.45,3.66),(.45,-4.65),5.84,[])
    gable(m,.45,10.86,-4.65,3.66,5.84,8.73,RED)
    m.box(4.92,6.14,-1.24,-.24,7.96,9.68,'brick','#824736')
    m.box(4.86,6.2,-1.3,-.18,9.64,9.8,'brick','#633d33')
    # Recessed entry under the connecting roof.
    side((-2.31,-3.91),(.45,-3.91),2.97,[door(1.52,.006)],BOARD)
    side((.45,3.65),(-2.31,3.65),3.055,[sash(1.36,.74)],BOARD)
    gable(m,-5.99,.45,-4.31,3.31,3.20,5.82,BOARD)
    for x,y,t in [(5.77,-4.65,.008),(-.79,-3.91,.006)]:
        m.box(x-.86,x+.86,y-1.04,y-.006,-.62,t,'stone',STONE)
        m.box(x-.56,x+.56,y-.07,y+.19,t+.005,t+.029,'wood',TRIM)
        m.box(x-.86,x+.86,y-1.37,y-1.03,-.59,t-.17,'stone','#857c73')
    for x,angle in [(.45,-math.pi/2),(10.86,math.pi/2)]:
        f=Mesh()
        bx(f,-.39,.39,-.01,.04,6.21,7.52,'#e1dfd1','wood','')
        for z in (6.27,6.9):q(f,-.33,.33,z,z+.56,.054,'#273337','glass')
        if not lod:bx(f,-.02,.02,.05,.08,6.26,7.46,'#c9c4ac','wood','')
        m.add(f,at=(x,-.5,0),yaw=angle)
    # Garage faces the drive. Clipped upper corners and a row of eight lights.
    side((-9.7,6.04),(-9.7,-4.65),3.02,[sash(3,.66),sash(7.62,.66)],BOARD)
    side((-2.31,-4.65),(-2.31,6.04),3.02,[sash(9,.69)],BOARD)
    side((-2.31,6.04),(-9.7,6.04),3.02,[sash(2,.75),sash(5.4,.75)],BOARD)
    f=Mesh()
    gable(f,-4.65,6.04,2.31,9.7,3.02,5.88,BOARD)
    m.add(f,yaw=math.pi/2)
    f=Mesh()
    for a,c in [(-9.7,-8.96),(-6.27,-5.69),(-3,-2.31)]:
        bx(f,a,c,-.21,0,-.83,2.14,BOARD,'board_batten','lr')
    bx(f,-9.7,-2.31,-.21,0,2.14,3.02,BOARD,'board_batten','lr')
    for x in [-7.615,-4.345]:
        bx(f,x-1.345,x+1.345,-.24,-.12,-.55,2.14,TRIM,'wood','')
        for s in [-1,1]:
            a=x+s*1.345
            f.poly([(a,0,1.75),(a,0,2.14),(a-s*.39,0,2.14)][::s],'wood',BOARD)
        if not lod:
            for j in range(8):
                u=x-1.27+j*.32
                q(f,u,u+.265,1.19,1.57,-.108,'#27262a','glass')
                for z in (-.25,.21,.67):bx(f,u,u+.26,-.12,-.09,z,z+.38,BOARD,'wood','')
    bx(f,-6.39,-5.62,0,.06,3.22,4.82,'#d7d3c4','wood','')
    for z in (3.3,4.04):q(f,-6.32,-5.69,z,z+.68,.075,'#263437','glass')
    for z in [5.17,5.28]:bx(f,-6.14,-5.87,0,.12,z,z+.08,'#bcb9a6','metal','')
    m.add(f,at=(0,-4.65,0))
    # Two vehicle thresholds feather into edge 5, B profile.
    def apron(x,high,toe):
        xs=[x-1.46,x,x+1.46]
        outer=[(u,-6.15,z) for u,z in zip(xs,toe)]
        inner=[(u,-4.48,z+.018) for u,z in zip(xs,high)]
        for j in (0,1):
            A,B,C,D=outer[j],outer[j+1],inner[j+1],inner[j]
            for triangle in [(A,B,C),(C,D,A)]:
                m.poly(triangle,'concrete','#837e78')
        loop=outer+inner[::-1]
        for a,c in zip(loop,loop[1:]+loop[:1]):
            m.poly([(*a[:2],-.63),(*c[:2],-.63),c,a],'concrete',STONE)
    apron(-7.615,[-.436,-.420,-.403],[-.518,-.502,-.486])
    apron(-4.345,[-.400,-.383,-.360],[-.482,-.466,-.441])
draw.angle=-86.9


def build(b,lod,m,pieces):
    local=Mesh()
    draw(local,b,lod,pieces)
    m.add(local,yaw=math.radians(draw.angle))
