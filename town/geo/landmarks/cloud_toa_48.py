"""1950 two-story industrial warehouse, concrete or cinder block with a flat membrane roof.
Amherst card 821, MassGIS aerial and 2024 laser survey. Wall openings,
paint and joinery are designs. See out/research/toa-48.md for evidence.
"""
from math import pi
from mesh import Mesh

NAME = 'cloud_toa_48'
IDS = ['toa-48']


def build(b, lod, m, pieces):
    material, siding = 'block', '#b3aea2'
    door, garage, shingle = '#365259', '#819194', '#d0cdc4'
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

    # Long clerestories above the dispatch office. South apron has a
    # projecting receiving room and the west yard gets its own vehicle door.
    h = 6.31
    wall(-10,-13.2,0,7.7,h,[(1.5,1.05,.18,2.32,'door'),(4.8,3.5,1,2.42,5)])
    wall(4.7,-13.2,0,9.2,h,[(2,2.4,1.25,2.6,4),(5.8,3.2,1.25,2.6,5)])
    wall(13.9,-13.2,1,30.6,h,[(3.4,2,1.4,2.6,3),(7,1,.16,2.3,'door')] +
         [(x,3.2,4.4,5.65,5) for x in (11,16,21,26)])
    wall(13.9,17.4,2,23.9,h,[(2,1,.18,2.3,'door'),(6,3,3.9,5.4,4),
         (12,4,3.9,5.4,6),(18,3.5,3.9,5.4,5),(22,1,1.2,2.4,2)])
    wall(-10,17.4,3,15.4,h,[(3,3.6,.16,4.2,'bay'),(7.1,1,.18,2.34,'door'),
         (11,3.9,4.1,5.6,6)])
    wall(-10,-1.2,3,.7,h,[])
    wall(-10,-1.9,3,11.3,h,[(x,3,4.65,5.7,4) for x in (2.4,6,9.5)])
    wall(-2.3,-13.2,0,7,h,[(3.5,4,4.5,5.65,6)])

    def membrane(a,b,c,d,z):
        house.box(a-.025,b+.025,c-.025,d+.025,z-.18,z,'roof_membrane',shingle)
        for x in (a,b):
            house.box(x-.095,x+.095,c+.095,d-.095,z-.076,z+.14,'metal','#a8aaa4')
        for y in (c,d):
            house.box(a-.095,b+.095,y-.095,y+.095,z-.07,z+.15,'metal','#b5b4ae')
    membrane(-10,13.9,-13.2,17.4,h)
    west = 2.46
    wall(-18.1,-13.2,0,8.1,west,[(2.45,3.4,.16,2.29,'bay'),(6,1,.17,2.27,'door')])
    wall(-18.1,-1.9,3,11.3,west,[(2,1.8,1.5,2.31,3),(5,1.8,1.5,2.31,3),(8.7,3.3,.16,2.31,'bay')])
    wall(-10,-1.9,2,8.1,west,[(4,2,1.4,2.31,3)])
    house.extrude([(-13.2,2.44),(-1.9,2.44),(-7.75,4.16)],-18.1,-10,material,siding)
    for y in (-13.4,-1.7):
        house.extrude([(y,2.31),(y,2.46),(-7.75,4.3),(-7.75,4.15)],-18.24,-10,'roof_seam','#c5c3bd')
    dock = 2.94
    wall(-2.3,-20.5,0,7,dock,[(3.5,3.9,.16,2.85,'bay')])
    wall(4.7,-20.5,1,7.3,dock,[(4,1.2,1.5,2.5,2)])
    wall(-2.3,-13.2,3,7.3,dock,[(2.6,1,.17,2.27,'door')])
    membrane(-2.3,4.7,-20.5,-13.2,dock)
    house.box(-13.5,-10,-1.2,2,-1.2,2.5,'block',siding)
    membrane(-13.5,-10,-1.2,2,2.61)
    house.box(-9.6,-7.1,-14.6,-13.18,2.57,2.73,'metal',door)
    if not lod:
        for x,y in [(-17.65,-13.77),(-13.65,-13.77),(-1.05,-21),(3.45,-21)]:
            house.tube((x,y,-.2),(x,y,1.07),.095,slot='metal',color='#d9a538')
        for x,y in [(-5,4),(6,10),(4,-4),(-3,-7)]:
            house.box(x,x+1.3,y,y+.9,h,h+.29,'metal','#90938d')
            for j in range(6):
                house.box(x+.1,x+1.2,y+.1+j*.12,y+.15+j*.12,h+.29,h+.32,'metal','#626867')

    m.add(house, yaw=0.18426)
