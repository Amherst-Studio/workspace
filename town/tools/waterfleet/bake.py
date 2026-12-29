"""Compile the checked water fleet into RiverAtlas.bytes for Amherst-Studio/game.

Uses the same survey, grading, three-metre diagonal and datum as WorldData.
The game retains its road surface. Bridge furniture follows that grade and
channel cuts taper out at the road shoulders. No changes to authored reaches.
Source road alignments © OpenStreetMap contributors, ODbL 1.0.
"""
import argparse
import array
from collections import Counter, defaultdict
import json
from math import ceil, cos, floor, hypot, radians, sin, isfinite
from pathlib import Path
from statistics import median
import struct
import sys

from jobs import structures, verify

HERE = Path(__file__).resolve().parent
# 2024 FHWA NBI MA24.txt, columns 008, 049, 052 and 045. Length is
# the whole structure. Two-unit support locations are visual estimates.
# https://www.fhwa.dot.gov/bridge/nbi/2024/delimited/MA24.txt
BRIDGES = {
    'A08003': (23.6, 15.8, 1), 'A08005': (20.7, 18.4, 1),
    'A08006': (11, 10.5, 2), 'A08007': (40.7, 15, 1),
    'A08013': (11.1, 9.8, 1), 'A08020': (12, 9.1, 1),
    'A08027': (7.6, None, 2),  # twin culvert, no NBI deck width
}


def reviewed(atlas, records):
    sites = {s['id']: s for s in atlas['structures']}
    for rec in records:
        key = rec['id']
        if key not in BRIDGES or rec['status'] != 'review':
            continue
        length, width, count = BRIDGES[key]
        site = sites[key]
        if site['length_raw'] != length or rec['bearing_deg'] is None:
            raise ValueError('Changed structure ' + key)
        rec.update(status='ready', span_m=length, deck_y=0., deck_width_m=width)
        if count == 2 and width:
            rec['pier_stations_m'] = [0.]
        rec['evidence'].append('FHWA 2024 MA NBI ' + key + ' items 45,49,52. Local grade at export.')


