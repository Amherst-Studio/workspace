"""North double range with higher south ridge.
MEASURED 18TXN699702. See matching research note for the roof breaks.
FOUND Complex materials and entrance type https://www.thesocialamherst.com/gallery/
INFERRED Access from paving. MADE UP opening schedules, lamps and service fittings.
"""
import math
from pathlib import Path
from kit import module
from mesh import Mesh

court = module(str(Path(__file__).with_name('cloud_na312_075.py')))
NAME = 'cloud_na312_091'
IDS = ['na312-091']


def build(b, lod, m, pieces):
    r = court.detail.frame(b, -70)
    h = Mesh()
    brick, siding = court.BRICK, court.SIDING
    roof = court.LIGHT

    def wall(material, windows=(), entries=(), patios=()):
        return court.elevation(h, lod, material, windows, entries, patios, bool(patios), roof)

    faces = {
        0: wall(brick, [2, 6.3, 10.8, 17.3, 20.5, 24], [14.2]),
        2: wall(siding, [1.8, 5, 8.1, 14.5, 19, 24.2], [11.25]),
        3: wall(siding, [4.2, 10.7]),
        4: wall(brick, [1.7, 6.1, 10.5, 18.8, 21.5, 24], [15.4]),
        6: wall(brick, [1.9, 5.4, 8.7, 15.1, 19.5, 24.7], [11.9]),
        7: wall(siding, [4, 11.4])}
    court.pitch(h, lod, r, [1,2,3,4,5], 1.08, .01, 8.11, roof, faces)
    court.pitch(h, lod, r, [5,6,7,0,1], -1.28, .01, 8.41, roof, faces)
    m.add(h, yaw=math.radians(-70))
