"""1971 cape cod, one and a half stories, aluminum siding, composite roof, open porch and unfinished garage.
Amherst card 897, MassGIS aerial and 2024 laser survey. Wall openings,
paint and joinery are designs. See out/research/toa-47.md for evidence.
"""
from math import pi
from mesh import Mesh

NAME = 'cloud_toa_47'
IDS = ['toa-47']


def build(b, lod, m, pieces):
    material, siding = 'metal_panel', '#ece5d0'
    door, garage, shingle = '#792e24', '#ebebdf', '#746f67'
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

    h = 3.96
    # Two vehicle leaves under the west end. Narrow open stoop and
    # paired shutters on the living room side of the brick stack.
    wall(-7.6,-6.9,0,17,h,[(1.85,2.8,.16,2.46,'bay'),(5.13,2.8,.16,2.46,'bay'),
         (8.13,1.13,.94,2.42,2),(11.48,1.03,.34,2.49,'door'),
         (14,1.07,.94,2.42,2),(15.76,1.07,.94,2.42,2)])
    wall(9.4,-6.9,1,11,h,[(2.03,1.12,.96,2.4,2),(5.5,1.75,.96,2.4,3),(9,1.12,.96,2.4,2)])
    wall(9.4,4.1,2,11.1,h,[(1.8,1.9,.98,2.39,3),(4.6,1,.34,2.49,'door'),(7.6,2,1.31,2.43,3),(10,1,.94,2.43,2)])
    wall(-7.6,4.1,3,11,h,[(1.84,1,.18,2.3,'door'),(4.6,1.7,1.15,2.31,2),(8.6,1.7,1.15,2.31,2)])
    ridge(-7.6,9.4,-6.9,4.1,h,7.96)
    end = 3.83
    wall(-1.7,4.1,1,6.1,end,[(2,1,.19,2.31,'door'),(4.7,1.56,1.1,2.28,2)])
    wall(-1.7,10.2,2,5.9,end,[(1.6,1.2,1,2.25,2),(4.3,1.2,1,2.25,2)])
    wall(-7.6,10.2,3,6.1,end,[(3,2.5,1.2,2.25,3)])
    ridge(.5,10.2,-7.6,-1.7,end,6.02,True)
    house.box(-1.65,-.81,-1.71,-.95,3.2,8.32,'brick','#965d4e')
    house.box(-1.73,-.73,-1.79,-.87,8.32,8.45,'stone','#a69988')
    house.box(2.58,5.17,-8.5,-6.87,2.73,2.85,'wood',trim)
    house.box(2.68,5.07,-8.4,-6.9,-.43,.29,'stone','#958f84')
    for x in (2.74,4.93):
        house.box(x-.06,x+.06,-8.32,-8.2,.29,2.73,'paint',trim)
    for x in (-.25,1.31,5.65,8.89):
        house.box(x-.14,x+.14,-6.98,-6.91,.91,2.46,'wood','#405147')
    for x in (-7.6,9.4):
        for y in (-2.65,-.15):
            house.box(x-.05,x+.05,y-.54,y+.54,4,5.48,'paint',trim)
            house.box(x-.07,x+.07,y-.45,y+.45,4.1,5.38,'glass',glass)
            house.box(x-.09,x+.09,y-.46,y+.46,4.7,4.75,'paint',trim)

    # Divided entrance light and a boxed lintel under the small porch.
    house.box(3.84,3.92,-6.89,-6.84,1.63,2.34,'paint',trim)
    house.box(3.48,4.28,-6.865,-6.83,1.96,2.01,'paint',trim)
    house.box(3.14,4.62,-7.08,-6.89,2.55,2.67,'paint',trim)

    m.add(house, yaw=-0.3067)
