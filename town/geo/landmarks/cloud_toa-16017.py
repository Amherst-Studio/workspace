"""Saltbox on the town line, low north garage, narrow connecting ridge.

Measured USGS roof sections in metres. See out/research/toa-16017.md
for assessor evidence and the designed openings and finishes.
"""
NAME = "south_amherst_16017"
IDS = ["toa-16017"]
wall = "clapboard"
paint = '#c2a875'
trim = '#f3e8cd'
accent = '#445843'
roof = '#595652'
drain = '#e1d8c4'

from math import radians
from mesh import Mesh


def build(b, lod, m, pieces):
    h = Mesh()
    box = h.box
    glass = '#344653'
    stone = '#938b7e'
    steel = '#424441'

    def gable(x, X, y, Y, e, peak, ridge, cross=False, other=None, base=.28,
              finish=wall, color=paint, over=.28, skip=''):
        # Local section looks down the ridge from the positive end.
        q = Mesh()
        if cross:
            x, X, y, Y, ridge = y, Y, -X, -x, -ridge
        end = e if other is None else other
        q.box(x, X, y, Y, -1.35, base, 'concrete', stone, skip+'du')
        q.box(x, X, y, Y, base, min(e,end)-.08, finish, color, skip+'du')
        profile = [(y,min(e,end)-.08), (Y,min(e,end)-.08)]
        if end > min(e,end):
            profile.append((Y,end-.08))
        profile.append((ridge,peak-.08))
        if e > min(e,end):
            profile.append((y,e-.08))
        q.extrude(profile,x,X,finish,color)
        for edge, level in [(y,e),(Y,end)]:
            t = edge + (-over if edge < ridge else over)
            z = level - over*(peak-level)/abs(edge-ridge)
            q.extrude([(t,z-.15),(ridge,peak-.15),(ridge,peak),(t,z)],
                      x-over,X+over,'paint',trim)
            a,c = sorted([(t,z),(ridge,peak)])
            q.poly([(x-over,a[0],a[1]+.01),(X+over,a[0],a[1]+.01),
                    (X+over,c[0],c[1]+.01),(x-over,c[0],c[1]+.01)],'roof_asphalt',roof)
            if not lod:
                q.box(x-over+.02,X+over-.02,t-.055,t+.055,z-.14,z-.025,'metal',drain)
        h.add(q,yaw=radians(90 if cross else 0))

    def bay(side, plane, u, z, w, height, panes=1, kind='sash', frame=trim, lamp=0):
        # Positive u is north for east/west walls and east for north/south.
        q = Mesh()
        a = w/2
        def band(l,r,bottom,top,depth,colour,slot='paint',start=.008):
            if lod:
                q.poly([(l,-depth,bottom),(r,-depth,bottom),(r,-depth,top),(l,-depth,top)],slot,colour)
            else:
                q.box(l,r,-depth,-start,bottom,top,slot,colour,'b')
        band(-a-.075,a+.075,-.07,height+.085,.042,frame)
        door = kind in ('entry','service')
        garage = kind == 'garage'
        band(-a,a,0,height,.057,accent if door else paint if garage else glass,
             'wood' if door or garage else 'glass',.045)
        if not lod:
            for l in (-a-.065,a):
                band(l,l+.065,0,height,.114,frame,start=.048)
            band(-a-.095,a+.095,height,height+.07,.13,frame,start=.05)
            band(-a-.085,a+.085,-.057,0,.162,stone if door or garage else frame,start=.05)
        if door:
            band(-a+.13,a-.13,1.14,height-.16,.075,glass,'glass',.062)
            if not lod:
                for j in (-1,1):
                    mid=j*a/2
                    band(mid-.15,mid+.15,.17,.98,.079,accent,'wood',.06)
                band(-a+.12,a-.12,1.51,1.54,.09,frame,start=.08)
                band(-.016,.016,1.14,height-.16,.099,frame,start=.08)
                band(a-.13,a-.065,.87,1.08,.088,steel,'metal',.06)
                band(a-.21,a-.08,.95,.99,.148,'#bd995f','metal',.09)
                band(a+lamp+.18,a+lamp+.34,1.55,1.90,.158,steel,'metal')
                band(a+lamp+.20,a+lamp+.32,1.61,1.84,.19,'#f3d99b','lit_glass',.16)
        elif garage:
            for j in range(panes):
                mid=-a+(j+.5)*w/panes
                band(mid-.26,mid+.26,1.58,1.88,.076,glass,'glass',.06)
                if not lod:
                    for k in range(3):
                        band(mid-.27,mid+.27,.11+.47*k,.48+.47*k,.073,trim,'wood',.06)
            if not lod:
                for k in range(1,5):
                    band(-a,a,.47*k,.47*k+.017,.084,steel,start=.059)
        else:
            for j in range(1,panes):
                mid=-a+w*j/panes
                band(mid-.032,mid+.032,0,height,.096,frame,start=.06)
            if not lod and kind=='sash':
                band(-a,a,height*.49,height*.49+.046,.104,frame,start=.062)
                for j in range(panes):
                    mid=-a+w*(j+.5)/panes
                    band(mid-.012,mid+.012,0,height,.082,frame,start=.06)
                    for r in (.25,.75):
                        band(mid-w/panes/2,mid+w/panes/2,height*r,height*r+.022,.088,frame,start=.06)
        at = (plane,u,z) if side in 'EW' else (u,plane,z)
        h.add(q,at,radians(dict(E=90,W=-90,N=180,S=0)[side]))

    def stack(x,y,bottom,top,width=.78):
        for z,Z,d,slot,col in [(bottom,top,0,'brick','#895442'),(top,top+.12,.072,'concrete',stone),
                               (top+.12,top+.25,-.13,'metal',steel)]:
            box(x-width/2-d,x+width/2+d,y-.31-d,y+.31+d,z,Z,slot,col,'d')

    def pipe(x,y,z):
        if not lod:
            box(x-.044,x+.044,y-.044,y+.044,.08,z,'metal',drain)
            for k in (.52,z-.45):
                box(x-.05,x+.05,y-.05,y+.05,k,k+.045,'metal',steel)


    gable(-5.88,4.42,-9.76,1.36,5.99,9.24,-6.06,other=3.24,base=.52)
    gable(-2.78,4.59,2.41,11.68,3.29,5.86,6.54,other=2.66,over=.23)
    gable(-2.75,2.43,.04,4.4,3.16,4.84,-.03,True,over=.16)
    # Shed plane recorded beyond the eastern wall, open on three sides.
    box(4.42,5.26,-6.39,-.73,-1.35,3.69,wall,paint,'ld')
    shed = Mesh()
    shed.extrude([(-8.35,2.84),(-4.33,3.95),(-4.33,4.11),(-8.35,3.0)],
                 -6.61,-.57,'wood',trim)
    shed.poly([(-6.61,-8.35,3.01),(-.57,-8.35,3.01),(-.57,-4.33,4.12),
               (-6.61,-4.33,4.12)],'roof_asphalt',roof)
    h.add(shed,yaw=radians(90))
    for u in (-6.42,-3.6,-.77):
        box(8.02,8.18,u-.08,u+.08,.52,3.04,'wood',trim)
    box(5.26,8.32,-6.59,-.61,-.63,.62,'wood','#86715a')
    bay('E',5.26,-3.58,.68,2.58,2.13,3,'light')
    bay('E',4.42,-7.78,1.45,1.35,1.45)
    bay('E',4.42,-6.08,5.01,1.01,1.44)
    bay('W',-5.88,-3.24,.43,.97,2.11,kind='entry')
    for x,z in [(-6.55,.37),(-6.91,.2),(-7.27,.03)]:
        box(x,x+(.67 if z==.37 else .36),-4.19,-2.28,-.53,z,'stone',stone)
    for u in (-8.31,-6.24,-.27):
        bay('W',-5.88,u,1.07,1.09,1.46)
    for u in (-7.49,-4.36):
        bay('W',-5.88,u,4.35,1.08,1.51)
    for x in (-4.51,-2.43,-.64,1.28,3.16):
        bay('S',-9.76,x,3.89,.97,1.51)
        if x!=-.64:
            bay('S',-9.76,x,1.23,1.02,1.58)
    bay('S',-9.76,-.64,.79,1,2.14,kind='entry')
    box(-1.56,.28,-10.71,-9.76,-.2,.73,'stone',stone)
    box(-1.6,.32,-11.05,-10.71,-.23,.55,'stone',stone)
    bay('N',1.36,-4.26,1.39,1.49,1.04,2)
    for u in (4.48,8.66):
        bay('W',-2.78,u,.12,3.12,2.24,4,'garage')
        bay('E',4.59,u,1.35,1.18,1,2,'light')
    bay('N',11.68,-.87,1.16,1.37,1.05,2)
    bay('N',11.68,2.76,.22,.94,2.07,kind='service')
    stack(-1.21,-5.62,7.82,9.71,1.03)
    pipe(-5.73,-9.83,5.63)
    pipe(4.43,11.75,2.38)

    m.add(h, yaw=radians(7.2))
