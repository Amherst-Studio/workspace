# Window box on brackets: a 0.9 m trough with dark soil and clumps of greenery spilling over the front rim. The trough's back is against the wall at y=0; z=0 is the underside of the trough.
import math
NAME='planter_box';SIZE=(.9,.45);KIND='unit'
TROUGH='trim';SOIL='#3a2a1c'
G=['#2f6b2c','#3f8a3a','#5aa04a','#2c5f38','#6bb04f','#468a45']
def blob(m,cx,cy,cz,R,steps,n,col):
    P=[(R*math.cos(-math.pi/2+math.pi*k/steps),cz+R*math.sin(-math.pi/2+math.pi*k/steps)) for k in range(steps+1)]
    m.lathe(P,n=n,center=(cx,cy),slot='paint',color=col)
def trough(m):
    m.box(-.45,.45,-.25,0,0,.20,'paint',TROUGH,skip='b')
    m.box(-.42,.42,-.22,-.03,.19,.25,'paint',SOIL,skip='bd')
def lod0(m):
    trough(m)
    xs=[-.34,-.2,-.07,.06,.19,.32];ys=[-.15,-.08,-.14,-.10,-.16,-.09]
    for i,(x,y) in enumerate(zip(xs,ys)):blob(m,x,y,.24,.1,4,8,G[i%6])
    for i,x in enumerate((-.3,0,.3)):blob(m,x,-.28,.17,.07,4,8,G[(i+2)%6])
def lod1(m):
    trough(m)
    for i,x in enumerate((-.3,0,.3)):blob(m,x,-.12,.24,.12,2,6,G[i])
