"""1963 split-level, one recorded story, clapboard, asphalt composite, enclosed porch and unfinished garage.
Amherst card 2623, MassGIS aerial and 2024 laser survey. Wall openings,
paint and joinery are designs. See out/research/toa-30.md for evidence.
"""
from math import pi
from mesh import Mesh

NAME = 'cloud_toa_30'
IDS = ['toa-30']


def build(b, lod, m, pieces):
    material, siding = 'clapboard', '#9b6452'
    door, garage, shingle = '#334953', '#cec5ae', '#646766'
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

    # Projected double garage and recessed entry, glazed rear sunroom.
    h = 4.45
    wall(-7.8,-7.3,0,8.3,h,[(2.26,3.12,.16,2.51,'bay'),(6.04,3.12,.16,2.51,'bay')])
    wall(.5,-7.3,1,3,h,[(1.52,1.61,1.37,2.4,2)])
    h = 2.98
    wall(.5,-4.3,0,8.4,h,[(1.38,1.11,.69,2.86,'door'),(4.53,2.78,.88,2.45,3),(7.24,1.16,1,2.43,2)])
    wall(8.9,-4.3,1,8.9,h,[(1.8,1.4,1,2.4,2),(4.66,1.52,.64,1.34,2),(7.18,1.4,1,2.4,2)])
    wall(8.9,4.6,2,6,h,[(1.55,1.4,1.04,2.4,2),(4.5,1.4,1.04,2.4,2)])
    wall(-1.8,4.6,2,6,4.45,[(1.77,1.73,1.5,2.9,3),(4.56,1,.18,2.29,'door')])
    wall(-7.8,4.6,3,11.9,4.45,[(1.66,1.5,1.39,2.63,2),(4.4,1.5,1.39,2.63,2),(8.9,2.32,1.46,2.42,3)])
    ridge(.5,8.9,-4.3,4.6,h,5.09)
    house.box(.35,.5,-4.3,4.46,2.96,4.44,material,siding)
    house.box(-1.8,.5,4.46,4.6,3,4.44,material,siding)
    # Hipped garage wing, short ridge running away from the street.
    corners = [(-8.04,-7.54,4.41),(.74,-7.54,4.41),(.74,4.84,4.41),(-8.04,4.84,4.41)]
    south, north = (-3.65,-3.15,6.56), (-3.65,.45,6.56)
    for j, ends in enumerate(((south,), (north,south), (north,), (south,north))):
        a, b = corners[j], corners[(j+1)%4]
        house.poly([a,b,*ends],'roof_asphalt',shingle)
        house.poly([a[:2]+(4.25,),b[:2]+(4.25,),b,a],'paint',trim)
    wall(2.9,4.6,1,4,2.95,[(1.98,3.48,.83,2.78,4)])
    wall(2.9,8.6,2,4.7,2.95,[(2.35,4.16,.83,2.78,5)])
    wall(-1.8,8.6,3,4,2.95,[(1.2,1.72,.83,2.78,2),(3.12,1,.51,2.66,'door')])
    ridge(4.6,8.6,-1.8,2.9,2.95,3.55,True)
    house.box(.55,3.06,-5.82,-4.28,2.94,3.06,'metal','#414643')
    for x in (.73,2.92):
        house.box(x-.05,x+.05,-5.67,-5.56,-.24,2.94,'metal','#414643')
    for x in (-6.6,-2.8):
        house.box(x,x+2,-7.39,-7.31,2.88,3.49,'paint',trim)
        house.box(x+.08,x+1.92,-7.41,-7.38,2.95,3.42,'glass',glass)

    for y, count in ((.64,8),(2.49,6)):
        for j in range(count):
            x = 1.02+j*.93
            z = 5.23-(y-.15)*.474
            house.extrude([(y,z),(y+1.79,z-.85),(y+1.79,z-.91),(y,z-.06)],x,x+.9,'glass','#24313a')

    # Separated short arrays on the hip leave the ridge and hips clear.
    for j in range(3):
        for side in (-1,1):
            x = -3.65+side*.38
            far = x+side*2.82
            a,b = -3.06+j,-2.12+j
            panel = [(x,a,6.5),(far,a,5.12),(far,b,5.12),(x,b,6.5)]
            house.poly(panel if side>0 else panel[::-1],'glass','#24313a')
    for z in (2.18,2.43):
        house.box(1.47,2.29,-4.27,-4.23,z,z+.033,'wood',door)

    m.add(house, yaw=2.82214)
