"""Rank dirt-road grades and export paired Unity coast probes for the steepest stretches."""
import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np

from world_inspector import sample_grade, terrain
from world_routes import HEADER, segments


def export(roads, dirt, field, out, limit=12):
    if limit < 1:
        raise ValueError('positive probe count required')
    if not dirt or any(type(i) is not int or not 0 <= i < len(roads) for i in dirt):
        raise ValueError('invalid dirt road list')
    if len(set(dirt)) != len(dirt):
        raise ValueError('duplicate dirt road')
    out.mkdir(parents=True, exist_ok=False)
    best = {}
    with (out/'grades.csv').open('x', newline='') as grades, (out/'short.csv').open('x', newline='') as short:
        write = csv.writer(grades).writerow
        write(['road','segment','x','z','end_x','end_z','length_m','samples','peak_grade_pct','survey'])
        skipped = csv.writer(short)
        skipped.writerow(['road','edge','x1','z1','x2','z2','length_m'])
        for road in sorted(dirt):
            for key,a,b in segments(f'dirt{road}',roads[road][2],skipped):
                length = math.dist(a,b)
                n = math.ceil(length/.75)
                heights = sample_grade(field, np.linspace(a,b,n+1))
                span = [road,key,*a,*b,round(length,3)]
                if heights is None:
                    write([*span,0,'','outside'])
                    continue
                peak = float(np.max(np.abs(np.diff(heights))))*n/length
                if not math.isfinite(peak):
                    raise ValueError(f'nonfinite grade at {key}')
                write([*span,n+1,round(peak*100,2),'covered'])
                if road not in best or peak > best[road][0]:
                    best[road] = (peak,key,a,b)
    with (out/'coast.csv').open('x',newline='') as probes:
        write = csv.writer(probes).writerow
        write(HEADER)
        for _,key,a,b in sorted(best.values(),reverse=True)[:limit]:
            for suffix,start,end in [('A',a,b),('B',b,a)]:
                write([key+suffix,*start,*end,2,60,14,0,'coast',0])
    return len(best)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stream',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--limit',type=int,default=12)
    args = parser.parse_args()
    ids = json.loads((args.stream/'rural.json').read_bytes())['dirt']
    roads = json.loads((args.stream/'routes.bin').read_bytes())['roads']
    count = export(roads,ids,terrain(args.stream)[2],args.output,args.limit)
    print(f'{count} of {len(ids)} dirt roads sampled, {min(count,args.limit)*2} driving directions planned')
