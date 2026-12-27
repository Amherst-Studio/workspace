"""Fayerweather Hall. The west loggia opens to the upper campus lawn."""
from math import pi, sin, cos, atan2, hypot
from mesh import Mesh

NAME = 'cloud_toa_9032'
IDS = ['toa-9032']
BRICK = '#975c34'
BAND = '#814838'
STONE = '#aa8167'
SASH = '#d3cdb7'
SLATE = '#798580'
GLASS = '#2b331e'
GRADES = [
    [-.07,.12,.24], [.24,.23,.22], [.22,.30], [.30,.28,.25,.28],
    [.28,.20], [.20,.23], [.23,.03,-.05,-.36,-1.33],
    [-1.33,-1.43,-1.52], [-1.52,-2.30], [-2.30,-2.36,-2.41],
    [-2.41,-1.77], [-1.77,-1.84,-1.87],
    [-1.87,-.97,-.50,-.15,-.02,.12,.28,.63,1.16,1.94],
    [1.94,2.23,2.31,2.43,2.62,2.86,3.06,3.03,2.93,2.77,2.49,2.26,2.20,2.13],
    [2.13,1.21,.46,.29,.17,.07,.01,-.17], [-.17,-.02,-.03,-.04,-.07]
]


def opening(wall, x, z, lod, w=1.34, h=2.54, depth=0):
    m = Mesh()
    sash(m,x,z,lod,w,h)
    wall.add(m,at=(0,depth,0))


def sash(m,x,z,lod,w,h):
    l, r = x-w/2, x+w/2
    m.poly([(l,-.03,z),(r,-.03,z),(r,-.03,z+h),(l,-.03,z+h)],'glass',GLASS)
    if lod:
        return
    box = m.box
    for a in (l,r):
        box(a-.055,a+.055,-.145,.015,z,z+h,'paint',SASH)
    for a in (z,z+h*.55,z+h):
        box(l,r,-.115,0,a-.045,a+.045,'paint',SASH)
    for i in (-1,0,1):
        box(x+i*w/4-.021,x+i*w/4+.021,-.075,-.025,z+h*.55,z+h,'paint',SASH)
    for i in (.7,.85):
        box(l,r,-.065,-.028,z+h*i-.021,z+h*i+.021,'paint',SASH)
    box(l-.15,r+.15,-.25,.02,z-.13,z,'stone',STONE)
    if w>.8:
        box(l-.12,r+.12,-.14,.02,z+h+.06,z+h+.28,'brick',BAND)


