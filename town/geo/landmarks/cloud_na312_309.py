"""Orchard solar shed, Whately.
MEASURED 4.68 m ridge, shallow pitches in USGS 2024.
FOUND South array, white roof in MassGIS. See out/research/na312-309.md.
INFERRED Access and finishes from yard and roof evidence.
MADE UP Unseen openings, hardware and trim details.
"""
from math import sin, cos
from pathlib import Path
import sys
from mesh import Mesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_na312_285 import panels, wall
sys.path.pop(0)

NAME = "orchard_solar"
# Align the survey datum with the game terrain around this footprint.
SEAT = {"na312-309": -0.27}
IDS = ["na312-309"]


def build(b,lod,m,pieces):
    angle = .14773
    c,s = cos(angle),sin(angle)
    ring = [(x*c+y*s,y*c-x*s) for x,y in b["ring"]]
    body = Mesh()
    nw,sw,se,ne = ring
    trim = "#d6cab4"
    def plane(x,y):
        return 4.68-.32*abs(y)
    edges = panels(body,ring,[[(-18,0),(18,0)]],plane,"#dedbd2",trim)
    wall(body,lod,nw,sw,edges,2.97,"#994e43",trim,
         [(2.4,.83,1.67,.75,"light"),(6.3,1.08,.73,2.1,"door")])
    wall(body,lod,sw,se,edges,3,"#a85b4a",trim,
         [(2,1.05,.34,2.1,"door"),(6,3.6,.06,2.82,"slide"),
          (11,1.15,1.25,.75,"light"),(14,1.15,1.25,.75,"light"),
          (18,1.15,1.25,.75,"light"),(22,1.15,1.25,.75,"light"),
          (26,3.8,-.47,2.92,"slide"),(31,1.05,-.74,2.1,"door")])
    wall(body,lod,se,ne,edges,2.96,"#92433a",trim,
         [(4.45,3.88,-.34,2.92,"slide")])
    wall(body,lod,ne,nw,edges,2.97,"#904138",trim,
         [(x,.82,1.93,.72,"vent") for x in (4,13,19,29)])
    # The array stops short of both gable ends. Preserve the dark field at distance.
    n = 1 if lod else 30
    for j in range(n):
        x = -16.35+j*32.7/n
        body.extrude([(y,plane(x,y)+d) for y,d in
                      [(-4.13,.04),(-.38,.04),(-.38,.118),(-4.13,.118)]],
                     x,x+32.7/n-.026,"glass","#292f40")
    if not lod:
        body.box(12.3,12.95,-4.7,-4.41,.58,1.4,"metal","#858477")
        body.tube((12.6,-4.6,1.35),(12.6,-4.6,3.25),.038,slot="metal",color=trim)
    m.add(body,yaw=angle)
