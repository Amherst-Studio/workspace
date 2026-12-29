"""Screen the graded valley lattice and packed FAB1 shells for places to replay."""
import argparse
import csv
import json
import math
from pathlib import Path
import struct

import numpy as np
import shapely as sh

import check_terrain as grid
import check_terrain_pack as pack


def edges(field):
    # An edge is owned by its start node. Include the final east and south borders.
    return (abs(np.diff(field, axis=1)), abs(np.diff(field, axis=0)),
            abs(field[1:, :-1] - field[:-1, 1:]))


def screen(base, prior, current, emit, tile=48):
    rows, cols = np.subtract(base.shape, 1)
    if rows % tile or cols % tile or prior.shape != base.shape or current.shape != base.shape:
        raise ValueError('Incomplete tile grid')
    counts = np.zeros((rows//tile, cols//tile, 3), dtype=int)
    for y in range(0, rows, tile):
        block = np.s_[y:y+tile+1]
        for k, (raw, old, new) in enumerate(zip(*(edges(h[block]) for h in (base, prior, current)))):
            if k == 0 and y+tile < rows:
                raw, old, new = raw[:-1], old[:-1], new[:-1]
            scale = math.sqrt(2) if k == 2 else 1
            high = new >= 2*scale
            added = high & (old < 2*scale)
            suspect = high & (raw < .9*scale)
            for channel, mask in enumerate((high, suspect, added)):
                js, ix = np.nonzero(mask)
                np.add.at(counts[y//tile,:,channel], np.minimum(ix, cols-1)//tile, 1)
            for j,i in zip(*np.nonzero(suspect | added)):
                emit((int(i)+(k==2), int(j)+y, ('E','S','SW')[k],
                      round(float(old[j,i]),4), round(float(new[j,i]),4), int(added[j,i])))
    return counts


def mesh_min(blob, count):
    step, ns = struct.unpack_from('<fB',blob)
    if not math.isfinite(step) or step<=0:
        raise ValueError('Invalid vertex quantization')
    pos = 5+pack.SUB.size*ns
    bottom = np.full(count, np.inf)
    for i in range(ns):
        _, runs, nv, ni = pack.SUB.unpack_from(blob, 5+i*pack.SUB.size)
        coords = np.frombuffer(blob, '<i2', count=nv*3, offset=pos+8*runs).reshape(nv,3)
        v = indices = 0
        for _ in range(runs):
            b, vertices, n = pack.RUN.unpack_from(blob,pos)
            pos += 8
            if b>=count or v+vertices>nv or n%3:
                raise ValueError('Invalid shell run')
            if vertices and n:
                bottom[b] = min(bottom[b], coords[v:v+vertices,1].min()*step)
            v += vertices
            indices += n
        if v != nv or indices != ni:
            raise ValueError('Shell totals differ from runs')
        pos += 15*nv+2*ni
        if pos>len(blob):
            raise ValueError('Truncated shell')
    return bottom


def buildings(path, emit):
    ids, polygons = [], []
    def visit(f, directory, offsets, first, near):
        f.seek(near[0])
        low = mesh_min(pack.inflate(f,*near[1:]),len(offsets))
        for i,pos in enumerate(offsets):
            x,z,n = struct.unpack_from('<ffH',directory,pos)
            ring = np.frombuffer(directory,'<f4',count=2*n,offset=pos+10).reshape(n,2)+[x,z]
            if n<3 or not np.isfinite(ring).all():
                raise ValueError('Invalid building ring')
            poly = sh.Polygon(ring)
            b = first+i
            if not poly.is_valid:
                emit((b, '', 'invalid_ring', ''))
            else:
                ids.append(b)
                polygons.append(poly)
            # Kit instances and bespoke replacements can legitimately supply the geometry.
            if not np.isfinite(low[i]):
                emit((b, '', 'check_replacement', ''))
            elif low[i]>.25:
                emit((b, '', 'above_datum_m', round(float(low[i]),3)))
    with path.open('rb') as f:
        pack.inspect(f,visit)
    a,b = sh.STRtree(polygons).query(polygons,predicate='intersects')
    for i,j in zip(a[a<b],b[a<b]):
        area = polygons[i].intersection(polygons[j]).area
        if area>.25:
            emit((ids[i], ids[j], 'footprint_overlap_m2', round(area,3)))
    return len(polygons)


def terrain(root):
    base, grade = grid.lattice(root)
    fixed = set(zip(*grid.bridges(root,base,grade)))
    before = base + grade.astype(np.float32)*.001
    seen = set()
    for x,z,mm in json.loads((root/'rural.json').read_bytes())['adjustments']:
        j,i = (z-grid.NORTH)//3,(x-grid.WEST)//3
        if (j,i) in seen or not (0<=i<=grid.COLS and 0<=j<=grid.ROWS) or x%3 or z%3:
            raise ValueError('Invalid rural adjustment coordinate')
        seen.add((j,i))
        if (j,i) not in fixed:
            grade[j,i] = int(grade[j,i])+mm
    return base,before,base+grade.astype(np.float32)*.001


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('stream',type=Path)
    p.add_argument('out',type=Path)
    args = p.parse_args()
    out = args.out
    out.mkdir(parents=True, exist_ok=False)
    with (out/'edges.csv').open('w',newline='') as f:
        write = csv.writer(f).writerow
        write(['x','z','direction','before_m','after_m','new'])
        def emit(row):
            write([grid.WEST+3*row[0],grid.NORTH+3*row[1],*row[2:]])
        counts = screen(*terrain(args.stream),emit)
    with (out/'tiles.csv').open('w',newline='') as f, (out/'heatmap.svg').open('w') as svg:
        write = csv.writer(f).writerow
        write(['x','z','steep','low_relief','new'])
        svg.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {grid.NX} {grid.NY}" shape-rendering="crispEdges">')
        for j,i in np.ndindex(counts.shape[:2]):
            x,z = i-72,j-59
            total,low,added = counts[j,i]
            write([x,z,total,low,added])
            color = '#dc3434' if added else '#e89b39' if low else '#52787a' if total else '#dde9e5'
            svg.write(f'<rect x="{i}" y="{j}" width="1" height="1" fill="{color}"><title>{x},{z} / {total} steep / {low} low relief / {added} new</title></rect>\n')
        svg.write('</svg>')
    with (out/'shells.csv').open('w',newline='') as f:
        write = csv.writer(f).writerow
        write(['building','other','check','value'])
        valid = buildings(args.stream/'fabric.bin',write)
    print('Valid rings',valid,'tiles',counts.shape[0]*counts.shape[1],
          'steep, low relief, newly steep',counts.sum(axis=(0,1)))
    if counts[:,:,2].any():
        raise SystemExit('New steep edges require review')


if __name__ == '__main__':
    main()
