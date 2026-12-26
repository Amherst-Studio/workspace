"""Cylindrical water tank near East Pleasant Street, Amherst.

MEASURED: scan apex, dome curvature, cylindrical radius and perimeter grades.
FOUND: 2025 MassGIS shows a pale circular lid and a small east-side fitting.
OpenStreetMap tags the structure as a water tower.
INFERRED: painted steel shell with a low concrete seat. No street facade.
MADE UP: panel seam spacing and the shape of the small exterior fitting.
"""
import math

NAME = 'cloud_survey_40_ma_116830_905187'
IDS = ['ma-116830_905187']

CENTER = (-1.90, -2.00)
RADIUS = 11.22
TOP = 17.77
CURVATURE = .01857
LID = '#dfe1da'
STEEL = '#b9bab2'
CONCRETE = '#989890'


def dome_height(radius):
    return TOP-CURVATURE*radius**2


def build(record, lod, mesh, pieces):
    slices = 28 if lod else 64
    eave = dome_height(RADIUS)
    mesh.lathe([(RADIUS-.09,-.69),(RADIUS+.055,-.40),(RADIUS+.055,.32),
                (RADIUS,.44)], slices, CENTER, 'concrete', CONCRETE)
    mesh.lathe([(RADIUS,.44),(RADIUS,eave-.14)], slices, CENTER, 'metal_panel', STEEL)
    mesh.lathe([(RADIUS,eave-.14),(RADIUS+.055,eave-.13),
                (RADIUS+.055,eave),(RADIUS,eave)], slices, CENTER, 'metal_panel', LID)
    roof_radii = (RADIUS, .78*RADIUS, .50*RADIUS, .24*RADIUS, 0) if lod else (
        RADIUS, .9*RADIUS, .76*RADIUS, .61*RADIUS, .46*RADIUS, .31*RADIUS, .16*RADIUS, 0)
    mesh.lathe([(radius,dome_height(radius)) for radius in roof_radii],
               slices, CENTER, 'metal_panel', LID)
    if not lod:
        for z in (3.02,6.12,9.22,12.32):
            mesh.lathe([(RADIUS-.005,z-.025),(RADIUS+.012,z),
                        (RADIUS-.005,z+.029)],slices,CENTER,'metal_panel','#afb1a8')
        x,y = CENTER
        angle = math.radians(16)
        normal = (math.cos(angle), math.sin(angle))
        foot = (x+normal[0]*RADIUS, y+normal[1]*RADIUS)
        mesh.tube((*foot,eave-.42),(foot[0]+normal[0]*.37,foot[1]+normal[1]*.37,eave+.1),
                  .18,n=12,slot='metal_panel',color=LID)
