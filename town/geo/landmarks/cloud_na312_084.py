"""Diagonal central court, short northeast end and five linked bays.
MEASURED 18TXN699702. See matching research note for the roof breaks.
FOUND Complex materials and entrance type https://www.thesocialamherst.com/gallery/
INFERRED Access from paving. MADE UP opening schedules, lamps and service fittings.
"""
import math
from pathlib import Path
from kit import module
from mesh import Mesh

court = module(str(Path(__file__).with_name('cloud_na312_075.py')))
NAME = 'cloud_na312_084'
IDS = ['na312-084']


def build(b, lod, m, pieces):
    r = court.detail.frame(b, 63)
    h = Mesh()
    brick, siding = court.BRICK, court.SIDING
    roof = court.LIGHT

    def wall(material, windows=(), entries=(), patios=()):
        return court.elevation(h, lod, material, windows, entries, patios, bool(patios), roof)

    faces = {
        0: wall(siding, [1.6]), 2: wall(brick, [1.7, 5.1, 8.9], patios=[3.4, 7]),
        4: wall(siding, [2, 6.1, 9.6], patios=[4, 7.8]),
        6: wall(brick, [1.7, 6.3, 10.6, 14.7, 19.4], patios=[4, 8.5, 12.5, 17]),
        8: wall(siding, [2.2, 5.7, 9.3], patios=[4, 7.5]),
        10: wall(brick, [2, 5.6, 9.4, 12.8], patios=[3.9, 11]),
        11: wall(siding, [3.1, 7.9]), 12: wall(brick, [1.9, 5.3, 9.2]),
        14: wall(siding, [4.3, 6.4], [1.65, 8.65]), 16: wall(brick, [1.8, 6, 15, 19.5], [10.7]),
        18: wall(siding, [4.3, 6.4], [1.65, 8.7]), 20: wall(brick, [2.4, 6, 10.2, 13.3]),
        21: wall(siding, [2.4, 6])}
    faces["split"] = [(21,0), (20,22), (22,21)]
    r = list(r)
    r.append(r[20]+.778*(r[21]-r[20]))
    faces[20] = wall(brick, [2.1, 5.8, 9.6])
    faces[22] = wall(siding, entries=[1.6])
    for wing, ridge, height in [
            ([12,13,10,11], .09, 7.35), ([13,14,15,16,7,8,9,10], 1.89, 7.35),
            ([16,17,6,7], .09, 7.35), ([17,18,19,20,3,4,5,6], 1.89, 7.34),
            ([20,22,1,2,3], .07, 7.35), ([22,21,0,1], -.84, 6.95)]:
        court.pitch(h, lod, r, wing, ridge, -.015, height, roof, faces)
    m.add(h, yaw=math.radians(63))
