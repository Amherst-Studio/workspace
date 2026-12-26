"""Palette adjustment shared by the clapboard houses in survey 24."""


def siding_palette(builder, siding):
    """Choose each house's inferred clapboard without recolouring its trim."""
    def build(record, lod, mesh, pieces):
        builder(record, lod, mesh, pieces)
        mesh.f = [
            (indices, slot, siding if slot == "clapboard" else color, smooth)
            for indices, slot, color, smooth in mesh.f
        ]

    return build
