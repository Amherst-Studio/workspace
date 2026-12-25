"""Makes data/ways.json: lines that people of the activities walk along. Shortest line over mapped footpaths, off the streets, whose every
half metre is clear of walls and lakes. Run after places.py."""
import functools, heapq, json, os, sys
from town import *

WAYS = {'professor': ('prof_start', 'prof_end')}      # name: two places


def main():
    T = Town(); here = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data'); out = {}; ok = True
    P = json.load(open(os.path.join(here, 'places.json')))

    def clear(p, q, step=.5):
        n = max(1, int(math.dist(p, q) / step))
        return not any(T.building(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n, .4) or T.wet(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n) for i in range(n + 1))
    link = functools.lru_cache(None)(lambda a, b: clear(T.xy[a], T.xy[b]))
    for name, (a, b) in WAYS.items():
        a, b = [(P[k]['x'], P[k]['y']) for k in (a, b)]
        s, e = [T.near(*p, low=-2, core='foot')[4] for p in (a, b)]
        came = {}; q = [(0, s, -1)]
        while q and e not in came:
            d, n, prev = heapq.heappop(q)
            if n in came: continue
            came[n] = prev
            for t, l, r, _ in T.out[n]:
                if t not in came and T.roads[r][1] < 0 and link(n, t): heapq.heappush(q, (d + l, t, n))
        if e not in came: print(name, 'no way'); ok = False; continue
        line = [b]; n = e
        while n != -1: line.append(T.xy[n]); n = came[n]
        line = (line + [a])[::-1]
        bad = [i for i in range(len(line) - 1) if not clear(line[i], line[i + 1])]; ok &= not bad
        print(name, round(sum(math.dist(p, q) for p, q in zip(line, line[1:]))), 'm', len(line), 'points', f'blocked at {bad}' if bad else 'clear')
        out[name] = [round(c, 1) for p in line for c in p]
    with open(os.path.join(here, 'ways.json'), 'w') as f: f.write('{\n' + ',\n'.join(f' {json.dumps(k)}: {json.dumps(v)}' for k, v in out.items()) + '\n}\n')
    return ok


if __name__ == '__main__': sys.exit(0 if main() else 1)
