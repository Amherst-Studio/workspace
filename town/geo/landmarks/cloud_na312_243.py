"""White shed-roof hall on the west edge of the Deerfield yard.
MEASURED USGS 2024 single draining deck, east grade, two rooftop clusters.
FOUND MassGIS 109657_913385, white deck, paved east and low southeast lane.
https://www.mass.gov/info-details/massgis-data-2023-aerial-imagery
INFERRED Southeast loading dock, north pedestrian entrance on upper grade.
MADE UP Door positions, hardware, concrete plinth and blue-grey ribbed cladding.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from cloud_na312_240 import elevation, plant
from mesh import Mesh

NAME = 'cloud_na312_243'
IDS = ['na312-243']


def build(b, lod, m, pieces):
    ring = b['ring']
    def deck(p):
        return 9.227+.0208*p[0]+.0032*p[1]
    m.poly([(*p,deck(p)) for p in ring], 'roof_membrane', '#dfdfd7')
    # The truck lane is cut below the parking apron. Dock floor meets
    # the upper slab while the buffers hang over the lowered approach.
    openings = [
        [(2.1,3.1,.98,'dock'),(11.8,3.6,1.06,'roll'),
         (23.6,2.7,2.15,'light'),(29.1,2.7,2.15,'light'),
         (34.6,2.7,2.15,'light'),(40.9,2.1,1.02,'entry')],
        [(5.4,1.8,2.05,'light'),(9,1.8,2.05,'light'),(20.5,2.1,4.15,'vent')],
        [(9,2.4,4.5,'vent'),(24,2.4,4.5,'vent'),(39,1.9,-.24,'entry')],
        [(6.4,2,3.8,'vent'),(18.3,2,3.8,'vent')]]
    for i,(a,d) in enumerate(zip(ring,ring[1:]+ring[:1])):
        elevation(m,lod,a,d,8.46,openings[i],1.27,'#99a4a5','#394c58')
        h,k = deck(a),deck(d)
        m.poly([(*a,8.46),(*d,8.46),(*d,k-.23),(*a,h-.23)],'metal_panel','#99a4a5')
        m.poly([(*a,h-.23),(*d,k-.23),(*d,k),(*a,h)],'metal','#dedbd2')
    plant(m,lod,.163,[(-2.2,5.7,2.75,3.25,9.05,10.62),
                      (-2.3,-13.5,2.6,2.22,9.05,10.55)])
    if lod:
        return
    east = Mesh()
    east.box(12.59,13.76,16.55,19.3,-.58,.77,'concrete','#8d8a82',skip='u')
    for y in [-16.7,-6,-2.5]:
        east.box(12.56,12.86,y-.5,y+.5,1.76,2.88,'metal','#687579')
        east.box(12.86,12.91,y-.39,y+.39,2.46,2.72,'glass','#2c3d44')
    # Thin rain hood hung off the uphill wall.
    east.box(12.57,13.94,16.14,19.75,3.45,3.59,'metal','#394c58')
    for y in (16.42,19.41):
        east.tube((12.58,y,4.22),(13.88,y,3.54),.035,slot='metal',color='#5f686a')
    m.add(east,yaw=.163)
