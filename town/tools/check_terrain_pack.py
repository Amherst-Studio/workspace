"""Check the reviewed barns in a staged FAB1 pack and compare the player terrain with game main."""
import argparse
import math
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


def near_ring(x,y,ring):
    """Same inside-or-within-three-metres test as FabricBuilding.Holds."""
    inside = False
    for i,(ax,ay) in enumerate(ring):
        bx,by = ring[i-1]
        if (ay>y)!=(by>y) and x<(bx-ax)*(y-ay)/(by-ay)+ax:
            inside = not inside
        dx,dy = bx-ax,by-ay
        t = min(1,max(0,((x-ax)*dx+(y-ay)*dy)/max(dx*dx+dy*dy,.0001)))
        if (ax+t*dx-x)**2+(ay+t*dy-y)**2<9:
            return True
    return inside


def check_solids(directory,pos,records):
    """The optional COL1 section follows the complete cell table, never a cell blob."""
    def take(fmt):
        nonlocal pos
        if pos+struct.calcsize(fmt)>len(directory):
            raise ValueError('Truncated COL1 directory')
        values = struct.unpack_from(fmt,directory,pos)
        pos += struct.calcsize(fmt)
        return values

    tag,count = take('<4sI')
    if tag!=b'COL1' or not 0<count<=len(records):
        raise ValueError('Invalid COL1 header')
    seen = set()
    for _ in range(count):
        index,parts = take('<IB')
        if index>=len(records) or index in seen or not parts:
            raise ValueError('Invalid COL1 owner')
        seen.add(index)
        start = records[index]
        east,south,n = struct.unpack_from('<ffH',directory,start)
        ring = [(east+x,south+y) for x,y in
                struct.iter_unpack('<ff',directory[start+10:start+10+8*n])]
        for _ in range(parts):
            low,vertices = take('<BH')
            if low>1 or not 3<=vertices<=1024:
                raise ValueError('Invalid COL1 polygon')
            for _ in range(vertices):
                x,y = take('<ff')
                if not (math.isfinite(x) and math.isfinite(y) and near_ring(x,y,ring)):
                    raise ValueError('COL1 vertex outside building vicinity')
    if pos!=len(directory):
        raise ValueError('Trailing data after COL1')


def inspect(f, visit=None):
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
    records = []
    for index in range(buildings):
        records.append(pos)
        x,z,n = struct.unpack_from('<ffH',directory,pos)
        pos += 10+8*n
        pos += 1+8*directory[pos]
        for name,(east,south,_) in BARNS.items():
            if abs(x-east)<.02 and abs(z-south)<.02:
                if name in targets.values():
                    raise ValueError(f'Duplicate barn at {name}')
                targets[index] = name
    end = pos+cells*CELL.size
    if end>len(directory):
        raise ValueError('Invalid FAB1 directory')
    if end<len(directory):
        check_solids(directory,end,records)
    found = {}
    owned = bytearray(buildings)
    keys = set()
    for x,z,first,count,*blobs in CELL.iter_unpack(directory[pos:end]):
        limit = first+count
        if (x,z) in keys or limit>buildings or any(owned[first:limit]):
            raise ValueError('Duplicate or out-of-range FAB1 cell ownership')
        for start in records[first:limit]:
            east,south = struct.unpack_from('<ff',directory,start)
            # The packer assigns 144 m cells before rounding origins to float32.
            # A stored origin on a boundary can therefore belong to either side.
            if not (144*x<=east<=144*(x+1) and 144*z<=south<=144*(z+1)):
                raise ValueError('FAB1 building origin outside its FAB1 cell')
        keys.add((x,z))
        owned[first:limit] = bytes([1])*count
        if visit:
            visit(f, directory, records[first:limit], first, blobs[:3])
        for index,name in targets.items():
            if first<=index<first+count:
                found[name] = tuple(triangles(f,*blobs[k:k+3],index-first) for k in (0,3))
    if not all(owned):
        raise ValueError('Unassigned FAB1 buildings')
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
