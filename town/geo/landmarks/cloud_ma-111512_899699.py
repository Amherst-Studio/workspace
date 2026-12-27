"""Drive-side hip • long low clapboard building with paired entry bays.
Roof and outline measured. Openings, construction details and finishes inferred.
See out/research/ma-111512_899699.md for side-by-side provenance.
"""
from math import radians, pi, sqrt
from mesh import Mesh

IDS = ['ma-111512_899699']
NAME = 'cloud_' + IDS[0].replace('-', '_')
SEAT = {IDS[0]: 0.0}


def build(b, lod, m, pieces):
    body = Mesh()
    trim,glass,sage='#e9e4d2','#344852','#9ba891'
    body.box(-5.34,5.34,-13,13,-1.78,.43,'concrete','#8d8b80')
    body.box(-5.33,5.33,-12.99,12.99,.43,2.98,'clapboard',sage,skip='d')
    # Slightly off-centre ridge. The short triangles end at the scan breaks.
    a,b,c,d=[(x,y,3.08) for x,y in [(-5.66,-13.27),(5.58,-13.27),(5.58,13.27),(-5.66,13.27)]]
    s,n=(-.48,-8.16,5.59),(-.48,7.83,5.59)
    body.box(-5.66,5.58,-13.27,13.27,2.89,3.08,'paint',trim,skip='u')
    for face in ([a,b,s],[b,c,n,s],[c,d,n],[d,a,s,n]):
        body.poly(face,'roof_asphalt','#828481')
    for u,v in [(a,s),(b,s),(c,n),(d,n),(n,s)]:
        body.tube(u,v,.073,n=6,slot='roof_asphalt',color='#70726e')
    body.box(1.47,2.02,1.73,2.26,4.27,5.13,'metal','#b8bcb8')
    body.box(1.39,2.1,1.64,2.34,5.14,5.24,'metal','#ddded6')
    def frame(wall,x,z,w,h,fill,slot='glass'):
        l,r=x-w/2,x+w/2
        wall.box(l,r,-.038,.01,z,z+h,slot,fill,skip='b')
        if lod:
            return
        for u in (l,r):
            wall.box(u-.051,u+.051,-.136,-.004,z,z+h,'paint',trim)
        wall.box(l-.08,r+.08,-.148,0,z+h,z+h+.096,'paint',trim)
        wall.box(l-.075,r+.075,-.175,.012,z-.066,z,'metal',trim)

    def sash(wall,x,width=1.06):
        frame(wall,x,.83,width,1.47,glass)
        if not lod:
            wall.box(x-width/2,x+width/2,-.104,-.03,1.54,1.6,'wood',trim)
            for dx in (-width/6,width/6):
                wall.box(x+dx-.014,x+dx+.014,-.082,-.033,1.6,2.3,'wood',trim)
    drive=Mesh()
    for x in (-11,-9.65,-6.88,-5.53,-2.7,-1.35,4.06,5.41,8.7,10.05):
        sash(drive,x)
    for x in (1.16,-8.29):
        frame(drive,x,.08,1,2.12,'#344b46','wood')
        if not lod:
            drive.box(x-.36,x+.36,-.063,-.032,1.04,2.03,'glass','#678089')
            drive.box(x-.38,x+.38,-.09,-.04,1.51,1.57,'wood',trim)
            drive.box(x+.32,x+.46,-.157,-.036,.91,.97,'metal','#e0bb73')
            drive.box(x-.73,x+.73,-.49,.017,-.47,.077,'concrete','#a09e92')
    for x in (.37,1.95):
        frame(drive,x,.49,.36,1.71,glass)
    if not lod:
        for x in (.37,1.95):
            for z in (.99,1.57):
                drive.box(x-.17,x+.17,-.087,-.03,z,z+.039,'wood',trim)
        for x in (-12.69,12.69):
            drive.tube((x,-.088,.19),(x,-.088,2.92),.065,color=trim)
    drive.box(-.13,2.45,-1.15,.016,2.49,2.66,'wood',trim)
    drive.extrude([(-1.19,2.65),(.02,2.78),(.02,2.85),(-1.19,2.72)],-.2,2.52,'metal','#505c55')
    drive.box(-.16,2.48,-1.24,.01,-.67,.061,'concrete','#969383')
    for x in (.05,2.27):
        drive.box(x-.078,x+.078,-1.07,-.91,.055,2.49,'wood',trim)
        if not lod:
            for z in (.06,2.32):
                drive.box(x-.124,x+.124,-1.12,-.86,z,z+.16,'paint',trim)
            drive.box(x-.075,x+.075,-.21,-.01,1.59,1.88,'lit_glass','#ffe2a6')
    body.add(drive,(5.33,0,0),pi/2)
    garden=Mesh()
    for x in (-11.5,-8.13,-6.71,-2.47,1.31,2.76,6.14,9.85,11.27):
        sash(garden,x)
    if not lod:
        for x in (-9.85,-3.9,4.57,8.13):
            frame(garden,x,-.67,.95,.49,glass)
        for x in (-12.7,12.7):
            garden.tube((x,-.16,-1.46),(x,-.16,2.92),.066,color=trim)
    body.add(garden,(-5.33,0,0),-pi/2)
    for sign,centers in [(-1,[-3.51,-1.58,0,1.58,3.51]),(1,[-3.76,-2.35,2.9])]:
        end=Mesh()
        for x in centers:
            sash(end,x,1.22)
        if sign>0:
            frame(end,.24,1.42,1.66,.79,glass)
            end.box(4,4.68,-.23,.012,.79,1.55,'metal','#686f6d')
        for x in (-5.22,5.22):
            end.box(x-.1,x+.1,-.079,0,.44,2.89,'wood',trim,skip='b')
        body.add(end,(0,12.99*sign,0),pi if sign>0 else 0)
    m.add(body,yaw=radians(-4.27))
