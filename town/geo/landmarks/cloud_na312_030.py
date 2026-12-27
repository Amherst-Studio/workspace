"""Sunderland bank-side agricultural building.
MEASURED USGS spring 2024, transverse 6.6 m gable, east skirt and low north return.
FOUND https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
Black main covering, pale narrow wing and a gravel court above the west slope.
INFERRED transparent cover on north wing, open east apron from ground returns.
MADE UP boarding, latches, pier spacing, glazing and low retaining wall finish.
"""
import os,sys,math
import numpy as np
from mesh import Mesh
sys.path.insert(0,os.path.dirname(__file__))
from cloud_na312_018 import fold,elevation

NAME = 'cloud_na312_030'
IDS = ['na312-030']


def build(b,lod,m,pieces):
    angle = math.radians(34.7)
    c,s = math.cos(angle),math.sin(angle)
    r = np.array(b['ring']) @ [[c,-s],[s,c]]
    f = Mesh()
    paint,trim = '#827264','#c1bba8'
    north,south = (2.31,-.99),(2.31,-12.87)
    body = np.array([north,r[2],r[3],r[4],south])
    fold(f,body,1,[(-13,3.76),(-7.06,6.64),(-.65,3.62)],'roof_asphalt','#3d3e40','board_batten',paint,3.39)
    openings = {1:[(4.4,2.94,.1,3.24,'bay')],2:[(2.2,1.08,1,2.25,'light'),(8.2,1.08,1,2.25,'light')],
                3:[(3.1,1.14,1.18,2.4,'light'),(8.2,1.14,1.18,2.4,'light')],
                4:[(2.1,1.06,.82,2.92,'entry'),(6.72,3.74,.83,3.36,'bay'),(10.42,1.04,1.7,2.84,'light')]}
    for i in range(5):
        elevation(f,body,i,lod,3.39,'board_batten',paint,trim,openings.get(i,()),i in (1,3))
    # The shallow roof below the east rake covers an open apron.
    apron = [north,south,r[5],r[6]]
    fold(f,apron,0,[(2.25,3.83),(4.9,3.26)],'roof_asphalt','#48484b','wood','#554942',3.10)
    f.poly([(*p,3.1) for p in reversed(apron)],'wood','#706655')
    for y in (-12.68,-9.28,-4.03,-1.25):
        f.box(4.45,4.64,y-.1,y+.1,.83,3.12,'wood',trim)
        f.box(4.39,4.7,y-.15,y+.15,-.35,.84,'concrete','#908b7e')
    f.box(2.28,4.72,-12.78,-1.13,-.45,.755,'concrete','#9a948a')
    # The long pale cover has returns at grade throughout its length.
    wing = np.array([r[0],r[1],r[2],north,r[7]])
    fold(f,wing,0,[(-1.9,2.84),(-1.32,3.49),(-.4,3.94),(1.1,4.12),(2.4,4.01),(3.16,3.8),(3.89,2.73)],
         'glass','#bac0c1','glass','#8c999b',2.51)
    for i in (0,1,4):
        elevation(f,wing,i,lod,2.51,'glass','#8c999b',trim)
    for x in (-1.79,3.81):
        f.box(x-.075,x+.075,-.94,17.26,.57,.91,'metal','#757d78')
        if not lod:
            for y in np.linspace(-.86,17.16,11):
                f.box(x-.048,x+.048,y-.04,y+.04,.91,2.54,'metal','#c6cbca')
    m.add(f,yaw=angle)
