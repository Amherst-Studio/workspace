"""West Common cross gables. East glazed porch and south return from tour p44.
Laser sections locate north projection and low rear wing. Back bays inferred."""
from mesh import Mesh
from math import pi

NAME='common_sleeping_porch'
IDS=['ma-109583_899330']

def build(b,lod,m,pieces):
    a=Mesh()
    B=a.box
    wall='#faf6ea'
    edge='#fffdf1'
    grey='#505358'
    glass='#38444a'

    def block(x,X,y,Y,e):
        B(x,X,y,Y,-.53,.26,'stone','#736c63')
        B(x,X,y,Y,.26,e,'clapboard',wall)

    def gable(o,x,X,y,Y,r,e,z):
        o.extrude([(y,e),(r,z),(Y,e)],x,X,'clapboard',wall)
        p=[(y-.26,e-.19),(r,z),(Y+.26,e-.19)]
        o.extrude(p+[(j,k+.16) for j,k in reversed(p)],x-.24,X+.24,'roof_asphalt',grey)
        for u in (x-.22,X+.06):
            o.extrude(p+[(j,k-.13) for j,k in reversed(p)],u,u+.16,'paint',edge)
    # East ridge, intersecting north gable and low rear extension
    block(-1.12,9.89,-2.24,5.49,6.16)
    gable(a,-1.12,9.89,-2.24,5.49,.97,6.16,8.89)
    block(-12.06,-.97,-5.76,3.16,3.05)
    gable(a,-12.06,-.97,-5.76,3.16,-2.03,3.05,5.47)
    cross=Mesh()
    cross.box(-4.13,6.66,-5.18,1.09,-.54,.28,'stone','#70695d')
    cross.box(-4.13,6.66,-5.18,1.09,.28,5.94,'clapboard',wall)
    gable(cross,-4.13,6.66,-5.18,1.09,-2.96,5.94,8.12)
    a.add(cross,yaw=pi/2)
    B(-2.06,-1.46,-2.8,-2.18,5.1,6.65,'brick','#926654')
    B(-2.13,-1.39,-2.87,-2.11,6.61,6.78,'brick','#784c43')
    a.extrude([(-5.8,3.32),(-2.05,6.74),(1.8,3.32)],-2.56,.37,"roof_asphalt",grey)
    light_yard=0
    # Enclosed L porch, shed roofs meet below the projecting upper lights
    block(9.85,11.43,-4.17,5.5,3.01)
    block(5.16,9.85,-4.17,-2.23,2.98)
    a.extrude([(-4.42,2.99),(-2.17,2.99),(-2.17,3.93),(-4.42,3.16)],5.07,9.88,'roof_asphalt',grey)
    def shed(x,X,y,Y,z,Z):
        s=Mesh()
        s.extrude([(-X,z-.13),(-x,z-.13),(-x,Z),(-X,z)],y,Y,'roof_asphalt',grey)
        a.add(s,yaw=pi/2)
    shed(9.26,11.71,-4.38,5.73,3.18,3.92)
    bay_face=10.97
    B(9.85,bay_face,-2.18,1.52,3.55,5.91,'clapboard',wall)
    a.extrude([(-2.37,5.91),(-.36,6.39),(1.72,5.91)],9.29,11.16,'roof_asphalt',grey)
    B(11.41,11.58,-4.22,5.58,2.89,3.05,'paint',edge)
    B(10.97,11.08,-2.23,1.57,5.76,5.91,'paint',edge)

    def light(x,y,z,w,h,angle=pi/2):
        p=Mesh()
        P=p.box
        u=w/2
        P(-u,u,-.08,.012,z,z+h,'paint',edge)
        P(.085-u,u-.085,-.095,-.076,z+.095,z+h-.095,'glass',glass)
        if not lod:
            P(-u-.04,u+.04,-.16,0,z-.04,z+.035,'paint',edge)
            P(-u+.04,u-.04,-.14,-.09,z+.49*h,z+.49*h+.055,'paint',edge)
            for d in [-1,1]:
                P(d*u,d*(u-.075),-.13,-.07,z+.04,z+h-.02,'paint',edge)
        a.add(p,(x,y,0),angle)
    for y in [-3.55,-2.33,-1.23,1.36,2.49,3.69,4.89]:
        light(11.43,y,1.06,.77 if abs(y)<1.4 else 1.04,1.66)
    for y in [-1.46,-.33,.8]:light(10.97,y,4.08,1.1,1.55)
    light(9.89,2.96,4.17,.92,1.53)
    light(9.89,1,6.79,.7,1.18)
    for x in [5.77,7.01,8.25,9.47,10.7]:light(x,-4.17,1.03,.99,1.61,0)
    for x in [1,3.03]:light(x,-4.13,4.15,.93,1.5,0)
    light(5.18,-3.29,4.13,.82,1.5)
    light(10.41,-2.18,4.08,.88,1.55,0)
    light(10.41,1.52,4.08,.88,1.55,pi)
    for x in [.43,2.27,4.04]:light(x,-4.13,.96,.9,1.51,0)
    B(11.44,11.64,-.69,.83,2.73,2.84,"paint",edge)
    B(11.43,11.62,-4.19,5.53,.32,.44,"paint",edge)
    B(11.43,11.59,-4.18,-.57,.86,.98,"paint",edge)
    B(11.43,11.59,.68,5.48,.86,.98,"paint",edge)
    for x in [-10,-7.42,-4.85]:
        light(x,-5.76,.92,1,1.51,0)
        light(x,3.16,.89,.96,1.54,pi)
    for x in [.21,2.2,3.92,6.43,8.48]:
        for z in [.97,4.16]:light(x,6.66 if x<5 else 5.49,z,.93,1.5,pi)
    for y in [-4,-1.45,1.38]:light(-12.06,y,.92,.95,1.51,-pi/2)
    light(-1.12,4.28,4.07,.91,1.5,-pi/2)
    light(-1.12,4.28,1.02,.91,1.5,-pi/2)
    light(-12.06,-2.03,3.46,.61,.78,-pi/2)
    light(7.73,-2.24,4.15,.93,1.54,0)
    # East storm door, tall top light and graduated masonry treads
    B(11.42,11.56,-.54,.67,.39,2.74,'wood',edge)
    B(11.56,11.59,-.34,.47,1.17,2.49,'glass',glass)
    B(11.56,11.601,-.36,.49,.53,1.06,'paint','#dbd6c7')
    for j in range(3):
        B(11.39,12.58-.32*j,-.83,.98,-.56 if j==0 else .08+(j-1)*.17,.08+j*.17,'stone','#90877b')
    if not lod:
        B(11.57,11.69,-.46,-.39,1.29,1.51,'metal','#645643')
        for y in [-4.12,-.64,.79,5.44]:
            B(11.4,11.61,y-.068,y+.068,.29,2.86,'paint',edge)
    B(-3.52,-2.35,-5.88,-5.74,.22,2.57,'paint',edge)
    B(-3.39,-2.48,-5.91,-5.88,1.39,2.4,'glass',glass)
    B(-3.75,-2.1,-6.75,-5.75,-.45,.065,"stone","#8c8173")
    B(-1.02,-.85,-5.56,-4.35,.27,2.47,"paint",edge)
    B(-.85,-.82,-5.44,-4.47,1.49,2.28,"glass",glass)
    B(-1.05,-.18,-5.66,-4.25,-.46,.09,"stone","#928677")
    B(-1.04,-.47,-5.62,-4.29,.09,.26,"stone","#91867c")
    B(-3.7,-2.15,-6.42,-5.72,-.41,.23,'stone','#8d8276')
    m.add(a,yaw=.016)
