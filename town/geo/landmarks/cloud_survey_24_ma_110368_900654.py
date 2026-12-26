"""Linked house and outbuilding near River Drive, Hadley. LOOKS UNPROVEN.

MEASURED  Roof sections from the state scan and record footprint.
FOUND     The MassGIS 2025 aerial shows a dark west gable, two lighter
          links, and a broad mottled roof on the east end.
INFERRED  West house and east service building from the massing and yard.
MADE UP   Wall finishes, most trim and all opening layouts.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_hadley_route9_middle_house import gable
from old_campus_common import bx, face, q, turned

from cloud_survey_24_common import shed_slab, siding_palette

NAME = "cloud_survey_24_ma_110368_900654"
IDS = ["ma-110368_900654"]
DARK = "#6e7071"
LINK = "#99958a"
BARN = "#958778"


def row(positions, low, high, width=1.04):
    return tuple((x,width,low,high) for x in positions)


def lean_to(mesh, west, east, south, north, low, high, lod):
    for (x,y,z),(u,v,h) in (
        ((west,south,low),(east,south,low)),
        ((east,south,low),(east,north,high)),
        ((west,north,high),(west,south,low)),
    ):
        mesh.poly([(x,y,-.45),(u,v,-.45),(u,v,h),(x,y,z)],"clapboard","#b8afa0")
    shed_slab(mesh,[(west,south,low),(east,south,low),(east,north,high),
               (west,north,high)],LINK,lod)


def draw(mesh, record, lod, pieces):
    gable(mesh,-26.65,-13.08,-1.95,8.06,3.15,5.73,8.60,5.76,DARK,lod,
          S=dict(wins=row((2.4,6.7,10.8),3.42,4.65)),
          N=dict(wins=row((2.3,6.9,11.2),.95,2.18)+row((2.3,6.9,11.2),3.55,4.76),
                 doors=((4.6,1.00),)),
          W=dict(wins=row((2.1,7.7),.95,2.19)+row((2.1,7.7),3.55,4.77)))
    lean_to(mesh,-26.45,-16.25,-3.08,-1.84,3.07,3.75,lod)
    gable(mesh,-13.12,-4.26,-1.35,5.93,1.77,3.22,5.46,3.10,LINK,lod,
          S=dict(wins=row((2.1,4.9),.94,2.11),doors=((7.1,.96),)),
          N=dict(wins=row((2.2,6.0),.92,2.10)))
    gable(mesh,-4.32,6.88,1.06,6.74,3.53,3.56,5.62,2.73,LINK,lod,
          S=dict(wins=row((3.5,8.8),.96,2.21)),
          N=dict(wins=row((2.0,7.3),.85,1.98),doors=((9.5,.90),)))
    gable(mesh,6.85,19.73,-8.89,5.36,-1.55,4.06,9.29,4.70,BARN,lod,
          N=dict(wins=row((3.1,9.7),1.59,2.73,.88)),
          E=dict(wins=row((11.8,),2.0,3.03,.85)),
          W=dict(wins=row((4.0,),5.2,6.25,.95),doors=((1.5,.95),)))
    lean_to(mesh,7.03,20.24,-11.78,-8.79,2.73,4.03,lod)
    gable(mesh,19.70,23.87,-7.73,-2.51,-5.14,2.38,3.66,2.55,DARK,lod,
          E=dict(doors=((2.6,.95),)))

    if not lod:
        def steps(frame, length):
            bx(frame,3.93,5.27,-.015,.47,-.18,.06,"#9c9388","stone","d")
            bx(frame,4.01,5.19,-.015,.23,.06,.17,"#a79e91","stone","d")
            bx(frame,5.23,5.38,.03,.15,1.83,2.06,"#595245","metal","")
        face(mesh,(-13.08,8.06),(-26.65,8.06),steps)

    def apron(frame,length):
        q(frame,1.5,7.0,.08,2.52,.025,"#817068","wood")
        if not lod:
            for x in (1.48,7.0):
                bx(frame,x,x+.11,0,.11,.08,2.52,"#c2b5a5","paint","d")
            bx(frame,1.44,7.16,-.012,.13,2.52,2.65,"#c2b5a5","paint","")
            bx(frame,1.45,7.13,-.012,.38,-.04,.08,"#928880","concrete","d")
    face(mesh,(7.03,-11.78),(20.24,-11.78),apron)


draw.angle = 2.0
build = siding_palette(turned(draw), "#b9bca8")
