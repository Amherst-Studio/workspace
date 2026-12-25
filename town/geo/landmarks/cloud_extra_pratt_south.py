"""Second grandstand of Pratt Field (Lehrman Stadium), Amherst College, across the field from the one with the press building. The batch lists
it as one of two long halls south-west of the college; OpenStreetMap has it as building=grandstand.
Read: rebuilt 2012-13 with the field (Amherst magazine and the football league's page of 2012; the college's list of finished projects, 2013).
Measured in the public laser scan of 14 May 2024: front walk 1.1 m above the ground behind it, nine rows, back wall 1.3 m thick and 4.6 m high,
 five aisles, ramps at both ends, two floodlight masts 28 m high.
Invented: brick, stone coping, benches, rails, steps to the track, store doors at the back."""
from cloud_newer_stands import *
NAME,IDS='cloud_extra_pratt_south',[]
ORIGIN=(-794.5,2376.6);ZERO=-13.45;A=-30.6;SHIFT=(-1.3,0)
RING=[(-31.1,24.3),(-36.4,15.1),(-28.1,10.4),(-27.1,12.2),(23.2,-16.9),(22.0,-19.0),(30.9,-24.2),(36.4,-14.7)]
GROUND=[z-ZERO for z in (-14.22,-13.44,-13.58,-13.61,-13.49,-13.59,-13.73,-14.09)]

def draw(m,b,lod,pieces):
    f=Mesh()
    grand(f,-37.4,37.2,(-28.6,-18.2,-7.2,4.0,15.3,26.0),lod)
    for x in (-30.4,30.1):mast(f,x,7.0,27.9,lod)
    m.add(f,yaw=math.pi)
draw.angle=A
build=turned(draw)
if __name__=='__main__':raise SystemExit(finish(globals(),'newer','src/map.json, buildings, index 25667'))
