"""Long field barn, Whately.
MEASURED Lower middle ridge and unequal pitches from 2024 USGS.
FOUND North roof patch in MassGIS. See out/research/na312-287.md.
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

NAME = "field_barn"
# Align the survey datum with the game terrain around this footprint.
SEAT = {"na312-287": -0.15}
IDS = ["na312-287"]


def build(b,lod,m,pieces):
    angle = .11638
    c,s = cos(angle),sin(angle)
    ring = [(x*c+y*s,y*c-x*s) for x,y in b["ring"]]
    body = Mesh()
    trim = "#af9a81"
    def level(x,y):
        sag = .44*max(0,1-abs(x+2)/15)
        return 8.28-sag-(.74 if y>0 else .67)*abs(y)

    cuts = [[(-29,0),(29,0)]] + [[(x,-6),(x,6)] for x in (-17,-2,11.5,13)]
    edges = panels(body,ring,cuts,level,
                   lambda x,y: "#bfc2bd" if y<0 else "#abb1af" if x>11.5 else "#554e47",trim)
    nw,sw,se,ne = ring
    wall(body,lod,nw,sw,edges,4.22,"#793d30",trim,[(5,4.6,-.12,3.9,"slide")])
    vents = [(x,.64,1.7,1.67,"vent") for x in (2,5,8,11,20,23,26,29,32,35,44,47,50)]
    wall(body,lod,sw,se,edges,4.08,"#864438",trim,
         sorted(vents+[(15.5,3.2,.02,3.4,"slide"),(39.6,3.4,.23,3.4,"slide"),(54,1,.40,2.1,"door")]))
    wall(body,lod,se,ne,edges,4.28,"#723c33",trim,[(5,4.35,.26,3.78,"slide")])
    wall(body,lod,ne,nw,edges,3.92,"#6c3a2e",trim,
         [(x,.86,1.38,1.95,"vent") for x in (3,7,11,15,19,23,27,31,35,39,43,47,51,54)])
    if not lod:
        for x in (-23.5,-9.5,5.6,17.5,24.5):
            body.box(x-.07,x+.07,-5.12,-5.01,.12,level(x,-5)-.18,"wood","#664237")
    m.add(body,yaw=angle)
