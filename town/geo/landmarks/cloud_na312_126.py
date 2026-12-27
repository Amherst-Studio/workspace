"""Sunderland, field_edge_long_barn.
MEASURED USGS spring 2024 gable section. FOUND pale roof and farm tracks
in MassGIS 2025 (URLs in research). INFERRED crop storage.
MADE UP board colour, sliding leaves, hardware, vent positions and lamps.
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import (Mesh, face, wall, W, bx, q, lamp, downpipe,
                               louvre, pitched, FRAME, DARK, METAL, uv, turned)


def gable(m, plan, ridge, height, slope, skin, colour, roof, decorate, lod):
    """Cut the actual perimeter at the ridge and carry the rake to each corner."""
    def z(p):
        return height - slope * abs(p[1] - ridge)

    path = []
    for p, t in zip(plan, plan[1:] + plan[:1]):
        path.append(p)
        if (p[1]-ridge)*(t[1]-ridge) < 0:
            path.append((p[0]+(t[0]-p[0])*(ridge-p[1])/(t[1]-p[1]), ridge))
    for sign in [-1, 1]:
        half = [p for p in path if sign*(p[1]-ridge) >= 0]
        m.poly([(*p,z(p)) for p in half], roof[0], roof[1])
    for p,t in zip(path, path[1:]+path[:1]):
        def draw(f,L):
            u,v = z(p),z(t)
            base = min(u,v)-.17
            decorate(f,L,p,t,base)
            f.poly([(0,0,base),(L,0,base),(L,0,v-.12),(0,0,u-.12)],skin,colour)
            f.poly([(0,0,u-.12),(L,0,v-.12),(L,0,v),(0,0,u)],'metal',FRAME)
        face(m,p,t,draw)


NAME = 'field_edge_long_barn'
IDS = ['na312-126']
angle = -14.29
axis, peak, pitch = -.357, 8.084, .659
SIDING, TRIM, cap = '#776655', '#584d40', '#aeb6b6'
door = 1.96
vents = (4, 10, 16, 22, 33, 39, 45, 51)


def draw(m,b,lod,pieces):
    ring = uv(b['ring'], draw.angle)

    def boards(f,L,p,t,h):
        q(f,0,L,-1.2,h,0,SIDING,'board_batten')
        if abs(t[0]-p[0]) > 10:
            for x in vents:
                width = .51
                bx(f,x-width,x+width,0,.05,2.4,3.43,DARK,'wood')
                if not lod:
                    for j in range(6):
                        bx(f,x-width,x+width,.05,.11,2.43+j*.16,2.52+j*.16,TRIM,'wood')
            if not lod:
                for x in (.17,L-.17):
                    downpipe(f,x,h)
                bx(f,0,L,0,.06,.05,.24,TRIM,'wood')
        else:
            # One half of the sliding pair on either side of the ridge.
            x = L if p[1]!=axis else 0
            a,c = (x-door,x) if x else (0,door)
            bx(f,a,c,.01,.09,-.23,4.03,TRIM,'board_batten')
            bx(f,a,c,.10,.17,4.04,4.18,DARK,'metal')
            if not lod:
                for j in (.15,1.95,3.85):
                    bx(f,a+.03,c-.03,.09,.14,j,j+.09,SIDING,'wood')
                for j in (a+.1,c-.1):
                    bx(f,j-.04,j+.04,.14,.17,.12,3.97,METAL,'metal')
                if x:
                    lamp(f,a-.45,3.5)
                    q(f,a-1.63,a-.62,-.08,2.12,.04,TRIM,'wood')
                    bx(f,a-1.58,a-.67,.04,.08,1.2,1.86,DARK,'glass')

    gable(m,ring,axis,peak,pitch,'board_batten',SIDING,
          ('roof_seam',cap),boards,lod)


draw.angle = angle
build = turned(draw)
