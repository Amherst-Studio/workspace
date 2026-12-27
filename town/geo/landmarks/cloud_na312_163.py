"""Sugarloaf Estates, row north of the pool on the east lawn.
MEASURED  North step and west and east hips. USGS B24.
FOUND  https://www.apartments.com/sugarloaf-estates-sunderland-ma/phep4qv/
shows the south rear with paired sash and small flanking lights.
INFERRED  Parking entries on north. MADE UP  Exact bays, thresholds and fixtures.
"""
import os, sys
from math import pi
from mesh import Mesh
sys.path.insert(0,os.path.dirname(__file__))
from cloud_na312_152 import span

NAME='cloud_na312_163'
IDS=['na312-163']


def build(b,lod,m,pieces):
    s=Mesh()
    span(s,lod,-40.8,-24.25,-4.8,6.15,.75,9.03,.401,-1,
         [(1.9,1.1),(5.3,1.74),(8.25,0),(11.25,1.74),(14.6,1.1)],
         [(2.2,1.56),(5.3,.98),(8.3,.94),(11.4,1.02),(14.5,1.62)],.03)
    span(s,lod,-24.25,24.4,-6.2,6.15,-.016,9.4,.412,0,
         [(2.1,1.06),(5,1.73),(8.2,0),(11.3,1.73),(14.3,1.06),
          (18.15,1.06),(21.1,1.73),(24.32,0),(27.5,1.73),(30.5,1.06),
          (34.4,1.06),(37.4,1.73),(40.5,0),(43.6,1.73),(46.5,1.06)],
         [(x,w) for a in (0,16.2,32.4) for x,w in
          [(a+2,1.05),(a+5.35,1.65),(a+8.1,1),(a+10.85,1.65),(a+14.2,1.05)]],
         [-.08,-.11,-.03])
    span(s,lod,24.4,40.7,-4.5,6.15,.75,9.05,.407,1,
         [(1.9,1.04),(5.1,1.7),(8.15,0),(11.2,1.7),(14.3,1.04)],
         [(1.85,1),(4.8,1.7),(8.1,1.1),(11.4,1.7),(14.45,1)],-.04)
    m.add(s,(.1,.82,0),pi-.219)
