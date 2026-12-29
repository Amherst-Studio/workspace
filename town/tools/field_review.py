"""Compare farm rules, packed field directions and woodland masks to a second CIR reading.

Run with STREAM OUTPUT.csv [--observations REVIEW.csv]. REVIEW has one row per
survey pin with columns parcel,visual,bearing,edge. Use the same 2025 z17 pins
as parcel_fields.csv. R/G/O/T/B/U denote rows, grass, open, trees, built and
uncertain. Supply a 0..179 degree bearing for R only. Edge H/S/N/U denotes
woodland within 30 m, scattered trees, no trees or unclear. A second reading
is evidence at a point. It never authorizes clearing or planting a parcel.
"""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path

from check_terrain import COLS, NORTH, ROWS, WEST
from parcel_fields import cover_at, select
from rural import ROOT, fields, project

TABLE = Path(__file__).with_name('parcel_fields.csv')


def observations(rows, count):
    result = {}
    for row in rows:
        key = int(row['parcel'])
        kind, angle, edge = row['visual'], row['bearing'], row['edge']
        if key in result or not 0 <= key < count:
            raise ValueError(f'Duplicate or unknown parcel {key}')
        if (kind not in ('R','G','O','T','B','U') or edge not in ('H','S','N','U')
                or (kind == 'R') != bool(angle) or (angle and not 0 <= int(angle) < 180)):
            raise ValueError(f'Invalid observation at {key}')
        result[key] = kind, angle, edge
    return result


def layer(color):
    # RuralGround.Cultivated/Pasture and WoodlandEdge. These masks only
    # admit candidates. Runtime track, house, water and other tests still apply.
    r,g,b,a = color
    if (r,g,b) == (184,162,80):
        if a == 6:
            return 'cultivated'
        if a in (7,8):
            return 'pasture'
    if (r,g) == (146,155) and a in (9,10,13):
        return 'woodland'
    return 'other'


def nearby(cover, x, z):
    # Sample a 3 m lattice across tile boundaries. Keep the denominator for
    # clipped circles. A pin can round just beyond the playable rectangle.
    forest = total = 0
    center = 'outside'
    for dx in range(-30,31,3):
        for dz in range(-30,31,3):
            if dx*dx+dz*dz > 900:
                continue
            a,b = x+dx,z+dz
            if not (WEST <= a < WEST+3*COLS and NORTH <= b < NORTH+3*ROWS):
                continue
            mask = layer(cover(a,b))
            if dx == dz == 0:
                center = mask
            forest += mask == 'woodland'
            total += 1
    return center, forest, total


def decision(row, second, mask, packed, woods):
    kind,angle,edge = second
    rule = 'prior' if row['prior'] else 'texture' if row['accepted'] else 'shape'
    issues = []
    if not kind:
        issues.append('await-review')
    elif kind == 'U':
        issues.append('uncertain')
    elif kind != row['visual']:
        issues.append('recheck-class')
    if kind == 'R':
        if mask != 'cultivated':
            issues.append('recheck-cover')
        elif packed == '':
            issues.append('no-row-at-pin')
        elif abs((int(angle)-int(packed)+90)%180-90) > 12:
            issues.append('recheck-direction')
    if edge == 'U':
        issues.append('uncertain-edge')
    if edge == 'H' and not woods:
        issues.append('inspect-woodland-gap')
    if edge == 'N' and woods:
        issues.append('inspect-woodland-mask')
    # Preserve the original survey, including conflicting measurements.
    # Only nominate a texture-supported fallback for manual inspection.
    candidate = ''
    if rule == 'shape' and mask == 'cultivated' and packed != '' and row['visual'] in ('U','O'):
        proposed = select([None]*8+[row['proposed'],row['prior']],kind,angle)
        if proposed and int(proposed) != int(packed):
            candidate = proposed
            issues.append('check-texture')
    return rule, candidate, '|'.join(issues) or 'keep'


def audit(root, table, reviews):
    runs = json.loads((root/'rural.json').read_text())['fields']
    areas = json.loads((ROOT/'src/map.json').read_text())['areas']
    if fields(areas) != runs:
        raise ValueError('Packed field runs differ from the mapped parcel rules')
    by_row = {}
    for i,j,n,value in runs:
        by_row.setdefault(j,[]).append((i,i+n,value-1))
    with (root/'world.bin').open('rb') as stream:
        cover = cover_at(root,stream)
        for key,row in enumerate(table):
            x,z = project(*(int(row[k]) for k in ('tile_x','tile_y','pixel_x','pixel_y')))
            i,j = int((x-WEST)//6),int((z-NORTH)//6)
            packed = next((a for left,right,a in by_row.get(j,()) if left <= i < right),'')
            mask,woods,total = nearby(cover,x,z)
            second = reviews.get(key,('','',''))
            rule,candidate,action = decision(row,second,mask,packed,woods)
            yield [key,rule,packed,mask,woods,total,row['visual'],*second,candidate,action]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stream',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--observations',type=Path)
    args = parser.parse_args()
    with TABLE.open() as f:
        table = list(csv.DictReader(f))
    reviews = {}
    if args.observations:
        with args.observations.open() as f:
            reviews = observations(csv.DictReader(f),len(table))
    rows = list(audit(args.stream,table,reviews))
    with args.output.open('x',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow('parcel rule packed_at_pin mask woodland_samples samples visual second bearing edge candidate action'.split())
        writer.writerows(rows)
    print('Mapped',len(rows),'second readings',len(reviews),'rules',dict(Counter(r[1] for r in rows)))
    print(dict(Counter(flag for r in rows for flag in r[-1].split('|'))))


if __name__ == '__main__':
    main()
