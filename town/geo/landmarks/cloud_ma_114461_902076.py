"""Hadley Tire. Edge 4 faces the road. Coordinates along and behind the shopfront."""
import math
from mesh import Mesh
from letters import sign

NAME = 'Hadley Tire'
IDS = ['ma-114461_902076']
WHITE = '#eeece7'
FRAME = '#201f25'
BLUE = '#32a8cf'
CAP = '#2c609c'
YELLOW = '#e2b63e'


def build(b, lod, m, pieces):
    q = Mesh()

    def box(x, X, y, Y, z, Z, color=WHITE, slot='brick', skip=''):
        q.box(x,X,y,Y,z,Z,slot,color,skip)

    # The white deck falls about 39 cm to the junction. A much steeper
    # brown-grey shed roof continues over the narrower rear shop.
    q.extrude([(-10.51,-.56),(5.45,-.56),(5.45,3.93),(-10.51,4.31)],
              -7.68,6.08,'block','#dad9d2')
    q.extrude([(-11.21,4.54),(5.51,4.15),(5.51,3.92),(-11.21,4.30)],
              -7.97,6.87,'roof_membrane','#dbdcd9')
    q.extrude([(5.45,-.59),(12.67,-.59),(12.67,3.02),(5.45,3.68)],
              -3.55,6.75,'block','#c5c2ba')
    q.extrude([(5.39,3.84),(12.84,3.15),(12.84,2.98),(5.39,3.67)],
              -3.66,6.9,'metal_panel','#b6a99e')
    box(-3.72,6.95,12.79,12.95,2.89,3.04,'#aaa6a0','metal')
    for x in (-3.46,6.51):
        box(x,x+.13,12.67,12.84,-.55,2.93,'#a39e98','metal')
    if not lod:
        for i in range(16):
            x = -3.41+.67*i
            q.extrude([(5.43,3.83),(12.81,3.14),(12.81,3.18),(5.43,3.87)],
                      x,x+.024,'metal','#89786d')

    # Cluster of high returns by the back corner, next to the low plant
    # visible in the roof notch. Its precise function is not identifiable.
    box(-5.82,-5.17,4.72,5.37,4.1,4.36,'#8e8b88','metal')
    q.tube((-5.49,5.05,4.36),(-5.49,5.05,5.69),.16,n=10,slot='metal',color='#686568')
    box(-5.73,-5.25,4.81,5.29,5.68,5.82,'#69686a','metal')
    box(-7.62,-5.64,5.68,7.63,-.59,2.94,'#868784','metal_panel')
    box(-7.65,-5.61,5.65,7.66,2.94,3.08,'#a3a29c','metal')
    if not lod:
        for j in range(11):
            box(-7.69,-7.61,5.86,7.41,1.25+.13*j,1.32+.13*j,'#585b5c','metal')
    # The short raised edge on the service side follows the measured deck slope.
    q.extrude([(-10.91,4.48),(5.37,4.11),(5.37,4.33),(-10.91,4.79)],
              6.49,6.69,'metal_panel','#cac6be')
    # Continuous side skins with dark returns at the recessed overhead doors.
    q.extrude([(-10.56,3.91),(5.42,3.91),(5.42,3.95),(-10.56,4.30)],
              -7.92,6.71,"block","#e3e0d8")
    box(-7.91,-7.67,-11.1,5.44,-.54,3.97)
    box(6.06,6.68,-11.1,-6.26,-.53,3.98)
    box(6.07,6.7,-6.26,5.44,3.46,3.94)
    for a,d in [(-6.26,-5.68),(-2.09,-1.53),(2.18,2.69),(4.03,5.44)]:
        box(6.08,6.69,a,d,-.51,3.46)
    for a,d,floor in [(-5.68,-2.09,-.041),(-1.53,2.18,-.041)]:
        box(6.08,6.19,a,d,floor,3.46,FRAME,'metal')
        box(6.08,6.74,a,d,-.5,floor,'#a7a49c','concrete')
        for edge in (a,d-.07):
            box(6.17,6.51,edge,edge+.07,floor,3.44,'#60646b','metal')
        pitch = (3.43-floor)/7
        for j in range(7):
            z = floor+j*pitch
            box(6.19,6.23,a+.075,d-.075,z,z+pitch-.017,'#b7b7b4','metal_panel')
            if j == 3:
                for k in range(4):
                    y = a+.19+k*(d-a-.25)/4
                    box(6.23,6.26,y,y+.68,z+.06,z+.4,FRAME,'metal')
                    box(6.26,6.27,y+.038,y+.64,z+.1,z+.36,'#354049','glass')
            elif not lod:
                for y in (a+.3,d-.36):
                    box(6.22,6.25,y,y+.06,z+.07,z+.35,'#94938f','metal')
        if not lod:
            box(6.69,6.89,(a+d)/2-.29,(a+d)/2+.29,3.56,3.72,FRAME,'metal')
    box(6.08,6.42,2.69,4.03,-.46,3.46,'#aba9a1','metal')
    box(6.42,6.49,2.78,3.94,-.095,2.13,FRAME,'metal')
    box(6.49,6.51,2.84,3.88,-.095,2.07,'#737b84','metal')
    box(6.42,6.73,2.74,4,-.47,-.095,'#a6a5a0','concrete')
    if not lod:
        box(6.51,6.62,3.59,3.82,.76,.8,FRAME,'metal')
        for z in (1.5,1.66,1.82,1.98,2.14):
            box(-2.35,-1.1,12.67,12.78,z,z+.11,'#7a7975','metal')
        box(4.32,4.9,12.67,12.87,.41,1.27,'#838586','metal')
        box(4.51,4.59,12.72,12.79,-.52,.41,'#777675','metal')

    # Front masonry, two broad multi-light windows, recessed central group.
    for a,d in [(-7.89,-7.24),(-3.81,-3.16),(2.47,3.12),(6.08,6.73)]:
        box(a,d,-11.15,-10.52,-.45,2.16)
        box(a,d,-11.155,-10.52,2.16,2.9,YELLOW,'brick')
    for a,d in [(-7.24,-3.81),(3.12,6.08),(-1.61,.96)]:
        y = -10.81 if a == -1.61 else -11.125
        box(a,d,y,-10.51,-.43,.79)
        box(a,d,y-.045,-10.53,.79,.92,YELLOW,'paint')
        box(a,d,y+.12,-10.54,.92,2.87,'#222531','glass')
        for x in (a+.025,a+(d-a)*.25,a+(d-a)*.75,d-.025):
            box(x-.025,x+.025,y+.047,y+.13,.976,2.77,FRAME,'metal')
        for z in (.92,2.77):
            box(a,d,y+.04,y+.13,z,z+.056,FRAME,'metal')
    for a,d,sill in [(-3.16,-1.61,.123),(.96,2.47,.102)]:
        box(a,d,-10.73,-10.53,sill,2.88,'#1c2029','glass')
        box(a,d,-11.33,-10.51,-.39,sill,'#bab6b0','concrete')
        for x in (a+.04,(a+d)/2,d-.04):
            box(x-.034,x+.034,-10.82,-10.72,sill,2.84,FRAME,'metal')
        for z in (sill,2.13,2.76):
            box(a,d,-10.84,-10.71,z,z+.072,FRAME,'metal')
        if not lod:
            for x in ((a+d)/2-.093,(a+d)/2+.093):
                box(x-.017,x+.017,-10.96,-10.92,.92,1.32,'#a8a9a9','metal')
                for z in (.92,1.29):
                    box(x-.017,x+.017,-10.94,-10.79,z,z+.028,'#a8a9a9','metal')
            box(a+.11,a+.45,-10.89,-10.77,2.03,2.13,FRAME,'metal')
        # Short flush transitions over the existing forecourt.
        q.extrude([(-12.07,sill-.17),(-11.33,sill-.17),(-11.33,sill),
                   (-12.07,sill-.011)],a,d,'concrete','#b8b3ab')
    # Two narrow side lights visible around the west corner.
    for y in (-10.87,-9.22):
        box(-7.96,-7.91,y,y+1.21,.87,2.8,FRAME,'metal')
        box(-7.973,-7.96,y+.07,y+1.14,.95,2.73,'#252832','glass')
        box(-8,-7.91,y,y+1.21,.79,.88,YELLOW,'paint')
    box(-7.98,-7.91,-11.09,-7.38,2.17,2.84,YELLOW,'brick')
    box(-8.02,6.84,-11.42,-10.48,2.84,4.34,'#c1bdb0','paint')

    # Stepped sloping steel fascia. Rib pitch read from the front photo.
    for a,d,h in [(-8.24,-4.78,4.68),(-4.78,3.83,5.19),(3.83,7.08,4.68)]:
        q.extrude([(-11.94,2.81),(-11.45,h),(-11.09,h),(-11.09,2.81)],
                  a,d,'metal_panel',BLUE)
        box(a,d,-11.54,-11.04,h-.13,h+.025,CAP,'metal_panel')
        if not lod:
            n = round((d-a)/.407)
            for j in range(n):
                x = a+.035+j*(d-a)/n
                q.extrude([(-11.974,2.82),(-11.487,h-.1),(-11.442,h-.1),(-11.93,2.82)],
                          x,x+.028,'metal_panel',CAP)
    box(-8.26,7.11,-11.98,-11.85,2.79,2.855,CAP,'metal_panel')
    for x in [-8.23,7.07]:
        side = Mesh()
        side.extrude([(0,2.83),(.34,4.65),(.57,4.65),(.57,2.83)],
                     -11.4,-7.29,'metal_panel',BLUE)
        if not lod:
            for j in range(10):
                u = -11.37+.407*j
                side.extrude([(-.03,2.86),(.31,4.63),(.35,4.63),(.01,2.86)],
                             u,u+.027,'metal_panel',CAP)
        if x < 0:
            q.add(side,(x,-18.69,0),yaw=-math.pi/2)
        else:
            q.add(side,(x,0,0),yaw=math.pi/2)
    sign(q,'H A D L E Y   T I R E',-.47,-11.592,4.64,.334,depth=.061,
         color='#ffdb84',lod=lod)
    if not lod:
        for x in (-5.49,-.45,4.59):
            box(x-1.19,x+1.19,-11.67,-11.31,2.735,2.82,'#c3c1b5','metal')
            box(x-1.08,x+1.08,-11.63,-11.37,2.71,2.735,'#ebe9cf','paint')
        for x,word in [(-7.55,'BRAKES'),(2.79,'EXHAUST'),(6.39,'TUNE UPS')]:
            box(x-.115,x+.115,-11.17,-11.15,1.6,2.69,WHITE,'paint')
            for j,ch in enumerate(word):
                if ch!=' ':
                    sign(q,ch,x,-11.175,2.5-j*.121,.096,depth=.008,color=CAP)
    m.add(join_faces(q),yaw=math.radians(35.3))


def join_faces(source):
    """Trim the flush joints where mansard, service doors and window frames cross."""
    import numpy as np
    import shapely as sh
    result = Mesh()
    planes = {}
    vertices = np.array(source.v)
    for ids, slot, color, smooth in reversed(source.f):
        p = vertices[list(ids)]
        n = np.cross(p[1]-p[0], p[2]-p[0])
        n /= np.linalg.norm(n)
        axis = np.argmax(abs(n))
        distance = n @ p[0]
        key = tuple(np.round([*n, distance], 8))
        face = sh.Polygon(np.delete(p, axis, axis=1))
        remainder = face
        for prior in planes.setdefault(key, []):
            if prior.intersects(remainder):
                remainder = remainder.difference(prior)
        planes[key].append(face)
        if abs(face.area-remainder.area) < 1e-9:
            result.poly(p,slot,color)
            continue
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(remainder)):
            if tri.area < 1e-8:
                continue
            q = np.insert(np.array(tri.exterior.coords)[:3],axis,0.,axis=1)
            q[:,axis] = (distance-q@n)/n[axis]
            if np.cross(q[1]-q[0], q[2]-q[0]) @ n < 0:
                q = q[::-1]
            result.poly(q,slot,color)
    return result
