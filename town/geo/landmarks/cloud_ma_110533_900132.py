"""Brick ranch with attached projecting garage, viewed looking south.
MEASURED: spring 2024 USGS returns and MassGIS perimeter. See research note.
FOUND: historic north elevation https://ssl.cdn-redfin.com/photo/52/bigphoto/459/70638459_2.jpg
INFERRED: obscured entry and foundation, pool elevation and end lights.
"""
from mesh import Mesh
from math import pi

NAME = 'brick_pool_ranch'
IDS = ['ma-110533_900132']


def build(b, lod, m, pieces):
    house = Mesh()
    box = house.box
    cream, red, wall, glass = '#ebe5d5', '#a1333b', '#b27a60', '#34495a'
    roof = '#b5ada1'
    def trim(x, y, z, w, d, h, col=cream):
        box(x-w/2, x+w/2, y-d/2, y+d/2, z, z+h, 'paint', col)

    def bay(x, y, w, base, height, panes, door=False):
        # Face coordinates. Trim projects beyond the recessed opaque or glass leaf.
        z = base+height
        a, c = x-w/2, x+w/2
        box(a, c, y-.02, y+.023, base+.012, z-.013, 'paint' if door else 'glass', red if door else glass)
        for u in (a,c):
            trim(u,y-.065,base,.095,.15,height)
        trim(x,y-.065,z-.05,w+.18,.16,.115)
        if w<4: trim(x,y-.085,base-.045,w+.15,.2,.09)
        if door:
            if w>2:
                for j in range(6):
                    u = x+(j-2.5)*w/6
                    if not lod:
                        for k in range(4):
                            trim(u,y-.044,base+.1+k*.46,w/6-.075,.038,.36,'#9b3832')
                    box(u-.24,u+.24,y-.066,y-.04,base+1.38,base+1.65,'glass',glass)
            else:
                trim(x,y-.045,base+.83,.72,.06,1.15,'#692d32')
                box(x-.31,x+.31,y-.09,y-.06,base+.93,z-.22,'glass',glass)
                trim(x+.35,y-.125,base+.92,.075,.14,.085,'#b8a275')
        else:
            for j in range(1,panes):
                trim(a+w*j/panes,y-.06,base+.02,.075,.12,height-.04)
            if panes==1 and not lod:
                trim(x,y-.044,base+height*.43,w,.075,.05)
            if not lod:
                for u in (a,c):
                    trim(u,y-.15,base-.04,.132,.11,.07,'#995c45')
                trim(x,y-.134,z+.06,w+.29,.13,.083,'#955942')
                for u in (a+.068,c-.068):
                    trim(u,y-.042,base+.023,.035,.065,height-.03,'#abac99')

    # North is local -Y. Rear slope is steeper than the street plane.
    box(-9.04,10.1,-4.49,5.48,-1.2,.24,'concrete','#948f86')
    house.extrude([(-4.49,.24),(5.48,.24),(5.48,2.78),(1.35,4.89),(-4.49,2.42)],-9.04,10.1,'brick',wall)
    for lo,hi in [((-4.87,2.339),(1.35,5.03)),((1.35,5.03),(5.88,2.71))]:
        l,h=lo
        r,t=hi
        if l<0:
            house.extrude([(l,h-.15),(-4.53,h+.01),(-4.53,h+.16),lo],-3.24,10.38,'roof_asphalt',roof)
            l,h=-4.53,2.55
            lo=(l,h)
        house.extrude([(l,h-.15),(r,t-.15),hi,lo],-9.32,10.38,'roof_asphalt',roof)
        if l<0:
            house.extrude([(-4.91,2.22),(-4.53,2.38),(-4.53,2.54),(-4.91,2.38)],10.372,10.408,'paint',cream)
        for x in (-9.33,10.39):
            house.extrude([(l,h-.17),(r,t-.17),(r,t-.01),(l,h-.01)],x-.018,x+.018,'paint',cream)
    trim(3.63,-4.91,2.21,13.74,.067,.17)
    trim(.53,5.88,2.53,19.94,.067,.17)
    # The garage ridge dies into the front roof, with solid cheeks below both valleys.
    wing=Mesh()
    wing.extrude([(3.18,-1.2),(9.0,-1.2),(9.0,2.82),(6.12,4.31),(3.18,2.79)],-7.16,-4.49,'brick',wall)
    wing.extrude([(3.18,2.37),(9.0,2.37),(9.0,2.82),(6.12,4.31),(3.18,2.8)],-4.49,.02,'clapboard','#c9c4af')
    for l,h,r,t in [(2.89,2.79,6.12,4.46),(6.12,4.46,9.008,2.97)]:
        wing.extrude([(l,h-.15),(r,t-.15),(r,t),(l,h)],-7.49,.07,'roof_asphalt',roof)
        wing.extrude([(l,h-.17),(r,t-.17),(r,t-.01),(l,h-.01)],-7.53,-7.48,'paint',cream)
    house.add(wing,yaw=pi/2)
    bay(-6.1,-7.16,4.94,-.075,2.28,6,True)
    # Curb-free slab, rising toward the east corner.
    house.poly([(-8.62,-8.66,-.12),(-3.58,-8.66,-.13),(-3.58,-7.16,-.075),(-8.62,-7.16,-.075)],'concrete','#858482')
    for x,toe,sign in [(-8.62,-.12,-1),(-3.58,-.13,1)]:
        side=[(x,-8.66,-.6),(x,-7.16,-.6),(x,-7.16,-.075),(x,-8.66,toe)]
        house.poly(side[::sign],'concrete','#77726a')
    house.poly([(-8.62,-8.66,-.6),(-3.58,-8.66,-.6),(-3.58,-8.66,-.13),(-8.62,-8.66,-.12)],'concrete','#77726a')
    box(-2.37,.23,-4.8,-4.45,.54,2.16,'paint',cream)
    bay(-1.07,-4.8,2.35,.61,1.45,3)
    bay(2.1,-4.49,1.02,.414,1.92,1,True)
    for x in (5.22,8.13):
        bay(x,-4.49,.99,.77,1.42,1)
    for j in range(3):
        box(1.17,3.03,-6.14+j*.32,-4.48,-.4 if j==0 else .094+.16*(j-1),.094+.16*j,'concrete','#aa9f8b')
    trim(2.88,-4.58,1.8,.22,.22,.38,'#463a34')
    box(2.8,2.96,-4.78,-4.66,1.85,2.11,'lit_glass','#ffe5ac')
    # Pool side, mostly hidden from public view.
    body=house
    house=Mesh()
    box=house.box
    for x in (-7.6,-4.3,5.9):
        bay(x,-5.48,1.72,.83,1.4,2)
    bay(1.1,-5.48,2.93,.54,1.72,3)
    body.add(house,yaw=pi)
    house=Mesh()
    box=house.box
    for x in (-2,1.6):
        bay(x,-10.1,.89,.88,1.27,1)
    body.add(house,yaw=pi/2)
    house=body
    box=house.box
    box(-.04,.89,.26,1.15,4.24,5.73,'brick',wall)
    box(-.12,.97,.18,1.23,5.73,5.84,'concrete','#afaca1')
    if not lod:
        for x in (-2.77,9.96):
            house.tube((x,-4.6,-.32),(x,-4.6,2.3),.052,n=8,slot='metal',color=cream)
            house.tube((x,-4.6,2.3),(x,-4.87,2.33),.052,n=8,slot='metal',color=cream)
        for j in range(5):
            trim(-6.12,-7.22,3.22+j*.09,.62,.15,.055,'#746958')
    m.add(house,yaw=pi+.072)
