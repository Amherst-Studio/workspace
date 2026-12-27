"""East Street. Coordinates along the long north wall and perpendicular to it."""
from mesh import Mesh
from math import pi

NAME = 'cloud_ma_110879_899555'
IDS = ['ma-110879_899555']
cream, white, dark = '#f1dfbf', '#ede9d9', '#393736'
glass, concrete = '#34434a', '#938c7e'

def build(b, lod, m, pieces):
    a = Mesh()
    box = a.box
    # Extrude the unequal main slopes and the lower east gable along the street normal.
    def hall(l,r,s,n,ridge,h,left,right,roof):
        box(l,r,s,n,-.36,.34,'concrete',concrete)
        a.extrude([(s,.34),(n,.34),(n,right-.09),(ridge,h-.09),(s,left-.09)],l,r,'clapboard',cream)
        for y,z,d in [(s,left,-.29),(n,right,.23)]:
            end = y+d
            e = z+d*(z-h)/(y-ridge)
            profile = [(ridge,h),(end,e),(end,e-.14),(ridge,h-.14)]
            a.extrude(profile,l-.18,r+.18,'roof_asphalt',roof)
            for x in (l-.2,r+.18):
                a.extrude([(ridge,h+.01),(end,e+.01),(end,e-.18),(ridge,h-.18)],x,x+.02,'paint',white)
            box(l-.16,r+.16,end-.036,end+.036,e-.18,e,'paint',white)
        for x in (l,r):
            for y,z in [(s,left),(n,right)]:
                if x==l==3.15 and y==n: continue
                box(x-.05,x+.05,y-.05,y+.05,.32,z-.1,'paint',white)
    hall(-9.11,3.15,-2.90,5.27,.32,7.19,4.87,4.0,'#c7b19e')
    hall(3.15,11.14,-.51,5.27,1.52,4.74,3.63,2.98,'#b9a595')
    # Cross gable over the south door. Its east eave runs into a low shed.
    box(-4.92,1.62,-8.24,-2.9,-.32,.36,'concrete','#91877a')
    box(-4.92,1.62,-8.24,-2.9,.36,3.14,'clapboard',cream)
    gable=Mesh()
    gable.extrude([(-4.92,3.14),(1.62,3.14),(-2,4.79)],2.90,8.24,'clapboard',cream)
    gable.extrude([(-5.11,3.02),(-2,4.78),(1.81,3.02),(1.81,2.99),(-2,4.75),(-5.11,2.99)],8.23,8.47,"paint",white)
    a.add(gable,yaw=-pi/2)
    for x in (-5.13,1.83):
        p=Mesh()
        p.extrude([(-2,4.92),(x,3.15),(x,3.0),(-2,4.77)],2.89,8.46,'roof_asphalt','#b5a18e')
        # Painted underside of the rake and boxed eave return into the wall.
        wall = -4.91 if x < 0 else 1.61
        box(x+.015 if x<0 else x-.015,wall,-8.44,-2.91,2.99,3.035,'paint',white)
        p.extrude([(-2,4.93),(x,3.16),(x,2.97),(-2,4.74)],8.46,8.5,'paint',white)
        a.add(p,yaw=-pi/2)
        box(x-.035,x+.035,-8.45,-2.93,2.98,3.14,'paint',white)
    box(1.62,4.02,-5.78,-.51,-.34,.38,'concrete',concrete)
    a.extrude([(-5.78,.38),(-.51,.38),(-.51,3.55),(-3.2,4.18),(-5.78,3.35)],1.62,4.02,'clapboard','#efddbb')
    a.extrude([(-6,3.39),(-3.2,4.32),(-.45,3.68),(-.45,3.53),(-3.2,4.17),(-6,3.24)],.1,4.19,'roof_asphalt','#bda692')
    box(.2,4.2,-6.06,-6,3.21,3.39,'paint',white)
    box(-2.91,-2.12,-.26,.34,6.6,8,'brick','#895343')
    box(-2.95,-2.08,-.3,.36,7.96,8.07,'stone','#776659')

    def opening(x,y,angle,w,z,h,count=1,door=False):
        f=Mesh()
        def board(l,r,b,t,depth,col=white,mat='paint'):
            f.box(l,r,-depth,-depth+.036,b,t,mat,col)
        u=w/2
        if lod:
            board(-u,u,0,h,.04,glass if not door else white,'glass' if not door else 'paint')
        else:
            board(-u,u,.008,h-.005,.04,dark)
            if door:
                board(.045-u,u-.045,.04,h-.065,.075,white)
                board(.11-u,u-.11,.15,.83,.09,'#c5c1b5')
                f.tube((u-.14,-.09,.94),(u-.14,-.16,.94),.042,slot='metal',color=dark)
            for k in range(count):
                l=-u+k*w/count
                r=l+w/count
                bottom=.98 if door else .045
                board(l+.04,r-.04,bottom,h-.04,.095,glass,'glass')
                board(l-.036,l+.036,0,h,.14)
                for fraction in (() if door else (.33,.67)):
                    mid=l+(r-l)*fraction
                    board(mid-.009,mid+.009,bottom-.025,h-.02,.115)
                for fraction in ((.68,) if door else (.32,.64,.82)):
                    mid=bottom+(h-bottom)*fraction
                    board(l+.03,r-.03,mid-.012,mid+.012,.12)
            board(u-.036,u+.036,0,h,.14)
            board(-u-.055,u+.055,h,h+.074,.15)
            board(-u-.06,u+.06,-.065,.018 if door else 0,.17)
        a.add(f,(x,y,z),angle)

    west,east=-pi/2,pi/2
    opening(-9.11,.25,west,1.93,4.23,1.12,2)
    opening(-9.11,3.62,west,.81,1.19,1.52)
    box(-9.51,-9.1,-2.24,.76,1.08,2.91,'paint','#e5ddc3')
    opening(-9.51,-.74,west,2.77,1.19,1.55,4)
    opening(-6.93,-2.9,0,.85,1.48,1.24)
    opening(-4.92,-6.04,west,1.31,1.45,1.05,2)
    for y in (-6.98,-5.1):
        box(-5.01,-4.93,y-.18,y+.18,1.38,2.58,'paint','#f0e2c0')
    opening(-1.78,-8.24,0,.96,.52,2.13,door=True)
    opening(1.62,-7.01,east,1.66,1.57,1.03,2)
    opening(2.83,-5.78,0,1.68,1.41,1.17,2)
    opening(4.02,-4.48,east,1.35,1.38,1.17,2)
    opening(4.02,-1.47,east,.99,.32,2.13,door=True)
    opening(3.15,.27,east,1.82,4.88,1.01,2)
    for x in (5.35,7.56,9.77):
        opening(x,-.51,0,1.94,1.02,1.64,3)
    opening(11.14,1.44,east,2.92,1,1.64,4)
    opening(11.14,4.02,east,1.42,1,1.64,2)
    for x in (-7.1,-3.8,.64,5.6,9.24):
        opening(x,5.27,pi,1.48,1.14,1.38,2)

    # The approach turns across the south face of the enclosed porch.
    box(4.02,5.56,-2.65,-.59,-.26,.313,'wood','#9e876a')
    # Match the landing, then ease the last rail bay down to driveway grade.
    def rise(x):
        return .313 - (x-5.56)*.082 - max(0,x-9.61)*.001
    ramp=Mesh()
    deck=[(x,rise(x)) for x in (5.56,9.61,10.96)]
    ramp.extrude(deck+[(x,z-.14) for x,z in reversed(deck)],.97,2.42,'wood','#aa967b')
    a.add(ramp,yaw=-pi/2)
    for y in (-2.39,-1):
        for j in range(5):
            x=5.56+1.35*j
            box(x-.048,x+.048,y-.05,y+.05,-.29,rise(x)+.92,'paint',white)
            if j==4: break
            a.tube((x,y,rise(x)+.86),(x+1.35,y,rise(x+1.35)+.86),.043,n=6,color=white)
            if not lod:
                for k in range(1,10):
                    t=x+k*.135
                    box(t-.018,t+.018,y-.019,y+.019,rise(t),rise(t)+.86,'paint',white)
    drive = -.056
    step = (.513-drive)/3
    for j in range(3):
        box(-2.54,-1.02,-9.38+j*.32,-9.06+j*.32 if j<2 else -8.24,-.22,drive+step*(j+1),'concrete',concrete)
    for x in (-2.49,-1.07):
        for y,z in [(-9.29,drive+step+.867),(-8.62,1.38),(-8.27,1.38)]:
            box(x-.025,x+.025,y-.025,y+.025,-.18,z,'metal',dark)
        a.tube((x,-9.29,drive+step+.867),(x,-8.62,1.38),.03,n=6,slot='metal',color=dark)
        a.tube((x,-8.62,1.38),(x,-8.27,1.38),.03,n=6,slot='metal',color=dark)
    if not lod:
        box(-1.89,-1.67,-8.36,-8.24,2.95,3.07,'metal',dark)
        box(-1.85,-1.71,-8.35,-8.26,2.83,2.96,'glass','#f9edc1')
        for x in (-4.9,1.59):
            box(x-.048,x+.048,-8.28,-8.18,.3,3.16,'paint',white)
    m.add(a,yaw=.0465)
