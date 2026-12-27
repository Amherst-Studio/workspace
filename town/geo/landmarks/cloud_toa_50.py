"""1972 single-story ranch with clapboard, composite shingles and unfinished garage.
Amherst card 1424, MassGIS aerial and 2024 laser survey. Wall openings,
paint and joinery are designs. See out/research/toa-50.md for evidence.
"""
from math import pi
from mesh import Mesh

NAME = 'cloud_toa_50'
IDS = ['toa-50']


def build(b, lod, m, pieces):
    material, siding = 'clapboard', '#9caa8c'
    door, garage, shingle = '#87492f', '#d8cfb7', '#666767'
    house = Mesh()
    trim, glass = '#eee8d8', '#405560'

    def wall(x, y, angle, length, height, openings):
        """Stations along this elevation, from outside left to right."""
        face = Mesh()
        box = face.box
        def panel(a, b, z, top):
            if b-a > .005 and top-z > .005:
                box(a,b,0,.17,z,top,material,siding,skip='lrud')
        cursor = 0
        for center, width, sill, head, kind in openings:
            a, b = center-width/2, center+width/2
            assert a >= cursor and b <= length and head <= height, (x,y,center)
            panel(cursor,a,.16,height)
            panel(a,b,.16,sill)
            panel(a,b,head,height)
            cursor = b
            color = {'door':door, 'bay':garage}.get(kind,glass)
            box(a,b,.095,.16,sill,head,'glass' if color==glass else 'paint',color,skip='lrud')
            if lod:
                continue
            for edge in (a,b):
                box(edge-.045,edge+.045,-.063,.10,sill+.048,head-.048,'paint',trim)
            for level in (head,sill):
                box(a-.08,b+.08,-.115,.106,level-.048,level+.048,'paint',trim)
            if kind == 'bay':
                for j in range(1,6):
                    h = sill+(head-sill)*j/6
                    box(a+.05,b-.05,.064,.098,h-.014,h+.014,'metal','#766e61')
                for j in range(4):
                    c = a+width*(j+.5)/4
                    box(c-width*.089,c+width*.089,.05,.09,head-.66,head-.41,'glass',glass)
                for edge in (a+.14,b-.14):
                    box(edge-.09,edge+.09,.032,.08,sill+.22,sill+.27,'metal','#383737')
            elif kind == 'door':
                box(a+.14,b-.14,.055,.098,head-.86,head-.15,'glass',glass)
                for c in (a+.26,b-.26):
                    box(c-.15,c+.15,.054,.10,sill+.19,sill+.85,'wood',door)
                box(b-.17,b-.11,-.04,.096,sill+.94,sill+1.11,'metal','#b89758')
                box(a-.31,a-.13,-.18,0,head-.41,head-.11,'lit_glass','#ffe2af')
                box(a-.34,a-.10,-.2,.01,head-.11,head-.05,'metal','#373637')
                count = max(1,round(sill/.17))
                for j in range(count):
                    box(a-.29,b+.29,-.86-.29*j,-.86-.29*j+.29 if j else .01,-.24,sill-.04-j*sill/count,'concrete','#a49d90',skip='bd')
            else:
                for j in range(1,kind):
                    c = a+width*j/kind
                    box(c-.034,c+.034,.012,.08,sill+.05,head-.05,'paint',trim)
                if head-sill > .9:
                    h = head-(head-sill)*.44
                    box(a,b,.033,.072,h-.024,h+.024,'paint',trim)
        panel(cursor,length,.16,height)
        box(0,length,0,.18,-1.2,.16,'concrete','#918d83',skip='lrud')
        if not lod:
            box(0,length,-.08,.12,height-.14,height,'paint',trim,skip='lrud')
            box(0,.105,-.052,.02,.16,height-.15,'paint',trim,skip='lud')
            if length > 5:
                box(length-.19,length-.11,-.104,-.01,.2,height-.1,'metal',trim)
        house.add(face,(x,y,0),angle*pi/2)

    def ridge(start, end, low, high, eave, peak, cross=False):
        roof = Mesh()
        if cross:
            low, high = -high, -low
        mid = (low+high)/2
        roof.extrude([(low,eave-.02),(high,eave-.02),(mid,peak-.17)],start,end,material,siding)
        lip = eave-.28*(peak-eave)/(mid-low)
        for edge in (low-.28,high+.28):
            roof.extrude([(edge,lip-.17),(edge,lip),(mid,peak),(mid,peak-.17)],
                         start-.24,end+.24,'roof_asphalt',shingle)
            if not lod:
                roof.box(start-.25,end+.25,edge-.04,edge+.04,lip-.17,lip-.015,'paint',trim)
                for x in (start-.26,end+.24):
                    roof.extrude([(edge,lip-.19),(edge,lip+.01),(mid,peak+.01),(mid,peak-.19)],x,x+.02,'paint',trim)
        house.add(roof,yaw=pi/2 if cross else 0)

    h = 3.32
    wall(-11.4,-4.6,0,14,h,[(1.49,1.38,1,2.34,2),(4.32,1.38,1,2.34,2),
         (8.45,3.72,.67,2.38,4),(12.62,1.12,.35,2.51,'door')])
    wall(2.6,-4.6,3,2.6,h,[])
    wall(2.6,-7.2,0,7.7,h,[(3.85,5.74,.16,2.46,'bay')])
    wall(10.3,-7.2,1,3.7,h,[(1.84,1.39,1.28,2.31,2)])
    wall(10.3,-3.5,2,.4,h,[])
    wall(9.9,-3.5,1,8.4,h,[(2.1,1.08,.2,2.32,'door'),(5.8,2.1,.89,2.38,3)])
    wall(9.9,4.9,0,.5,h,[])
    wall(10.4,4.9,1,.9,h,[])
    wall(10.4,5.8,2,21.8,h,[(2,2.62,.44,2.48,3),(5.1,1.03,.43,2.54,'door'),
         (8.7,2.72,1.11,2.39,4),(12.5,.94,1.55,2.38,1),(15.47,1.62,.99,2.4,2),
         (19.27,1.62,.99,2.4,2)])
    wall(-11.4,5.8,3,10.4,h,[(2.4,1.32,.94,2.33,2),(5,1.2,1.53,2.33,2),(8,1.32,.94,2.33,2)])
    ridge(-11.4,10.3,-4.6,5.8,h,5.52)
    ridge(-7.2,5.77,2.6,10.3,3.35,4.91,True)
    house.box(-.62,2.59,-6.3,-4.57,2.72,2.85,'wood','#604b3c')
    house.box(-.44,-.17,-6.22,-5.91,-.25,2.72,'stone','#957f62')
    house.box(4.7,10.35,5.78,8.83,.23,.36,'wood','#95714c')
    for x in (4.85,6.6,8.4,10.2):
        house.box(x-.06,x+.06,8.61,8.74,-.45,1.27,'wood','#806141')
    for z in (.79,1.24):
        house.box(4.74,10.34,8.6,8.75,z,z+.08,'wood','#806141')
    house.box(-4.13,-3.31,1.59,2.22,3,6,'brick','#975844')

    # The lower south pitch carries a continuous dark PV bank.
    for j in range(12):
        x = -11.04+j*.99
        house.extrude([(-4.45,3.48),(-1,4.94),(-1,5),(-4.45,3.54)],x,x+.96,'glass','#293643')

    # Open flight down the east end of the mapped deck.
    for j in range(3):
        house.box(10.35+j*.34,10.69+j*.34,6.05,7.1,.22-j*.13,.32-j*.13,'wood','#95714c')
    for x in (.94,1.18,1.42):
        house.box(x,x+.04,-4.58,-4.52,1.66,2.35,'wood',door)

    m.add(house, yaw=-0.23872)
