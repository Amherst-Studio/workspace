"""Check the reviewed barns in a staged FAB1 pack and compare the player terrain with game main."""
import argparse
import struct
import zlib
from pathlib import Path

# Record origin (east, south) and near/far triangle counts for the reviewed shells.
BARNS = {
    'ma-111099_904418': (-5330.63,539.52,(788,106)),
    'ma-112340_906565': (-4107.31,-1630.4,(546,86)),
}
CELL = struct.Struct('<hhIHIIIIII')
SUB = struct.Struct('<BHII')
RUN = struct.Struct('<HHI')


def inflate(f,packed,size):
    data = zlib.decompress(f.read(packed),-15)
    if len(data)!=size:
        raise ValueError('FAB1 length mismatch')
    return data


def triangles(f,offset,packed,size,local):
    f.seek(offset)
    blob = inflate(f,packed,size)
    pos = 5+SUB.size*blob[4]
    total = 0
    for k in range(blob[4]):
        _,runs,nv,ni = SUB.unpack_from(blob,5+k*SUB.size)
        for _ in range(runs):
            building,_,indices = RUN.unpack_from(blob,pos)
            if building==local:
                total += indices
            pos += RUN.size
        pos += 15*nv+2*ni
    if total%3:
        raise ValueError('Incomplete FAB1 triangle')
    return total//3


def inspect(f):
    magic,version,colours = struct.unpack('<4sII',f.read(12))
    if (magic,version)!=(b'FAB1',1):
        raise ValueError('Expected FAB1 version 1')
    f.seek(3*colours,1)
    for _ in range(f.read(1)[0]):
        f.seek(f.read(1)[0]+4,1)
    f.seek(96,1)  # 12 colour schemes
    buildings,cells,packed,size = struct.unpack('<IIII',f.read(16))
    directory = inflate(f,packed,size)
    pos = 0
    targets = {}
    for index in range(buildings):
        x,z,n = struct.unpack_from('<ffH',directory,pos)
        pos += 10+8*n
        pos += 1+8*directory[pos]
        for name,(east,south,_) in BARNS.items():
            if abs(x-east)<.02 and abs(z-south)<.02:
                if name in targets.values():
                    raise ValueError(f'Duplicate barn at {name}')
                targets[index] = name
    if pos+cells*CELL.size!=len(directory):
        raise ValueError('Invalid FAB1 directory')
    found = {}
    for _,_,first,count,*blobs in CELL.iter_unpack(directory[pos:]):
        for index,name in targets.items():
            if first<=index<first+count:
                found[name] = tuple(triangles(f,*blobs[k:k+3],index-first) for k in (0,3))
    return found


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stream',type=Path,help='staged StreamingAssets/Amherst directory')
    parser.add_argument('expected',type=Path,help='rural.json from the reviewed game revision')
    args = parser.parse_args()
    with (args.stream/'fabric.bin').open('rb') as f:
        found = inspect(f)
    errors = []
    for name,(_,_,expected) in BARNS.items():
        if found.get(name)!=expected:
            errors.append(f'{name} expected {expected} triangles, got {found.get(name)}')
    if (args.stream/'rural.json').read_bytes()!=args.expected.read_bytes():
        errors.append('rural.json differs from the reviewed game revision')
    if errors:
        raise SystemExit('\n'.join(errors))
    print('Terrain stream matches. Barn triangle counts (near, far)',found)
