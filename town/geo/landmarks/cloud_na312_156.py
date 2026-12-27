"""Sugarloaf Estates, south parking elevation.
Measured central projection, ridge and hips. Brick and trim from the court
gallery cited in the research. Individual door and window bays inferred.
"""
import os
import sys
from math import radians
from mesh import Mesh
sys.path.insert(0, os.path.dirname(__file__))
from cloud_na312_152 import span

NAME = 'sunderland_long_range'
IDS = ['na312-156']


def build(b, lod, m, pieces):
    house = Mesh()
    # Keep the measured 48.74 m projecting middle and unequal hip wings.
    # Each front landing follows the grade at its parking-side entrance.
    span(house, lod, -39.74, -24.10, -5.38, 5.40, 0, 9.08, .4, -1,
         [(1.8,1), (4.65,1.62), (7.72,0), (10.87,1.62), (13.88,1)],
         [(1.7,1.12), (4.62,1.6), (7.8,1.12), (11,1.6), (14,1.12)], .035)
    span(house, lod, -24.10, 24.64, -7.29, 5.40, -.83, 9.412, .4, 0,
         [(x,w) for start in (0,16.24,32.48) for x,w in
          [(start+1.91,1.12), (start+5.07,1.64), (start+8.1,0),
           (start+11.2,1.64), (start+14.38,1.12)]],
         [(x,w) for start in (0,16.24,32.48) for x,w in
          [(start+1.92,1), (start+5.17,1.65), (start+8.15,1),
           (start+11.21,1.65), (start+14.4,1)]], [-.06,-.08,-.09])
    span(house, lod, 24.64, 39.78, -5.41, 5.37, 0, 9.08, .4, 1,
         [(1.78,1.06), (4.58,1.6), (7.55,0), (10.61,1.6), (13.42,1.06)],
         [(1.7,1), (4.53,1.63), (7.48,1), (10.53,1.63), (13.37,1)], -.09)
    m.add(house, yaw=radians(-12.4))
