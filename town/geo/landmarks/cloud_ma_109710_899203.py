"""White, twin-stack house east of the common. Door faces south."""
import math

NAME = 'east_common_twin_stacks'
IDS = ['ma-109710_899203']


def build(b, lod, m, pieces):
    white, casing, shadow = '#eceae4', '#eeece3', '#adaea6'
    glass, granite = '#3c5155', '#89867f'
    box = m.box

    def block(left, right, south, north, peak, high, pitch, finish):
        verge = 1.48 if right==.28 else 6.12 if right==5.04 else right+.26
        low = lambda y: high-pitch*abs(y-peak)
        box(left,right,south,north,-.49,.33,'stone',granite)
        m.extrude([(south,.33),(north,.33),(north,low(north)-.12),
                   (peak,high-.12),(south,low(south)-.12)], left,right,'clapboard',white)
        for y,sign in [(south,-1),(north,1)]:
            edge = y+sign*.29
            z = low(edge)
            m.extrude([(peak,high),(edge,z),(edge,z-.135),(peak,high-.135)],
                      left-.26,verge,finish,'#d4d3ca' if finish=='roof_seam' else '#8b8274')
            box(left-.29,verge+.03,edge-.05,edge+.05,z-.17,z+.025,'paint',casing)
            box(left-.21,verge-.05,y-.18,y+.18,z-.24,z-.10,'paint',shadow)
            for x,s in ((left,-1),(right,1)):
                if not (s<0 and ((x==.28 and sign==1) or (x==5.04 and sign==-1))):
                    box(x-.055,x+.055,y-.074,y+.074,.27,z-.18,'paint',casing)
                m.extrude([(peak,high+.01),(edge,z+.01),(edge,z-.20),(peak,high-.20)],
                          (x-.25 if s<0 else verge-.01),(x-.31 if s<0 else verge+.05),'wood',casing)

    block(-11.93,.28,-6.135,4.15,-1.675,10.68,.815,'roof_seam')
    block(.28,5.04,-2.51,4.15,.27,7.96,.805,'roof_asphalt')
    block(5.04,13.24,-2.51,6.02,1.29,5.29,.626,'roof_asphalt')
    for x in (-7.45,-1.84):
        box(x-.32,x+.32,-1.98,-1.28,10.26,12.07,'brick','#8c4835')
        box(x-.36,x+.36,-2.02,-1.24,12.07,12.16,'brick','#6f4233')
        box(x-.23,x+.23,-1.87,-1.39,12.16,12.19,'metal','#403833')
    if not lod:
        for j in range(22):
            x = -11.85+.57*j
            for y in (-6.42,4.43):
                z = 10.68-.815*abs(y+1.675)
                m.extrude([(-1.675,10.67),(y,z-.01),(y,z+.024),(-1.675,10.704)],
                          x,x+.024,'metal','#a4a5a1')

    # Return a local horizontal/vertical drawing plane on each facade.
    def face(axis, wall):
        def part(a,b,z,t,d,e,color,material='paint'):
            if axis=='S':
                box(a,b,wall-e,wall-d,z,t,material,color,skip={"N":"f","S":"b","W":"r","E":"l"}[axis])
            elif axis=='N':
                box(a,b,wall+d,wall+e,z,t,material,color,skip={"N":"f","S":"b","W":"r","E":"l"}[axis])
            else:
                sign = 1 if axis=='E' else -1
                box(wall+sign*d,wall+sign*e,a,b,z,t,material,color,skip={"N":"f","S":"b","W":"r","E":"l"}[axis])
        return part

    def sash(draw,x,z,w=.84,h=1.58):
        l,r = x-w/2,x+w/2
        draw(l,r,z,z+h,0,.026,glass,'glass')
        if lod:
            draw(l-.07,r+.07,z-.06,z+.025,.004,.11,casing)
            return
        for a in (l,r):
            draw(a-.047,a+.047,z,z+h,0,.098,casing)
        draw(l-.084,r+.084,z-.081,z,0,.145,casing)
        draw(l-.075,r+.075,z+h,z+h+.085,0,.117,casing)
        draw(l+.047,r-.047,z+h*.49,z+h*.52,.026,.074,white)

    front = face('S',-6.135)
    for x in (-10.08,-7.97,-5.76,-3.51,-1.56):
        sash(front,x,4.31)
        if x!=-5.76:
            sash(front,x,1.16)
    west = face('W',-11.93)
    for y in (-4.74,-2.55,1.63):
        for z in (1.16,4.31):
            sash(west,y,z,.77)
    sash(west,-1.62,7.18,.69,1.12)
    # Fanlights above the attic sash and the central entry.
    for axis,center,wall,z,r in [('W',-1.62,-11.93,8.36,.39),('S',-5.76,-6.135,2.78,.88)]:
        def point(angle,radius,depth):
            u = center+radius*math.cos(angle)
            h = z+radius*math.sin(angle)
            return (u,wall-depth,h) if axis=='S' else (wall-depth,u,h)
        n = 10 if lod else 22
        for j in range(n):
            a, c = math.pi*j/n, math.pi*(j+1)/n
            pts = [point(0,0,.06),point(a,r,.06),point(c,r,.06)]
            m.poly(pts if axis=='S' else pts[::-1],'glass','#635f52' if axis=='W' else '#b6b6ae')
            m.tube(point(a,r,.12),point(c,r,.12),.052,n=5,slot='paint',color=casing,caps=False)
    x = -5.76
    front(x-.47,x+.47,.32,2.74,0,.065,'#b9ac8f','wood')
    for s in (-1,1):
        front(x+s*.51,x+s*.77,.49,2.71,0,.033,glass,'glass')
        for j in (.47,.82):
            front(x+s*j-.049,x+s*j+.049,.31,2.76,0,.158,casing)
        if not lod:
            for h in (.55,1.25,2.06):
                front(x+s*.055,x+s*.38,h,h+.49,.065,.091,'#cbbea5','wood')
            for h in (.91,1.37,1.83,2.29):
                front(x+s*.52,x+s*.77,h,h+.025,.033,.071,casing)
    front(x-.99,x+.99,2.70,2.80,0,.21,casing)
    front(x-.39,x-.33,1.28,1.43,.065,.17,'#947444','metal')
    for j,z in enumerate((.32,.156,-.008)):
        front(x-1,x+1,-.36,z,(0,.65,.96)[j],(.65,.96,1.27)[j],granite,'stone')

    # Recessed link and glazed entrance on the driveway side.
    box(.282,2.49,-5.26,-2.51,-.36,3.12,'clapboard',white)
    m.extrude([(-5.48,3.05),(-2.51,4.12),(-2.51,4.27),(-5.48,3.20)],
              .27,2.68,'roof_seam','#a7a9a3')
    link = face('S',-5.26)
    link(.8,1.76,.22,2.44,0,.048,'#bcb399','wood')
    link(.96,1.60,1.06,2.18,.048,.081,glass,'glass')
    for u in (.68,1.88):
        link(u-.053,u+.053,.13,2.51,0,.13,casing)
    link(.53,2.03,2.48,2.59,0,.18,casing)
    link(.55,2.01,-.29,.22,0,.64,granite,'stone')
    link(.55,2.01,-.30,.06,.64,.93,granite,'stone')
    garage = face('S',-2.51)
    for center in (7.17,11.12):
        garage(center-1.55,center+1.55,-.21,2.22,0,.041,'#d5d2c7','wood')
        for s in (-1,1):
            u = center+s*1.61
            garage(u-.06,u+.06,-.24,2.23,0,.14,casing)
            garage(center+s*.35,center+s*.88,1.64,1.82,.041,.062,glass,'glass')
        garage(center-1.7,center+1.7,2.23,2.36,0,.15,casing)
        if not lod:
            for j in range(1,5):
                garage(center-1.55,center+1.55,.44*j,.44*j+.023,.041,.051,shadow)
    # The lane falls eastward. Keep the concrete lip level with the supplied profiles.
    stations = [(5.45,.018,-.023),(7.17,-.008,-.043),(8.95,-.038,-.070),
                (11.12,-.083,-.108),(12.83,-.121,-.139)]
    for (a,h,t),(b,k,u) in zip(stations,stations[1:]):
        p,q,r,v = (a,-2.51,h),(a,-3.71,t),(b,-3.71,u),(b,-2.51,k)
        for tri in ((p,q,r),(p,r,v)):
            m.poly(tri,'concrete',granite)
        m.poly([(a,-3.71,-.35),(b,-3.71,-.35),r,q],"concrete",granite)
    for end in (0,-1):
        u,h,t = stations[end]
        pts = [(u,-2.51,-.35),(u,-3.71,-.35),(u,-3.71,t),(u,-2.51,h)]
        m.poly(pts if end==0 else pts[::-1],"concrete",granite)
    for x in (-10,-7.7,-4.1,-1.7,2.9):
        for z in (1.04,3.95):
            if x==2.9 and z>3: continue
            sash(face('N',4.15),x,z,.77,1.24)
    for x in (7.2,10.8):
        sash(face('N',6.02),x,1.01,.83,.94)
    sash(face('E',13.24),1.3,3.06,.71,.94)
    a = .04765
    m.v = [(math.cos(a)*x-math.sin(a)*y,math.sin(a)*x+math.cos(a)*y,z) for x,y,z in m.v]
