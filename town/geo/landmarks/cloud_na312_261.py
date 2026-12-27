"""Whately north-south store alongside the paved lane.
MEASURED 2024 USGS planes meeting along the full roof. MassGIS 109016_913073.
FOUND Bright west pitch above equipment yard. Road parallels east wall.
https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
INFERRED Working side west, facing stored implements.
MADE UP Access positions, dark boards, stops, grilles, fittings and paint.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from cloud_na312_249 import frame, pitches, boards, gate

NAME = 'cloud_na312_261'
IDS = ['na312-261']


def build(b,lod,m,pieces):
    se,ne,nw,sw=b['ring']
    pitches(m,b['ring'],(.6415,.0815,8.903),(-.642,-.0826,8.853),
            ('#cccac0','#808f98'),'#625241')

    w,L,yaw=frame(se,ne)
    boards(w,lod,0,8.7,'#675748',15,())
    boards(w,lod,8.7,35.6,'#605346',48,(0,))
    boards(w,lod,35.6,L,'#69594c',16,())
    m.add(w,(*se,0),yaw)

    w,L,yaw=frame(ne,nw)
    boards(w,lod,0,3.46,'#705e4b',6,())
    gate(w,lod,5.44,3.96,-.22,4.13,'#51463b')
    boards(w,lod,7.42,L,'#6a5748',6,())
    m.add(w,(*ne,0),yaw)

    w,L,yaw=frame(nw,sw)
    boards(w,lod,0,6.7,'#725e4f',12,())
    gate(w,lod,7.26,1.12,.14,2.24,'#54514a')
    boards(w,lod,7.82,10.4,'#6e5947',4,())
    gate(w,lod,12.8,4.8,.19,4.2,'#5d4b3b')
    boards(w,lod,15.2,30.15,'#675447',26,(1,))
    gate(w,lod,32.55,4.8,.10,4.2,'#675746')
    boards(w,lod,34.95,L,'#705e50',17,())
    if not lod:
        for j in [9.93,15.66,29.68,35.43]:
            w.tube((j,-.41,-.19),(j,-.41,1.13),.098,n=8,slot='wood',color='#90826e')
        w.box(6.51,8.04,-.29,.02,2.65,2.76,'metal','#8b908e')
        w.box(6.54,7.98,-.32,.01,-.28,.06,'concrete','#807b70')
    m.add(w,(*nw,0),yaw)

    w,L,yaw=frame(sw,se)
    boards(w,lod,0,L,'#685644',18,(0,2))
    if not lod:
        w.box(4.56,6.06,-.06,.01,5.34,6.82,'wood','#362f27')
        for j in range(9):
            z=5.37+j*.16
            w.box(4.48,6.14,-.17,-.055,z,z+.075,'wood','#726451')
    m.add(w,(*sw,0),yaw)
