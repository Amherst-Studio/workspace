"""Hipped Colonial with a skewed garage wing and west drive, Amherst."""
import os
import sys

import numpy as np
from shapely import LineString, Point, Polygon, set_precision

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import turned, uv
from cloud_survey_08_common import GRID, _lines, _patches, _z, angled, assemble, hip

NAME = 'cloud_survey_08_toa_15443'
IDS = ['toa-15443']
ROOF = '#697172'
SLOT = 'roof_asphalt'
SIDING = '#c1beb1'
TRIM = '#dedcd1'
OVERHANG = .36
FASCIA = .16


def eaves(m, ring, volumes):
    """Extend the actual perimeter roof planes past the walls, with return caps."""
    outline = np.array(ring)
    directions = np.roll(outline,-1,axis=0)-outline
    lengths = np.linalg.norm(directions,axis=1)
    normals = directions[:,[1,0]]/lengths[:,None]*np.array([1,-1])
    previous = np.roll(normals,1,axis=0)
    # Equal offset from both walls at each corner keeps the fascia joined.
    miters = (previous+normals)/(1+(previous*normals).sum(axis=1)[:,None])
    widths = np.full(len(outline),OVERHANG)
    # The short re-entrant jog at the east garage return cannot take a
    # full-depth miter without crossing its adjacent fascia.
    widths[[12,13]] = .18
    exterior = outline+widths[:,None]*miters
    patches = _patches(set_precision(Polygon(ring),GRID),volumes)
    caps = []

    def cap(inner, outer, low, high, last=False):
        a,b = inner,outer
        p = [(*a,low[0]-FASCIA),(*b,low[1]-FASCIA),
             (*b,high[1]),(*a,high[0])]
        m.poly(p[::-1] if last else p,'clapboard',SIDING)

    for i,(a,b) in enumerate(zip(outline,np.roll(outline,-1,axis=0))):
        j = (i+1)%len(outline)
        edge = LineString((a,b))
        bounds = [0.,1.]
        nearby = []
        for plane,poly,slot,colour in patches:
            spans = _lines(edge.intersection(poly.buffer(.001)))
            nearby.extend((plane,poly,slot,colour) for _ in spans[:1])
            for line in spans:
                bounds.extend(edge.project(Point(xy),normalized=True) for xy in
                              (line.coords[0],line.coords[-1]))
        cuts = [0.]
        for t in sorted(bounds):
            if .003 < t < .997 and (t-cuts[-1])*lengths[i]>.013:
                cuts.append(t)
        cuts.append(1.)
        ends = []
        for lo,hi in zip(cuts,cuts[1:]):
            mid = a+(b-a)*(lo+hi)*.5
            samples = [p for p in nearby if p[1].distance(Point(mid))<.002]
            if not samples:
                raise ValueError(f'No roof at eave edge {i}')
            plane,_,slot,colour = max(samples,key=lambda p:_z(p[0],*mid))
            u,v = a+(b-a)*lo,a+(b-a)*hi
            ua,va = exterior[i]+(exterior[j]-exterior[i])*lo,exterior[i]+(exterior[j]-exterior[i])*hi
            z = _z(plane,*u),_z(plane,*ua)
            h = _z(plane,*v),_z(plane,*va)
            if ends:
                previous_end = ends[-1]
                if abs(previous_end[0]-z[0])>.015 or abs(previous_end[1]-z[1])>.015:
                    if sum(previous_end)>sum(z):
                        cap(u,ua,z,previous_end,last=True)
                    else:
                        cap(u,ua,previous_end,z)
            else:
                caps.append((z, None))
            ends.append(h)
            m.poly([(*ua,z[1]),(*va,h[1]),(*v,h[0]),(*u,z[0])],slot,colour)
            m.poly([(*ua,z[1]-FASCIA),(*va,h[1]-FASCIA),
                    (*va,h[1]),(*ua,z[1])],'paint',TRIM)
            m.poly([(*u,z[0]-FASCIA),(*v,h[0]-FASCIA),
                    (*va,h[1]-FASCIA),(*ua,z[1]-FASCIA)],'paint',TRIM)
        caps[-1] = (caps[-1][0],ends[-1])
    for i,(start,_) in enumerate(caps):
        end = caps[i-1][1]
        if max(abs(a-b) for a,b in zip(start,end))>.015:
            if sum(end)>sum(start):
                cap(outline[i],exterior[i],start,end,last=True)
            else:
                cap(outline[i],exterior[i],end,start)


def draw(m,b,lod,pieces):
    ring = uv(b['ring'],-16.1)
    volumes = [
        ((-6.12,5.75,-7.40,14.10),
         [(.72,0,11.0364),(-.78,0,11.115),(0,.71,10.5492),(0,-.82,18.192)],SLOT,ROOF),
        hip((-7.77,-1.95,-5.57,3.17),6.77,(1.5,1.85,.48,.50),SLOT,ROOF),
        hip((-6.38,-2.10,3.03,6.25),7.95,(1.05,1.6,.56,.56),SLOT,ROOF),
        hip((-7.06,-2.05,6.13,10.05),7.45,(1.54,1.4,.64,.60),SLOT,ROOF),
        hip((-5.15,-2.1,9.96,14.10),7.08,(1.18,1.5,.74,.72),SLOT,ROOF),
        ((5.50,6.98,-6.76,14.10),[(-.58,0,8.10)],SLOT,ROOF),
        # The garage has its own bearing. Continue its ridge into the house
        # so the meeting planes form a valley instead of facing a narrow slot.
        angled(((-8.38,5.80,-16.30,-1.5),
                [(.66,0,10.34),(-.235,0,6.85),(-.70,0,7.013),(0,.72,16.62)],
                SLOT,ROOF),22.5),
        # Low east return connects the garage to the long shed roof.
        ((-.10,6.99,-8.33,-5.30),[(-.58,0,8.10)],SLOT,ROOF),
    ]

    def facade(i,L):
        if L<2.45:
            return -.10,[]
        openings=[(L*.5,min(1.26,L*.45),.89,1.30,False)]
        if L>5.5:
            openings=[(L*.30,1.21,.94,1.31,False),(L*.69,1.21,.94,1.31,False)]
        if i in (2,6,14,16,17):
            openings += [(c,w,3.75,1.34,False) for c,w,_,_,_ in openings]
        if i==6:
            openings=[(L*.43,1.18,.12,2.10,True),(L*.75,1.18,.92,1.30,False),
                      (L*.43,1.24,3.78,1.35,False),(L*.75,1.18,3.78,1.35,False)]
        if i in (9,10) and L>4.0:
            openings=[(L*.52,min(3.53,L*.68),.11,2.25,True)]
        return -.10,openings

    assemble(m,ring,lod,volumes,facade,SIDING,TRIM)
    eaves(m,ring,volumes)


draw.angle = -16.1
build = turned(draw)
