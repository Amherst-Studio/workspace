"""Stadium, narrow range beside the elbow of the western shed."""
import math
import numpy as np
from mesh import Mesh

NAME = 'cloud_ma_114559_902913'
IDS = ['ma-114559_902913']


def build(b, lod, m, pieces):
    ring = np.array(b['ring'])
    taupe, hem = '#b8aba5', '#685c54'
    eave, crown = 2.83, 2.94
    for edge, start in enumerate(ring):
        dx, dy = ring[(edge+1)%4] - start
        length = math.hypot(dx, dy)
        face = Mesh()
        box = face.box
        end = edge % 2
        grade = [[-5,-2,0,2,2,3,3,3,3,2,1,-1,-3,-5,-7,-7,-7],
                 [-7,-6,-4], [-4,-4,-4,-3,-2,-1,0,1,2,2,2,1,0,-1,-3,-5,-8],
                 [-8,-6,-5]][edge]
        box(0,length,0,.13,-.26,.045,'concrete','#938779',skip='lrdu')
        box(0,length,0,.11,.045,eave-.05,'metal_panel',taupe,skip='lrdu')
        box(-.08,length+.08,-.09,.06,eave-.14,eave,'metal',hem)
        if end:
            face.poly([(0,0,eave-.05),(length,0,eave-.05),(length/2,0,crown-.02)],'metal',taupe)
            for x in (-.14,length+.14):
                face.tube((x,-.2,-.24),(x,-.2,1.36),.068,n=6,color='#dc4428')
                if not lod:
                    face.tube((x,-.2,1.15),(x,-.2,1.19),.074,n=8,color='#ffba56')
        # Four cool blue leaves across each end. Narrow hot-rolled guides
        # on the brown side doors, with occasional replacement curtains.
        count = 4 if end else 36
        margin = .08 if end else 3.12
        step = (length-2*margin)/count
        for j in range(count):
            x = margin+(j+.5)*step
            z = np.interp(x/length,np.linspace(0,1,len(grade)),grade)*.01+.035
            a, d = x-.566, x+.566
            paint = ('#a1b6cd' if end else
                     '#805845' if (j+edge)%9 == 3 else '#986e56')
            if lod:
                box(a,d,-.12,.04,z-.14,z,'concrete','#958e83')
                face.poly([(a,-.02,z),(d,-.02,z),(d,-.02,2.29),(a,-.02,2.29)],'metal',paint)
                continue
            box(a-.05,d+.05,-.04,.01,z-.012,2.34,'metal','#413831')
            box(a,d,-.058,-.045,z,2.29,'metal',paint)
            for t in (a-.066,d+.066):
                box(t-.052,t+.052,-.132,.014,z-.05,2.38,'metal',taupe)
            box(a-.1,d+.1,-.11,.024,2.3,2.37,'metal',hem)
            box(a,d,-.15,.03,z-.15,z,'concrete','#a69a89')
            for h in np.arange(z+.074,2.27,.092):
                face.poly([(a,-.072,h),(d,-.069,h),(d,-.058,h+.014),(a,-.058,h+.022)],'metal',paint)
            box(d-.19,d+.06,-.124,-.065,.86,.923,'metal','#c6c4b6')
            box(d-.12,d-.072,-.15,-.118,.795,.89,'metal','#463933')
            box(x-.065,x+.065,-.04,0,2.435,2.51,'paint','#aaa69c')
        if not lod:
            for x in np.arange(.12,length,.31):
                if min(x,length-x)<margin:
                    box(x,x+.038,-.032,.01,-.03,2.71,'metal',taupe)
            if end:
                box(length*.5-.12,length*.5+.12,-.06,.018,1.34,1.74,'paint','#e6e2d8')
                box(length*.5-.1,length*.5+.1,-.073,-.054,1.58,1.69,'paint','#354966')
        m.add(face,(*start,0),math.atan2(dy,dx))

    roof = Mesh()
    # Short pitched sheets and four caps visible looking down the drive.
    for side in (-1,1):
        x = side*3.26
        panel = [(0,-30.8,crown),(x,-30.8,eave),(x,30.8,eave),(0,30.8,crown)]
        roof.poly(panel[::side],'roof_seam','#d6d4cf')
        for y in (-30.8,30.8):
            roof.tube((0,y,crown-.04),(x,y,eave-.04),.068,n=6,slot='metal',color=hem)
        if not lod:
            for y in np.arange(-30.5,30.7,.76):
                roof.tube((0,y,crown),(x,y,eave),.018,n=4,slot='metal',color='#938e87')
    for y in (-25,-9.6,7.2,23):
        roof.lathe([(.22,2.9),(.22,2.98),(.105,3.01),(.105,3.08),(.23,3.11),
                    (.21,3.15),(.001,3.19)],8,(-.26,y),'metal','#838585')
    m.add(roof,yaw=-.09625)
