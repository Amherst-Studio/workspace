"""1965 split-level, one recorded story, vinyl siding, composite shingles, screened porch and unfinished garage.
Amherst card 2674, MassGIS aerial and 2024 laser survey. Wall openings,
paint and joinery are designs. See out/research/toa-29.md for evidence.
"""
from math import pi
from mesh import Mesh

NAME = 'cloud_toa_29'
IDS = ['toa-29']


def build(b, lod, m, pieces):
    material, siding = 'clapboard', '#e1d6ae'
    door, garage, shingle = '#364944', '#f5efd8', '#706f6d'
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

    # Long east range carries a screened room off the back. The garage
    # occupies the projecting west half, below the bedroom windows.
    h = 2.91
    wall(-7.3,-5,0,8,h,[(1.58,1.36,1.02,2.41,2),(4.16,2.31,.86,2.41,3),
         (6.88,1.08,.53,2.64,'door')])
    wall(.7,-5,3,1.3,h,[])
    h = 4.32
    wall(.7,-6.3,0,7.5,h,[(2.4,3.55,.16,2.42,'bay'),(5.97,1.57,2.23,3.62,2)])
    wall(8.2,-6.3,1,10.1,h,[(1.6,1.2,2.21,3.62,2),(4.9,1.2,2.21,3.62,2),(8.2,1.2,2.21,3.62,2)])
    wall(8.2,3.8,2,9.7,h,[(1.74,1.6,2.28,3.61,2),(5,1,.53,2.66,'door'),(7.7,1.82,2.3,3.6,3)])
    wall(-7.3,3.8,3,8.8,2.91,[(1.5,1.4,1.14,2.36,2),(4.46,1.6,.61,1.37,3),(7,1.8,1.01,2.36,3)])
    house.box(.7,.81,-5,3.79,2.91,4.33,material,siding)
    ridge(-7.3,.7,-5,3.8,2.92,5.11)
    ridge(.7,8.2,-6.3,3.8,h,6.88)
    wall(-1.5,3.8,1,4,3,[(2,3.46,.76,2.71,4)])
    wall(-1.5,7.8,2,5.8,3,[(2.9,5.27,.76,2.71,6)])
    wall(-7.3,7.8,3,4,3,[(2,3.46,.76,2.71,4)])
    house.extrude([(3.8,2.89),(7.8,2.89),(3.8,3.41)],-7.31,-1.49,material,siding)
    house.extrude([(3.51,3.4),(8,2.79),(8,2.93),(3.51,3.54)],-7.47,-1.35,'roof_asphalt',shingle)
    house.box(-1.67,.64,-6.46,-4.99,2.73,2.86,'wood',door)
    for j in range(8):
        x = -1.64+j*.085
        house.box(x,x+.045,-6.37,-6.29,.03,2.72,'wood',door)
    house.box(-7.15,-6.3,-1.38,-.64,2.7,5.68,'brick','#915139')
    for x in (2.04,3.14):
        house.box(x-.48,x+.48,-6.39,-6.31,2.89,3.83,'paint',trim)
        house.box(x-.41,x+.41,-6.41,-6.38,2.96,3.76,'glass',glass)

    m.add(house, yaw=2.79467)
