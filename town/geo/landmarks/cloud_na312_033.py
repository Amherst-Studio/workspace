"""Field barn, Sunderland.
MEASURED 2024 3DEP ridge slightly south of the roofprint midline.
FOUND bright metal on MassGIS 2025 aerial. See out/research/na312-033.md.
INFERRED agricultural use. MADE UP board siding, paired sliding leaves,
track hardware, loft vents and field-side entry. No elevation photos.
"""
import numpy as np
from mesh import Mesh

NAME = 'sunderland_field_barn'
IDS = ['na312-033']


def build(b, lod, m, pieces):
    ring = np.array(b['ring'])
    axis = np.array([.9367, .3501])
    normal = np.array([-axis[1], axis[0]]) - .0108*axis
    # Intersect both irregular rake edges with the measured ridge.
    def split(a, c):
        return a + (c-a)*((-0.286-a@normal)/((c-a)@normal))

    sw, se, ne, nw = ring
    west, east = split(sw, nw), split(se, ne)
    def z(p):
        return 7.98 - .6505*abs(p@normal+.286)

    trim = '#d0c6ae'
    red = '#804c40'
    for quad in ([sw, se, east, west], [west, east, ne, nw]):
        m.poly([(*p,z(p)) for p in quad], 'roof_seam', '#dbd9ce')
    if not lod:
        m.tube((*(west-.13*axis),7.97), (*(east+.13*axis),7.97), .085, slot='metal', color='#989a98')
    for j,(a,c) in enumerate(zip(ring, np.roll(ring,-1,0))):
        length = np.linalg.norm(c-a)
        edge = (c-a)/length
        wall = Mesh()
        line = [a,split(a,c),c] if j%2 else [a,c]
        for l,r in zip(line,line[1:]):
            m.poly([(*l,-1.2),(*r,-1.2),(*r,.31),(*l,.31)],'concrete','#837e74')
            m.poly([(*l,.31),(*r,.31),(*r,z(r)),(*l,z(l))],'board_batten',red)
            if not lod:
                m.tube((*l,z(l)-.06),(*r,z(r)-.06),.095,n=6,caps=False,slot='wood',color=trim)
        box = wall.box
        if j%2:
            mid = length/2
            for side in (-1,1):
                x = mid+side*1.16
                box(x-1.155,x+1.155,-.135,-.015,.24,4.12,'wood','#674033')
                if lod:
                    continue
                for h in (.35,2.1,3.99):
                    box(x-1.15,x+1.15,-.19,-.13,h,h+.095,'wood',trim)
                for h in (.45,2.2):
                    wall.tube((x-side*1.08,-.165,h),(x+side*1.08,-.165,h+1.76),.055,n=4,slot='wood',color=trim)
                box(mid+side*.09-.025,mid+side*.09+.025,-.235,-.13,1.1,1.46,'metal','#333331')
            box(.39,length-.39,-.26,-.02,4.16,4.3,'metal','#514e49')
            box(mid-.58,mid+.58,-.05,-.01,5.25,6.38,'wood','#362e29')
            if not lod:
                for h in np.arange(5.29,6.4,.14):
                    box(mid-.6,mid+.6,-.125,-.045,h,h+.065,'wood',trim)
        elif not lod:
            for x in np.arange(.82,length-.3,1.24):
                if j==2 and 3.85 < x < 5.3:
                    continue
                box(x-.025,x+.025,-.04,.01,.32,z(a+edge*x)-.16,'wood','#704337')
            if j==2:
                box(4,5.12,-.09,0,.05,2.15,'wood','#493d36')
                for x in (3.93,5.13):
                    box(x,x+.065,-.14,0,.05,2.23,'wood',trim)
                box(3.9,5.23,-.18,0,2.16,2.25,'wood',trim)
                box(4.88,5.02,-.16,-.09,1.06,1.11,'metal','#aaa593')
                box(3.92,5.2,-.38,0,-.17,.05,'concrete','#908b80')
        if not lod:
            box(.012,.15,-.065,-.008,.29,z(a)-.12,'wood',trim)
        m.add(wall,(*a,0),np.arctan2(edge[1],edge[0]))
