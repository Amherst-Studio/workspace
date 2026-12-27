"""MEASURED Ridge near v=-.11, steep drying shed on a falling field.
FOUND Two distinct sheet colours, small light patch north of ridge.
INFERRED Eastern continuation from sparse returns and aerials.
MADE UP Hinged vent shutters, doors and wall stain. See out/research/na312-127.md.
"""
import math
import numpy as np
from mesh import Mesh

NAME = 'two_tone_field_shed'
IDS = ['na312-127']


def build(b, lod, m, pieces):
    angle = math.radians(-11.63)
    c, s = math.cos(angle), math.sin(angle)
    ring = np.array(b['ring']) @ [[c,-s],[s,c]]
    barn = Mesh()
    red, blue, iron = '#806860', '#515e67', '#353334'
    boards = ['#684739','#634638','#785243','#715044']
    ridge = -.11
    def z(x,y):
        return (8.24 + .001*x - (.655 if y>ridge else .632)*abs(y-ridge)
                - .014*max(x-7,0))

    for i in [0,2]:
        p, q = ring[i:i+2]
        for left,right,tone in [(-25.525,7,red),(7,25.515,blue)]:
            def edge(x):
                return p[1]+(q[1]-p[1])*(x-p[0])/(q[0]-p[0])
            yz = [(left,edge(left)),(right,edge(right)),(right,ridge),(left,ridge)]
            if i == 0:
                yz.reverse()
            barn.poly([(x,y,z(x,y)) for x,y in yz],'roof_seam',tone)
            if not lod:
                for x in np.arange(left+.42,right,.86):
                    barn.tube((x,edge(x),z(x,edge(x))),(x,ridge,z(x,ridge)),.021,
                              n=5,slot='metal',color=iron,caps=False)
        # Light replacement sheets along the north slope in the later photo.
        if i == 0:
            barn.poly([(x,y,z(x,y)+.026) for x,y in [(1.9,2.4),(6,2.4),(6,5),(1.9,5)]],
                      'roof_seam','#b5b8b6')

    for i,p in enumerate(ring):
        d = ring[(i+1)%4]-p
        length = np.linalg.norm(d)
        f = Mesh()
        def panel(x,w,lo,hi,t,col,slot='wood'):
            if w <= .18 and hi - lo < .1:
                # Flush hinge plates only need a visible front face.
                f.poly([(x-w/2,-t,lo), (x+w/2,-t,lo),
                        (x+w/2,-t,hi), (x-w/2,-t,hi)], slot, col)
            else:
                f.box(x-w/2,x+w/2,-t,-.004,lo,hi,slot,col,skip='b')

        path = [length,0]
        if i%2:
            path.insert(1,length*(ridge-p[1])/d[1])
        else:
            path.insert(1,length*(7-p[0])/d[0])
        f.poly([(0,0,-1.2),(length,0,-1.2)] +
               [(x,0,z(*(p+d*x/length))) for x in path], 'board_batten', boards[1])
        if i%2:
            # Terrain at the two vehicle entrances differs by about 0.7 m.
            grade = -.49 if i == 3 else .22
            x = length/2
            panel(x,4.26,grade,grade+3.87,.054,iron)
            for side in [-1,1]:
                center = x+side*1.047
                panel(center,2.05,grade+.05,grade+3.8,.086,boards[2])
                if not lod:
                    for j in range(9):
                        panel(center+(j-4)*.22,.041,grade+.08,grade+3.78,.114,boards[0])
                    for h in (.27,1.86,3.48):
                        panel(center,2,grade+h,grade+h+.107,.145,'#927463')
                        panel(center+side*.73,.52,grade+h+.023,grade+h+.085,.17,iron,'metal')
                    panel(x+side*.15,.045,grade+.91,grade+1.19,.19,iron,'metal')
            panel(x,4.62,grade+3.87,grade+4.04,.2,'#a18570')
            panel(x,1.65,5.37,6.84,.05,iron)
            if not lod:
                for j in range(9):
                    panel(x,1.6,5.42+j*.155,5.49+j*.155,.113,boards[3])
                for side in [-1,1]:
                    panel(x+side*2.21,.14,grade,grade+3.85,.14,'#937563')
        elif not lod:
            # Full-height ventilation leaves in groups of four.
            for j in range(28):
                x = length*(j+.5)/28
                u,v = p+d*x/length
                g = .14-.016*u
                top = z(u,v)-.2
                panel(x,1.76,g,top,.03,boards[(j//4+i)%4])
                for dx in [-.66,-.22,.22,.66]:
                    panel(x+dx,.36,g+.21,top-.18,.062,boards[(j+i)%4])
                    for h in (g+.54,top-.55):
                        panel(x+dx-.1,.17,h,h+.05,.077,iron,'metal')
        if not lod:
            for a,bx in zip(path,path[1:]):
                f.tube((a,-.05,z(*(p+d*a/length))-.08),(bx,-.05,z(*(p+d*bx/length))-.08),
                       .096,n=4,slot='wood',color='#987e68')
        barn.add(f,(*p,0),math.atan2(d[1],d[0]))
    m.add(barn,yaw=angle)
