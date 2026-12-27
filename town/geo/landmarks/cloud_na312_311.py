"""Orchard farmstand, Whately.
MEASURED Five scanned vents, 6.37 m ridge, low south canopy.
FOUND Red boards, braces and gridded lights in farm photo. See out/research/na312-311.md.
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

NAME = "orchard_farmstand"
# Align the survey datum with the game terrain around this footprint.
SEAT = {"na312-311": -0.71}
IDS = ["na312-311"]


def build(b,lod,m,pieces):
    angle = .16887
    c,s = cos(angle),sin(angle)
    ring = [(x*c+y*s,y*c-x*s) for x,y in b["ring"]]
    body = Mesh()
    a,b,e,se,ne,nw,sw,w = ring
    trim = "#664334"
    red = "#b55845"
    edges = panels(body,[sw,w,e,se,ne,nw],[[(-16,.72),(16,.72)]],
                   lambda x,y:6.37-.495*abs(y-.72),"#b6b8b4",trim)
    wall(body,lod,sw,w,edges,3.83,red,trim,
         [(x,.86,1.05,1.04,"light") for x in (1.2,3.4,5.6,7.8,9.45)])
    wall(body,lod,w,e,edges,3.78,"#a24a39",trim,
         [(1.18,.9,1,1.04,"light"),(3.6,1.84,.20,2.1,"door"),
          (6.1,1.46,1,1.1,"light"),(8.3,1.46,1,1.1,"light"),(10.53,1,.17,2.1,"door")])
    wall(body,lod,e,se,edges,3.77,red,trim,
         [(x,.85,1.04,1.04,"light") for x in (1,2.64,4.28,5.92,7.56)])
    wall(body,lod,se,ne,edges,3.82,"#a5483b",trim,[(4.2,1.24,1.86,1.17,"light")])
    wall(body,lod,ne,nw,edges,3.88,"#994433",trim,
         [(4,1.1,1.15,2.1,"door"),(10,.88,2.22,.9,"light"),
          (17,2.75,.92,2.25,"slide"),(24,.94,2.31,.8,"vent"),(28,.94,2.31,.8,"vent")])
    wall(body,lod,nw,sw,edges,3.86,red,trim,[(3,.85,1.8,1,"light"),(6,.85,1.8,1,"light")])

    # Open timber canopy. Keep the covered walk clear.
    def cover(x,y):
        return 2.53+.355*(y+7.1)
    panels(body,[a,b,e,w],[],cover,"#d4c7ae",trim)
    body.poly([(x,y,cover(x,y)-.13) for x,y in [w,e,b,a]],"wood",trim)
    body.box(-4.62,6.97,-7.01,-6.84,2.24,2.48,"wood",trim)
    for x in (-4.43,1.12,6.77):
        body.box(x-.12,x+.12,-7.05,-6.81,-1.35,2.29,"wood","#503c33")
        if not lod:
            for sign in (-1,1):
                if -4.6<x+sign*.8<7:
                    body.tube((x,-6.94,1.54),(x+sign*.8,-6.94,2.32),.09,n=4,slot="wood",color=trim)
            body.tube((x,-6.91,1.6),(x,-5.7,2.87),.1,n=4,slot="wood",color=trim)
    for x in (-12.2,-5.64,0,5.49,12.22):
        body.tube((x,.72,6.06),(x,.72,7.04),.38,n=5 if lod else 12,slot="metal",color="#999e9d")
        body.tube((x,.72,7.04),(x,.72,7.32),.53,.1,n=5 if lod else 12,slot="metal",color="#c1c3be")
    m.add(body,yaw=angle)
