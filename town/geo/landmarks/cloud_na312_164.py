"""Sugarloaf Estates, southwest row by the fields.
MEASURED  North projection, 9.31 m center and lower hips from B24.
FOUND  https://www.apartments.com/sugarloaf-estates-sunderland-ma/phep4qv/
documents complex palette. INFERRED  North doors at parking.
MADE UP  Glazing and hardware, concealed yard wall and individual bay positions.
"""
import os,sys
from math import pi
from mesh import Mesh
sys.path.insert(0,os.path.dirname(__file__))
from cloud_na312_152 import span

NAME='cloud_na312_164'
IDS=['na312-164']


def build(b,lod,m,pieces):
    s=Mesh()
    span(s,lod,-40.95,-24.7,-4.5,6.18,.91,8.94,.405,-1,
         [(1.75,1.55),(4.85,1.02),(8,0),(11.2,1.05),(14.3,1.58)],
         [(2,1.05),(5.3,1.55),(8.1,1),(11,1.55),(14.1,1.05)],.06)
    span(s,lod,-24.7,23.9,-6.1,6.18,.1,9.31,.409,0,
         [(2,1.12),(5.2,1.6),(8.1,0),(11.05,1.6),(14.2,1.12),
          (18.25,1.12),(21.3,1.6),(24.3,0),(27.25,1.6),(30.35,1.12),
          (34.4,1.12),(37.55,1.6),(40.5,0),(43.4,1.6),(46.6,1.12)],
         [(x,1.68 if j%5 in (1,3) else 1.05) for j,x in enumerate(
          [1.9,5,8.1,11.3,14.4,18.1,21.3,24.3,27.5,30.4,34.3,37.5,40.6,43.7,46.7])],
         [-.05,-.08,-.01])
    span(s,lod,23.9,40.3,-4.55,6.18,.91,8.94,.398,1,
         [(2,1.65),(5.1,1.05),(8.35,0),(11.5,1.05),(14.5,1.6)],
         [(1.95,1.66),(5.1,1),(8,1.02),(11.4,1.02),(14.55,1.68)],.07)
    m.add(s,(-.16,.86,0),pi-.194)
