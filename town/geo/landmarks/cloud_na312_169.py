"""Sugarloaf Estates, northwest boundary row.
MEASURED  2024 USGS south projection, hips and three ridges.
FOUND  https://www.apartments.com/sugarloaf-estates-sunderland-ma/phep4qv/
shows the pale roof beyond the inner walk.
INFERRED  Parking side stair locations. MADE UP  Openings and service equipment.
"""
import os,sys
from mesh import Mesh
sys.path.insert(0,os.path.dirname(__file__))
from cloud_na312_152 import span

NAME='cloud_na312_169'
IDS=['na312-169']


def build(b,lod,m,pieces):
    s=Mesh()
    span(s,lod,-40.35,-23.95,-7.35,3.35,-2.04,8.94,.40,-1,
         [(2,1.6),(5.1,1.04),(8.15,0),(11.23,1.04),(14.4,1.6)],
         [(1.95,1.05),(5.1,1.62),(8.2,1.05),(11.3,1.62),(14.45,1.05)],.03)
    span(s,lod,-23.95,24.25,-9,3.35,-2.865,9.34,.412,0,
         [(1.82,1.04),(4.96,1.65),(8,0),(11.08,1.65),(14.25,1.04),
          (17.97,1.04),(21,1.65),(24.1,0),(27.2,1.65),(30.23,1.04),
          (33.95,1.04),(37.12,1.65),(40.2,0),(43.24,1.65),(46.38,1.04)],
         [(x,w) for a in (0,16.05,32.1) for x,w in
          [(a+1.9,1),(a+4.92,1.62),(a+8,1.08),(a+11.14,1.62),(a+14.16,1)]],
         [.02,-.07,-.03])
    span(s,lod,24.25,40.55,-7.2,3.35,-2.02,8.96,.402,1,
         [(1.95,1.6),(5,1.05),(8.23,0),(11.32,1.05),(14.35,1.6)],
         [(1.8,1.08),(4.9,1.6),(8,1.05),(11.25,1.6),(14.38,1.06)],.04)
    m.add(s,(.34,1.9,0),-.219592654)
