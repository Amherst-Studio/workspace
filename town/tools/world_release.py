"""Compare a packed player with its selected map inputs and run the world checks."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROAD_FILES = ('index.bin','world.bin','paint.bin','paintfix.bin')
REQUIRED = ROAD_FILES + ('fabric.bin','rural.json','survey.bin','grading.bin','routes.bin',
                         'edgefix.bin','ground.bin','groundedge.bin','riverbanks.bin','lake/places.json')


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def inventory(root):
    return {p.relative_to(root).as_posix():p for p in root.rglob('*')
            if p.is_file() and p.suffix != '.meta'
            and not any(x.startswith('.') for x in p.relative_to(root).parts)}


def ground_stamp(root):
    """Mirror Groundwork.Load even if the same stale file reached staging and the player."""
    with (root/'groundedge.bin').open('rb') as f:
        if f.seek(0,os.SEEK_END) < 16:
            raise ValueError('Missing ground edge stamp')
        f.seek(-16,os.SEEK_END)
        sizes = struct.unpack('<qq',f.read(16))
    for name,size in zip(('fabric.bin','ground.bin'),sizes):
        if size != (root/name).stat().st_size:
            raise ValueError(f'Ground edges belong to another {name}')


def compare(source, player, reviewed, roads=None):
    if source.samefile(player):
        raise ValueError('Use distinct staging and player folders')
    staged, packed = inventory(source), inventory(player)
    missing = sorted(set(REQUIRED)-packed.keys())
    if missing:
        raise ValueError(f'Incomplete player map: {missing}')
    if staged.keys() != packed.keys():
        raise ValueError(f'Different stream inventory: {sorted(staged.keys() ^ packed.keys())}')
    hashes = {}
    for name in sorted(staged):
        file = packed[name]
        if staged[name].samefile(file):
            raise ValueError(f'Output aliases input: {name}')
        hashes[name] = digest(file)
        if hashes[name] != digest(staged[name]):
            raise ValueError(f'Staged and packaged bytes differ: {name}')
    if hashes['rural.json'] != digest(reviewed):
        raise ValueError('Wrong rural revision')
    if roads:
        for name in ROAD_FILES:
            if digest(roads/name) != hashes[name]:
                raise ValueError(f'Wrong road stage: {name}')
    ground_stamp(player)
    return hashes


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('project',type=Path,help='Unity project used for the build')
    p.add_argument('player',type=Path,help='packaged StreamingAssets/Amherst')
    p.add_argument('reviewed',type=Path,help='rural.json from selected game revision')
    p.add_argument('out',type=Path,help='new local report directory')
    p.add_argument('--roads',type=Path,help='independent carriageway stage')
    p.add_argument('--observations',type=Path,help='independent parcel readings')
    args = p.parse_args()
    source = args.project/'Assets/StreamingAssets/Amherst'
    hashes = compare(source,args.player,args.reviewed,args.roads)
    if args.roads:
        for name in ('NightLamps.txt','RoadRules.json'):
            if digest(args.project/'Assets/Resources'/name) != digest(args.roads/name):
                raise ValueError(f'Wrong project road resource: {name}')
    env = dict(os.environ,AMHERST_GAME=str(args.project.resolve()))
    def run(script,*params):
        subprocess.run([sys.executable,'-B',HERE/script,args.player,*params],check=True,env=env)
    args.out.mkdir(parents=True, exist_ok=False)
    run('check_terrain_pack.py',args.reviewed)
    run('bespoke_guard.py')
    run('world_inspector.py',args.out/'map')
    options = ['--observations',args.observations] if args.observations else []
    run('field_review.py',args.out/'fields.csv',*options)
    # Only a completely successful run produces this inventory.
    (args.out/'stream.sha256.json').write_text(json.dumps(hashes,indent=2)+'\n')
    print(len(hashes),'map files matched. Player traversal and performance remain separate.')


if __name__ == '__main__':
    main()
