"""East arm of south loop, lower roof at the south tip.
MEASURED 18TXN699702. See matching research note for the roof breaks.
FOUND Complex materials and entrance type https://www.thesocialamherst.com/gallery/
INFERRED Access from paving. MADE UP opening schedules, lamps and service fittings.
"""
import math
from pathlib import Path
from kit import module
from mesh import Mesh

court = module(str(Path(__file__).with_name('cloud_na312_075.py')))
NAME = 'cloud_na312_078'
IDS = ['na312-078']


def build(b, lod, m, pieces):
    r = court.detail.frame(b, 98.5)
    h = Mesh()
    brick, siding = court.BRICK, court.SIDING
    roof = court.SLATE

    def wall(material, windows=(), entries=(), patios=()):
        return court.elevation(h, lod, material, windows, entries, patios, bool(patios), roof)

    faces = {
        0: wall(siding, [3.1, 8]), 1: wall(brick, [1.9, 8.4, 12.6], [4.8]),
        3: wall(siding, [4.2, 6.5], [1.65, 8.95]), 5: wall(brick, [2.3, 6, 14.5, 18.9], [11.5]),
        7: wall(siding, [4.3, 6.6], [1.63]), 9: wall(brick, [2.2, 6, 9.5, 13.5]),
        10: wall(siding, [2.2, 6.8]), 13: wall(brick, [2, 5.6, 9.3], patios=[3.8, 7.6]),
        15: wall(siding, [1.8, 5.2, 9.1], patios=[3.6, 7.2]),
        17: wall(brick, [1.7, 5.8, 9.8, 14.3, 18.4], patios=[4, 8, 12, 16]),
        19: wall(siding, [2.2, 5.9, 9.1], patios=[4.1, 7.6]),
        21: wall(brick, [1.9, 5.6, 9, 12.8], patios=[3.8, 11])}
    faces["split"] = [(21,0), (9,22), (22,10)]
    r = list(r)
    r.append(r[10] + .235*(r[9]-r[10]))
    faces[9] = wall(brick, [4.6, 8.1, 10.9], [1.8])
    faces[22] = wall(siding, [1.8])
    for wing, ridge, height in [
            ([11,12,22,10], .96, 6.99),
            ([12,13,14,8,9,22], -.33, 7.34),
            ([14,15,16,17,6,7,8], -2.22, 7.37),
            ([17,18,4,5,6], -.39, 7.38),
            ([18,19,20,21,2,3,4], -2.19, 7.39),
            ([21,0,1,2], -.39, 7.39)]:
        court.pitch(h, lod, r, wing, ridge, .028, height, roof, faces)
    m.add(h, yaw=math.radians(98.5))
