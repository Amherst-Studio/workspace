"""Bake rural.json from the matching game stream, public surveys and OSM map."""
import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np
import shapely as sh

from terrain_review import refine
from terrain_crossings import fit
from check_terrain import WEST, NORTH, COLS, ROWS, lattice, bridges

ROOT = Path(__file__).resolve().parents[2]
LOOSE = {'gravel', 'fine_gravel', 'unpaved', 'dirt', 'ground', 'compacted'}
HALF = (2.85, 4.3, 5., 5.9, 7.)


def dirt_ids(mapped, roads, survey):
    lines = [r for r in mapped if r[1] >= 0]
    ids = survey['wayIds']
    if len(ids) != len(roads) or [r[:2] for r in lines] != [r[:2] for r in roads]:
        raise ValueError('Road order changed. Reconcile the map and survey first.')
    return [i for i, way in enumerate(ids)
            if survey['tags'].get(str(way), {}).get('surface') in LOOSE]


# Spring 2025 MassGIS CIR tiles, Web Mercator z17. Pixel positions are
# measured in the original 256 px images, not on a resized map. Row angles
# describe field texture, not a claim about crops growing this season.
# Tile x, tile y, local pixel u, v and bearing clockwise from north.
ROWS_CIR = [
    (39091,48485,128,128,176), (39091,48508,96,128,6), (39093,48508,128,128,176),
    (39094,48457,128,128,7), (39095,48458,96,128,5), (39096,48485,128,128,2),
    (39096,48493,128,96,93), (39096,48498,128,128,110), (39096,48506,128,160,94),
    (39097,48488,128,128,177), (39098,48486,128,128,179), (39098,48488,128,128,0),
    (39098,48506,160,128,79), (39099,48486,128,128,1), (39099,48488,128,128,178),
    (39099,48505,128,128,83), (39100,48430,128,128,2), (39100,48432,128,128,87),
    (39100,48491,96,128,177), (39100,48495,128,128,146), (39100,48497,128,128,49),
    (39100,48499,128,128,64), (39100,48506,128,128,51), (39102,48486,128,96,89),
    (39102,48499,128,128,48), (39102,48510,128,128,9), (39103,48501,128,128,154),
    (39105,48486,128,128,91), (39105,48490,128,96,90), (39106,48439,128,128,170),
    (39107,48442,128,128,174), (39107,48474,128,128,178), (39108,48430,128,128,6),
    (39108,48475,96,128,177), (39108,48488,96,128,88), (39109,48442,128,128,100),
    (39110,48445,160,128,171), (39110,48457,128,96,6), (39111,48451,160,128,165),
    (39111,48481,128,128,176), (39111,48487,128,128,46), (39111,48488,128,128,90),
    (39111,48489,160,128,44), (39112,48434,128,128,178), (39113,48433,128,128,7),
    (39113,48447,128,128,82), (39113,48452,128,128,168), (39114,48440,128,96,100),
    (39114,48448,128,128,83), (39114,48449,128,128,175), (39114,48481,128,128,85),
    (39114,48482,160,96,85), (39114,48490,96,128,87), (39117,48438,128,128,174),
    (39119,48455,96,128,85), (39120,48449,96,128,168), (39120,48459,160,128,2),
    (39120,48472,128,128,86), (39121,48462,128,128,89), (39123,48461,128,128,85),
    (39123,48464,128,64,90), (39123,48488,128,128,179), (39124,48459,128,128,88),
    (39126,48453,160,128,87),
]
LANES_CIR = [
    (39110,48457,[(148,0),(151,12),(148,36),(127,139),(106,255)]),
    (39110,48457,[(151,12),(172,15),(210,38),(255,52)]),
    (39113,48452,[(0,120),(58,101),(99,90),(111,79)]),
    (39091,48485,[(0,206),(100,191),(180,185),(233,180)]),
    (39143,48466,[(0,132),(54,123),(94,122),(120,118)]),
    (39143,48466,[(124,146),(122,177),(128,207),(154,255)]),
    (39121,48462,[(0,128),(38,126),(71,124)]),
    (39121,48462,[(82,123),(130,120),(177,117),(223,115)]),
    (39124,48459,[(0,84),(42,79),(76,75)]),
    (39123,48464,[(177,108),(186,100),(201,95),(225,93),(244,90),(255,87)]),
    (39107,48442,[(0,36),(15,40),(29,46),(36,51)]),
    (39114,48449,[(0,85),(43,80),(96,74),(153,65),(205,57),(207,40),(207,18),(208,0)]),
    (39114,48449,[(43,80),(23,87),(13,96),(8,110),(8,135),(13,166),(18,197),(24,225)]),
    (39114,48448,[(0,242),(53,234),(106,225),(164,216),(195,213),(210,213),(212,223),(208,239),(208,256)]),
    (39100,48432,[(0,132),(20,130),(38,130),(48,127),(56,125)]),
    (39111,48487,[(77,148),(80,168),(86,187),(94,210),(100,232),(108,255)]),
    (39100,48495,[(41,0),(31,20),(20,40),(11,59),(0,74)]),
    (39100,48495,[(0,146),(19,160),(41,180),(64,200),(87,220),(109,240),(126,255)]),
    (39102,48510,[(0,148),(13,140),(35,125),(55,110),(66,102)]),
    # Field access lanes measured on adjoining MassGIS CIR tiles.
    (39110,48458,[(106,0),(95,63),(86,130),(74,170),(67,211),(66,245)]),
    (39120,48462,[(203,138),(213,132),(229,129),(256,128)]),
    (39123,48459,[(154,101),(191,96),(224,92),(246,88),(256,84)]),
    (39110,48456,[(0,197),(35,202),(84,214),(102,219),(130,232),(148,256)]),
    (39111,48457,[(0,52),(36,65),(65,78),(101,101),(122,117)]),
    (39112,48452,[(43,203),(44,195),(54,184),(85,175),(140,156),(177,144),(221,133),(256,120)]),
    (39124,48464,[(0,87),(28,74),(55,70),(81,68),(88,65),(89,51)]),
    (39113,48449,[(25,117),(64,115),(100,108),(155,101),(215,91),(256,85)]),
    (39100,48494,[(41,256),(62,216),(90,172),(102,159),(119,155),(133,157),(202,185),(245,206)]),
    (39101,48510,[(34,31),(70,96),(108,157),(127,201),(135,216)]),
    (39101,48510,[(95,256),(151,225),(189,201),(228,170),(256,148)]),
    (39101,48511,[(95,0),(50,35),(0,73)]),
    (39100,48511,[(256,73),(176,131),(79,201),(6,256)]),
    (39099,48512,[(256,4),(216,30),(156,75),(93,117)]),
    (39105,48437,[(35,128),(72,134),(152,146),(223,156),(256,164)]),
    (39106,48437,[(95,181),(103,186),(117,207),(133,238),(145,246),(173,256)]),
    (39106,48438,[(173,0),(184,9),(191,24),(191,47),(186,80),(189,93),(205,120),(225,154),(238,207),(232,221),(224,228)]),
    (39106,48438,[(224,228),(181,221),(76,203),(0,192)]),
    (39105,48438,[(256,192),(213,189),(196,187)]),
    (39097,48456,[(0,40),(70,42),(205,45),(256,47)]),
    (39098,48456,[(0,47),(58,48),(105,50)]),
    (39109,48456,[(256,197),(181,185),(123,172),(64,159),(31,152),(14,137),(7,116),(8,99),(31,34),(41,0)]),
    (39109,48455,[(41,256),(53,193),(63,126),(81,37),(80,23)]),
    (39144,48467,[(87,0),(106,10),(142,50),(169,73),(194,84),(219,85),(237,78)]),
    (39144,48466,[(0,251),(37,249),(68,252),(87,256)]),
    (39117,48461,[(220,0),(232,77),(236,112),(231,124),(211,133),(175,139),(133,145),(126,161),(122,200)]),
    (39096,48485,[(157,15),(178,15),(183,43),(188,125),(197,256)]),
    (39096,48486,[(197,0),(201,38),(205,87)]),
    (39100,48433,[(5,68),(51,62),(127,50),(213,34),(256,28)]),
    (39099,48433,[(86,82),(87,116),(98,176),(105,228),(105,256)]),
    (39099,48433,[(0,117),(86,116),(194,111)]),
    (39099,48433,[(105,228),(166,224),(256,221)]),
    (39114,48439,[(6,214),(40,224),(103,240),(151,253),(172,256)]),
    (39110,48445,[(138,72),(138,101),(150,159),(156,178)]),
    (39110,48445,[(70,47),(112,61),(138,72),(160,70),(220,90),(256,103)]),
    (39110,48446,[(175,0),(185,57),(191,109),(197,158),(209,169),(256,182)]),
    (39113,48456,[(88,81),(99,122),(111,187),(118,256)]),
    (39113,48457,[(118,0),(124,72),(124,172),(123,256)]),
    (39113,48458,[(123,0),(120,74),(113,133),(114,148),(122,161)]),
]


