"""Cruciform ranch over a steep bank with a clipped east gable.

Measured USGS roof sections in metres. See out/research/toa-16299.md
for assessor evidence and the designed openings and finishes.
"""
NAME = "south_amherst_16299"
IDS = ["toa-16299"]
wall = "board_batten"
paint = '#aa845b'
trim = '#e8dabd'
accent = '#604537'
roof = '#807463'
drain = '#b8a78e'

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


    gable(-3.31,2.66,-10.24,10.17,4.07,5.34,-.19,True,other=4.15,base=2.18,over=.38)
    gable(-9.17,-3.31,-3.66,3.76,2.81,4.29,.08,other=2.79,base=-.68)
    # Broad front brow returns across the gable, with a short exposed triangle.
    box(2.66,9.98,-3.26,3.36,-1.74,2.19,'brick','#7c4a2f','ldu')
    box(2.66,9.98,-3.26,3.36,2.19,3.94,wall,paint,'ldu')
    box(2.65,10.04,-3.32,3.42,2.14,2.21,'wood',trim)
    h.extrude([(-3.26,3.94),(3.36,3.94),(.05,5.19)],2.66,9.57,wall,paint)
    a=(.01,.05,5.32)
    p=(9.64,.05,5.32)
    l=(.01,-3.69,3.91)
    r=(.01,3.79,3.91)
    L=(10.4,-3.69,3.91)
    R=(10.4,3.79,3.91)
    for face in [(l,L,p,a),(p,R,r,a),(L,R,p)]:
        h.poly(face,'roof_asphalt',roof)
    box(2.64,10.4,-3.69,3.79,3.77,3.9,'paint',trim,'u')
    # Low paired rooflets visible on either side of the central projection.
    # The card shows a pale rake above a shallow shingled eyebrow.
    h.extrude([(-2.26,4.31),(2.36,4.31),(.05,5.29)],9.43,9.86,wall,paint)
    for k in (-1,1):
        t=.05+2.45*k
        h.extrude([(t,4.21),(.05,5.24),(.05,5.37),(t,4.34)],9.45,9.99,'wood',trim)
    hood=Mesh()
    hood.extrude([(-10.52,3.84),(-9.4,4.29),(-9.4,4.4),(-10.52,3.95)],-3.69,3.79,'wood',trim)
    hood.poly([(-3.69,-10.52,3.96),(3.79,-10.52,3.96),(3.79,-9.4,4.41),
               (-3.69,-9.4,4.41)],'roof_asphalt',roof)
    h.add(hood,yaw=radians(90))
    for u in (-7.59,7.51):
        h.extrude([(u-1.66,3.89),(u+1.66,3.89),(u,4.69)],.58,3.01,wall,paint)
        for j in (-1,1):
            t=u+1.76*j
            h.extrude([(t,3.93),(u,4.63),(u,4.74),(t,4.04)],.55,3.16,'paint',trim)
            y,Y=sorted((t,u))
            z,Z=(4.05,4.75) if j<0 else (4.75,4.05)
            h.poly([(.55,y,z),(3.16,y,z),(3.16,Y,Z),(.55,Y,Z)],'roof_asphalt',roof)
        bay('E',2.66,u,2.59,.95,1.03,2,'light')
        low, high = (-10.23,-5.89) if u<0 else (3.36,10.16)
        box(2.67,2.72,low,high,-1.6,2.15,'brick','#7c4a2f','b')
        box(2.665,2.78,low-.01,high+.01,2.15,2.21,'wood',trim)
    bay('E',9.98,.05,2.58,1.83,1.23,3,'light')
    box(2.67,2.72,-4.74,-3.26,.18,2.15,'brick','#7c4a2f')
    box(2.66,2.78,-4.74,-3.26,2.15,2.21,'wood',trim)
    bay('E',2.66,-5.32,1.64,.92,2.02,kind='entry',lamp=.05)
    for j in range(3):
        box(2.66+.36*j,3.02+.36*j,-6.11,-4.49,.64,1.58-.16*j,'stone',stone)
    for side,v in [('S',-3.26),('N',3.36)]:
        bay(side,v,5.21,2.63,1.51,1.03,2,'light')
        bay(side,v,8.19,2.65,1.24,.99,2,'light')
    for side,v in [('S',-10.24),('N',10.17)]:
        bay(side,v,-.56,2.47,2.12,1.21,3,'light')
        bay(side,v,-2.27,.12,1.21,.86,2,'light')
    for u in (-7.08,6.8):
        bay('W',-3.31,u,2.43,2.17,1.19,3,'light')
        bay('W',-3.31,u,-.26,1.54,1.16,2,'light')
    for u in (-2.31,2.28):
        bay('W',-9.17,u,-.14,1.39,1.52,2,'light')
    bay('W',-9.17,0,-.97,1.04,2.13,kind='service')
    for side,v in [('N',3.76),('S',-3.66)]:
        bay(side,v,-6.27,.16,2.84,1.53,4,'light')
    box(-10.45,-9.18,-3.54,3.52,-1.23,-1.03,'wood','#896346')
    for u in (-3.31,.14,3.29):
        box(-10.36,-10.19,u,u+.17,-2.5,-1.23,'wood',steel)
    stack(-.97,-1.42,4.28,6.28,1.14)
    pipe(10.05,3.23,3.81)
    pipe(-9.24,-3.44,2.57)

    m.add(h, yaw=radians(-4.4))
