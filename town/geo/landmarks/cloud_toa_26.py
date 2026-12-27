"""1971 split-level, one recorded story, clapboard, asphalt composite and unfinished garage.
Amherst card 108, MassGIS aerial and 2024 laser survey. Wall openings,
paint and joinery are designs. See out/research/toa-26.md for evidence.
"""
from math import pi
from mesh import Mesh

NAME = 'cloud_toa_26'
IDS = ['toa-26']


def build(b, lod, m, pieces):
    material, siding = 'clapboard', '#abc0bf'
    door, garage, shingle = '#713a32', '#dad6c6', '#796356'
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

    # Short forward bedroom offset. The driveway curves to the east end.
    h = 4.13
    wall(-8.6,-4.7,0,8.6,h,[(2.25,3.05,.16,2.45,'bay'),(5.1,1.4,1.85,3.24,2),
         (7.36,1.04,.72,2.87,'door')])
    wall(0,-4.7,3,.5,h,[])
    h = 2.92
    wall(0,-5.2,0,8.4,h,[(1.2,1.15,1.07,2.43,2),(4,2.7,1,2.49,3),(7.1,1.18,1.07,2.43,2)])
    wall(8.4,-5.2,1,10.1,h,[(2.2,1.25,1,2.37,2),(5.2,1.4,.59,1.25,2),(7.8,1.25,1,2.37,2)])
    wall(8.4,4.9,2,17,h,[(1.8,1.34,1.1,2.4,2),(4.9,1.34,1.1,2.4,2),
         (7.4,.87,1.52,2.4,1),(10,2.1,1.3,2.35,3),(12.3,1,.52,2.64,'door'),(15.2,1.25,1.5,2.4,2)])
    h = 4.13
    wall(-8.6,4.9,3,9.6,h,[(2,1.52,1.3,2.35,2),(5.5,1.1,1.47,2.42,2),(8,1,.68,1.3,2)])
    house.box(-8.57,-.01,4.75,4.9,2.91,4.14,material,siding)
    house.box(-.15,0,-4.69,4.74,2.92,4.13,material,siding)
    ridge(-4.7,4.9,-8.6,0,h,6.1,True)
    ridge(0,8.4,-5.2,4.9,2.92,4.97)
    house.box(-2.43,-.14,-5.85,-4.65,3,3.14,'metal',door)
    for x in (-2.26,-.32):
        house.box(x,x+.09,-5.47,-5.38,.66,3,'wood',trim)
    for x in (.52,1.88,6.42,7.78):
        house.box(x-.105,x+.105,-5.29,-5.21,.99,2.51,'wood','#425559')
    house.box(7.93,8.61,-3.01,-2.28,2.8,5.4,'brick','#925b46')

    # Metal handrail follows three risers beside the landing.
    for y,z in ((-5.54,.68),(-6.41,.14)):
        house.tube((-.57,y,z),(-.57,y,z+.91),.031,slot='metal',color='#39464a')
    house.tube((-.57,-5.54,1.59),(-.57,-6.41,1.05),.039,slot='metal',color='#39464a')
    for x in (-1.4,-1.08):
        house.box(x,x+.035,-4.68,-4.635,2.01,2.72,'wood',door)

    m.add(house, yaw=2.94853)
