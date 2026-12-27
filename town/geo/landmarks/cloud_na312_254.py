"""Whately east-west shed at the bend of the paved road.
MEASURED MassGIS 109001_913016 and USGS 2024 opposing slopes.
FOUND Pale roof, yard north and unpaved west access.
https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
INFERRED A store with cart access from the yard.
MADE UP Grey timber, vent positions, door and ironwork.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from cloud_na312_249 import boards, gate, frame

NAME = 'cloud_na312_254'
IDS = ['na312-254']


def build(b,lod,m,pieces):
    se,ne,nw,sw=b['ring']
    def south(x,y):
        return -.0803*x+.6383*y+8.78

    def north(x,y):
        return .0815*x-.6541*y+8.834

    def peak(a,d):
        f=south(*a)-north(*a)
        t=f/(f-south(*d)+north(*d))
        return tuple(x+t*(y-x) for x,y in zip(a,d))

    east,west=peak(se,ne),peak(sw,nw)
    for run,plane,tint in [([west,sw,se,east],south,'#c2c6c5'),
                           ([east,ne,nw,west],north,'#9ba7ac')]:
        m.poly([(*u,plane(*u)) for u in run],'roof_seam',tint)
        for a,d in zip(run,run[1:]):
            h,k=plane(*a),plane(*d)
            m.poly([(*a,4.4),(*d,4.4),(*d,k-.16),(*a,h-.16)],'board_batten','#817567')
            m.poly([(*a,h-.16),(*d,k-.16),(*d,k),(*a,h)],'metal','#999d9a')
    m.tube((west[0]-.12,west[1]-.015,south(*west)),
           (east[0]+.12,east[1]+.015,south(*east)),.09,n=6,slot='metal',color='#bebfbc')

    # Toward the road, closed boards and two banks of vents.
    w,L,yaw=frame(se,ne)
    boards(w,lod,0,L,'#827567',17,())
    if not lod:
        for x in (3.5,6.45):
            w.box(x-.61,x+.61,-.05,.02,5.09,6.15,'wood','#332f29')
            for j in range(7):
                w.box(x-.65,x+.65,-.14,-.04,5.11+j*.15,5.18+j*.15,'metal','#918d83')
    m.add(w,(*se,0),yaw)

    w,L,yaw=frame(ne,nw)
    boards(w,lod,0,11.8,'#786959',21,(1,))
    boards(w,lod,11.8,32.2,'#837464',36,())
    gate(w,lod,34.25,4.1,.07,4.16,'#635445')
    boards(w,lod,36.3,38,'#807264',3,())
    gate(w,lod,38.51,1.02,.09,2.19,'#54524a')
    boards(w,lod,39.02,L,'#796d60',11,())
    if not lod:
        w.box(37.66,39.32,-.21,.02,2.51,2.64,'metal','#8e918c')
        w.box(39.38,39.59,-.25,.01,1.96,2.28,'metal','#434640')
        w.box(39.41,39.56,-.27,-.24,2,2.2,'lit_glass','#e0d5af')
    m.add(w,(*ne,0),yaw)

    w,L,yaw=frame(nw,sw)
    boards(w,lod,0,3.2,'#736553',6,())
    gate(w,lod,5.1,3.8,-.04,4.2,'#706253')
    boards(w,lod,7,L,'#736553',5,())
    m.add(w,(*nw,0),yaw)

    w,L,yaw=frame(sw,se)
    boards(w,lod,0,15.1,'#857867',27,(1,))
    boards(w,lod,15.1,30.5,'#796e60',28,())
    boards(w,lod,30.5,L,'#817361',27,(1,))
    m.add(w,(*sw,0),yaw)
