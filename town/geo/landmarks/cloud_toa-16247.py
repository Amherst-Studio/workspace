"""Low brick residence with a glazed gable, garage and screened west room.

Measured USGS roof sections in metres. See out/research/toa-16247.md
for assessor evidence and the designed openings and finishes.
"""
NAME = "south_amherst_16247"
IDS = ["toa-16247"]
wall = "brick"
paint = '#874f40'
trim = '#d2c0a4'
accent = '#654031'
roof = '#897e6b'
drain = '#58483c'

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

    def pipe(x,y,z):
        if not lod:
            box(x-.044,x+.044,y-.044,y+.044,.08,z,'metal',drain)
            for k in (.52,z-.45):
                box(x-.05,x+.05,y-.05,y+.05,k,k+.045,'metal',steel)


    gable(-6.73,5.61,-10.04,5.6,3.02,4.98,.48,True,other=2.68,base=.29,over=.54)
    gable(-6.72,6.7,5.6,16.89,2.76,4.96,.42,True,other=2.7,base=.26,over=.34)
    gable(-6.71,10.34,-15.01,-4.87,2.93,4.53,-10.09,over=.41)
    gable(-10.29,-4.33,-5.06,2.76,2.83,4.29,-1.14,other=2.8,
          finish='wood',color='#735343',base=.54)
    # Deep shadow line under the continuous eave at the arrival court.
    box(5.62,6.73,-4.83,5.56,2.58,2.73,'wood',drain)
    for u in (-4.32,-.36,4.93):
        box(6.37,6.51,u-.07,u+.07,.31,2.58,'wood',drain)
        box(6.31,6.57,u-.13,u+.13,-.64,.36,'concrete',stone)
    box(5.61,6.72,-4.84,5.59,.15,.34,'concrete',stone,'lr')
    bay('E',5.61,2,.41,1.1,2.08,kind='entry',frame=drain)
    for u in (-2.59,.55,3.87):
        bay('E',5.61,u,.95,1.83 if u<0 else 1.28,1.36,2,'light',drain)
    bay('E',10.34,-10.09,.51,2.09,3.43,3,'light',drain)
    box(10.41,10.46,-11.15,-9.03,2.31,2.42,'wood',drain)
    for u in (7.37,10.33,13.18,15.56):
        bay('E',6.7,u,1.02,1.68,1.27,2,'light',drain)
    for u in (-5.04,-2.42,.02,2.71,5.44,8.29):
        bay('S',-15.01,u,1.09,1.52,1.27,2,'light',drain)
    for u in (-4.85,-1.56):
        bay('N',16.89,u,.23,2.84,2.23,4,'garage',drain)
    bay('N',16.89,1.32,.33,.98,2.02,kind='service',frame=drain)
    box(.58,2.06,16.89,17.81,-.18,.27,'concrete',stone)
    bay('N',16.89,4.38,1.11,2.44,1.2,3,'light',drain)
    for u in (4.16,7.44,10.03,13.04,15.69):
        bay('W',-6.72 if u>5.6 else -6.73,u,1.22,1.56,1.09,2,'light',drain)
    for u in (-7.45,-10.57,-13.41):
        bay('W',-6.73,u,.95,1.91,1.41,3,'light',drain)
    for u in (-3.77,-1.14,1.46):
        bay('W',-10.29,u,.83,2.29,1.73,3,'light',drain)
    bay('S',-5.06,-8.53,.83,2.77,1.73,4,'light',drain)
    bay('N',2.76,-8.42,.67,1.86,1.96,2,'light',drain)
    box(-10.32,-6.74,2.76,10.13,.33,.59,'wood','#946f52')
    for u in (3.07,6.51,9.86):
        box(-10.22,-10.07,u,u+.14,-.81,.33,'wood',drain)
    for j in range(4):
        box(-10.32,-8.64,10.13+.31*j,10.44+.31*j,-.38,.45-.15*j,'wood','#946f52')
    pipe(6.77,16.63,2.51)
    pipe(-10.36,-4.82,2.52)
    pipe(10.41,-14.78,2.61)

    m.add(h, yaw=radians(5.2))
