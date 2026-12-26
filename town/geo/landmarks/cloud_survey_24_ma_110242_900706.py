"""Stepped gabled building off River Drive, Hadley. LOOKS UNPROVEN.

MEASURED  Three roof sections from the scan.
FOUND     MassGIS 2025: light metal on the east gable, grey-brown roof on
          the central block, dark west end, drive and yard to the north.
INFERRED  North access from the yard. The parcel has a medical-office code.
MADE UP   Cladding, doors and windows. No occupant identification.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, turned, wall

NAME = "cloud_survey_24_ma_110242_900706"
IDS = ["ma-110242_900706"]

WHITE = "#d2c9b8"
GLASS = "#455559"
BASE = "#8d857a"


def pane(x, width=1.19):
    return W(x, width, 1.04, 2.23, depth=.13, frame=WHITE, glass=GLASS, bars=(0, 1))


def entry(x):
    return W(x, 1.06, .14, 2.24, door=True, depth=.24, frame=WHITE, leaf="#646458",
             glass=GLASS)


def facade(frame, length, height, color, lod, windows, doors):
    wall(frame, length, -.49, height, color, [*windows, *map(entry, doors)],
         lod, "clapboard")
    if lod:
        return
    for x in doors:
        bx(frame, x-.66, x+.66, 0, .35, -.22, .14, BASE, "concrete", "d")
        bx(frame, x-.77, x+.77, 0, .47, -.36, -.22, BASE, "concrete", "d")
        bx(frame, x+.69, x+.83, .02, .13, 2.10, 2.30, "#665c4d", "metal", "")
    for x in (.03, length-.15):
        bx(frame,x,x+.12,0,.05,-.46,height,WHITE,"paint","d")


def gable(mesh, bounds, ridge, heights, roof, color, lod, openings):
    west, east, south, north = bounds
    z_south, z_ridge, z_north = heights
    profile = [(south,z_south), (ridge,z_ridge), (north,z_north)]
    for (a,h), (b,k) in zip(profile,profile[1:]):
        mesh.poly([(west,a,h),(east,a,h),(east,b,k),(west,b,k)], *roof)
    cut = min(z_south,z_north)-.02
    for x, outward in ((west,-1),(east,1)):
        vertices = [(x,v,z) for v,z in profile] + [(x,north,cut),(x,south,cut)]
        mesh.poly(vertices[::-1] if outward == 1 else vertices, "clapboard", color)
    edges = [
        ((west,south),(east,south),z_south),
        ((east,south),(east,north),cut),
        ((east,north),(west,north),z_north),
        ((west,north),(west,south),cut),
    ]
    for i,(a,b,z) in enumerate(edges):
        windows,doors = openings.get(i, ((),()))
        face(mesh,a,b,lambda f,length: facade(f,length,z,color,lod,windows,doors))


def draw(mesh, record, lod, pieces):
    gable(mesh,(-16.90,2.70,-6.54,4.08),-1.75,(3.34,5.40,2.97),
          ("roof_asphalt","#81766d"),"#b9b0a0",lod,
          {0:([pane(x) for x in (3.4,8.0,14.9)],()),
           2:([pane(x) for x in (2.5,8.0,16.4)],(12.2,))})
    gable(mesh,(2.66,18.24,-6.44,7.01),.02,(4.31,6.47,4.26),
          ("roof_seam","#b3b4ad"),"#a69f90",lod,
          {0:([pane(x,1.40) for x in (3.3,8.9,12.1)],()),
           1:([pane(3.1),pane(10.1)],()),
           2:([pane(2.2),pane(10.5,1.63)],(6.3,))})
    # Narrow western cross-gable. Rotate the local profile so the
    # short annex ridge runs north-south.
    from mesh import Mesh
    annex = Mesh()
    gable(annex,(-6.40,2.80,16.87,21.19),19.10,(2.58,3.17,2.38),
          ("roof_asphalt","#655d57"),"#897e70",lod,
          {0:([pane(5.5,.85)],()),2:([],(3.7,))})
    mesh.add(annex,yaw=1.5707963267948966)


draw.angle = .84
build = turned(draw)
