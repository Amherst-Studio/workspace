"""The garage subset uses the standard FAB1 map and COL1 footprints.
Run from town/geo with AMHERST_GAME pointing at a restored Unity checkout:
    ./run.sh py engine/garage_sites.py /path/to/garages.bin
"""
from pathlib import Path
import math
import shutil
import subprocess
import sys
import tempfile

SITES = (
    'toa-9132',
    'toa-9137',
    'toa-9001',
    'toa-8993',
    'ma-108849_899467',
    'ma-112337_907069',
    'ma-110660_901998',
    'toa-16729',
    'toa-16749',
    'toa-16737',
    'ma-109205_899483',
)


def wash_solids(meta):
    """Subtract the surveyed lanes from the original outline, keeping the piers."""
    from kit import module
    from shapely.geometry import Polygon, box
    from shapely import get_parts
    folder = Path(__file__).resolve().parents[1] / 'landmarks'
    if meta['style'] == 'hadley_big_y_wash_west':
        return module(str(folder / 'codex_wash_west.py')).solids(meta)
    site = module(str(folder / 'codex_wash_east.py'))
    yaw, ring = site.frame(meta)
    footprint = Polygon(ring)
    for u, width, _, confidence in site.LANES[meta['id']]:
        if confidence == 'low':
            continue
        # Allow for rails, nozzles and brushes inside the openings.
        half = (width - {site.TUNNEL:.32, site.NORTH:.36, site.SQUARE:.26}[meta['id']]) / 2
        footprint = footprint.difference(box(u-half, -50, u+half, 50))
    x, y = meta['origin']
    c, s = math.cos(yaw), math.sin(yaw)
    return [(False, [(x+c*u-s*v, y-s*u-c*v) for u, v in part.exterior.coords[:-1]])
            for part in get_parts(footprint)]


def export(output):
    import json
    import places
    from mesh import load
    geo = Path(__file__).resolve().parents[1]
    records = {r['id']: r for r in json.loads((geo/'records/buildings.json').read_text())}
    for key in SITES:
        meta, _ = load(str(geo/'out/landmarks'/f'{key}.npz'))
        if records[key]['protected'] or meta['pieces'] or meta['id'] != key:
            raise ValueError('Expected freestanding, unprotected landmark ' + key)
    with tempfile.TemporaryDirectory() as temp:
        targets = Path(temp)/'ids.txt'
        targets.write_text('\n'.join(SITES))
        stream = Path(temp)/'StreamingAssets'/'Amherst'
        stream.mkdir(parents=True)
        shutil.copyfile(Path(places.STREAM)/'routes.bin', stream/'routes.bin')
        subprocess.run([sys.executable, str(geo/'engine/pack.py'), '--sample', str(targets),
                        '--out', temp], check=True, cwd=geo)
        shutil.copyfile(stream/'fabric.bin', output)


if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'lib'))
    export(sys.argv[1])
