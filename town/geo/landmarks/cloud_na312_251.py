"""West member of the pair on the northern field track.
MEASURED USGS MA_Western_1_B24 asymmetric pitches. MassGIS 109396_913278.
FOUND Narrow blue-grey roof repeated east across a gap, pale objects to south.
https://www.mass.gov/info-details/massgis-data-2023-aerial-imagery
INFERRED Ventilated agricultural store. Access along the southern track.
MADE UP Red boards, sliding leaves and opening sequence.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from cloud_na312_249 import boards, gate, pitches, frame

NAME = 'cloud_na312_251'
IDS = ['na312-251']


def build(b,lod,m,pieces):
    east,north,west,south=b['ring']
    pitches(m,b['ring'],(-.0939,.637,8.663),(.0967,-.6492,8.718),
            ('#97a4a6','#788a92'),'#784a38')
    # Access from the gap between the two field roofs.
    w,L,yaw=frame(east,north)
    boards(w,lod,0,3.05,'#814d3b',5,())
    gate(w,lod,5.15,4.2,.16,4.22,'#693e30')
    boards(w,lod,7.25,L,'#714333',6,())
    if not lod:
        w.box(4.31,6.12,-.05,.02,5.55,6.51,'wood','#342d25')
        for j in range(6):
            w.box(4.26,6.17,-.14,-.04,5.57+j*.16,5.63+j*.16,'wood','#865e49')
    m.add(w,(*east,0),yaw)

    w,L,yaw=frame(north,west)
    boards(w,lod,0,14.55,'#6f4637',25,(0,))
    boards(w,lod,14.55,29.38,'#704636',26,())
    boards(w,lod,29.38,L,'#744531',25,(2,))
    m.add(w,(*north,0),yaw)

    w,L,yaw=frame(west,south)
    boards(w,lod,0,L,'#784837',19,(0,2))
    m.add(w,(*west,0),yaw)

    w,L,yaw=frame(south,east)
    boards(w,lod,0,17.9,'#804b37',32,(1,))
    gate(w,lod,18.45,1.1,.14,2.24,'#583d32')
    boards(w,lod,19,34.4,'#744231',28,(2,))
    boards(w,lod,34.4,L,'#794939',17,())
    if not lod:
        w.box(17.54,19.33,-.24,.02,2.46,2.56,'metal','#7f8581')
        w.box(19.21,19.44,-.19,.01,1.57,1.92,'metal','#53554d')
        w.tube((19.33,-.05,1.6),(19.33,-.05,.31),.034,slot='metal',color='#68675b')
    m.add(w,(*south,0),yaw)
