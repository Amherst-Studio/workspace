"""Sugarloaf Estates west court, south of the northern parking lot.
MEASURED  Low west hip, 9.34 m ridge, east hip masked in part by canopy.
FOUND  https://www.apartments.com/sugarloaf-estates-sunderland-ma/phep4qv/
shows three south rows of pale sash in brick.
INFERRED  North doors aligned with walks. MADE UP  Bay widths and trim details.
"""
import os,sys
from math import pi
from mesh import Mesh
sys.path.insert(0,os.path.dirname(__file__))
from cloud_na312_152 import span

NAME='cloud_na312_168'
IDS=['na312-168']


def build(b,lod,m,pieces):
    s=Mesh()
    # East corner facing the central walk. Mirror of the west block across the lot.
    span(s,lod,-40.3,-23.9,-4.55,6.38,1.06,8.98,.407,-1,
         [(1.96,1.02),(5.05,1.65),(8.3,0),(11.41,1.65),(14.3,1.02)],
         [(2,1.03),(5,1.7),(8.1,1.03),(11.2,1.7),(14.35,1.03)],.04)
    span(s,lod,-23.9,24.55,-6,6.38,.24,9.34,.414,0,
         [(1.9,1.04),(4.9,1.69),(8,0),(11.1,1.69),(14.1,1.04),
          (18.1,1.04),(21.1,1.69),(24.22,0),(27.35,1.69),(30.35,1.04),
          (34.35,1.04),(37.35,1.69),(40.45,0),(43.55,1.69),(46.55,1.04)],
         [(a+t,w) for a in (0,16.15,32.3) for t,w in
          [(2,1.03),(5.12,1.04),(8.08,1.72),(11.04,1.04),(14.15,1.03)]],
         [.01,-.01,-.01])
    span(s,lod,24.55,40.6,-4.45,6.38,.88,8.97,.406,1,
         [(1.78,1.05),(4.85,1.68),(8,0),(11.15,1.68),(14.27,1.05)],
         [(1.86,1.05),(4.9,1),(8,1.7),(11.15,1.05),(14.27,1)],.02)
    m.add(s,(.34,.91,0),pi-.214)
