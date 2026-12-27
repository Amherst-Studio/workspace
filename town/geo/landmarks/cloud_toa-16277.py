"""Red clapboard Cape with a long rear shed dormer and low garage.

Measured USGS roof sections in metres. See out/research/toa-16277.md
for assessor evidence and the designed openings and finishes.
"""
NAME = "south_amherst_16277"
IDS = ["toa-16277"]
wall = "clapboard"
paint = '#962328'
trim = '#762325'
accent = '#842023'
roof = '#393939'
drain = '#583538'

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


    # The western slope breaks high over the upper floor.
    gable(-3.63,5.41,-1.94,9.13,3.52,7.56,1.52,True,other=6.02,base=.54)
    gable(-3.58,1.27,-5.98,-1.94,3.13,4.93,-1.18,True,other=3.19)
    gable(-5.45,1.27,-10.68,-4.68,2.52,4.96,-7.48,other=2.79,over=.22)
    stack(1.94,3.34,6.34,8.09,.64)
    # Four narrow dark lights in the winter photograph. No shutters.
    for u in (-.96,.93,5.72,7.79):
        bay('E',5.41,u,1.31,.69,1.32,frame='#582528')
    bay('E',5.41,3.32,.62,.96,2.07,kind='entry')
    box(5.41,6.49,2.55,4.08,-.21,.56,'stone',stone)
    box(6.49,6.85,2.51,4.12,-.19,.41,'stone',stone)
    bay('E',1.27,-7.64,.49,3.15,2.12,5,'garage')
    bay('E',1.27,-3.37,1.41,1.36,1.01,2,'light')
    for x in (-3.98,-1.34):
        bay('S',-10.68,x,1.07,.96,1.02)
    for x in (2.46,4.23):
        bay('S',-1.94,x,1.24,.87,1.37)
    bay('S',-1.94,1.56,4.39,1.39,1.33,2)
    for x in (-2.18,.29,3.69):
        bay('N',9.13,x,1.13,1.01,1.44)
    for x in (-1.78,1.45):
        bay('N',9.13,x,4.36,1.04,1.26)
    bay('W',-5.45,-7.82,.31,.92,2.05,kind='service')
    for u in (-.21,3.43,7.41):
        bay('W',-3.63,u,4.24,1.56,1.18,2)
    bay('W',-3.63,.26,1.31,1.88,1.08,2)
    bay('W',-3.63,3.42,1.12,1.05,1.31)
    bay('W',-3.63,6.26,.57,1.89,2.04,2,'light')
    box(-6.61,-3.63,4.82,7.89,.32,.51,'wood','#94664a')
    for y in (5,7.72):
        box(-6.48,-6.35,y,y+.13,-.75,.32,'wood',steel)
    pipe(5.48,8.94,3.2)
    pipe(-3.70,-1.65,5.88)

    m.add(h, yaw=radians(8.06))
