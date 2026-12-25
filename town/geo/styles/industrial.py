"""Warehouses, workshops and vehicle sheds: ribbed metal on a block plinth, all block, or brick below metal; an
office front with windows and a canopied door, big roller doors on the side and back, low gable or flat roof.
The record gives outline, height and use; wall system, colours and door places are guesses."""
import math
from shapely.geometry import Polygon
import dressing as Dr
import largedress as Ld

SKIN = ['#b9bcb8', '#a9b0b3', '#c6bfae', '#8d979c', '#9aa097', '#b4a78f']
BLOCK = ['#a8a296', '#9d9a92', '#b3ab9a']


def design(b, rng):
    b.found = .15
    h = min(max(b.height or 5.6, 3.6), 13.0)
    flat = b.area > 900 or h < 4.2 or bool(b.holes) or len(b.ring) > 12
    skin, block = rng.choice(SKIN), rng.choice(BLOCK)
    system = rng.choice(['plinth', 'plinth', 'block', 'brick'])
    slot, col = ('block', block) if system == 'block' else ('metal_panel', skin)
    low = None if system == 'block' else ('brick', rng.choice(['#8f4a3b', '#7d5248']), 2.4) if system == 'brick' and h >= 4.6 \
        else ('block', block, 1.1)
    walls = dict(slot=slot, color=col, window=None, margin=.4, base=low,
                 cornice=(.1, .24, 0, rng.choice(['#4d5256', '#6e6a62', '#d2cfc6']), 0.) if flat else None)
    front = dict(window='punched_window', win_size=(1.5, 1.4), bay=3.8, margin=1.2, rhythm='even')
    if flat:
        mass = b.mass(b.ring, 1, 'flat', 0, storey=(3.3, h - .7, 12.0), walls=walls, front=front, frieze=False,
                      sill=.9, ridge=h, parapet=.5)
    else:
        mass = b.mass(b.ring, 1, 'gable', 14, (8, 24), storey=(3.0, max(3.0, h - 1.6), 11.0), walls=walls, front=front,
                      frieze=False, overhang=.25, sill=.9, ridge=h)
    if b.holes:
        mass['holes'] = b.holes
    masses = [mass]
    x = Dr.Extras()
    eave = mass['eave']
    if flat:
        Dr.downpipes(x, b, eave, most=4)
        if b.area > 300:
            Dr.plant(x, b, Polygon(b.ring, b.holes).buffer(0), eave + .05, rng, b.area * .4)
    D = dict(scheme=rng.choice([0, 1, 6, 11]), masses=masses, wall=(slot, col),
             roof=('roof_membrane', '#66676a') if flat else ('roof_seam', rng.choice(['#8a8d8c', '#767a7a', '#6f7471'])),
             foundation=('concrete', '#8f8b82'), door='door_half_glass', door_at=.2, back_door='service_door',
             canopy='entry_canopy', porch=dict(post='post_square', rail=None, roof=('roof_seam', '#6d7276')),
             pieces=x.pieces, shell=x.shell, downspouts=not flat,
             extras=[dict(kit='dock_door', edge='side', near=.3), dict(kit='dock_door', edge='side', near=.62),
                     dict(kit='dock_door', edge='back', near=.3), dict(kit='electric_meter', edge='back', near=.9),
                     dict(kit='gas_meter', edge='side', near=.92)])
    return Ld.finish(b, D, 'industrial')