class Ground:
    def __init__(self, folder):
        self.heights = array.array('h', (folder / 'survey.bin').read_bytes())
        if sys.byteorder != 'little' or len(self.heights) != 5500 * 3900:
            raise ValueError('Expected the Amherst little-endian 6 m survey')
        self.pages = {}
        with (folder / 'grading.bin').open('rb') as f:
            while word := f.read(4):
                page, = struct.unpack('<i', word)
                self.pages[page] = array.array('h', f.read(4608))

    def node(self, i, j):
        a, b = i+3600, j+3100
        k = a//2 + b//2*5500
        du, dv = a%2, b%2*5500
        h = self.heights
        p = self.pages.get(a//48 + b//48*256)
        return ((h[k]+h[k+du]+h[k+dv]+h[k+du+dv])*.0125-95
                + (p[a%48 + b%48*48]*.001 if p else 0))

    def height(self, x, s):
        i, j = floor(x/3), floor(s/3)
        u, v = x/3-i, s/3-j
        a, b = self.node(i+1,j), self.node(i,j+1)
        if u+v <= 1:
            return a*u+b*v+self.node(i,j)*(1-u-v)
        return a*(1-v)+b*(1-u)+self.node(i+1,j+1)*(u+v-1)


class Roads:
    """Bucket segments to protect pavement even between widely spaced vertices."""
    def __init__(self, roads, widths):
        self.grid = defaultdict(list)
        for index, (_, kind, pts) in enumerate(roads):
            widths_m = widths.get(index, [])
            for k in range(0, len(pts)-2, 2):
                x,s,u,v = pts[k:k+4]
                if max(x,u)<-2700 or min(x,u)>4300 or min(s,v)>10000 or max(s,v)<-5000:
                    continue
                w = max([1.5 if kind < 0 else 5.5 if kind > 1 else 3.5] +
                        [a/2 for a in widths_m[k//2:k//2+2] if a])
                for i in range(floor((min(x,u)-w-6)/32),floor((max(x,u)+w+6)/32)+1):
                    for j in range(floor((min(s,v)-w-6)/32),floor((max(s,v)+w+6)/32)+1):
                        self.grid[i,j].append((x,s,u-x,v-s,w))

    def clearance(self, x, s):
        gap = 10.
        for a,b,u,v,w in self.grid.get((floor(x/32),floor(s/32)), ()):
            t = max(0.,min(1.,((x-a)*u+(s-b)*v)/max(1e-8,u*u+v*v)))
            gap = min(gap,hypot(x-a-u*t,s-b-v*t)-w)
        return gap


def reserved(x, s):
    return (602 < x < 885 and 3358 < s < 3610 or
            -535 < x < 10 and -3300 < s < -2740 or
            -1160 < x < -850 and -155 < s < 295)


def sample(tri, x, s):
    (a,h,b),(u,y,v),(m,z,n) = tri
    u,v,m,n = u-a,v-b,m-a,n-b
    det = u*n-v*m
    if abs(det)<1e-8:
        return None
    p,q = ((x-a)*n-(s-b)*m)/det, (u*(s-b)-v*(x-a))/det
    if min(p,q,1-p-q) >= -1e-6:
        return h+(y-h)*p+(z-h)*q


def refine(stream, channel):
    """Interpolate the original stations, keeping all endpoint joins fixed."""
    if not channel['active']:
        return
    rows = channel['samples']
    old = stream['survey']
    points, survey = [], []
    for i,(b,c) in enumerate(zip(rows,rows[1:])):
        a,d = rows[max(0,i-1)],rows[min(len(rows)-1,i+2)]
        steps = max(1,ceil(hypot(c[0]-b[0],c[1]-b[1])/4.5))
        for k in range(steps):
            t = k/steps
            p = [u+(v-u)*t for u,v in zip(b,c)]
            # A restrained cubic rounds the turns without cutting across bends.
            for axis in (0,1):
                v,w,x,y = a[axis],b[axis],c[axis],d[axis]
                offset = .5*t*(1-t)*((w-v-x+w)*(1-t)+(x-w-y+x)*t)
                p[axis] += max(-.85,min(.85,offset))
            x,s = p[:2]
            p[6] *= 1 + .108*sin(x*.27+s*.14)+.075*sin(s*.73-x*.35)
            points.append(p)
            survey.append([x,s]+[u+(v-u)*t for u,v in zip(old[i][2:],old[i+1][2:])])
    points.append(rows[-1])
    survey.append(old[-1])
    channel['samples'],stream['survey'] = points,survey


def split_faces(pts, face, river, ground):
    """Sample long polygon diagonals so they cannot span whole bends or roads."""
    tri = [pts[i] for i in face]
    work = [tri]
    while work:
        tri = work.pop()
        length,i = max((hypot(a[0]-b[0],a[2]-b[2]),j)
                       for j,(a,b) in enumerate(zip(tri,tri[1:]+tri[:1])))
        if length <= 10:
            yield tri
            continue
        a,b,c = tri[i],tri[(i+1)%3],tri[(i+2)%3]
        x,h,s = [(u+v)*.5 for u,v in zip(a,b)]
        mid = (x,ground.height(x,s)-.08 if river else h,s)
        work.extend(([a,mid,c],[mid,b,c]))


def compile_scene(folder):
    atlas = json.loads((HERE/'atlas.json').read_bytes())
    ground = Ground(folder)
    lines, widths = structures._sources(atlas)
    roads = Roads(lines, widths)
    records = [r for name in verify.OWNERS for r in verify._load(name)(atlas)]
    reviewed(atlas, records)
    channels = verify._load('hydraulics')(atlas, records)
    for stream in atlas['streams']:
        refine(stream,channels[stream['id']])
    meshes = verify._load('surface')(atlas,records,channels) + structures.build(atlas,records)
    issues = verify.run(atlas,records,channels,meshes)
    if issues:
        raise ValueError(issues[:5])
    cells, cuts, rails = defaultdict(list), {}, []
    included = defaultdict(set)
    stats = Counter()
    sites = {s['id']:s for s in atlas['structures']}
    decisions = {r['id']:r for r in records}
    layouts = {}
    for key, (length,width,units) in BRIDGES.items():
        r = decisions[key]
        angle = radians(r['bearing_deg'])
        dx,ds = sin(angle),-cos(angle)
        index = r['road_index']
        x,s,pave = structures._project(*sites[key]['xy'],dx,ds,lines[index][2],widths.get(index, []))
        layouts[key] = x,s,dx,ds
        if width:
            rails.append((x,s,dx,ds,length/2,width/2-.11))
    # FortFlow owns the connected channel, including the downstream polygon.
    fort = {r['id'] for r in atlas['streams'] + atlas['areas'] if r.get('name') == 'Fort River'}
    fort.add('P642.0')  # short connecting pool between L20136 and L20599
    for mesh in meshes:
        if mesh['id'] in fort:
            continue
        key, role = mesh['id'], mesh['role']
        pts = [(x,h,-z) for x,h,z in mesh['vertices']]
        if role == 'wetland_mask' or role == 'deck':
            continue  # marsh stays dry, road already has its own deck
        if key in layouts:
            x,s,dx,ds = layouts[key]
            kind = 4 if mesh['material']=='steel' else 3
            def fit(a,y,b):
                t = (a-x)*dx+(b-s)*ds
                return a,ground.height(x+t*dx,s+t*ds)+y+.035,b
            pts = [fit(*p) for p in pts]
        elif role == 'area' and mesh['treatment'] == 'open':
            heights = sorted(ground.height(x,s) for x,_,s in pts)
            stage = heights[len(heights)//5]-.055
            if stage-heights[0]>.55 or median(heights)-stage>1.25:
                stats['steep basins held'] += 1
                continue
            pts = [(x,stage,s) for x,_,s in pts]
            kind = 1
        else:
            kind = 2 if role=='bank' else 0
            # Reconcile channel levels with actual graded ground. Use the
            # same height on both wet edges and sink the far bank into soil.
            if role=='area':
                pts = [(x,ground.height(x,s)-.08,s) for x,_,s in pts]
            else:
                stride = 3 if role=='water' else 4
                for i,(x,h,s) in enumerate(pts):
                    row = channels[key]['samples'][i//stride]
                    centre = ground.height(*row[:2])
                    h = min(centre+.06,max(centre-.26,row[3]))
                    if kind==2 and i%4 in (0,3):
                        h = ground.height(x,s)-.12-.075*sin(x*.9+s*.4)
                    pts[i] = x,h,s
        if role == 'area':
            faces = [(None,t) for f in mesh['triangles'] for t in split_faces(pts,f,kind==0,ground)]
        else:
            faces = ((f,[pts[i] for i in f]) for f in mesh['triangles'])
        for face,tri in faces:
            cx,cs = (sum(p[k] for p in tri)/3 for k in (0,2))
            if kind < 3:
                check = tri + [(cx,0,cs)]
                if role=='area':
                    check += [((a[0]+b[0])/2,0,(a[2]+b[2])/2) for a,b in zip(tri,tri[1:]+tri[:1])]
                if any(reserved(x,s) or roads.clearance(x,s)<.6 for x,_,s in check):
                    continue
                if kind <= 1:
                    if max(h-ground.height(x,s) for x,h,s in tri)>.6 or sum(v[1] for v in tri)/3-ground.height(cx,cs)>.85:
                        continue
                    lo,hi = [min(p[k] for p in tri) for k in (0,2)], [max(p[k] for p in tri) for k in (0,2)]
                    for i in range(floor(lo[0]/3),ceil(hi[0]/3)+1):
                        for j in range(floor(lo[1]/3),ceil(hi[1]/3)+1):
                            x,s = i*3,j*3
                            if (i,j) in cuts and cuts[i,j]==550:
                                continue
                            # A small fringe lets narrow streams cut the 3 m grid.
                            h = sample(tri,x,s)
                            if h is None and kind==0 and role=='water':
                                for a,b in zip(tri,tri[1:]+tri[:1]):
                                    u,v = b[0]-a[0],b[2]-a[2]
                                    t = min(1,max(0,((x-a[0])*u+(s-a[2])*v)/max(1e-8,u*u+v*v)))
                                    if hypot(x-a[0]-u*t,s-a[2]-v*t)<1.55:
                                        h = a[1]+t*(b[1]-a[1])+.09
                                        break
                            if h is None or reserved(x,s) or roads.clearance(x,s)<4.5:
                                continue
                            mm = min(550,round(1000*(ground.node(i,j)-h+(.32 if kind==0 else .40))))
                            if mm>0:
                                cuts[i,j] = max(mm,cuts.get((i,j),0))
            vx,vz = (0.,0.)
            if role=='water':
                vx,vz = mesh['flow'][face[0]]
            elif role=='area' and kind==0:
                vx,vz = -.3,.04
            cells[floor(cx/144),floor(cs/144),kind].append((tri,vx,vz))
            included[kind].add(key)
    if included[3] != set(BRIDGES):
        raise ValueError('Missing crossing geometry')
    print('Feature counts by material', {k:len(v) for k,v in included.items()},stats)
    print('Terrain vertices',len(cuts),'batches',len(cells),'rails',len(rails))
    return cuts,rails,cells


def encode(cuts,rails,cells):
    out = bytearray(b'RIV1')
    out.extend(struct.pack('<iii',len(cuts),len(rails),len(cells)))
    for (i,j),mm in sorted(cuts.items()):
        if not 0<mm<=550 or reserved(i*3,j*3):
            raise ValueError('Unsafe terrain delta')
        out.extend(struct.pack('<hhh',i+3600,j+3100,mm))
    for rail in rails:
        out.extend(struct.pack('<6f',*rail))
    for (i,j,kind),tris in sorted(cells.items()):
        if not 0<len(tris)<21000 or kind not in range(5):
            raise ValueError('Invalid batch')
        vx,vz = (sum(t[k] for t in tris)/len(tris) for k in (1,2))
        out.extend(struct.pack('<hhBHff',i,j,kind,len(tris),vx,vz))
        for tri,_,_ in tris:
            for x,h,s in tri:
                if not all(map(isfinite,(x,h,s))):
                    raise ValueError('Invalid vertex')
                out.extend(struct.pack('<fff',x,h,-s))
    return out


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('terrain',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    payload = encode(*compile_scene(args.terrain))
    with args.output.open('xb') as f:
        f.write(payload)
    print('Wrote',len(payload),'bytes')
