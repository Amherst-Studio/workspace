"""Campus Auto Supply, detached shop south of the plaza.
MEASURED  May 2024, exact ten edges, north fall 0.02075, east plant, south vent.
FOUND  South entrance and east shopfront in the two undated exterior photos
https://www.loc8nearme.com/massachusetts/amherst/campus-auto-supply/4364009/
INFERRED  Dimensions from courses and perspective, simplified sign typography.
MADE UP  Unseen rear utility details, condenser grilles and lower glass tones.
"""
from math import atan2, cos, sin, hypot
from mesh import Mesh
from letters import sign

NAME = 'cloud_toa_16777'
IDS = ['toa-16777']
TAN = '#bab598'
BAND = '#a2b8bf'
BLUE = '#99bfca'
TRIM = '#607e9d'
CAP = '#9db1c1'
FRAME = '#697480'
PANE = '#394956'
WHITE = '#ecebe3'
ZINC = '#898e90'


def build(b, lod, m, pieces):
    ring = b['ring']
    def roof(x,y):
        return 4.227 - .02075*(.08166*x+.99666*y)
    m.poly([(x,y,roof(x,y)) for x,y in ring], 'roof_membrane', '#c3c1b6')

    for edge, (a,b0) in enumerate(ring):
        c,d = ring[(edge+1)%len(ring)]
        angle = atan2(d-b0,c-a)
        length = hypot(c-a,d-b0)
        w = Mesh()
        box = w.box
        south, east = edge == 8, edge == 9

        def slab(x0,x1,z0,z1,colour,slot='block',depth=0):
            if x1>x0 and z1>z0:
                w.poly([(x0,depth,z0),(x1,depth,z0),(x1,depth,z1),(x0,depth,z1)],slot,colour)

        def courses(left,right,low,high):
            for bot,top,tint in ((-.54,2.01,TAN),(2.01,2.42,BAND),(2.42,2.99,TAN)):
                slab(left,right,max(low,bot),min(high,top),tint)
            if lod or edge not in (8,9):
                return
            for j in range(14):
                z = .165 + j*.205
                if low < z < high-.008:
                    slab(left,right,z,z+.008,'#baa998' if j not in (9,10,11) else TRIM,'paint',-.008)
                lo,hi = max(low,z+.008),min(high,z+.205)
                for k in range(int(length/.411)+1):
                    x = k*.411 + .205*(j%2)
                    if left < x < right-.008:
                        slab(x,x+.008,lo,hi,'#b7a695' if j not in (9,10) else TRIM,'paint',-.008)

        def frame(left,right,base,n,kind):
            top = 2.79
            for x in (left,right):
                box(x-.048,x+.048,-.035,.205,base,top,'metal',FRAME,skip='ud')
            box(left-.052,right+.052,-.046,.204,top,top+.072,'metal',FRAME)
            box(left,right,-.057,.204,base-.053,base,'metal',FRAME)
            pitch = (right-left)/n
            for j in range(n):
                x = left+j*pitch
                if j:
                    box(x-.029,x+.029,.024,.183,base,top,'metal',FRAME,skip='ud')
                if kind=='poster':
                    slab(x,x+pitch,base,top,('#b4c4cf','#c1ccd2','#b5c6d5')[j],'paint',.142)
                    if not lod:
                        slab(x,x+pitch,base,base+.14,'#345779','paint',.129)
                        captions = ('OPEN TO PUBLIC','QUALITY','AUTO PARTS')
                        sign(w,captions[j],x+pitch/2,.12,base+.87,.093,0,.009,'paint','#334761',lod=lod)
                        for k in range(4):
                            width = pitch*(.56,.36,.64,.52)[k]
                            mid = x+pitch/2
                            slab(mid-width/2,mid+width/2,top-.44-.142*k,top-.38-.142*k,
                                 '#875850' if k==1 else '#465c7b','paint',.129)
                        w.tube((x+pitch*(.37,.52,.62)[j],.141,base+.46),(x+pitch*(.37,.52,.62)[j],.115,base+.46),
                               .21,n=14,slot='metal',color=TRIM)
                        w.tube((x+pitch*(.37,.52,.62)[j],.114,base+.46),(x+pitch*(.37,.52,.62)[j],.1,base+.46),
                               .115,n=12,slot='metal',color=WHITE)
                else:
                    slab(x,x+pitch,base,top,(PANE,'#435561','#344450','#42505c')[j],'glass',.147)
                    if kind=='screen':
                        slab(x,x+pitch,base,base+.62,'#718d99','paint',.132)
                        if not lod:
                            box(x+.03,x+pitch-.03,.087,.142,base+.61,base+.645,'metal',FRAME)
            if not lod:
                box(left-.054,right+.054,-.109,.207,base-.082,base-.054,'metal',TRIM)

        def entrance(left,right):
            # Paired dark aluminium leaves, continuous glazed transom.
            mid = (left+right)/2
            sill = .045
            for x in (left,right):
                box(x-.046,x+.046,-.039,.205,sill,2.8,'metal',FRAME,skip='ud')
            slab(left,right,2.15,2.8,'#566775','glass',.158)
            box(left,right,-.04,.18,2.1,2.2,'metal',FRAME)
            box(left,right,-.041,.181,2.79,2.86,'metal',FRAME)
            for i,(l,r) in enumerate(((left+.04,mid-.006),(mid+.006,right-.04))):
                slab(l,r,sill,2.1,'#283744','glass',.154)
                for x in (l,r-.066):
                    box(x,x+.066,.034,.166,sill,2.1,'metal',FRAME,skip='ud')
                for z,h in ((sill,.14),(1.01,.052),(2.01,.09)):
                    box(l+.066,r-.066,.038,.155,z,z+h,'metal',FRAME,skip='lr')
                if not lod:
                    x = mid + (2*i-1)*.085
                    for z in (.89,1.27):
                        w.tube((x,-.084,z),(x,.074,z),.017,n=8,slot='metal',color=WHITE)
                    w.tube((x,-.084,.875),(x,-.084,1.29),.021,n=8,slot='metal',color=WHITE)
                    box(l+.09,l+.4,.003,.07,1.94,2.015,'metal',ZINC)
                    for z in (.26,1.07,1.83):
                        x = l+.016 if i==0 else r-.016
                        box(x-.014,x+.014,.013,.05,z,z+.083,'metal',ZINC)
            if not lod:
                sign(w,'Entrance',mid,.149,2.345,.232,0,.011,'paint','#b56c51',lod=lod)
            box(left,right,-.105,.19,-.48,sill,'concrete','#ada89d')
            # Flush transition to the aisle, no posts or kerb across it.
            # Interpolated pavement at 1.28 m out is -35 to -47 mm.
            l,r = left+.006,right-.006
            nw,ne = (l,-.105,sill),(r,-.105,sill)
            sw,se = (l,-1.28,-.029),(r,-1.28,-.041)
            for face in ((sw,se,ne),(sw,ne,nw)):
                w.poly(face,'concrete','#aaa597')
            for p,q in ((nw,sw),(sw,se),(se,ne)):
                w.poly([(*p[:2],-.46),(*q[:2],-.46),q,p],'concrete','#aaa597')

        if south:
            jamb = length-3.39
            start,end = jamb-2.08,length-1.48
            courses(0,start,-.54,2.99)
            courses(start,jamb,-.54,.65)
            courses(start,end,2.79,2.99)
            frame(start,jamb-.096,.65,2,'side')
            if not lod:
                slab(jamb-1.04,jamb-.18,.72,1.12,WHITE,'paint',.094)
                sign(w,'OPEN',jamb-.61,.093,.812,.184,0,.009,'paint','#9a3e30',lod=lod)
            entrance(jamb,end)
            courses(end,length,-.54,2.99)
        elif east:
            prev = 0
            for l,r,n,kind in [(1.59,5.02,3,'poster'),(6.18,10.64,4,'screen'),(11.81,15.26,3,'side')]:
                courses(prev,l,-.54,2.99)
                courses(l,r,-.54,.66)
                courses(l,r,2.79,2.99)
                frame(l,r,.66,n,kind)
                prev = r
            courses(prev,length,-.54,2.99)
        else:
            courses(0,length,-.54,2.99)
        z0,z1 = roof(a,b0),roof(c,d)
        w.poly([(0,0,2.99),(length,0,2.99),(length,0,z1),(0,0,z0)],'block',TAN)

        # The high edge turns back just over seven metres along the north.
        if east or south or edge==0:
            end = 7.43 if edge==0 else length
            left = -.214 if edge==9 else 0
            right = end+.214 if east else end
            box(left,right,-.212,.008,2.83,4.78,'metal_panel',BLUE)
            box(left-.008,right+.008,-.251,.06,4.78,4.84,'metal',CAP)
            box(left,right,-.222,.016,2.785,2.83,'metal',TRIM)
            if not lod:
                for j in range(1,int(end/.318)+1):
                    x = j*.318
                    box(x-.018,x+.018,-.241,-.21,2.84,4.774,'metal',BLUE,skip='b')
        elif edge in (4,5,7):
            coping = Mesh()
            coping.extrude([(-.075,0),(.06,0),(.06,.072),(-.075,.072)],0,length,'metal',ZINC)
            # Move the coping onto the sloping roof edge.
            coping.v = [(x,y,z+z0+(z1-z0)*x/length) for x,y,z in coping.v]
            w.add(coping)

        def lamp(x):
            box(x-.168,x+.168,-.372,-.204,3.54,3.823,'metal',FRAME)
            if not lod:
                w.extrude([(-.57,3.8),(-.386,3.576),(-.34,3.596),(-.525,3.84)],
                          x-.145,x+.145,'metal',WHITE)
        if south:
            box(26.85,29.58,-.398,-.204,3.065,4.59,'metal',CAP)
            slab(26.89,29.54,3.115,4.55,WHITE,'metal',-.405)
            sign(w,'FISHER',27.6,-.406,3.94,.214,0,.02,'paint','#a6503b',lod=lod)
            sign(w,'Auto Parts',28.2,-.406,3.401,.377,0,.02,'paint','#b95736',lod=lod)
            if not lod:
                sign(w,'Federated',28.87,-.407,4.309,.128,0,.009,'paint','#425a8a',lod=lod)
                sign(w,'PROFESSIONALS',28.8,-.407,3.19,.083,0,.009,'paint','#435575',lod=lod)
            lamp(24.12)
            lamp(6.1)
            if not lod:
                box(14.45,15,-.398,-.218,3.3,3.7,'metal',ZINC)
                box(10.6,11.08,-.07,.015,2.24,2.773,'metal',WHITE)
                for z in range(6):
                    box(10.63,11.05,-.097,-.066,2.28+z*.078,2.316+z*.078,'metal',ZINC)
                box(11.28,11.81,-.234,0,1.03,1.62,'metal',ZINC)
                w.tube((11.5,-.21,1.35),(11.5,-.37,1.35),.12,slot='glass',color=PANE)
                for x,h in ((11.54,1.13),(12.69,.75),(13.12,.54)):
                    w.tube((x,-.175,-.41),(x,-.175,h),.042,slot='metal',color=ZINC)
                box(12.54,13.22,-.293,-.074,.22,.58,'metal',ZINC)
        if east:
            lamp(4.14)
            box(6.77,10.19,-.48,-.202,3.19,4.34,'metal',FRAME)
            slab(6.87,10.09,3.28,4.25,'#d3d8d4','paint',-.489)
            sign(w,'CAMPUS',8.48,-.497,3.32,.408,0,.022,'paint',FRAME,lod=lod)
            if not lod:
                box(7.41,9.55,-.485,-.239,3.002,3.195,'metal',FRAME)
                slab(7.51,9.45,3.086,3.3,'#d3d8d4','paint',-.495)
                sign(w,'Auto Supply',8.48,-.49,3.953,.178,0,.014,'paint',FRAME,lod=lod)
        if edge==4 and not lod:
            box(.3,1.1,-.165,.014,.81,1.66,'metal',ZINC)
            for x in (.49,.93):
                box(x-.033,x+.033,-.112,-.051,-.39,.92,'metal',TRIM)
        if edge in (0,4):
            # Run-off collects on the low side of the measured plane.
            box(7.32 if edge==0 else .014,length-.014,-.135,.01,3.87,4.047,'metal',ZINC)
            for x in ((8.2,) if edge==0 else (2.5,length-.58)):
                box(x-.062,x+.062,-.16,.005,-.45,3.925,'metal',ZINC)
                if not lod:
                    for z in (.52,1.87,3.46):
                        box(x-.079,x+.079,-.179,.007,z,z+.048,'metal',TRIM,skip='b')
        m.add(w,(a,b0,0),angle)

    plant = Mesh()
    plant.box(8.88,10.35,-2.05,.46,4.17,4.54,'metal',ZINC)
    plant.box(8.93,10.31,-2,.41,4.54,5.35,'metal','#b1afa4')
    plant.box(8.89,10.34,-2.035,.45,5.35,5.41,'metal','#c1bfb4')
    plant.tube((.09,-7.68,4.31),(.09,-7.68,5.37),.123,slot='metal',color=ZINC)
    plant.tube((.09,-7.68,5.35),(.09,-7.68,5.5),.26,slot='metal',color=FRAME)
    if not lod:
        for y in (-1.39,-.25):
            plant.tube((9.6,y,5.395),(9.6,y,5.435),.448,n=18,slot='metal',color=FRAME)
            for j in range(-4,5):
                dx=j*.091
                h=(.44**2-dx**2)**.5
                plant.box(9.59+dx,9.61+dx,y-h,y+h,5.434,5.455,'metal',ZINC)
        for j in range(8):
            plant.box(8.91,8.947,-1.83,.08,4.61+j*.08,4.65+j*.08,'metal',FRAME)
    m.add(plant,yaw=-.08175)
