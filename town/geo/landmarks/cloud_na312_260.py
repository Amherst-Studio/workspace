"""Whately production hall and southwest office beside the field.
MEASURED USGS 2024 main pitches, high east bay, stepped monitors, loading pit.
FOUND MassGIS 109149_913205, pale industrial roof and darker 2025 office.
https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
INFERRED Dock positions from trailer lanes, public access from south parking.
MADE UP Cladding, vents, plant details, doors, windows and pedestrian shelter.
"""
import os
import sys
from math import cos, sin
from shapely import Polygon, box, constrained_delaunay_triangles
from shapely.geometry.polygon import orient
from mesh import Mesh
sys.path.insert(0, os.path.dirname(__file__))
from cloud_na312_240 import elevation, plant

NAME = 'cloud_na312_260'
IDS = ['na312-260']
ANGLE = .16


def build(b,lod,m,pieces):
    # Work along the measured long axis. Keep the slight taper at the south.
    # Recover the survey frame from the recentered eight-corner ring.
    ring=[(x*cos(ANGLE)+y*sin(ANGLE), y*cos(ANGLE)-x*sin(ANGLE))
          for x0,y0 in b['ring'] for x,y in [(x0-1.048,y0-.143)]]
    hall=Polygon(ring[:6])
    office=Polygon(ring[5:]+ring[:1])
    body=Mesh()
    ridge=9.65
    step=53.72

    def sheet(plan, height, colour):
        for t in constrained_delaunay_triangles(plan).geoms:
            body.poly([(*p,height(*p)) for p in orient(t).exterior.coords[:-1]],
                      'roof_seam',colour)

    for left,right,peak in [(-130,step,7.14),(step,130,10.73)]:
        def roof(x,y):
            return peak-.02055*abs(y-ridge)
        for low,high in [(-65,ridge),(ridge,65)]:
            patch=orient(hall.intersection(box(left,low,right,high)))
            sheet(patch,roof,'#bcbab0' if left<0 else '#c4c2b9')
            for a,d in zip(patch.exterior.coords,patch.exterior.coords[1:]):
                if a[1]==d[1]==ridge:
                    continue
                h,k=roof(*a),roof(*d)
                if a[0]==d[0]==step:
                    if left<0:
                        continue
                    base,other=h-3.59,k-3.59
                else:
                    base=other=5.92
                body.poly([(*a,base),(*d,other),(*d,k-.19),(*a,h-.19)],
                          'metal_panel','#b6b3a7')
                body.poly([(*a,h-.19),(*d,k-.19),(*d,k),(*a,h)],'metal','#666d6b')
    # Office falls toward the parking area.
    def lean(x,y):
        return 5.079+.0218*y
    sheet(office,lean,'#757978')
    for a,d in zip(ring[5:],ring[6:]+ring[:1]):
        body.poly([(*a,3.81),(*d,3.81),(*d,lean(*d)),(*a,lean(*a))],
                  'metal','#646d6a')
    a,d=ring[5],ring[0]
    body.poly([(*a,lean(*a)),(*d,lean(*d)),(*d,5.92),(*a,5.92)],
              'metal_panel','#b6b3a7')

    # Independent sections of the raised strip drain north. Its short
    # terminal bay rises again before the equipment well.
    for l,r,y0,y1,intercept,base in [(-15.4,38.1,8.96,17.94,13.43,6.85),
                                   (38.1,46.75,8.96,17.94,16.24,6.85),
                                   (53.79,69.63,9.24,28.92,14.29,10.16)]:
        def drain(x,y):
            return intercept-.021*y
        run=[(l,y0),(r,y0),(r,y1),(l,y1)]
        sheet(Polygon(run),drain,'#b8b6ab')
        for j,(a,d) in enumerate(zip(run,run[1:]+run[:1])):
            if j==1 and r==38.1:
                continue
            h,k=drain(*a),drain(*d)
            lo,hi=(h-2.81,k-2.81) if j==3 and l==38.1 else (base,base)
            body.poly([(*a,lo),(*d,hi),(*d,k),(*a,h)],'metal_panel','#a5a69e')
        if not lod:
            for j in range(int((r-l)/6)):
                x=l+2.4+6*j
                body.box(x-1.26,x+1.26,y0-.085,y0+.01,intercept-2.2,
                         intercept-1.08,'metal','#666b64')
                for t in range(6):
                    z=intercept-2.15+t*.18
                    body.box(x-1.27,x+1.27,y0-.16,y0-.08,z,z+.065,'metal','#999a90')
    plant(body,lod,0,[(48.7,4.2,4.2,2.5,6.84,8.81),(52,7,2.1,10.3,6.87,8.37),
                      (50.6,14.8,3.9,2.4,6.86,9.43),(-89.8,-28.4,2.8,1.9,4.21,5.78),
                      (-82.35,-32.55,1.8,2.8,4.21,5.68),(-95.8,-28.25,1.5,1.2,4.26,5.27)])
    # Yard grade drops 1.05 m in front of the four loading positions.
    bays={
        0:[(11,2,.05,'entry'),(25,2.4,3.1,'vent'),
           (40,3.05,.11,'dock'),(43.99,3.05,.11,'dock'),
           (48.02,3.05,.11,'dock'),(51.99,3.05,.11,'dock'),
           (64,1.92,.05,'entry'),(80,2.7,3.52,'vent'),(121.5,2.2,-.035,'entry'),
           (112,3.3,3,'vent'),(136,3.6,-.15,'roll'),(144,2.05,-.06,'entry'),
           (156,3.8,-.07,'roll'),(166,3.8,-.07,'roll')],
        1:[(8,2.1,.30,'entry'),(17,3.55,.05,'roll'),(32,3,3,'vent'),(45,3,3,'vent')],
        2:[(14,2.25,.15,'entry'),(39,3,3.25,'vent'),(55,3,3.25,'vent'),
           (83,2.1,.08,'entry'),(104,2.85,2.9,'vent'),(125,3,2.9,'vent'),
           (133,3.6,-.01,'roll'),(141,2.1,.17,'entry'),(185,3,2.9,'vent'),
           (199,2.1,.19,'entry')],
        3:[(12,3,3,'vent'),(33,4,.09,'roll'),(49,2,.07,'entry')],
        5:[(4.3,2.6,1.09,'light'),(9.1,2.6,1.09,'light'),(15.4,2.6,1.09,'light')],
        6:[(3.1,2.8,1,'light'),(7.3,2.8,1,'light'),(13.8,2.1,.08,'entry'),
           (19.2,2.8,1,'light'),(23.3,2.8,1,'light'),(27.4,2.8,1,'light')],
        7:[(3,2.55,1.1,'light'),(8,2.55,1.1,'light'),(16.2,1.93,.06,'entry')]}
    for i,(a,d) in enumerate(zip(ring,ring[1:]+ring[:1])):
        low=i>=5
        elevation(body,lod,a,d,3.81 if low else 5.92,bays.get(i,[]),
                  .53 if low else .69,'#968a78' if low else '#b6b3a7','#465858')
    if not lod:
        body.box(-86.54,-82.15,-43.74,-41.76,2.91,3.12,'metal','#495956')
        for x in [-86.31,-82.38]:
            body.box(x-.09,x+.09,-43.6,-43.42,.19,2.91,'metal','#475451')
            body.box(x-.16,x+.16,-43.67,-43.35,-.54,.22,'concrete','#959488')
        # Paired exterior service vessels on the east wall.
        for y in [25.4,29.23]:
            body.tube((109.13,y,-.64),(109.13,y,11.37),1.58,n=16,
                      slot='metal',color='#cacac0')
            body.tube((109.13,y,11.37),(109.13,y,11.83),1.58,.42,n=16,
                      slot='metal',color='#b0b0aa',caps=False)
            body.tube((109.13,y,11.82),(109.13,y,11.91),.43,n=12,
                      slot='metal',color='#777973')
        for x in [32.06,34.19,36.85]:
            body.box(x-.94,x+.94,-25.23,-21.42,-.69,5.71,'metal_panel','#8d948e')
            body.box(x-.8,x+.8,-25.32,-25.21,1.4,4.9,'metal','#535955')
    m.add(body,at=(1.048,.143,0),yaw=ANGLE)
