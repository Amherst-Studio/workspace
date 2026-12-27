"""Parking warehouse. Scan gable and aerial sheet pattern, designed industrial sash and loading doors."""
import math
from mesh import Mesh

IDS = ["ma-109777_899737"]
NAME = "cloud_ma-109777_899737"


def build(b, lod, m, pieces):
    hall = Mesh()
    zinc, enamel, frame = '#a2a096', '#486461', '#d3c9ae'
    dark = '#302f2c'
    # Short oxidised sheets, with lighter ridge flashing and repairs.
    for side in (-1,1):
        y = side*5.29
        for j in range(22):
            x = -7.48+j*.68
            tint = ('#986b55','#8c6050','#a57c67','#806052','#986855')[j%5]
            if j in (3,11,17,18) or (side>0 and j==8):
                tint = zinc
            if j%3 and not lod:
                hall.tube((x+.3,y,4.75-.27*side),(x+.3,-.48,7.86),.016,n=4,slot='metal',color='#9e8775')
            hall.extrude([(y,4.75-.27*side),(-.48,7.86),(-.48,7.73),(y,4.6-.27*side)],
                         x,x+.68,'roof_seam',tint,caps=False)
            if not lod:
                hall.tube((x,y,4.75-.27*side),(x,-.48,7.86),.023,n=4,slot='metal',color='#785344')
        hall.box(-7.51,7.51,y-.06,y+.06,4.52-.27*side,4.76-.27*side,'metal',enamel)
    hall.box(-7.52,7.52,-.72,-.24,7.75,7.9,'metal',zinc)
    for side in (-1,1):
        end = Mesh()
        end.poly([(-5.14,0,-1.2),(5.14,0,-1.2),(5.14,0,4.77-.27*side),
                  (-side*.48,0,7.81),(-5.14,0,4.77+.27*side)],'metal_panel',zinc)
        for d in (-1,1):
            end.tube((-.48*side,-.175,7.83),(5.3*d,-.175,4.68-.27*side*d),
                     .115,n=4,slot='metal',color=frame)
        end.box(-5.12,5.12,-.045,.02,-1.2,.48,'block','#888074')
        end.box(-5.1,5.1,-.08,.03,4.39,4.53,'metal',enamel)
        for x in (-1,0,1):
            end.box(x-.46,x+.46,-.04,.01,5.1,6.14,'glass','#35464b')
            end.box(x-.5,x+.5,-.1,-.025,5.56,5.65,'metal',frame)
            for u in (x-.46,x+.46):
                end.box(u-.03,u+.03,-.09,-.01,5.04,6.2,'metal',frame)
        if side<0:
            end.box(-2.57,2.57,-.56,.08,-.48,.035,'concrete','#a6a19a')
            end.box(-2.36,2.36,-.11,.04,.03,3.86,'metal_panel',enamel)
            for x in (-2.43,2.43):
                end.box(x-.085,x+.085,-.18,.05,.02,4,'metal',frame)
            end.box(-2.56,2.56,-.29,.06,3.8,4.14,'metal',dark)
            if not lod:
                for j in range(12):
                    end.box(-2.32,2.32,-.14,-.105,.2+j*.3,.232+j*.3,'metal','#304746')
                for x in (-1.5,-.5,.5,1.5):
                    end.box(x-.41,x+.41,-.16,-.11,1.68,2.04,'glass','#263239')
        else:
            for x in (-3.2,0,3.2):
                end.box(x-.75,x+.75,-.055,.01,1.8,3.25,'metal',dark)
                for j in range(0 if lod else 9):
                    end.box(x-.77,x+.77,-.115,-.05,1.82+.16*j,1.9+.16*j,'metal',enamel)
        hall.add(end,(7.34*side,0,0),side*math.pi/2)
        wall = Mesh()
        wall.box(-7.34,7.34,0,.15,-1.2,.48,'block','#888074',skip='lru')
        wall.box(-7.34,7.34,0,.15,.48,4.8-.27*side,'metal_panel',zinc,skip='lrd')
        for x in (-7.25,-3.65,0,3.65,7.25):
            wall.box(x-.065,x+.065,-.12,.02,.35,4.62-.27*side,'metal',enamel)
        for x in (-5.45,-1.8,1.8,5.45):
            if side>0 and x==1.8:
                wall.box(1.19,2.41,-.093,.04,.02,2.29,'metal',enamel)
                wall.box(1.4,2.2,-.11,-.08,1.11,2.06,'glass','#26373c')
                wall.box(.85,2.75,-.94,.05,2.55,2.69,'metal',enamel)
                wall.box(1,2.6,-.87,.01,-.4,.045,'concrete','#9d9789')
                wall.box(.94,2.66,-1.21,-.8,-.44,-.097,'concrete','#918b80')
                if not lod:
                    wall.box(2.23,2.27,-.21,-.09,.86,1.21,'metal',frame)
                    for u in (1.12,2.48):
                        wall.box(u-.06,u+.06,-.14,.01,.05,2.33,'metal',frame)
                        wall.tube((u,0,2.06),(u,-.75,2.56),.036,slot='metal',color=enamel)
                    wall.box(1.25,2.35,-.123,-.086,.08,.3,'metal',zinc)
                    wall.box(1.3,1.63,-.17,-.08,2.16,2.24,'metal',dark)
                    wall.box(1.38,2.22,-.15,-.098,1.55,1.6,'metal',enamel)
                    wall.box(2.73,2.98,-.16,.017,1.74,2.12,'metal',dark)
                    wall.box(2.76,2.95,-.178,-.14,1.8,2.07,'lit_glass','#f7dfae')
                continue
            wall.box(x-1.24,x+1.24,-.06,.01,1.84,3.52,'glass','#3b5055')
            wall.box(x-1.31,x+1.31,-.17,.04,1.74,1.85,'concrete',frame)
            if lod:
                continue
            for j in range(5):
                u=x-1.24+j*.62
                wall.box(u-.032,u+.032,-.1,-.03,1.85,3.58,'metal',enamel)
            for z in (2.37,2.93,3.5):
                wall.box(x-1.27,x+1.27,-.106,-.05,z,z+.065,'metal',enamel)
        if not lod:
            for x in (-6.98,6.98):
                wall.tube((x,-.14,.21),(x,-.14,4.66-.27*side),.065,slot='metal',color=enamel)
                wall.tube((x,-.14,.21),(x,-.31,.11),.067,slot='metal',color=enamel)
                for z in (.61,3.52):
                    wall.box(x-.085,x+.085,-.219,.012,z,z+.046,'metal',frame)
        hall.add(wall,(0,5.14*side,0),math.pi if side>0 else 0)
    m.add(hall,yaw=.068)