def arcade(m, lod, c):
    # Three deep, open arches. The central axis faces a window, not a door.
    box = m.box
    box(c-9.5,c+9.5,2.7,2.96,2.72,9.3,'brick',BAND)
    box(c-9.5,c+9.5,-.18,2.97,2.12,3.16,'stone',STONE)
    box(c-9.5,c+9.5,-.16,2.94,8.85,13.72,'brick',BRICK)
    for side in (-1,1):
        x = c+side*7.75
        box(x-1.83,x+1.83,-.135,2.9,2.54,9,'brick',BRICK)
        opening(m,x,4.16,lod,1.05,2.05,-.14)
        opening(m,x,9.55,lod,.76,2.12,-.16)
        # The narrow upper sash finishes in a glazed semicircle.
        def fan(j,r,y):
            t = j*pi/12
            return x+r*cos(t),y,11.67+r*sin(t)
        for j in range(12):
            m.poly([(x,-.21,11.67),fan(j,.38,-.21),fan(j+1,.38,-.21)],'glass',GLASS)
            m.poly([fan(j,.38,-.29),fan(j,.44,-.29),fan(j+1,.44,-.29),fan(j+1,.38,-.29)],'paint',SASH)
            m.poly([fan(j,.44,-.27),fan(j,.57,-.27),fan(j+1,.57,-.27),fan(j+1,.44,-.27)],'brick',BAND)
        if not lod:
            for j in (3,6,9):
                m.tube((x,-.266,11.67),fan(j,.39,-.266),.021,n=5,color=SASH)
            for z in (9.82,10.1,10.38):
                box(x-.38,x+.38,-.258,-.20,z,z+.037,'paint',SASH)
        # Blind fan arches over the narrower flanking lights.
        for j in range(12):
            def arc(k,r):
                t = k*pi/12
                return x+r*cos(t),-.24,6.41+r*sin(t)
            m.poly([arc(j,.95),arc(j,1.28),arc(j+1,1.28),arc(j+1,.95)],'brick',BAND)
            if not lod:
                m.poly([arc(j,.37),arc(j,.94),arc(j+1,.94),arc(j+1,.37)],'brick','#75412f')
        if not lod:
            m.poly([(x-.88,-.33,6.41),(x+.88,-.33,6.41),(x,-.33,6.93)],'stone',STONE)
            for a in (-1,1):
                m.tube((x,-.36,6.93),(x+a*.88,-.36,6.41),.075,n=6,slot='stone',color=STONE)
            for z in (4.6,5,5.4):
                box(x-.51,x+.51,-.228,-.20,z,z+.035,'paint',SASH)
            for z in (4.16,9.55):
                box(x-.03,x+.03,-.26,-.21,z,z+1.1,'paint',SASH)
        if not lod:
            # Return doors inside the arcade
            a = c+side*5.89
            box(a-.08,a+.08,.65,2.39,3.11,5.54,'wood','#4a3024')
            for y in (.73,1.52,2.31):
                box(a-.13,a+.13,y-.05,y+.05,3.13,5.55,'paint',SASH)
            for y in (1.13,1.93):
                box(a-.10,a+.10,y-.32,y+.32,4.05,5.38,'glass',GLASS)
                box(a-.17,a+.17,y-.035,y+.035,4,4.32,'metal',STONE)
    for i in range(6):
        x = c+(i-2.5)*2.16
        opening(m,x,9.48,lod,1.57,2.35,-.16)
        if not lod:
            box(x-.044,x+.044,-.31,-.21,9.48,10.76,'paint',SASH)
            for z in (9.81,10.14,10.47):
                box(x-.78,x+.78,-.251,-.21,z,z+.033,'paint',SASH)
            a = x-1.08
            m.tube((a,-.23,9.31),(a,-.23,12.41),.149,.126,n=10,slot='stone',color=STONE)
            box(a-.21,a+.21,-.42,-.17,9.26,9.44,'stone',STONE)
    if not lod:
        m.tube((c+6.48,-.23,9.31),(c+6.48,-.23,12.41),.149,.126,n=10,slot='stone',color=STONE)
    if not lod:
        for j in range(7):
            x = c+(j-3)*2.16
            box(x-.215,x+.215,-.409,-.12,12.34,12.51,'stone',BAND)
    for j in (-1,0,1):
        x = c+j*4.25
        opening(m,x,4.32,lod,1.52,2.43,2.7)
        for side in (-1,1):
            a = x+side*1.9525
            box(a-.1725,a+.1725,-.14,2.72,3.14,6.38,'brick',BRICK)
            box(a-.232,a+.232,-.31,2.6,6.13,6.37,'stone',STONE)
        n = 6 if lod else 18
        for i in range(n):
            def point(k,r,y):
                t = k*pi/n
                return (x+r*cos(t),y,6.38+r*sin(t))
            a,b = point(i,1.78,-.14),point(i+1,1.78,-.14)
            m.poly([b,a,(a[0],-.14,8.9),(b[0],-.14,8.9)],'brick',BRICK)
            m.poly([a,b,point(i+1,1.78,2.74),point(i,1.78,2.74)],'brick',BAND)
            if not lod:
                m.poly([point(i,1.78,-.17),point(i,2.08,-.17),
                        point(i+1,2.08,-.17),point(i+1,1.78,-.17)],'stone',STONE)
        box(x-2.125,x-1.78,-.14,2.75,6.38,8.9,'brick',BRICK)
        box(x+1.78,x+2.125,-.14,2.75,6.38,8.9,'brick',BRICK)
    for a in (c-2.125,c+2.125):
        m.tube((a,-.14,8.04),(a,-.26,8.04),.42,n=16,slot='stone',color='#d3cdbf')
    # Each transverse station divides the rise from the toe to the
    # landing into thirds. Interpolate the new ends at ±3 m on the lawn.
    stations = [(-3,2.879),(-2,2.929),(0,2.917),(2,2.909),(3,2.89817)]
    for i in range(3):
        y = -1.26+.36*i
        def tread(x,g):
            return c+x, y, g+(3.16-g)*(i+1)/3
        for left,right in zip(stations,stations[1:]):
            a,b = tread(*left),tread(*right)
            d,e = (a[0],y+.36,a[2]),(b[0],y+.36,b[2])
            m.poly([a,b,e,d],'stone','#c6ac92')
            m.poly([(a[0],y,2.6),(b[0],y,2.6),b,a],'stone','#b79b82')
            for p,q in ((d,a),(b,e)):
                if abs(p[0]-c)>2.99:
                    m.poly([(*p[:2],2.6),(*q[:2],2.6),q,p],'stone','#b79b82')


