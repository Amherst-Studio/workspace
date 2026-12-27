"""Raised ranch with a split landing, undercroft garage and L deck.

Measured USGS roof sections in metres. See out/research/toa-16320.md
for assessor evidence and the designed openings and finishes.
"""
NAME = "south_amherst_16320"
IDS = ["toa-16320"]
wall = "clapboard"
paint = '#7e989d'
trim = '#e8e4d8'
accent = '#a55436'
roof = '#64615c'
drain = '#d2cec1'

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


    gable(-5.01,4.48,-7.58,7.96,5.07,7.45,.04,True,other=4.93,base=2.31)
    # Front half steps forward below the shared ridge.
    box(4.48,5.45,-7.58,.58,-1.35,2.32,'concrete',stone,'ldu')
    box(4.48,5.45,-7.58,.58,2.32,4.86,wall,paint,'ldu')
    h.extrude([(-7.58,4.86),(.58,4.86),(-3.51,5.57)],4.49,5.45,wall,paint)
    for y,Y,z,Z in [(-7.87,-3.51,4.91,5.72),(-3.51,.87,5.72,4.91)]:
        h.extrude([(y,z-.13),(Y,Z-.13),(Y,Z),(y,z)],2.98,5.76,'paint',trim)
        h.poly([(2.98,y,z+.01),(5.76,y,z+.01),(5.76,Y,Z+.01),(2.98,Y,Z+.01)],'roof_asphalt',roof)
    for y in (-6.14,-3.53,-.96):
        bay('E',5.45,y,3.12,1.63,1.35,2,'light')
        bay('E',5.45,y,1.34,1.35,.63,2,'light')
    bay('E',4.48,1.71,.71,1.06,2.1,kind='entry')
    bay('E',4.48,1.71,3.06,1.17,1.25,3,'light')
    bay('E',4.48,5.18,3.14,3.63,1.28,4,'light')
    # Two low screened vents in the concrete garage wall.
    for u in (3.73,6.67):
        bay('E',4.48,u,1.56,.78,.43,kind='light',frame=steel)
        if not lod:
            for j in range(4):
                box(4.55,4.59,u-.37,u+.37,1.59+.1*j,1.63+.1*j,'metal',steel)
    for j in range(4):
        box(4.49+j*.35,4.84+j*.35,.81,2.58,-.28,.65-.16*j,'stone',stone)
    for u in (.85,2.55):
        h.tube((4.57,u,1.56),(5.85,u,1.01),.036,n=6,slot='metal',color=steel)
        for j in (0,3):
            box(4.55+j*.42,4.6+j*.42,u-.025,u+.025,.12,1.56-j*.18,'metal',steel)
    # Drive passes the north end, away from the raised bank.
    for x in (-2.54,1.92):
        bay('N',7.96,x,.06,3.32,2.15,5,'garage')
        bay('N',7.96,x,3.22,1.47,1.27,2,'light')
    for x in (-3.54,-.64,2.12):
        bay('S',-7.58,x,3.21,1.27,1.17,2,'light')
    for u in (-6.23,4.26,6.38):
        bay('W',-5.01,u,3.17,1.15,1.25)
    bay('W',-5.01,-2.75,2.54,2.34,2.06,2,'light')
    bay('W',-5.01,1.07,3.47,1.61,.91,2,'light')
    bay('W',-5.01,5.35,.11,.94,2.07,kind='service')
    wood = '#986f4b'
    for x,X,y,Y in [(-9.8,-5.01,-.8,2.17),(-7.97,-5.01,-4.95,-.8)]:
        box(x,X,y,Y,2.23,2.48,'wood',wood)
        for u in (y+.08,Y-.08):
            box(x+.05,x+.19,u,u+.13,-.54,2.23,'wood',wood)
        box(x,x+.11,y+.02,Y-.02,3.33,3.44,'wood',wood)
        for j in range(0,20,5 if lod else 1):
            a=y+.13+j*(Y-y-.22)/20
            box(x+.02,x+.08,a,a+.054,2.48,3.33,'wood',wood)
    for y,x,X in [(-4.95,-7.97,-5.01),(-.8,-9.8,-7.97),(2.1,-8.38,-5.01)]:
        box(x+.035,X-.025,y,y+.08,3.31,3.41,'wood',wood)
        for j in range(0,15,5 if lod else 1):
            a=x+.14+j*(X-x-.23)/15
            box(a,a+.05,y+.01,y+.07,2.48,3.31,'wood',wood)
    for j in range(13):
        y=2.17+.24*j
        box(-9.69,-8.47,y,y+.24,2.18-.18*j,2.31-.18*j,'wood',wood,'fb')
    for x in (-9.64,-8.53):
        for z in (2.15,3.29):
            h.tube((x,2.16,z),(x,5.21,z-2.29),.074,n=4,slot='wood',color=wood)
        for j in range(4):
            box(x-.04,x+.04,2.2+j,2.28+j,2.11-.75*j,3.28-.75*j,'wood',wood)
    stack(-1.35,-5.42,6.26,7.94)
    pipe(-5.08,7.79,4.76)
    pipe(4.55,7.78,4.85)

    m.add(h, yaw=radians(17.9))
