"""Northeast broad double range facing the drive.
MEASURED 18TXN699702. See matching research note for the roof breaks.
FOUND Complex materials and entrance type https://www.thesocialamherst.com/gallery/
INFERRED Access from paving. MADE UP opening schedules, lamps and service fittings.
"""
import math
from pathlib import Path
from kit import module
from mesh import Mesh

court = module(str(Path(__file__).with_name('cloud_na312_075.py')))
NAME = 'cloud_na312_082'
IDS = ['na312-082']


def build(b, lod, m, pieces):
    r = court.detail.frame(b, 41)
    h = Mesh()
    brick, siding = court.BRICK, court.SIDING
    roof = court.LIGHT

    def wall(material, windows=(), entries=(), patios=()):
        return court.elevation(h, lod, material, windows, entries, patios, bool(patios), roof)

    faces = {
        0: wall(siding, [3.8, 10.7]),
        1: wall(brick, [2.3, 6.2, 10.6, 17.9, 21.2, 24.4], [15.3]),
        3: wall(brick, [2, 6.7, 9.7, 15.2, 19.6, 24.4], [12.5]),
        4: wall(siding, [4.1, 11.8]),
        5: wall(siding, [2.3, 6.2, 10.9, 17.6, 20.4, 24.1], [14.4]),
        7: wall(brick, [2, 6.7, 9.3, 15.1, 19.5, 24.5], [12.4])}
    court.pitch(h, lod, r, [5,6,3,4], 1.08, .03, 8.28, roof, faces)
    court.pitch(h, lod, r, [6,7,0,1,2,3], -1.27, .03, 8.29, roof, faces)
    m.add(h, yaw=math.radians(41))
