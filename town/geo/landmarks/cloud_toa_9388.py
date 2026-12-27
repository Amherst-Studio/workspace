"""Gray Amity house, porch on the north and the west return."""
import math
from mesh import Mesh

NAME='cloud_toa_9388'
IDS=['toa-9388']
MIST='#bcc3ab'
TRIM='#e6e8df'
SLATE='#6d6b5c'
GLASS='#263638'


def build(b,lod,m,pieces):
    f=Mesh()
    box=f.box
    def light(panel,x,z,w,h):
        l,r=x-w/2,x+w/2
        panel.box(l-.085,r+.085,-.065,.03,z-.09,z+h+.08,'paint',TRIM,'b')
        panel.poly([(l,-.078,z),(r,-.078,z),(r,-.078,z+h),(l,-.078,z+h)],'glass',GLASS)
        if not lod:
            for a in [l-.071,r]:panel.box(a,a+.071,-.135,-.06,z,z+h,'wood',TRIM)
            panel.box(l,r,-.107,-.077,z+h*.46,z+h*.46+.055,'wood',TRIM)
            panel.box(l-.15,r+.15,-.175,-.059,z-.11,z-.04,'wood','#c8cec1')
    def side(a,c,lights,lo=-.74,hi=6.92):
        length=math.dist(a,c)
        panel=Mesh()
        panel.poly([(0,0,lo),(length,0,lo),(length,0,hi),(0,0,hi)],'clapboard',MIST)
        for x,z,w in lights:light(panel,x,z,w,1.71)
        if not lod:
            for u in (0,length-.124):panel.box(u,u+.124,-.05,.01,lo,hi,'wood',TRIM,'blrud')
            panel.box(0,length,-.113,0,hi-.16,hi,'wood',TRIM,'blrud')
        f.add(panel,at=(*a,0),yaw=math.atan2(c[1]-a[1],c[0]-a[0]))
    # Paired east and west sashes flank a cantilevered three-light bay.
    side((5.79,4.97),(-5.48,4.97),[(x,z,.88) for x in (1.58,2.7,8.22,9.36) for z in (1.33,4.68)])
    side((-5.48,4.97),(-5.48,.52),[(x,z,.88) for x in (1.16,3.12) for z in (1.36,4.59)])
    side((-5.48,.52),(-6,.52),[])
    side((-6,.52),(-6,-3.75),[(2.11,z,1.01) for z in (1.41,4.58)])
    side((-6,-3.75),(-2.48,-3.75),[(1.62,z,.91) for z in (1.49,4.61)])
    side((-2.48,-3.75),(-2.48,-9.52),[(2,z,1) for z in (1.43,4.5)])
    side((-2.48,-9.52),(3.26,-9.52),[(x,z,.85) for x in (1.31,3.57) for z in (1.33,4.68)])
    side((3.26,-9.52),(3.26,-5.27),[(2.35,z,.9) for z in (1.32,4.66)])
    side((3.26,-5.27),(6.4,-5.27),[(1.76,z,.82) for z in (1.41,4.57)])
    side((6.4,-5.27),(6.4,-.86),[(1.82,z,1.03) for z in (1.43,4.59)])
    side((6.4,-.86),(7.32,-.86),[])
    side((7.32,-.86),(7.32,5.24),[(x,z,.92) for x in (1.58,3.88) for z in (1.46,4.58)])
    side((7.32,5.24),(5.79,4.97),[])
    box(-4.03,-2.47,-9.52,-4.34,-.89,3.52,'clapboard','#919991')
    box(-4.17,-2.35,-9.63,-4.24,3.52,3.75,'roof_membrane',SLATE)
    bay=[(2.34,4.97),(1.54,5.58),(.11,5.58),(-.82,4.97)]
    for a,c in zip(bay,bay[1:]):side(a,c,[(math.dist(a,c)/2,4.61,math.dist(a,c)-.35)],4.36,6.98)
    box(-1.4,3.01,4.95,5.74,6.89,7.06,'wood',TRIM)
    # Main hipped cap and the four unequal cross ridges.
    def pitch(g,u,U,v,V,z,Z,ends):
        center=(v+V)/2
        for y,h,Y,H in [(v-.21,z-.19,center,Z),(center,Z,V+.21,z-.19)]:
            g.extrude([(y,h-.14),(Y,H-.14),(Y,H),(y,h)],u-.24,U+.24,'roof_asphalt',SLATE)
            for x in ([u-.27] if ends[0][1]<0 else [U+.24]):
                g.extrude([(y,h-.19),(Y,H-.19),(Y,H-.035),(y,h-.035)],x,x+.03,'wood',TRIM)
        for x,d in ends:
            g.poly([(x,v,z-.13),(x,V,z-.13),(x,center,Z-.105)][::d],'clapboard',MIST)
    A=(-5.64,-4.08,6.81)
    B=(6.6,-4.08,6.81)
    C=(6.6,5.26,6.81)
    D=(-5.64,5.26,6.81)
    L=(-1.46,.36,11.46)
    R=(1.93,.36,11.46)
    for panel in [(A,B,R,L),(B,C,R),(C,D,L,R),(D,A,L)]:
        f.poly(panel,'roof_asphalt',SLATE)
    pitch(f,-6,-1.38,-3.75,.52,7.10,9.55,[(-6,-1)])
    pitch(f,1.6,7.32,-.86,4.97,6.92,9.94,[(7.32,1)])
    g=Mesh()
    pitch(g,-9.52,-3.77,-3.26,2.48,6.98,9.97,[(-9.52,-1)])
    pitch(g,-5.27,.24,-6.4,2.48,6.87,11.38,[(-5.27,-1)])
    pitch(g,2.03,5.55,-3.46,1.85,7.13,9.74,[(5.55,1)])
    f.add(g,yaw=math.pi/2)
    # White diagonal bargeboard with a second narrow band inside.
    for d in (-1,1):
        f.tube((.805,5.60,9.34),(.805+2.26*d,5.60,7.11),.062,n=6,color=TRIM)
    upper=Mesh()
    light(upper,0,7.28,1.26,1.38)
    upper.box(-.036,.036,-.125,-.071,7.27,8.68,'wood',TRIM)
    upper.box(-.56,.56,-.114,-.072,8.28,8.335,'wood',TRIM)
    f.add(upper,at=(.805,5.55,0),yaw=math.pi)
    box(2.26,3.02,-.66,.2,9.24,11.72,'brick','#754d40')
    box(2.21,3.07,-.71,.25,11.68,11.87,'stone','#a0917e')
    # West return, then front gallery. The hip runs to the outside corner.
    box(-7.54,5.79,4.97,7.48,.54,.79,'wood','#858379')
    box(-7.54,-5.47,.52,4.97,.541,.79,'wood','#858379')
    for points in [[(-5.37,4.93,4.52),(6,4.93,4.52),(6,7.68,3.71),(-7.73,7.68,3.71)],
                   [(-7.73,.34,3.71),(-5.37,.34,4.52),(-5.37,4.93,4.52),(-7.73,7.68,3.71)]]:
        f.poly(points,'roof_asphalt',SLATE)
        bottom=[(x,y,z-.117) for x,y,z in points]
        f.poly(bottom[::-1],'wood',TRIM)
        for i in range(4):
            if {points[i-1],points[i]}=={points[0],points[3]} and points[0][0]==-5.37:continue
            if i==3 and points[0][0]==-7.73:continue
            f.poly([bottom[i-1],bottom[i],points[i],points[i-1]],'wood',TRIM)
    box(-7.55,5.88,7.27,7.56,3.44,3.68,'wood',TRIM)
    box(-7.54,-7.25,.51,7.27,3.43,3.69,'wood',TRIM)
    for x,y in [(x,7.36) for x in (-7.36,-5.11,-2.94,-.73,2.35,3.98,5.61)]+[(-7.36,1),(-7.36,3),(-7.36,5.2)]:
        box(x-.174,x+.174,y-.174,y+.174,-.89,.75,'stone','#857d73')
        box(x-.115,x+.115,y-.115,y+.115,.78,3.46,'wood',TRIM)
        if not lod:
            for z in [.79,1.16,3.22,3.33]:
                box(x-.15,x+.15,y-.15,y+.15,z,z+.1,'wood','#d3d6ca')
    for a,c in [(-7.36,-.73),(2.35,5.61)]:
        box(a,c,7.328,7.407,1.53,1.6,'wood',TRIM)
        box(a,c,7.31,7.41,.87,.94,'wood',TRIM)
        if not lod:
            n=round((c-a)/.165)
            for j in range(1,n):
                x=a+j*(c-a)/n
                if min(abs(x-u) for u in (-5.11,-2.94,3.98))<.16:continue
                box(x-.021,x+.021,7.33,7.38,.94,1.53,'wood',TRIM)
    box(-7.39,-7.32,.75,7.36,1.51,1.61,'wood',TRIM)
    box(-7.35,-7.29,.75,7.36,.83,1.51,'clapboard',MIST)
    box(-7.52,-7.4,.55,7.4,-.76,.54,'wood','#70746a')
    box(-7.49,5.66,7.199,7.37,-.7,.539,'wood','#71756c')
    # Shallow entry pediment and deep-set dark door behind a pale surround.
    f.poly([(2.69,7.79,3.76),(-1.07,7.79,3.76),(.81,7.79,4.31)],'clapboard',MIST)
    f.tube((-1.12,7.8,3.77),(2.74,7.8,3.77),.08,n=6,color=TRIM)
    for x in (-1.07,2.69):
        f.tube((x,7.82,3.78),(.81,7.82,4.33),.064,n=6,color=TRIM)
        p=[(x,5.58,3.79),(x,7.86,3.79),(.81,7.86,4.38),(.81,5.58,4.38)]
        f.poly(p if x>.81 else p[::-1],'roof_asphalt',SLATE)
    box(-.19,1.81,4.97,5.33,.79,3.29,'wood',TRIM)
    box(.24,1.38,5.33,5.37,.81,3.06,'wood','#353337')
    box(.35,.41,5.37,5.46,1.72,1.88,'metal','#bc9353')
    for x in (-.105,1.46):
        box(x,x+.26,5.33,5.348,1.44,3.03,'glass',GLASS)
    box(.22,1.4,5.37,5.39,3.1,3.21,'glass',GLASS)
    box(-.24,1.86,5.32,5.58,.792,.837,'stone','#a49d91')
    for k in range(5):
        y=7.48+k*.295
        box(-.31,1.93,y,y+.3,-.62,.79-.165*(k+1),'wood','#b1ada3','df')
        box(-.329,1.949,y,y+.325,.774-.165*(k+1),.804-.165*(k+1),'wood','#d1cfc4')
    m.add(f,yaw=math.radians(15.27))
