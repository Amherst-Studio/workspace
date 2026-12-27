"""Field barn south of Sugarloaf Estates.
MEASURED  Gable fall .623, crest 8.29 m and returns on both ends.
FOUND  MassGIS 2025 and Esri July 2024 show a bright long roof and east yard.
INFERRED  Farm storage, light metal sheets. No ground photo located.
MADE UP  Wood sliders, trim, siding, clerestories, lamps and vents.
"""
from mesh import Mesh
from math import pi

NAME = 'cloud_na312_149'
IDS = ['na312-149']
WALL, EDGE, TRACK = '#8c9087', '#d5d5c9', '#494e4d'


def build(b,lod,m,pieces):
    s=Mesh()
    for sign in (-1,1):
        s.extrude([(0,8.28),(sign*5.17,5.06),(sign*5.17,4.92),(0,8.14)],
                  -16.67,16.67,'roof_seam','#bfc2bf')
        g=Mesh()
        g.poly([(-4.84,0,5.19),(4.84,0,5.19),(0,0,8.19)],'metal_panel',WALL)
        gap=2.43 if sign==1 else 2.0
        for side in (-1,1):
            x=side*gap
            g.box(x,side*4.84,0,.15,-.65,5.19,'metal_panel',WALL,skip='budlr')
            g.box(x,0,.09,.14,-.02,4.27,'board_batten','#676c60',skip='brl')
            g.box(x-.084,x+.084,-.12,.11,-.05,4.52,'paint',EDGE,skip='b')
            g.box(side*4.74,side*4.85,-.05,.085,-.42,5.13,'paint',EDGE,skip='b')
            if not lod:
                g.box(side*.07,side*.14,-.055,.1,1,1.46,'metal',TRACK)
                for z in (.26,3.97):
                    g.box(0,x,-.018,.09,z,z+.12,'wood','#a7a593')
                g.tube((0,.017,.38),(x,.017,3.97),.085,n=4,slot='wood',color='#a7a593')
        g.box(-gap,gap,0,.15,4.27,5.19,'metal_panel',WALL,skip='budlr')
        g.box(-4.74,4.74,-.18,.01,4.34,4.45,'metal',TRACK)
        g.box(-.8,.8,-.08,0,5.72,6.69,'metal',TRACK)
        if not lod:
            for j in range(7):
                g.box(-.79,.79,-.135,-.07,5.75+j*.13,5.81+j*.13,'metal',EDGE)
            g.box(-.28,.28,-.32,.01,4.82,4.99,'metal',TRACK)
            g.box(-.21,.21,-.29,-.12,4.75,4.82,'glass','#e4dab8')
            g.box(-gap,gap,-.54,.12,-.15,-.035,'concrete','#93928a')
        s.add(g,(sign*16.3,0,0),sign*pi/2)
        w=Mesh()
        w.box(-16.3,16.3,0,.13,-.64,.29,'concrete','#818079',skip='blru')
        w.box(-16.3,16.3,0,.12,.29,3.42,'metal_panel',WALL,skip='blrud')
        w.box(-16.3,16.3,0,.12,4.22,5.18,'metal_panel',WALL,skip='blrud')
        prev=-16.3
        for t in ([-12,-8,0,8,12] if sign>0 else [-10,-5,5,10]):
            w.box(prev,t-1,0,.12,3.42,4.22,'metal_panel',WALL,skip='budlr')
            w.box(t-1,t+1,.09,.12,3.42,4.22,'glass','#61727a',skip='budlr')
            if not lod:
                for x in (t-1,t,t+1):
                    w.box(x-.04,x+.04,-.055,.11,3.42,4.22,'paint',EDGE)
                for z in (3.42,4.22):
                    w.box(t-1.05,t+1.05,-.08,.1,z-.05,z+.05,'paint',EDGE)
            prev=t+1
        w.box(prev,16.3,0,.12,3.42,4.22,'metal_panel',WALL,skip='budlr')
        w.box(-16.6,16.6,-.39,-.23,4.87,5.03,'metal',EDGE)
        if not lod:
            for x in (-16,16):
                w.tube((x,-.12,.16),(x,-.12,4.7),.07,slot='metal',color=EDGE)
                w.tube((x,-.12,4.7),(x,-.32,4.92),.07,slot='metal',color=EDGE)
        s.add(w,(0,-sign*4.84,0),0 if sign>0 else pi)
    m.add(s,yaw=-.215)
