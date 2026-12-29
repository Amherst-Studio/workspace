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
    if not all(np.isfinite(field).all() for field in (base, prior, current)):
        raise ValueError('Nonfinite terrain height')
    counts = np.zeros((rows//tile, cols//tile, 3), dtype=int)
    for y in range(0, rows, tile):
        block = np.s_[y:y+tile+1]
        for k, (raw, old, new) in enumerate(zip(*(edges(h[block]) for h in (base, prior, current)))):
            if k == 0 and y+tile < rows:
                raw, old, new = raw[:-1], old[:-1], new[:-1]
            start_offset = int(k == 2)
            scale = math.sqrt(2) if k == 2 else 1
            high = new >= 2*scale
            added = high & (old < 2*scale)
            suspect = high & (raw < .9*scale)
            for channel, mask in enumerate((high, suspect, added)):
                js, ix = np.nonzero(mask)
                np.add.at(counts[y//tile,:,channel], np.minimum(ix + start_offset, cols-1)//tile, 1)
            for j,i in zip(*np.nonzero(suspect | added)):
                emit((int(i) + start_offset, int(j)+y, ('E','S','SW')[k],
                      round(float(old[j,i]),4), round(float(new[j,i]),4), int(added[j,i])))
    return counts


def mesh_min(blob, count, collect=None):
    if len(blob)<5:
        raise ValueError('Truncated shell header')
    step, ns = struct.unpack_from('<fB',blob)
    if not math.isfinite(step) or step<=0:
        raise ValueError('Invalid vertex quantization')
    pos = 5+pack.SUB.size*ns
    if pos>len(blob):
        raise ValueError('Truncated shell header')
    bottom = np.full(count, np.inf)
    for i in range(ns):
        _, runs, nv, ni = pack.SUB.unpack_from(blob, 5+i*pack.SUB.size)
        coord_pos = pos+pack.RUN.size*runs
        index_pos = coord_pos+15*nv
        end = index_pos+2*ni
        if end>len(blob):
            raise ValueError('Truncated shell')
        coords = np.frombuffer(blob, '<i2', count=nv*3, offset=coord_pos).reshape(nv,3)
        index_data = np.frombuffer(blob, '<u2', count=ni, offset=index_pos)
        v = indices = 0
        for _ in range(runs):
            b, vertices, n = pack.RUN.unpack_from(blob,pos)
            pos += pack.RUN.size
            if b>=count or v+vertices>nv or indices+n>ni or n%3:
                raise ValueError('Invalid shell run')
            if n:
                used = index_data[indices:indices+n]
                if used.max()>=vertices:
                    raise ValueError('Invalid shell index')
                bottom[b] = min(bottom[b], coords[v:v+vertices,1][used].min()*step)
                if collect is not None and b in collect:
                    collect[b].append(coords[v:v+vertices][used] * step)
            v += vertices
            indices += n
        if v != nv or indices != ni:
            raise ValueError('Shell totals differ from runs')
        pos = end
    # The kit placement table is columnar. First column is the owner.
    if len(blob) < pos + 4:
        raise ValueError("Missing shell placement count")
    pieces, = struct.unpack_from('<I', blob, pos)
    if len(blob) != pos + 4 + 18*pieces:
        raise ValueError("Unexpected bytes after shell runs")
    if pieces and np.frombuffer(blob, '<u2', pieces, pos+4).max() >= count:
        raise ValueError("Invalid placement owner")
    return bottom


def sample_grade(field, points):
    """Use the two triangles of each survey quad, including its outer borders."""
    uv = (np.asarray(points, dtype=float) - [grid.WEST, grid.NORTH])/3
    limit = np.asarray(field.shape[::-1])-1
    if not np.isfinite(uv).all() or (uv < 0).any() or (uv > limit).any():
        return None
    cells = np.minimum(uv.astype(int), limit-1)
    i,j = cells.T
    u,v = (uv-cells).T
    a,b = field[j,i+1],field[j+1,i]
    return np.where(u+v<=1, a*u+b*v+field[j,i]*(1-u-v),
                    a*(1-v)+b*(1-u)+field[j+1,i+1]*(u+v-1))


def support(field, origin, ring, vertices):
    """Mirror FabricBuilding.Datum and measure indexed near vertices above the pre-site grade."""
    boundary = np.concatenate([ring, (ring+np.roll(ring,1,axis=0))*.5])
    heights = sample_grade(field, boundary)
    center = np.floor(np.asarray(origin)/144)*144+72
    points = center + vertices[:,[0,2]]*[1,-1]
    ground = sample_grade(field, points)
    if heights is None or ground is None:
        return ('outside_survey', '', '')
    datum = min(.4*heights.mean()+.6*heights.max(), heights.min()+1.35)
    gap = datum + vertices[:,1] - ground
    return (len(vertices), round(float(gap.min()),3), int(np.count_nonzero(gap<=.01)))


def buildings(path, emit, field=None, report=None):
    ids, polygons = [], []
    def visit(f, directory, offsets, first, near):
        f.seek(near[0])
        blob = pack.inflate(f,*near[1:])
        low = mesh_min(blob,len(offsets))
        if report is not None:
            # Only decode the flagged cells twice. Keep the original warnings.
            runs = {i: [] for i in np.flatnonzero(np.isfinite(low) & (low>.25))}
            if runs:
                mesh_min(blob,len(offsets),runs)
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
                if report is not None:
                    vertices = np.unique(np.concatenate(runs[i]),axis=0)
                    report((b, *support(field, (x,z), ring, vertices)))
    with path.open('rb') as f:
        pack.inspect(f,visit)
    a,b = sh.STRtree(polygons).query(polygons,predicate='intersects')
    for i,j in zip(a[a<b],b[a<b]):
        area = polygons[i].intersection(polygons[j]).area
        if area>.25 or polygons[i].equals(polygons[j]):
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
        base, before, current = terrain(args.stream)
        counts = screen(base, before, current, emit)
        del base, before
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
        with (out/'support.csv').open('w',newline='') as support_file:
            report = csv.writer(support_file).writerow
            report(['building','vertices','lowest_relative_to_grade_m','vertices_at_or_below_1cm'])
            valid = buildings(args.stream/'fabric.bin',write,current,report)
    print('Valid rings',valid,'tiles',counts.shape[0]*counts.shape[1],
          'steep, low relief, newly steep',counts.sum(axis=(0,1)))
    if counts[:,:,2].any():
        raise SystemExit('New steep edges require review')


if __name__ == '__main__':
    main()
