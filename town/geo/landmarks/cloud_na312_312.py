"""Gambrel and shed barn, Whately.
MEASURED USGS 2024 shows steep lower pitches, 8.69 m to 6.23 m step.
FOUND Muted oxide roof in both aerials. See out/research/na312-312.md.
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

NAME = "gambrel_and_shed"
# Align the survey datum with the game terrain around this footprint.
SEAT = {"na312-312": -0.35}
IDS = ["na312-312"]


def build(b,lod,m,pieces):
    angle = .12549
    c,s = cos(angle),sin(angle)
    ring = [(x*c+y*s,y*c-x*s) for x,y in b["ring"]]
    body = Mesh()
    nw,sw,se,inside,elbow,ne = ring
    trim = "#b09b84"
    def joint(a,b):
        return a[0]+(-5.62-a[1])*(b[0]-a[0])/(b[1]-a[1]),-5.62
    west,east = joint(nw,sw),joint(se,inside)
    def gambrel(x,y):
        d = abs(x+1.25)
        return 8.69-.635*min(d,2.65)-1.39*min(max(d-2.65,0),1.48)-.30*max(d-4.13,0)
    def shed(x,y):
        return 6.23-.37*abs(x+1.25)-.006*y
    cuts = [[(x,-18),(x,18)] for x in (-5.38,-3.9,-1.25,1.4,2.88)]
    high = panels(body,[west,sw,se,east],cuts,gambrel,"#98604b",trim)
    low = panels(body,[nw,west,east,inside,elbow,ne],cuts[2:3],shed,
                 lambda x,y:"#945946" if x<0 else "#a76952",trim)
    # Close the exposed upper gable down to the lower roof on its north side.
    for a,b,z,t in high:
        if abs(a[1]+5.62)<.001 and abs(b[1]+5.62)<.001:
            body.poly([(*a,shed(*a)),(*b,shed(*b)),(*b,t),(*a,z)],"board_batten","#794231")
    wall(body,lod,west,sw,high,3.7,"#794135",trim,[(u,.66,2.21,1,"vent") for u in (2,5,8)])
    wall(body,lod,sw,se,high,3.75,"#8d4835",trim,[(4.9,3.25,.96,2.36,"slide")])
    wall(body,lod,se,east,high,3.73,"#854534",trim,
         [(2.2,.88,2.24,.92,"light"),(5.35,1,.74,2.1,"door"),(8.5,.88,1.83,.92,"light")])
    wall(body,lod,east,inside,low,3.98,"#834130",trim,[(4.1,3.5,.02,3.35,"slide")])
    wall(body,lod,inside,elbow,low,2.23,"#814b39",trim,[(2.36,1,-.11,2.1,"door")])
    wall(body,lod,elbow,ne,low,2.22,"#754136",trim,[(3,2.6,-.30,2.24,"slide"),(9,2.65,-.66,2.45,"slide")])
    wall(body,lod,ne,nw,low,2.18,"#77402f",trim,[(4,.8,.8,1,"vent"),(9,2.47,-.91,2.92,"slide")])
    wall(body,lod,nw,west,low,4,"#773d30",trim,[(x,.8,1.81,1.34,"vent") for x in (2,7,12,17,20)])
    body.box(-1.92,-.58,-16.64,-16.49,5.01,6.64,"wood","#493528")
    if not lod:
        for j in range(9):
            z = 5.07+j*.18
            body.box(-1.9,-.6,-16.72,-16.62,z,z+.08,"wood",trim)
    m.add(body,yaw=angle)
