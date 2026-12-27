"""Loop-drive building immediately south of First Congregational Church.
MEASURED USGS spring 2024 cross gable, tall stack, west porch and rear shed.
FOUND https://www.redfin.com/MA/Hadley/home/16280441 exterior frames 0,1,2,30.
INFERRED window sizes and approach levels. MADE UP north openings and drainage.
"""
import math
from mesh import Mesh

NAME = 'cloud_ma_110299_899572'
IDS = ['ma-110299_899572']
LAP = '#e8e3d9'
TRIM = '#b4a171'
EAVE = '#f3ebd9'
SLATE = '#a69ca3'
DARK = '#534035'
GLASS = '#41505a'
BRICK = '#874c3f'


def build(b, lod, m, pieces):
    a = Mesh()
    box = a.box
    # West porch and rear ell are independently seated on the brick base.
    def mass(x,X,y,Y,h):
        box(x,X,y,Y,-.59,.48,'brick',BRICK)
        box(x,X,y,Y,.48,h,'clapboard',LAP)

    def gable(x,X,y,span,z,high,turn=False,material=SLATE):
        p=Mesh()
        p.extrude([(y-span,z),(y+span,z),(y,high)],x,X,'clapboard',LAP)
        e=span+.22
        low=z-.22*(high-z)/span
        # Only the main roof runs north–south. Carry its west drip edge
        # over the canted faces and retain the measured slope inboard.
        west = y+e+.44 if turn else y+e
        toe = low-.085 if turn else low
        outer = [(y+e,low),(west,toe)] if turn else [(west,toe)]
        prof=[(y-e,low),(y,high),*outer,
              *((v,h+.14) for v,h in reversed(outer)),(y,high+.14),(y-e,low+.14)]
        p.extrude(prof,x-.2,X+.2,'roof_slate',material)
        for edge in (x-.235,X+.235):
            p.extrude([(v,h-.04) for v,h in prof],edge-.035,edge+.035,'paint',TRIM)
        for v,base in ((y-e,low),(west,toe)):
            p.box(x-.185,X+.185,v-.07,v+.07,base-.13,base-.002,'paint',EAVE)
        a.add(p,yaw=math.pi/2 if turn else 0)

    def sash(x,y,z,w,h,angle,door=False):
        p=Mesh()
        # Reveal depth is measured from the outer casing to the inner sash.
        l,r=-w/2,w/2
        p.box(l+.024,r-.024,-.042,.012,z+.012,z+h-.012,'glass',GLASS)
        if lod:
            p.box(l-.08,r+.08,-.112,-.041,z+h,z+h+.1,'paint',TRIM)
        else:
            for t in (l,r):
                p.box(t-.06,t+.06,-.156,.016,z,z+h,'wood',TRIM)
                p.box(t-.024,t+.024,-.171,-.156,z,z+h,'paint',EAVE)
            p.box(l-.1,r+.1,-.177,.02,z+h,z+h+.112,'wood',TRIM)
            p.box(l-.12,r+.12,-.19,.01,z+h+.112,z+h+.146,'paint',EAVE)
            p.box(l-.09,r+.09,-.185,.013,z-.081,z,'wood',TRIM)
            if door:
                for t in (l+.107,r-.107):
                    p.box(t-.046,t+.046,-.109,-.04,z,z+h,'wood',DARK)
                p.box(l+.16,r-.16,-.114,-.04,z,z+.26,'wood',DARK)
                p.box(l+.16,r-.16,-.11,-.04,z+h-.15,z+h,'wood',DARK)
                p.box(r-.15,r-.11,-.175,-.106,z+.91,z+1.13,'metal','#b79863')
            else:
                p.box(l+.06,r-.06,-.115,-.04,z+h*.49,z+h*.53,'paint',EAVE)
                for t in (-w*.16,w*.16):
                    p.box(t-.011,t+.011,-.066,-.04,z+h*.53,z+h,'paint',TRIM)
                p.box(l+.06,r-.06,-.071,-.042,z+h*.77,z+h*.77+.019,'paint',TRIM)
        a.add(p,(x,y,0),math.radians(angle))

    mass(-5.05,3.06,-5.89,6.34,6.75)
    gable(-6.12,6.43,1.02,4.37,6.75,10.37,True)
    mass(2.98,6.36,-3.25,3.11,6.69)
    gable(.14,6.36,-.35,3.34,6.69,9.38)
    box(-1.77,-.65,-4.86,-3.61,9.69,11.5,'brick',BRICK)
    box(-1.84,-.58,-4.93,-3.54,11.5,11.72,'brick','#754136')
    # Gable-end frieze boards and sill returns.
    box(-5.35,3.31,-6.23,-5.83,6.56,6.77,'paint',TRIM)
    box(-5.39,3.35,-6.26,-5.85,6.77,6.83,'paint',EAVE)
    box(6.33,6.53,-3.67,2.97,6.48,6.69,'paint',TRIM)
    box(6.32,6.56,-3.69,3,6.69,6.76,'paint',EAVE)
    # Twin faceted west bays with an opening on each bevel.
    for cy in (-3.99,4.26):
        for z,H,mat,col in ((-.54,.48,'brick',BRICK),(.48,6.55,'clapboard',LAP)):
            pts=[(-5.02,cy+1.82),(-5.79,cy+.85),(-5.79,cy-.85),(-5.02,cy-1.82)]
            for i in range(3):
                v,w=pts[i:i+2]
                a.poly([(*v,z),(*w,z),(*w,H),(*v,H)],mat,col)
            a.poly([(*v,H) for v in pts],mat,col)
        for z in (1.19,4.33):
            for side in (-1,1):
                sash(-5.405,cy+side*1.335,z,.81,1.64,-90-side*38.45)
        for y in (cy-.85,cy+.85):
            box(-5.85,-5.74,y-.048,y+.048,.5,6.54,'wood',TRIM)
    for y in (-.61,.24,1.09):
        sash(-5.05,y,4.52,.73,1.23,-90)
    sash(-5.05,.24,.56,1.17,2.22,-90,True)
    for y in (-1.35,1.81):
        sash(-5.05,y,1.64,.79,.98,-90)
    # West attic dormer, paired lights and a recessed triangular vent.
    box(-4.6,-2.22,-1,1.42,7.13,8.69,'wall_shingle','#a99c8c')
    gable(-4.6,-2.23,.21,1.21,8.69,9.61)
    for y in (-.25,.66):
        sash(-4.6,y,7.64,.72,.77,-90)
    # South return and its shallow hipped extension.
    mass(-5.78,-.64,-8.57,-5.87,3.45)
    for x in (-5.78,-.64):
        sash(x,-6.93,1.28,.9,1.48,-90 if x< -2 else 90)
    for x in (-4.56,-2.04):
        sash(x,-8.57,1.32,1,1.5,0)
    for x in (-3.72,.78):
        sash(x,-5.89,4.38,.99,1.61,0)
    for x in (-1.57,-.46):
        sash(x,-6.12,7.34,.9,1.48,0)
    corners=[(-6,-8.8),(-.42,-8.8),(-.42,-5.72),(-6,-5.72)]
    hip=(-3.21,-6.4,4.59)
    for j,v in enumerate(corners):
        w=corners[(j+1)%4]
        a.poly([(*v,3.54),(*w,3.54),hip],'roof_asphalt','#8b8381')
        a.poly([(*v,3.41),(*w,3.41),(*w,3.54),(*v,3.54)],'paint',EAVE)
    # The loop-side porch and the door under the street porch have lanterns.
    if not lod:
        for x,y,side in ((-5.15,-.59,-1),(-5.15,1.06,-1),(9.34,-1.59,1)):
            box(x-.11,x+.11,y-.07,y+.07,2.31,2.43,'metal',DARK)
            x+=side*.09
            box(x-.08,x+.08,y-.08,y+.08,2.04,2.32,'lit_glass','#ebd59e')
            box(x-.11,x+.11,y-.11,y+.11,2,2.04,'metal',DARK)
            for t in (-.07,.07):
                box(x-.086,x+.086,y+t-.016,y+t+.016,2.05,2.31,'metal',DARK)
        for j in range(6):
            w=.55-j*.075
            box(-4.67,-4.59,.21-w,.21+w,8.91+j*.078,8.95+j*.078,'wood',DARK)
    # Main entry, boxed piers with shaped corner brackets and closed low rails.
    box(-7.23,-5.01,-3.62,4.29,-.49,.52,'brick',BRICK)
    box(-7.26,-5.02,-3.64,4.31,.52,.54,'wood','#98826d')
    p=Mesh()
    p.extrude([(5,3.58),(7.39,3.58),(7.39,3.84),(5,4.37)],-3.7,4.36,'roof_asphalt',SLATE)
    a.add(p,yaw=math.pi/2)
    box(-7.41,-7.18,-3.75,4.41,3.48,3.79,'wood',TRIM)
    box(-7.44,-7.16,-3.79,4.45,3.79,3.88,'paint',EAVE)
    for y in (-3.4,-.87,1.33,4.04):
        box(-7.23,-7.02,y-.105,y+.105,.54,3.58,'wood',TRIM)
        if not lod:
            for z in (.525,3.29):
                box(-7.275,-6.975,y-.145,y+.145,z,z+.18,'wood',EAVE)
            for side in (-1,1):
                if -3.6<y+side*.56<4.28:
                    p=[(.09,2.94),(.15,2.97),(.23,3.2),(.36,3.36),(.56,3.45),(.56,3.55),(.09,3.55)]
                    a.extrude([(y+side*t,z) for t,z in p],-7.22,-7.04,'paint',EAVE)
    for l,r in ((-3.39,-.88),(1.34,4.02)):
        box(-7.2,-7.08,l,r,.54,1.27,'clapboard',LAP,skip="d")
        box(-7.24,-7.04,l,r,1.27,1.35,'wood',TRIM)
    for j in range(4):
        x=-7.23-j*.3
        box(x-.30,x,-.87,1.33,-.56,.38-.16*j,'brick','#97604e')
    if not lod:
        for j in range(4):
            x=-7.23-(j+1)*.3
            z=.38-j*.16
            box(x-.026,x+.035,-.885,1.345,z-.04,z+.006,'brick','#ba8065')
        for y in (-3.54,4.21):
            box(-7.12,-5.04,y-.05,y+.05,.54,1.26,'clapboard',LAP)
            box(-7.17,-5.01,y-.08,y+.08,1.26,1.36,'wood',TRIM)
    # East shed and deck seen from the loop drive.
    mass(6.34,9.25,-3.24,3.1,3.28)
    p=Mesh()
    p.extrude([(-9.48,3.26),(-6.32,3.26),(-6.32,4.8),(-9.48,3.43)],-3.36,3.2,'roof_asphalt','#888284')
    a.add(p,yaw=math.pi/2)
    for z in (5.05,7.47):
        sash(6.36,-.35,z,.88,1.28,90)
    sash(9.25,-2.26,.61,1.03,2.12,90,True)
    for y in (-.89,.23,1.35):
        sash(9.25,y,1.07,1.03,1.73,90)
    box(9.25,10.95,-3.18,2.55,-.42,.6,'wood',DARK)
    for y in (-3.02,-1.51):
        box(10.65,10.79,y-.07,y+.07,.6,3.19,'wood',DARK)
    gable(9.26,10.86,-2.26,.92,3.16,3.99)
    box(9.21,9.5,-2.82,-1.70,.58,.62,'wood','#967d66')
    box(-5.28,-5.01,-.39,.87,.535,.568,'wood','#b1a085')
    # The outer tread follows grade. Each higher one takes up a quarter of the crossfall.
    for j in range(3):
        x=10.95+j*.30
        profile=[(-2.98,-.42),(-1.54,-.42)]
        for y,ground in ((-1.54,.019),(-2.98,-.093)):
            profile.append((y,.6+(ground-.6)*(j+1)/4))
        a.extrude(profile,x,x+.3,'wood','#81624d')
    # Horizontal deck guards and open diamond lattice in front of the skirt.
    for y in (-1.44,2.48):
        box(10.75,10.89,y-.055,y+.055,.6,1.08,'wood',DARK)
    box(10.68,10.96,-1.51,2.54,1.08,1.145,'wood','#85644e')
    box(9.29,10.68,2.32,2.54,1.08,1.145,'wood','#85644e')
    box(9.46,9.56,2.37,2.47,.60,1.08,'wood',DARK)
    if not lod:
        for j in range(16):
            y=-1.47+j*.245
            for d in (-1,1):
                a.tube((10.972,y,.32+d*.133),(10.972,y+.245,.32-d*.133),.023,n=5,slot='wood',color='#b18c72')
        for y in (-5.84,6.09):
            box(-5.54,-5.43,y-.054,y+.054,-.36,6.69,'metal',TRIM)
            for z in (1.08,3.29,5.25):
                box(-5.5,-5.03,y-.022,y+.022,z,z+.038,'metal',TRIM)
        box(1.75,1.87,-5.97,-5.89,3.96,6.65,'paint',EAVE)
    # North elevation faces the church. Window arrangement is inferred.
    for x in (-3.37,-.98,1.58):
        for z in (1.25,4.38):
            sash(x,6.34,z,.91,1.54,180)
    sash(-1,6.43,7.51,.98,1.41,180)
    for z in (1.32,4.44):
        sash(4.77,3.11,z,1.04,1.54,180)
        sash(4.77,-3.25,z,1.04,1.54,0)
    m.add(a,yaw=math.radians(5))
