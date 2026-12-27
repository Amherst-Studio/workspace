"""Painted gables west of Dana. Amherst card 2034 shows the porch,
bands, attic pair and western stack. Spring 2024 planes and low rear
platform measured. Rear openings, brackets and hardware inferred."""
from mesh import Mesh
from math import radians, sin, cos, pi

NAME='cloud_toa_17018'
IDS=['toa-17018']


def build(b,lod,m,pieces):
    house=Mesh()
    box=house.box
    blue,navy,white='#ccced7','#314c70','#eee9e0'
    slate,plum='#554e59','#98295e'
    def face(x,y,yaw,w,h,bays):
        g=Mesh()
        g.poly([(0,0,-1.49),(w,0,-1.49),(w,0,.55),(0,0,.55)],'brick','#985c4d')
        def siding(a,c,z,t):
            if c>a and t>z:
                g.poly([(a,0,z),(c,0,z),(c,0,t),(a,0,t)],'wall_shingle',blue)
        for level in range(2):
            bottom,top=(.55,min(3.78,h)) if not level else (3.78,h)
            if top<=bottom:continue
            last=0
            for u,width,kind in bays:
                if (kind=='upper' and not level) or (kind in ('door','low') and level):continue
                a,c=u-width/2,u+width/2
                siding(last,a,bottom,top)
                last=c
                z,t=(4.45,6.18) if level else (.68,2.86) if kind=='door' else (1.12,2.91)
                if t>top:
                    siding(a,c,bottom,top)
                    continue
                door=z<1
                siding(a,c,bottom,z)
                d=0 if lod else .14
                g.poly([(a,d,z),(c,d,z),(c,d,t),(a,d,t)],'wood' if door else 'glass',navy if door else '#364550')
                if not lod:
                    for l in [a,c]:g.box(l-.073,l+.073,-.05,.17,z,t,'wood',white)
                    for v in [z,t]:g.box(a-.095,c+.095,-.1,.16,v-.065,v+.065,'wood',white)
                    g.box(a-.119,c+.119,-.15,.1,t+.064,t+.108,'wood',navy)
                    if door:
                        g.box(a+.13,c-.13,.079,.15,z+.88,t-.18,'glass','#4a5554')
                        g.box(a+.12,c-.12,.083,.14,z+.13,z+.72,'wood','#526986')
                        g.tube((c-.125,-.07,z+.94),(c-.125,.13,z+.94),.046,n=8,color='#bf9255')
                    else:
                        g.box(a,c,.048,.148,z+.82,z+.866,'wood',white)
                siding(a,c,t,top)

            siding(last,w,bottom,top)
        for l in ([.1,w-.1] if w>1 else []):g.box(l-.061,l+.061,-.07,.023,.54,h,'wood',white,skip='du')
        house.add(g,(x,y,0),radians(yaw))

    def pitched(center,start,stop,half,peak,k,bed,cross=False,end_inset=.18):
        g=Mesh()
        z=peak-half*k
        g.extrude([(-half,z),(0,peak),(half,z),(half,z-.17),(0,peak-.17),(-half,z-.17)],
                  start,stop,'roof_asphalt',slate)
        for u in (-half,half):
            g.box(start+.01,stop-.01,u-.055,u+.055,z-.21,z-.03,'wood',navy)
        # Carry the end into its supporting wall. Full-depth side cheeks
        # close the dormers where they emerge from the main roof.
        span=half-.17
        shoulder=z+.17*k-.16
        g.extrude([(-span,bed),(span,bed),(span,shoulder),(0,peak-.16),
                   (-span,shoulder)],start+.18,stop-end_inset,'wall_shingle',blue)
        if cross:house.add(g,(0,center,0))
        else:house.add(g,(center,0,0),pi/2)

    pitched(.36,-6.84,4.81,4.56,10.5,.816,6.58,end_inset=.04)
    pitched(.23,-4.58,-1.25,2.76,9.17,.87,6.56,True)
    pitched(2.21,2.11,5.68,2.67,8.95,.815,6.6,True)
    pitched(-3.78,2.38,4.61,1.61,9.53,1.12,6.85,True)
    face(-3.86,-6.54,0,8.53,6.89,[(1.14,.94,'upper'),(2.41,1,'low'),(3.14,.94,'upper'),(5.03,1.09,'door'),(6.05,1.02,'upper'),(7.24,1.03,'low')])
    face(-3.86,4.5,-90,11.04,6.91,[(1.45,.97,''),(4.62,1,''),(8.09,1.02,'')])
    face(4.67,-6.54,90,6.38,6.87,[(1.87,.97,''),(4.67,.92,'')])
    face(5.45,-.16,90,4.89,6.96,[(1.36,.9,''),(3.7,.9,'')])
    face(4.67,-.16,0,.78,6.89,[])
    face(5.45,4.73,180,9.12,6.88,[(1.65,.91,''),(4.86,.88,''),(7.66,.97,'')])
    face(-3.67,4.73,180,.19,6.91,[])
    face(-3.86,4.73,-90,.23,6.91,[])
    # Front pediment with horizontal fishscale courses and paired attic sash.
    for i,col in enumerate([navy,'#dcb7bd','#ecd5d9','#c5d9e3','#e6bdc7','#be9098','#eec8cd','#f6d3d3',plum,plum,plum,plum]):
        z=6.89+.29*i
        a=(10.39-z)/.816
        c=max(.01,a-.29/.816)
        house.poly([(.36-a,-6.73,z),(.36+a,-6.73,z),(.36+c,-6.73,z+.29),(.36-c,-6.73,z+.29)],'wall_shingle',col)
    for x in (-.01,.73):
        box(x-.364,x+.364,-6.799,-6.718,7.54,8.96,'wood',white)
        box(x-.249,x+.249,-6.821,-6.787,7.66,8.84,'glass','#344351')
        if not lod:box(x-.25,x+.25,-6.849,-6.811,8.19,8.24,'wood',white)
    house.tube((.36,-6.87,9.44),(.36,-6.7,9.44),.338,n=20,color=white)
    house.tube((.36,-6.898,9.44),(.36,-6.85,9.44),.275,n=20,slot='glass',color='#20263d')
    box(-4.02,4.74,-6.937,-6.51,6.74,6.9,'wood',white)
    for s in (-1,1):
        house.tube((.36,-6.871,10.46),(.36+4.55*s,-6.871,6.75),.103,n=6,color=navy)
        if not lod:
            for j in range(8):
                x=.36+s*(.48+.294*j)
                z=10.46-abs(x-.36)*.816-.285
                for k in range(9):
                    def point(t):
                        return (x+.136*cos(t),-6.902,z+.136*sin(t))
                    house.tube(point(k*2*pi/9),point((k+1)*2*pi/9),.025,n=5,color=white)
    # Wrap at the west. Low outer shed, raised gable over the stair.
    box(-3.86,4.69,-8.26,-6.5,.44,.67,'wood',navy)
    box(-.01,2.35,-8.57,-8.22,.45,.664,'wood',navy)
    for x in [-3.68,-1.82,-.03,2.37,4.52]:
        box(x-.102,x+.102,-8.22,-8.01,-.46,1.51,'wood',white)
        box(x-.115,x+.115,-8.24,-8,1.49,1.66,'wood',navy)
        house.tube((x,-8.1,1.64),(x,-8.1,3.59),.086,n=8,color=white)
        if not lod:
            for z in [1.75,2.43,3.16,3.46]:
                house.tube((x,-8.1,z),(x,-8.1,z+.095),.13,n=8,color=navy)
            for side in [-1,1]:
                house.tube((x,-8.11,3.03),(x+.43*side,-8.11,3.56),.058,n=6,color=white)
    box(-3.99,4.84,-8.36,-8,3.52,3.74,'wood',navy)
    # Bridge the shed underside to the bearing over the porch posts.
    house.extrude([(-8.35,3.72),(-8.01,3.72),(-8.01,3.87),(-8.35,3.77)],
                  -3.975,4.825,'wood',navy)
    for v in (0,1):
        y=-8.77 if not v else -6.42
        box(-4,4.8,y,y+.09,3.68 if not v else 4.31,3.83 if not v else 4.46,'wood',white)
    house.extrude([(-8.79,3.79),(-6.4,4.48),(-6.4,4.32),(-8.79,3.63)],-4.05,4.86,'roof_asphalt','#646272')
    pitched(1.17,-8.88,-6.42,1.38,4.93,.78,3.615)
    for j in range(3):
        box(.14,2.2,-8.86-j*.29,-8.57-j*.29,-.48,.481-j*.18,'wood',navy)
    for x in (.13,2.21):
        box(x-.068,x+.068,-9.46,-9.33,-.34,1.02,'wood',white)
        house.tube((x,-9.42,1.02),(x,-8.16,1.59),.066,n=6,color=white)
        if not lod:
            for j in range(9):
                y=-9.36+.13*j
                box(x-.024,x+.024,y,y+.05,.081+.056*j,1.07+.06*j,'wood',white)
    for l,r in [(-3.67,-.04),(2.38,4.49)]:
        for z in (.81,1.47):
            box(l,r,-8.178,-8.05,z,z+.069,'wood',white)
        if not lod:
            for j in range(1,int((r-l)/.139)):
                x=l+j*.139
                box(x-.019,x+.019,-8.145,-8.098,.86,1.49,'wood',white)
    # West sunroom and the rear gabled link above the long low deck.
    face(-7.21,2.33,-90,3.9,3.44,[(.85,.94,''),(2.12,.88,''),(3.21,.77,'')])
    face(-7.21,-1.57,0,3.35,3.43,[(1.68,1.25,'')])
    face(-5.29,2.33,180,1.92,3.45,[])
    face(-5.29,3.17,-90,.84,3.45,[])
    face(-3.86,3.17,180,1.43,3.45,[])
    for l,r,end in [(-7.33,-5.22,2.44),(-5.22,-3.75,3.26)]:
        box(l,r,-1.68,end,3.39,3.64,'roof_membrane',slate,skip='r' if l<-6 else 'l')
    pitched(-.22,4.53,7.21,1.72,4.92,.77,3.415)
    box(-1.78,1.34,4.69,7,-1.475,3.59,'clapboard',blue)
    box(-1.79,2.46,4.7,10.74,1.46,1.68,'wood','#897665')
    for x in (-1.68,2.33):
        for y in (5.06,7.88,10.61):
            box(x-.09,x+.09,y-.09,y+.09,-1.49,2.69,'wood',navy)
        box(x-.052,x+.052,4.75,10.73,2.68,2.76,'wood',white)
        if not lod:
            for j in range(29):
                y=4.936+j*.2
                box(x-.025,x+.025,y,y+.045,1.65,2.72,'wood',white)
    for z in (1.81,2.65):
        box(-1.72,2.37,10.56,10.65,z,z+.067,'wood',white)
    if not lod:
        for j in range(19):
            x=-1.5+j*.2
            box(x,x+.045,10.57,10.62,1.66,2.69,'wood',white)
        box(-.73,.23,7.073,7.106,2.53,3.44,'glass','#3d4847')
        box(-1.07,-.91,7.02,7.16,2.96,3.29,'lit_glass','#f2dfab')
        box(.21,.4,-6.76,-6.52,2.29,2.64,'lit_glass','#fae4bb')
        for x in (-3.79,4.59):
            house.tube((x,-6.69,.21),(x,-6.69,6.71),.056,n=8,color=white)
        for j in range(4):
            z=3.83+j*.21
            half=(4.84-z)/.78
            house.poly([(1.17-half,-8.754,z),(1.17+half,-8.754,z),(1.17+half-.27,-8.754,z+.21),(1.17-half+.27,-8.754,z+.21)],'wall_shingle',['#e4b5c0','#e6d3d5','#bdd0da','#d597b0'][j])
    box(-.86,.35,6.99,7.08,1.68,3.78,'wood',navy)
    for x,y,z in [(-3.94,-5.49,9.85),(-1.43,3.17,10.17)]:
        box(x-.29,x+.29,y-.34,y+.34,-.64 if x < -3 else .23,z,'brick','#864c43')
        box(x-.34,x+.34,y-.4,y+.4,z,z+.13,'concrete','#ab978e')
    m.add(house,yaw=radians(26))
