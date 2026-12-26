"""Clapboard palettes and detached fascia for the survey 24 houses."""

from cloud_hadley_route9_middle_house import slab


def siding_palette(builder, siding):
    """Choose each house's inferred clapboard without recolouring its trim."""
    def build(record, lod, mesh, pieces):
        builder(record, lod, mesh, pieces)
        mesh.f = [
            (indices, slot, siding if slot == "clapboard" else color, smooth)
            for indices, slot, color, smooth in mesh.f
        ]

    return build

def shed_slab(mesh, corners, color, lod):
    """Extend the shed roof beyond the supporting walls in its own plane."""
    (west, south, z), (east, _, east_z), (_, north, _), (_, _, north_z) = corners
    lip = .04
    dx = lip * (east_z - z) / (east - west)
    dy = lip * (north_z - z) / (north - south)
    slab(mesh, [
        (west-lip, south-lip, z-dx-dy),
        (east+lip, south-lip, east_z+dx-dy),
        (east+lip, north+lip, corners[2][2]+dx+dy),
        (west-lip, north+lip, north_z-dx+dy),
    ], color, lod)
