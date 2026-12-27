"""Farmhouse with two cross gables above a continuous return veranda.
The back ell's openings are inferred from the scale of the main windows."""
from mesh import Mesh
from math import pi

NAME='northampton_return_veranda'
IDS=['toa-8952']


def build(b,lod,m,pieces):
    shell=Mesh()
    trim='#f6f4eb'
    siding='#ebe9e3'
    shingle='#939292'
    def block(x,X,y,Y,z,Z,slot='paint',c=trim):
        shell.box(x,X,y,Y,z,Z,slot,c)

    def gable(x,X,y,Y,ridge,e,h,side=False):
        def p(a,c,z):
            return (-c,a,z) if side else (a,c,z)
        for a,A,z,Z in [(x,ridge,e,h),(ridge,X,h,e)]:
            shell.poly([p(a,y,z),p(A,y,Z),p(A,Y,Z),p(a,Y,z)],'roof_asphalt',shingle)
            shell.poly([p(a,y,z-.09),p(a,Y,z-.09),p(A,Y,Z-.09),p(A,y,Z-.09)],"paint",trim)
            if z<Z:
                shell.poly([p(a,y,z-.09),p(a,y,z),p(a,Y,z),p(a,Y,z-.09)],"paint",trim)
            else:
                shell.poly([p(A,y,Z-.09),p(A,Y,Z-.09),p(A,Y,Z),p(A,y,Z)],"paint",trim)
            for c in (y,Y):
                shell.tube(p(a,c,z),p(A,c,Z),.084,n=3 if lod else 7,color=trim)
        for c,d in [(y+.16,1),(Y-.16,-1)]:
            shell.poly([p(x,c,e),p(X,c,e),p(ridge,c,h)][::d],'clapboard',siding)
    block(-4.07,4.76,-7.99,3.35,-1.55,.79,'stone','#72695f')
    block(-4.07,4.76,-7.99,3.35,.79,5.26,'clapboard',siding)
    gable(-4.29,4.98,-8.15,3.51,.23,5.26,8.19)
    block(-3.27,4.72,3.35,11.44,-1.56,.08,'stone','#716961')
    block(-3.27,4.72,3.35,11.44,.08,3.66,'clapboard',siding)
    gable(-1.98,3.05,3.07,11.6,.65,4.52,6.27)
    for x,X in [(-3.47,-1.78),(2.87,4.9)]:
        block(x,X,3.24,11.59,3.62,3.79,"roof_seam","#777471")
    block(4.76,6.34,-4.83,-2.01,-.82,3.85,'clapboard',siding)
    block(4.65,6.48,-4.94,-1.9,3.85,4.05,'roof_membrane','#686361')
    for y in (-5.58,.48):
        gable(y-1.39,y+1.34,1.54,4.28,y,5.24,6.95,True)
        block(-4.12,-2.3,y-1.16,y+1.16,5.06,5.24,"clapboard",siding)
    # Rear cross gable centred at y 7.16, class 6 peak 6.19 m.
    gable(6.18,8.14,-3.27,-.64,7.16,5.66,6.21,True)
    block(1.19,3.11,6.34,7.98,3.76,5.66,"clapboard",siding)
    block(-1.82,2.89,3.35,11.44,3.65,4.52,'clapboard',siding)
    block(.25,1.01,8.21,8.81,5.31,6.76,'brick','#835343')
    block(.17,1.09,8.13,8.89,6.76,6.91,'brick','#9c7458')

    def window(x,y,z,w,h,rot=0):
        win=Mesh()
        a=w/2
        win.box(-a-.084,a+.084,-.078,.018,-.11,h+.09,'paint',trim,'b')
        win.box(-a,a,-.098,-.07,0,h,'glass','#475359','b')
        win.box(-a,a,-.135,-.094,h*.47,h*.47+.057,'paint',trim,'b')
        if not lod:
            for j in (-a,a):
                win.box(j-.037,j+.037,-.16,-.047,-.03,h+.035,'paint',trim)
            win.box(-a-.14,a+.14,-.205,-.02,-.13,-.044,'paint',trim)
            win.box(-a-.11,a+.11,-.168,-.04,h+.04,h+.143,'paint',trim)
            for t in (.24,.74):
                win.box(-a,a,-.128,-.097,t*h,t*h+.024,'paint','#c7c7bc')
            win.box(-.016,.016,-.115,-.092,.02,h-.015,'paint','#c7c7bc')
        shell.add(win,(x,y,z),rot)

    for x in (-1.16,1.67):
        window(x,-7.99,4.64,.8,1.48)
    for x in (-.095,.56):
        window(x,-7.99,6.71,.49,.71)
    for x in (-2.11,.45):
        window(x,-7.99,1.54,1.01,1.72)
    for y in (-5.58,.48):
        window(-4.12,y,4.52,.81,1.51,-pi/2)
    for y in (-6.57,-4.42,-1.04,1.64):
        window(-4.07,y,1.45,1.01,1.77,-pi/2)
    for y in (-6.09,.55,2.31):
        window(4.76,y,1.55,.86,1.61,pi/2)
    for y in (5.04,8.06,10.24):
        window(-3.27,y,1,.96,1.32,-pi/2)
        window(4.72,y,1,.96,1.32,pi/2)
    for x in (-2.1,.67,3.34):
        window(x,11.44,.78,1.08,1.47,pi)
    window(.6,11.44,4.12,.87,1.16,pi)
    window(3.11,7.16,4.25,.9,1.03,pi/2)
    for y in (-4.14,-2.68):
        window(6.34,y,1.38,.72,1.63,pi/2)
    for x in (-4.1,4.63):
        block(x,x+.16,-8.06,-7.97,.79,5.24)
    # Veranda fascia and sloping zinc cover
    for x,X,y,Y,z,Z in [(-6.08,4.96,-10,-7.99,3.91,4.35),(-6.08,-3.97,-7.99,3.32,4.35,4.03)]:
        shell.extrude([(y,3.73),(Y,3.73),(Y,Z-.08),(y,z-.08)],x,X,'paint',trim)
        shell.extrude([(y,z-.08),(Y,Z-.08),(Y,Z),(y,z)],x-.045,X+.045,'roof_seam','#797b73')
        shell.box(x+.08,X-.08,y+.03,Y,.63,.82,'wood','#a39b89')
    block(-6,-4.05,-7.99,-7.96,.63,.82,'wood','#a39b89')
    for x,y in [(a,-9.73) for a in (-5.78,-3.4,-.95,1.64,4.62)]+[(-5.78,c) for c in (-6.74,-3.67,-.47,2.97)]:
        block(x-.19,x+.19,y-.19,y+.19,-1.14,.63,'stone','#8b8275')
        if lod:
            shell.tube((x,y,.82),(x,y,3.74),.099,n=5,color=trim)
        else:
            shell.lathe([(.145,.82),(.145,.98),(.105,1.01),(.105,1.53),(.129,1.59),
                         (.088,1.67),(.096,2.82),(.128,2.89),(.088,2.97),(.106,3.51),
                         (.162,3.58),(.162,3.75)],10,(x,y),color=trim)
            for sign in (-1,1):
                if -5.6<x<4.5:
                    shell.tube((x,y,3.28),(x+.42*sign,y,3.75),.045,n=5,color=trim)
    for x in (-4.09,4.76):
        block(x-.105,x+.1,-7.98,3.36,5.09,5.22)
    # Offset porch entry, count and position from the street photograph.
    block(2.62,3.99,-8.08,-7.98,.82,3.26)
    block(2.76,3.85,-8.14,-8.06,.84,3.09,'wood','#615747')
    block(2.87,3.74,-8.17,-8.12,1.94,2.98,'glass','#475052')
    block(2.58,4.02,-8.27,-8,.797,.88,'stone','#b3a89b')
    if not lod:
        for x in (2.89,3.34):
            block(x,x+.34,-8.19,-8.13,1,1.81,'wood','#7e6e5b')
        shell.tube((3.72,-8.15,1.85),(3.72,-8.28,1.85),.05,slot='metal',color='#ad8b50')
        block(2.21,2.39,-8.23,-7.98,2.6,2.96,'metal','#463c32')
        block(2.23,2.37,-8.25,-8.2,2.65,2.91,'lit_glass','#ffeaba')
    # Falling ground near the southwest end. Taper each successive tread.
    def step(x,i):
        slope=.035 if x<3.2 else .038
        ground=-.712-slope*(x-3.2)/1.09
        return .82-i*(.82-ground)/9
    for i in range(1,9):
        for left,right,inside in [(2.11,3.2,'r'),(3.2,4.29,'l')]:
            stair=Mesh()
            stair.box(left,right,-9.97-i*.32,-9.97-(i-1)*.32,-1.07,0,
                      'concrete','#999186',skip=inside)
            stair.v=[(x,y,step(x,i) if z==0 else z) for x,y,z in stair.v]
            shell.add(stair)
    for x in (2.16,4.24):
        for i in (0,4,8):
            y=-9.89-i*.32
            shell.tube((x,y,step(x,i)-.035),(x,y,step(x,i)+.88),.029,n=6,slot='metal',color='#333535')
        shell.tube((x,-9.89,step(x,0)+.88),(x,-12.45,step(x,8)+.88),.032,n=6,slot='metal',color='#333535')
    m.add(shell,yaw=-2.543069525)
