"""Pack the workspace school bus for the After School Unity shot. No numpy install required."""
import argparse
import ast
import json
import struct
import zipfile
from collections import defaultdict
from pathlib import Path


def array(archive, key, dtype, columns=1):
    raw = archive.read(key + '.npy')
    if raw[:8] != b'\x93NUMPY\x01\x00':
        raise ValueError('Expected NPY v1 for ' + key)
    start = 10 + int.from_bytes(raw[8:10], 'little')
    info = ast.literal_eval(raw[10:start].decode('ascii'))
    if info['fortran_order'] or not info['descr'].startswith(dtype):
        raise ValueError('Unexpected layout for ' + key)
    if dtype == '<U':
        width = int(info['descr'][2:])
        s = raw[start:].decode('utf-32-le')
        return [s[i:i+width].rstrip('\0') for i in range(0, len(s), width)]
    return list(struct.iter_unpack('<' + str(columns) + {'<f4':'f','|u1':'B','<u2':'H'}[dtype], raw[start:]))


def pack(source, dest):
    with zipfile.ZipFile(source) as z:
        meta = json.loads(array(z, 'meta', '<U')[0])
        palette = array(z, 'colors0', '<U')
        vertices = array(z, 'pos0', '<f4', 3)
        normals = array(z, 'nrm0', '<f4', 3)
        colors = array(z, 'color0', '<u2')
        parts = array(z, 'part0', '|u1')
        slots = array(z, 'slot0', '|u1')
    names = list(meta['parts'])
    tint = meta['colors'][0]
    groups = defaultdict(bytearray)
    for i, (v, n, (color,), (part,), (slot,)) in enumerate(zip(vertices, normals, colors, parts, slots, strict=True)):
        if i % 3 and (parts[i] != parts[i-i%3] or slots[i] != slots[i-i%3]):
            raise ValueError('Split triangle')
        material = meta['slots'][slot]
        kind = {'glass':1, 'carpaint':2, 'chrome':3, 'metal':3}.get(material, 0)
        name = names[part]
        if not name.startswith(('wheel_', 'door_f')):
            name = 'body'
        # Source +Y forward, +Z up. Unity +Z forward, +Y up.
        x,y,z = v
        a,b,c = n
        groups[name,kind] += struct.pack('<6fB', x,z,y,a,c,b,color)
    assert {'door_f1','door_f2','wheel_fl','wheel_fr','wheel_rl','wheel_rr'} <= {k[0] for k in groups}
    assert len(vertices) == meta['tris'][0] * 3
    with dest.open('wb') as out:
        out.write(struct.pack('<4sHH', b'BUS1',len(palette),len(groups)))
        for col in palette:
            out.write(bytes.fromhex(tint.get(col, col).removeprefix('#')))
        for (name, kind), data in groups.items():
            x,y,z = meta['parts'][name]['pivot']
            out.write(struct.pack('<B',len(name)) + name.encode('ascii'))
            out.write(struct.pack('<B3fI',kind,x,z,y,len(data)//25))
            out.write(data)
    print(f'{len(vertices)//3} triangles, {len(groups)} surfaces, {dest.stat().st_size} bytes')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dest', type=Path)
    args = parser.parse_args()
    pack(Path(__file__).resolve().parents[1]/'vehicles/out/schoolbus.npz', args.dest)
