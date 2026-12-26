"""UMass Recycling Facilities.
MEASURED ring, steps, gable fit in records and USGS 2015 QL1.
FOUND https://www.umass.edu/facilities/waste-management probable end cladding,
https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer roof lights.
INFERRED west photo orientation and trailer docks. MADE UP openings and hardware.
"""
from mesh import Mesh
import math

steel = '#42464a'
silver = '#bcbcb3'
glass = '#3d5460'
detail = True


def elevation(m, a, b, height, openings, slot, colour, lod):
    """Local x runs along the wall, positive y into the building."""
    w = Mesh()
    length = math.dist(a, b)
    box = w.box

    def panel(x, r, z, top, depth, material='metal', tint=steel):
        box(x-r, x+r, -depth, .035, z, top, material, tint, skip='b')

    def fill(l, r, z, h):
        if r > l and h > z:
            w.poly([(l,0,z),(r,0,z),(r,0,h),(l,0,h)], slot, colour)

    last = 0
    for x, width, z, h, kind in sorted(openings):
        l, r = x-width/2, x+width/2
        assert last <= l and r <= length, (a, last, l, r, length)
        fill(last, l, -1.18, height)
        fill(l, r, -1.18, z)
        fill(l, r, h, height)
        last = r
        door = kind == 'door'
        dock = kind == 'dock'
        vent = kind == 'vent'
        tint = silver if dock else steel if vent or door else glass
        mat = 'metal_panel' if dock or door else 'metal' if vent else 'glass'
        if lod:
            w.poly([(l,0,z),(r,0,z),(r,0,h),(l,0,h)], mat, tint)
            continue
        box(l,r,.16,.19,z+.04,h-.05,mat,tint,skip='lrdu')
        for j in (l,r):
            box(j-.045,j+.045,-.045,.175,z,h,'metal',steel,skip='du')
        box(l-.05,r+.05,-.065,.18,h-.06,h+.04,'metal',steel)
        box(l-.06,r+.06,-.13,.19,z-.07,z+.045,'concrete',silver)
        if not detail:
            continue
        if dock or vent:
            count = round((h-z)/(.43 if dock else .115))
            for j in range(1,count):
                u = z+j*(h-z)/count
                box(l+.04,r-.04,.09,.155,u,u+(.022 if dock else .06),'metal','#858780')
            if dock:
                for j in (l-.21,r+.21):
                    panel(j,.12,z+.04,z+.48,.17)
                    w.tube((j,-.54,z-.45),(j,-.54,z+1),.082,slot='metal',color='#cf9829')
        elif door:
            box(l+.12,r-.12,.132,.153,z+1.12,h-.21,'glass',glass)
            box(l+.07,r-.07,.126,.154,z+.07,z+.28,'metal',silver)
            box(l+.09,l+.35,.07,.15,h-.16,h-.08,'metal',silver)
            for u in (.87,1.08):
                w.tube((r-.14,.02,z+u),(r-.14,.16,z+u),.019,slot='metal',color=silver)
            w.tube((r-.14,.02,z+.87),(r-.14,.02,z+1.08),.022,slot='metal',color=silver)
            panel(x,.21,h+.28,h+.46,.25)
            panel(x,.18,h+.29,h+.38,.26,'lit_glass','#f6ebcb')
            panel(r+.21,.06,z+1,z+1.19,.055)
            box(l-.32,r+.32,-.85,.04,h+.65,h+.75,'metal',steel)
            for j in (l,r):
                w.tube((j,-.72,h+.74),(j,0,h+1.12),.02,slot='metal',color=steel)
        else:
            for j in range(1,max(1,round(width/1.1))):
                u = l+j*width/round(width/1.1)
                box(u-.026,u+.026,.035,.163,z,h,'metal',steel)
            box(l,r,.055,.16,h-.59,h-.54,'metal',steel)
    fill(last,length,-1.18,height)
    m.add(w, (*a,0), math.atan2(b[1]-a[1],b[0]-a[0]))


NAME = 'codex_ipf'
IDS = ['toa-3623']


def build(b, lod, m, pieces):
    hall = Mesh()
    L, W = 38.82, 12.3
    wall = '#bcb9a8'
    roof = '#e2e1d9'
    for side in range(2):
        face = Mesh()
        bays = ([(x,3.24,-.76,3.58,'dock') for x in (22,26,30,34,42,50,54)]
                + [(37,1.1,.36,2.46,'door')] if not side else
                [(13,1.15,.08,2.18,'door'),(37,4,.02,4.42,'dock'),(58,2,2.6,3.8,'vent')])
        elevation(face,(-L,-W),(L,-W),5.07,bays,'metal_panel',wall,lod)
        ends = [(6,1.5,2.5,3.6,'vent'),(17,1.1,.1,2.2,'door')] if not side else [(12,2,2.8,4,'vent')]
        elevation(face,(L,-W),(L,W),5.07,ends,'metal_panel',wall,lod)
        face.poly([(L,-W,5.07),(L,W,5.07),(L,0,9.16)],'metal_panel',wall)
        face.poly([(-39,-12.56,4.99),(39,-12.56,4.99),(39,0,9.16),(-39,0,9.16)],'roof_seam',roof)
        for sign in (-1,1):
            face.tube((39*sign,-12.56,4.94),(39*sign,0,9.13),.09,n=6,slot='metal',color=steel)
        face.box(-39,39,-12.64,-12.5,4.84,5.02,'metal',steel)
        if not lod:
            for j in range(10):
                x = -34+j*6.9
                face.extrude([(-8,6.51),(-4.8,7.57),(-4.8,7.63),(-8,6.57)],x,x+1,'roof_seam','#fafaf6')
            for j in range(80):
                u = -12+j*.304
                face.box(L-.015,L+.033,u,u+.038,5.05,9.13-abs(u)/3,'metal_panel','#aaa99c')
            for j in range(128):
                x = -38.5+j*.606
                face.box(x,x+.035,-12.34,-12.29,4.53 if any(abs(x+L-c)<w/2+.08 for c,w,*_ in bays) else -.15,5,'metal_panel','#aeac9f')
            for x in (-38,-10,22,38):
                face.box(x,x+.13,-12.53,-12.38,-.5,4.9,'metal',steel)
            if side:
                face.box(L,L+.06,-5,-3,4.1,4.93,'metal_panel','#762d39')
            elif detail:
                for j in range(3):
                    face.box(-2.45,-1.25,-14.12+j*.33,-13.8+j*.33,-.94,.12*j,'concrete','#928e82')
                face.box(-2.45,-1.25,-13.14,-12.31,-.94,.36,'concrete','#928e82')
                for x in (-2.44,-1.26):
                    for y in (-13.24,-12.6):
                        face.tube((x,y,.18),(x,y,1.28),.027,slot='metal',color=steel)
                    face.tube((x,-13.24,1.28),(x,-12.6,1.28),.03,slot='metal',color=steel)
        hall.add(face,yaw=side*math.pi)
    m.add(hall,yaw=.0229)
