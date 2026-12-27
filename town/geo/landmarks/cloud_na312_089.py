"""North garden row with two one-storey gable ends.
MEASURED 18TXN699702. See matching research note for the roof breaks.
FOUND Complex materials and entrance type https://www.thesocialamherst.com/gallery/
INFERRED Access from paving. MADE UP opening schedules, lamps and service fittings.
"""
import math
from pathlib import Path
from kit import module
from mesh import Mesh

court = module(str(Path(__file__).with_name('cloud_na312_075.py')))
NAME = 'cloud_na312_089'
IDS = ['na312-089']


def build(b, lod, m, pieces):
    r = court.detail.frame(b, 13.5)
    h = Mesh()
    brick, siding = court.BRICK, court.SIDING
    roof = court.LIGHT

    def wall(material, windows=(), entries=(), patios=()):
        return court.elevation(h, lod, material, windows, entries, patios, bool(patios), roof)

    faces = {
        0: wall(brick, [4.6, 8.5], [1.8]), 2: wall(siding, [4.1, 6.1], [1.6, 8.55]),
        4: wall(brick, [1.9, 5.5, 9.4]), 6: wall(siding, [4.08, 6.01], [1.6, 8.45]),
        8: wall(brick, [2.1, 5.6], [9.15]), 14: wall(brick, [2, 5.1, 8.7], patios=[3.6, 7]),
        16: wall(siding, [1.8, 5.6, 9.4], patios=[3.9, 7.5]),
        18: wall(brick, [1.6, 4.98, 8.2], patios=[3.3, 6.65]),
        20: wall(siding, [2, 5.8, 9.6], patios=[3.8, 7.7]),
        22: wall(brick, [2.1, 5.3, 8.8], patios=[3.8, 7])}
    for edge, x in [(11, 2.4), (25, 5.2)]:
        faces[edge] = court.detail.farm_wall(h, lod, siding,
            [(x, x+1, .09, 2.19, '#354861')], True)
    for wing, ridge, drift, height in [
            ([11,12,13,10], .88, 0, 4.41), ([13,14,15,8,9,10], -.28, -.02, 7.27),
            ([15,16,17,18,5,6,7,8], -2.03, -.02, 7.26),
            ([18,19,4,5], -.15, -.02, 7.26), ([19,20,21,22,1,2,3,4], -1.92, -.02, 7.26),
            ([22,23,24,27,0,1], -.06, -.02, 7.26), ([24,25,26,27], .06, 0, 4.43)]:
        court.pitch(h, lod, r, wing, ridge, drift, height, roof, faces)
    m.add(h, yaw=math.radians(13.5))