def build(b,lod,m,pieces):
    ring = b['ring']
    # Each plinth follows the sampled grade, including the low northeast return.
    for i,((x,y),(u,v)) in enumerate(zip(ring,ring[1:]+ring[:1])):
        f = Mesh()
        L = hypot(u-x,v-y)
        g = GRADES[i]
        c = L/2
        def face(l,r,a,d,z,col):
            f.poly([(l,0,a),(r,0,d),(r,0,z),(l,0,z)],'brick',col)
        for j,(a,d) in enumerate(zip(g,g[1:])):
            l,r = L*j/(len(g)-1),L*(j+1)/(len(g)-1)
            face(l,r,a-.38,d-.38,3.1 if i==13 and l>=c-7.5 and r<=c+7.5 else 3.45,BAND)
        if i==13:
            # Leave the arcade void through to its inner wall.
            face(0,c-9.45,3.45,3.45,13.7,BRICK)
            face(c+9.45,L,3.45,3.45,13.7,BRICK)
            arcade(f,lod,c)
            bays = [3.38,6.96,10.54,L-10.54,L-6.96,L-3.38]
        else:
            face(0,L,3.45,3.45,13.7,BRICK)
            count = {0:2,1:1,3:3,5:1,6:4,7:1,9:2,11:1,12:10,14:7,15:4}.get(i,0)
            bays = [(j+.5)*L/count for j in range(count)]
        for a in bays:
            opening(f,a,4.36,lod)
            opening(f,a,9.51,lod)
            if i!=13 and a>3 and L-a>3 and max(g)<2.1 and i!=3:
                opening(f,a,1.22,lod,1.25,1.48)
        if i in (3,9):
            z = .34 if i==3 else -2.29
            f.box(c-1,c+1,-.12,.02,z,z+2.46,'wood','#523f31')
            if not lod:
                for a in (c-.46,c+.46):
                    f.box(a-.38,a+.38,-.16,-.11,z+.82,z+2.22,'glass',GLASS)
                    f.box(a-.03,a+.03,-.24,-.16,z+.9,z+1.21,'metal',STONE)
                f.box(c-1.17,c+1.17,-.42,.04,z-.32,z,'stone',STONE)
                f.box(c-.22,c+.22,-.3,0,z+2.6,z+2.85,'paint',SASH)
        f.box(-.11,L+.11,-.32,.3,13.35,13.73,'metal','#493b34')
        if i==13:
            f.box(-.22,L+.22,-.6,.14,13.51,13.69,'metal','#44332b')
            f.box(-.18,L+.18,-.45,.06,13.25,13.36,'stone',BAND)
            if not lod:
                f.box(-.12,L+.12,-.37,.03,13.035,13.16,'brick','#713c30')
        if not lod:
            for z in (3.45,9.1,12.86,13.22):
                for l,r in ([(0,c-9.45),(c+9.45,L)] if i==13 and z<4 else [(0,L)]):
                    f.box(l,r,-.26,.08,z-.13,z,'brick',BAND)
            for a in ([.4,L-.4,c-9.35,c+9.35] if i==13 else [.38,L-.38] if L>8 else []):
                for j in range(23):
                    f.box(a-.44,a+.44,-.19,.03,3.48+.42*j,3.83+.42*j,'brick','#90503e',skip='b')
        m.add(f,at=(x,y,0),yaw=atan2(v-y,u-x))

    roof = Mesh()
    # Principal slate hips in local building axes. Valleys follow the two cross wings.
    def hip(l,r,s,n,a,b,d,e,h,base=13.69):
        low = [(l,s,base),(r,s,base),(r,n,base),(l,n,base)]
        high = [(a,d,h),(b,d,h),(b,e,h),(a,e,h)]
        for j in range(4):
            roof.poly(list(dict.fromkeys([low[j-1],low[j],high[j],high[j-1]])),'roof_slate',SLATE)
        if a<b and d<e:
            roof.poly(high,'roof_membrane','#82858a')
    hip(-14.64,4.6,-26.52,22.51,-6.5,-3.4,-18.35,14.35,17.04)
    hip(-13.9,20.94,6.68,22.4,-6,13.04,14.58,14.58,16.99)
    hip(-14,11.73,-26.49,-11,-6.4,4,-18.75,-18.75,16.97)
    # Raised cross hips and vertical cheeks above the lower gutter line.
    def raised(l,r,s,n,a,b,d,e):
        hip(l,r,s,n,a,b,d,e,17.02,15.52)
        roof.box(l,r,s,n,13.65,15.52,'metal_panel','#615d58',skip='ud')
    raised(9.55,16.97,7.12,15.5,13.26,13.26,10.83,14.6)
    raised(-6.3,3.18,-25.86,-17.9,-2.65,-.47,-22.21,-19.2)
    raised(2.2,10.45,-22.38,-15.02,5.5,7.15,-18.7,-18.7)
    hip(16,24.25,11.52,17.77,19,21.2,14.64,14.64,14.97)
    raised(-5.7,3.42,-6.88,2.7,-3.45,-.24,-3.22,-.96)
    for s,n in ((-11.7,-6.86),(2.94,7.15)):
        hip(1.7,6.09,s,n,3.7,4,s+2,n-2,14.28,13.66)
    for y in (-10.24,6.35):
        roof.box(-7.84,-5.45,y-1.72,y+1.72,16.25,18.38,'brick',BRICK)
        roof.box(-7.95,-5.34,y-1.85,y+1.85,18.34,18.59,'stone','#62473a')
        for a in (-.74,.74):
            roof.box(-7.86,-7.82,y+a-.45,y+a+.45,17.57,18.12,'metal','#403531')
    for y in (-18.62,14.61):
        roof.box(2.97,4.29,y-2.72,y+2.72,15.4,18.28,'metal_panel','#858484')
        roof.box(2.89,4.37,y-2.81,y+2.81,18.28,18.47,'metal','#686768')
    # Low dark fixtures resolved in the spring aerial. Follow each
    # roof pitch, without attributing a mechanical function to them.
    if not lod:
        def panel(x,y,w,d,plane):
            p = [(u,v,plane(u,v)+.085) for u,v in
                 [(x-w/2,y-d/2),(x+w/2,y-d/2),(x+w/2,y+d/2),(x-w/2,y+d/2)]]
            roof.poly(p,'metal','#3f4447')
            for a,b in zip(p,p[1:]+p[:1]):
                roof.poly([(*a[:2],a[2]-.13),(*b[:2],b[2]-.13),b,a],'metal','#555859')
        def north(x,y):
            return max(13.69+(22.51-y)*3.35/8.16,13.69+(22.4-y)*3.30/7.82)
        def east(x,y):
            return 13.69+(4.6-x)*3.35/8
        for y,start,count in ((19.35,-7.8,5),(16.72,-7.1,4)):
            for i in range(count):
                panel(start+i*1.04,y,.62,.55,north)
        for y in (5.54,-8.43):
            for x in (-2.8,-1.14,.53):
                panel(x,y,.98,.75,east)
            for x in (-1.14,.53):
                panel(x,y+(1.2 if y>0 else -1.2),.98,.75,east)
    m.add(roof,yaw=-.012)
