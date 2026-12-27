"""Two-storey Colonial with steep transverse garage and recessed link.

Measured USGS roof sections in metres. See out/research/toa-16232.md
for assessor evidence and the designed openings and finishes.
"""
NAME = "south_amherst_16232"
IDS = ["toa-16232"]
wall = "clapboard"
paint = '#b4b8aa'
trim = '#f5efda'
accent = '#354d56'
roof = '#424446'
drain = '#e2dfd2'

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


    gable(-4.02,4.32,-.78,11.5,5.99,8.53,.16,True,base=.44)
    gable(-4.01,2.69,-5.35,-.78,3.11,5.12,-.68,True,over=.19)
    gable(-4.02,4,-11.81,-3.83,3.37,7.48,-7.84,other=3.34,over=.24)
    stack(-.71,10.39,7.31,8.88)
    for y in (.51,2.86,5.34,7.82,10.17):
        bay('E',4.32,y,3.88,.94,1.47)
        if y!=5.34:
            bay('E',4.32,y,1.13,.99,1.61)
            if not lod:
                for z in (1.1,3.84):
                    for dy in (-.79,.54):
                        box(4.33,4.39,y+dy,y+dy+.25,z,z+1.56,'wood','#344847')
    bay('E',4.32,5.34,.64,1.01,2.15,kind='entry',lamp=.77)
    for y in (4.46,6.22):
        bay('E',4.32,y,.89,.32,1.77,kind='light')
    box(4.34,4.66,4.16,6.52,2.94,3.14,'wood',trim)
    for j in range(3):
        box(4.33+j*.34,4.67+j*.34,4.25,6.43,-.19,.59-j*.15,'stone',stone)
    for y in (-9.56,-6.16):
        bay('E',4,y,.39,2.81,2.3,4,'garage')
        bay('W',-4.02,y,1.23,1.19,1.23)
    bay('E',4,-7.84,3.94,1.79,1.38,2)
    bay('E',2.69,-2.32,.56,.91,2.01,kind='service')
    box(2.7,3.68,-2.98,-1.66,-.3,.5,'concrete',stone)
    for x in (-2.35,2.37):
        bay('S',-11.81,x,1.5,1.44,.86,2,'light')
        for z in (1.17,3.93):
            bay('N',11.5,x,z,1.18,1.41)
    bay('N',11.5,0,6.28,.74,.85)
    bay('S',-.78,1.45,4.04,1.03,1.42)
    bay('S',-.78,-1.56,5.21,.92,1.14)
    for u in (.73,4.69,7.11,10.21):
        bay('W',-4.02,u,3.97,1.02,1.32)
    bay('W',-4.02,1.19,1.52,2.15,1.18,3)
    bay('W',-4.02,5.32,.52,2.38,2.19,3,'light')
    bay('W',-4.02,9.41,1.1,2.05,1.54,2)
    for j in range(4):
        box(-4.38-j*.36,-4.03-j*.36,3.93,6.71,-.64,.46-.18*j,'wood','#927457')
    for u in (-.52,11.28):
        pipe(4.39,u,5.77)
    pipe(-3.85,-11.88,3.04)

    m.add(h, yaw=radians(8.04))
