"""First storage building east of the office. See the right of the operator
photo for the open southwest unit, corner guard and ribbed south wall.
The east aisle is inferred. Survey-based folded roof with a short south fall.
"""
from math import atan2, pi, sin, cos
from mesh import Mesh

NAME = 'cloud_ma_112433_900488'
IDS = ['ma-112433_900488']
W = '#e4e5e1'
STEEL = '#bbbfbd'
CURTAIN = '#004038'


def loading_face(lod, west):
    f=Mesh()
    f.box(0,90.2,0,.35,-.25,.105,'concrete','#9c968d','bdlr')
    f.box(0,90.2,0,.28,2.73,3.20,'metal_panel',W,'bulr')
    f.box(0,90.2,-.085,.015,3.1,3.22,'metal',STEEL,'b')
    for j in range(28):
        x=(j+.5)*90.2/28
        left,right=x-1.29,x+1.29
        opened=west and j==27
        z=2.28 if opened else .115
        f.box(left,right,.105,.15,z,2.73,'metal',CURTAIN,'bulr')
        f.box(left+.01,right-.01,.054,.15,z-.03,z+.04,'metal',STEEL,'b')
        if opened:
            # A shallow shaded return behind the half-raised curtain.
            recess=Mesh()
            recess.box(left,right,.16,1.92,.105,2.73,"metal_panel","#393c38","fb")
            for indices,slot,color,_ in recess.f:
                f.poly([recess.v[i] for i in reversed(indices)],slot,color)
            f.poly([(left,1.92,.105),(right,1.92,.105),(right,1.92,2.73),
                    (left,1.92,2.73)],'metal_panel','#192223')
            for u in (left+.07,right-.07):
                f.box(u-.04,u+.04,.15,.27,.105,z,'metal',STEEL,'bd')
        if lod:
            continue
        for k in range(1,26):
            h=.12+.098*k
            if h>z+.05:
                f.extrude([(.105,h),(.075,h+.02),(.105,h+.054)],
                          left,right,'metal','#00342d',caps=False)
        for u in (left-.045,right+.045):
            f.box(u-.035,u+.035,-.03,0,.11,2.72,'metal',STEEL,'b')
        if not opened:
            f.box(right-.19,right+.048,-.046,.12,.85,.94,'metal','#a5a6a2','b')
            f.box(right-.115,right-.045,-.086,-.046,.78,.9,'metal','#907a52','b')
    for k in range(29):
        x=k*90.2/28
        f.box(max(0,x-.320714),min(90.2,x+.320714),0,.2,.105,2.73,
              'metal_panel',W,'bud'+('l' if k==0 else 'r' if k==28 else ''))
        if not lod and k in (5,11,17,23,27):
            f.box(x-.06,x+.06,-.1,0,.16,3.1,'metal',W,'bu')
            f.tube((x,-.05,.19),(x,-.21,.1),.06,n=6,slot='metal',color=STEEL)
    return f


def build(b,lod,m,pieces):
    body=Mesh()
    for s in (-1,1):
        body.add(loading_face(lod,s<0),(6.25*s,-45.1*s,0),s*pi/2)
        end=Mesh()
        end.box(-6.25,6.25,0,.2,-.25,3.2,'metal_panel',W,'budlr')
        end.poly([(-6.25,0,3.2),(6.25,0,3.2),(0,0,3.35-.015*s)],'metal',W)
        end.box(-6.25,6.25,-.056,0,2.57,2.62,'metal',STEEL,'b')
        if not lod:
            for i in range(-20,21):
                x=i*.3048
                end.extrude([(-.042,.07),(0,.07),(0,3.17),(-.042,3.17)],
                            x-.02,x+.02,'metal',W)
            for x in (-5.9,-3,0,3,5.9):
                end.box(x-.06,x+.06,-.072,-.043,2.71,2.79,'metal','#898e89','b')
            end.box(-6.24,6.24,-.06,0,.045,.13,'metal',STEEL,'b')
        if s>0:
            end.box(-.12,.12,-.19,-.05,2.83,3.00,"metal","#484949","b")
            end.box(3.58,3.93,-.19,-.04,.64,1.31,"metal","#989d9c","b")
            end.box(3.68,3.76,-.12,-.04,.06,.64,"metal",STEEL,"bu")
        body.add(end,(0,-45.1*s,0),0 if s>0 else pi)
    for x in (-6.25,6.25):
        # Split planes at the change of pitch along the ridge.
        a,c=(x,0) if x<0 else (0,x)
        for y,t,r,q in [(-45.1,-35,3.335,3.365),(-35,45.1,3.365,3.365)]:
            A=(a,y,r if a==0 else 3.2)
            B=(c,y,r if c==0 else 3.2)
            C=(c,t,q if c==0 else 3.2)
            D=(a,t,q if a==0 else 3.2)
            body.poly([A,B,C],'roof_seam','#c3c5c1')
            body.poly([A,C,D],'roof_seam','#c3c5c1')
    for x in (-6.4,6.4):
        octagon=[(x+.105*cos(i*pi/4),-45.19+.105*sin(i*pi/4)) for i in range(8)]
        for a,b1 in zip(octagon,octagon[1:]+octagon[:1]):
            body.poly([(*a,-.18),(*b1,-.18),(*b1,1.12),(*a,1.12)],'paint','#ffaf00')
        body.poly([(*a,1.12) for a in octagon],'paint','#ffaf00')
    m.add(body,yaw=atan2(1.13,12.45))