def project(i,j,u,v):
    lon = (i+u/256)/131072*360-180
    lat = math.degrees(math.atan(math.sinh(math.pi*(1-2*(j+v/256)/131072))))
    return (lon+72.515)*82350,(42.39-lat)*111090


def tracks():
    return [[round(c,2) for u,v in line for c in project(i,j,u,v)] for i,j,line in LANES_CIR]


def fields(areas):
    # Clockwise from north, modulo 180. Use the long axis as a planting
    # direction where no individual rows have been measured. Store runs of
    # 6 m samples. The game still requires the half-metre farm pixel and
    # NOAA cultivated class, so an envelope never paints over a yard.
    cells = np.zeros((ROWS//2, COLS//2),np.uint8)
    measured_rows = [(sh.Point(*project(i,j,u,v)),a) for i,j,u,v,a in ROWS_CIR]
    # The audit table has one row per mapped farm in source order. A
    # direction needs agreement between repeated interior texture and
    # a separate visual reading. A changed parcel must be rechecked.
    with Path(__file__).with_name('parcel_fields.csv').open() as f:
        parcels = list(csv.DictReader(f))
    if len(parcels)!=sum(kind=='farm' for kind,_ in areas):
        raise ValueError('Recheck the farm inventory')
    world = sh.box(WEST,NORTH,WEST+COLS*3,NORTH+ROWS*3)
    key = 0
    for kind, ring in areas:
        if kind != 'farm':
            continue
        p = sh.Polygon(np.reshape(ring,(-1,2))).buffer(0)
        rec = parcels[key]
        sample = project(*(int(rec[k]) for k in ('tile_x','tile_y','pixel_x','pixel_y')))
        if (int(rec['parcel'])!=key or int(rec['area_m2'])!=round(p.intersection(world).area)
                or p.distance(sh.Point(sample))>=1.4):
            raise ValueError(f'Recheck farm polygon {key}')
        key += 1
        sides = np.diff(np.array(p.minimum_rotated_rectangle.exterior.coords),axis=0)
        dx,dy = sides[np.argmax(np.linalg.norm(sides,axis=1))]
        angle = round(math.degrees(math.atan2(dx,-dy)))%180
        if rec['accepted']:
            angle = int(rec['accepted'])
            if not 0<=angle<180:
                raise ValueError('Invalid field bearing')
        for point,measured in measured_rows:
            if p.contains(point):
                angle=measured
                break
        x0,y0,x1,y1 = p.bounds
        i,j = max(0,int((x0-WEST)//6)), max(0,int((y0-NORTH)//6))
        part = cells[j:max(0,int((y1-NORTH)//6)+1),i:max(0,int((x1-WEST)//6)+1)]
        y,x = np.ogrid[:part.shape[0],:part.shape[1]]
        part[sh.contains_xy(p,WEST+6*(x+i)+3,NORTH+6*(y+j)+3)] = angle+1
    runs = []
    for j,row in enumerate(cells):
        edges, = np.nonzero(np.diff(row,prepend=0,append=0))
        for a,b in zip(edges,edges[1:]):
            if row[a]:
                runs.append([int(a),j,int(b-a),int(row[a])])
    return runs


def pavement(points, roads, profiles):
    # Moving a vertex changes the six triangles touching it. Test this
    # hexagon against each nearby segment, including its two round caps.
    # The wider endpoint bounds every interpolated road width. Keep a
    # further 10 cm clear for survey and road-edge sampling differences.
    offsets = [(3,0),(0,3),(-3,3),(-3,0),(0,-3),(3,-3)]
    fans = sh.polygons(sh.get_coordinates(points)[:,None,:]+offsets)
    segments, widths = [], []
    for (_,kind,line),profile in zip(roads,profiles,strict=True):
        xy = np.reshape(line,(-1,2))
        segments.append(np.stack((xy[:-1],xy[1:]),axis=1))
        if len(profile)>3 and profile[3]:
            w = np.asarray(profile[3])
            if len(w)!=len(xy):
                raise ValueError("Pavement profile length mismatch")
            widths.append(np.maximum(w[1:],w[:-1])*.5)
        else:
            widths.append(np.full(len(xy)-1,HALF[kind]))
    blocked = np.zeros(len(points),bool)
    _,hits = sh.STRtree(fans).query(sh.linestrings(np.concatenate(segments)),
                                   predicate='dwithin',distance=np.concatenate(widths)+.10)
    blocked[hits] = True
    return blocked


def protected(points, roads, root, world, profiles):
    # Protect the complete road triangle, bridge abutments, shorelines,
    # and both the streamed and measured building footprints.
    zones = []
    for b in json.loads((root/'overpasses.bin').read_text())['bridges']:
        zones.append(sh.Point(b['x'],b['z']).buffer(b['end']+b['half']+18))
    for kind,ring in world['areas']:
        if kind=='lake':
            zones.append(sh.Polygon(np.reshape(ring,(-1,2))).buffer(12))
    for b in world['buildings']:
        zones.append(sh.Point(b[0],b[1]).buffer(math.hypot(b[2],b[3])*.5+6))
    for b in json.loads((ROOT/'town/geo/records/buildings.json').read_text()):
        radius = max(math.hypot(*v) for v in b['ring'])
        zones.append(sh.Point(*b['origin']).buffer(radius+6))
    blocked = pavement(points, roads, profiles)
    blocked[sh.STRtree(zones).query(points,predicate='intersects')[0]] = True
    return blocked


def reject_steep(h,base,grade,y,x,original,mm):
    # Quantise before checking the neighbourhood, including both diagonals
    # used by the ground triangles. Reject newly steep or worsened edges.
    while True:
        h[y,x] = original+mm*.001
        reject = np.zeros(len(x),bool)
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1),(1,-1),(-1,1)):
            a,b = y+dy,x+dx
            old = abs(original-(base[a,b]+grade[a,b]*.001))
            reject |= abs(h[y,x]-h[a,b]) > np.maximum(1.49,old+.0001)
        reject &= mm!=0
        if not reject.any():
            break
        mm[reject] = 0


def adjust(root, roads, world, dem):
    base, grade = lattice(root)
    if dem.shape != (ROWS//2,COLS//2) or not np.isfinite(dem).all():
        raise ValueError('Wrong MassGIS DEM')
    # Only artificial sharp steps where the bare earth itself is gentle.
    # Grade units are mm. Neighbours of untouched vertices stay pinned.
    h = base+grade.astype(np.float32)*.001
    mask = np.zeros_like(h,dtype=bool)
    for axis in (0,1):
        big = (abs(np.diff(h,axis=axis))>1.5)&(abs(np.diff(base,axis=axis))<.9)
        edges = mask.swapaxes(0,axis)
        edges[:-1] |= big.swapaxes(0,axis)
        edges[1:] |= big.swapaxes(0,axis)
    # Shared NE-SW edge is longer by sqrt(2). Use the same grade limit.
    diag = (abs(h[:-1,1:]-h[1:,:-1])>1.5*math.sqrt(2)) & (
        abs(base[:-1,1:]-base[1:,:-1])<.9*math.sqrt(2))
    mask[:-1,1:] |= diag
    mask[1:,:-1] |= diag
    # Include the lower lip of cuts, not only vertices that were graded.
    # The slope solver needs room to ease the transition into the field.
    mask[1:] |= mask[:-1].copy()
    mask[:-1] |= mask[1:].copy()
    mask[:,1:] |= mask[:,:-1].copy()
    mask[:,:-1] |= mask[:,1:].copy()
    mask[:2]=mask[-2:]=False
    mask[:,:2]=mask[:,-2:]=False
    y,x = np.nonzero(mask)
    # Require independent LiDAR support for the USGS reference.
    j,i = y//2,x//2
    good = abs(base[2*j,2*i]-dem[j,i]) < .8
    y,x = y[good],x[good]
    east,south = WEST+x*3,NORTH+y*3
    profiles = json.loads((root.parents[1]/'Resources/RoadRules.json').read_text())['profile']
    keep = ~protected(sh.points(east,south),roads,root,world,profiles)
    # Omit custom campus, mill and dam landscaping.
    keep &= ~(((east>-2200)&(east<800)&(south>-3400)&(south<2000)) |
              ((east>12800)&(south>9000)))
    y,x = y[keep],x[keep]
    # Keep the original broad pass stable. Only the bounded refinement
    # below may approach the verge between this envelope and the pavement.
    envelopes = []
    for (_,kind,line),profile in zip(roads,profiles,strict=True):
        width = max(profile[3])/2 if len(profile)>3 and profile[3] else HALF[kind]
        envelopes.append(sh.LineString(np.reshape(line,(-1,2))).buffer(width+4.4))
    pinned = sh.STRtree(envelopes).query(sh.points(east[keep],south[keep]),predicate='intersects')[0]
    original = h[y,x].copy()
    for _ in range(6):
        # Ease sharp edges across both lips, limiting edits to 75 cm. Do not
        # transfer a cliff to another edge or create a new sharp step.
        near = np.array([h[y+dy,x+dx] for dx,dy in ((1,0),(-1,0),(0,1),(0,-1),(1,-1),(-1,1))])
        lo,hi = near.min(axis=0),near.max(axis=0)
        incident = np.maximum(original-lo,hi-original)
        target = np.where((hi-lo>1.4)|(incident>1.5),(lo+hi)*.5,original)
        target = np.clip(target,original-.75,original+.75)
        h[y,x] += (target-h[y,x])*.5
        h[y[pinned],x[pinned]] = original[pinned]
    mm = np.rint((h[y,x]-original)*1000).astype(int)
    mm[abs(mm)<25]=0
    reject_steep(h,base,grade,y,x,original,mm)
    # Bridge beds replace grades after the broad pass. Drop edits on
    # replaced vertices and recheck their neighbours against the final bed.
    anchors = bridges(root,base,grade)
    h[anchors] = base[anchors]+grade[anchors].astype(np.float32)*.001
    mask.fill(True)
    mask[anchors] = False
    keep = mask[y,x]
    y,x,mm,original = y[keep],x[keep],mm[keep],original[keep]
    reject_steep(h,base,grade,y,x,original,mm)
    # Recover safe partial moves near an immovable edge. Dropping an
    # entire move because it would worsen one edge leaves the opposite
    # lip needlessly steep. Clip to the intersection of the six bounds.
    # The three colours separate every edge, including NE-SW. Neighbours
    # of the same colour never depend on each other's unfinished updates.
    dy, dx = np.array([(0,-1),(0,1),(-1,0),(1,0),(-1,1),(1,-1)]).T
    for _ in range(6):
        for colour in range(3):
            k = np.flatnonzero((x-y)%3 == colour)
            a, b = y[k], x[k]
            near = h[a[:,None]+dy,b[:,None]+dx]
            lo, hi = near.min(axis=1), near.max(axis=1)
            rise = np.maximum(h[a,b]-lo, hi-h[a,b])
            # Shrink the largest incident rise, without worsening any
            # existing steep edge or moving beyond the original survey cap.
            limit = np.maximum(1.49, abs(near-h[a,b,None]))
            low = (near-limit).max(axis=1)
            high = (near+limit).min(axis=1)
            want = np.clip((lo+hi)*.5, low, high)
            move = np.trunc((want-h[a,b])*1000).astype(int)
            candidate = np.clip(mm[k]+move, -750, 750)
            use = (rise>1.5)&(abs(candidate)>=25)&(abs(candidate-mm[k])>=2)
            mm[k[use]] = candidate[use]
            h[a,b] = original[k]+mm[k]*.001
    edits = [[int(WEST+i*3),int(NORTH+j*3),int(d)] for i,j,d in zip(x,y,mm) if d]
    def blocked(points):
        return protected(points,roads,root,world,profiles)
    reviewed = refine(base,grade,h,anchors,edits,blocked)
    return fit(base,grade,anchors,reviewed,blocked)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    p.add_argument('dem',type=Path)
    p.add_argument('output',type=Path)
    args=p.parse_args()
    world=json.loads((ROOT/'src/map.json').read_text())
    roads=json.loads((args.root/'routes.bin').read_text())['roads']
    survey=json.loads((ROOT/'src/road-survey.json').read_text())
    data=dict(tracks=tracks(),dirt=dirt_ids(world['roads'],roads,survey),fields=fields(world['areas']),
              adjustments=adjust(args.root,roads,world,np.load(args.dem)))
    print({k:len(v) for k,v in data.items()})
    args.output.write_text(json.dumps(data,separators=(',',':')).replace('],[','],\n[')+'\n')


if __name__=='__main__':
    main()
