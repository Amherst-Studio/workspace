"""Check the plan independently of the downtown placement score."""
import json
from math import atan2, ceil, cos, dist, pi, sin

import numpy as np
from pathlib import Path

from shapely.affinity import rotate, translate
from shapely.geometry import box, Polygon, LineString
from shapely.ops import unary_union
from shapely.prepared import prep

import dt
from car import bay_poly

plan = json.loads(Path(__file__).with_name('boltwood.json').read_text())
floor = box(*plan['bounds'])
assert plan['frame'] == 'metres [east,south], world [east,height,-south]'
assert plan['registration']['origin'] == list(floor.bounds[:2])
for axis, feet in enumerate((227, 122)):
    assert abs(floor.bounds[axis+2] - floor.bounds[axis] - feet*.3048) < .001
residuals = []
for name, predicted, observed in plan['registration']['controls']:
    error = dist(predicted, observed)
    print(name, round(error, 2), 'm')
    assert error < 1.5
    if name != 'mouth':
        residuals.append(error)
rms = (sum(r*r for r in residuals)/len(residuals))**.5
assert abs(rms-plan['registration']['rms_check_m']) < .01
ramp = plan['ramp']
a, b = ramp['profile']
assert abs(b[0]-floor.bounds[0]-124.5*.3048) < .001
assert abs(b[1]-floor.bounds[1]) < .001
assert abs(a[1] + 75*.3048 - b[1]) < .001
assert abs((a[2]-b[2]) - ((300.46+300.1)/2-294.5)*.3048) < .001
assert a[0] == b[0] and a[1] < b[1] and a[2] > b[2]
assert abs((b[2]-a[2]) / (b[1]-a[1]) - ramp['grade']) < .0001
assert abs(ramp['width'] - 27*.3048) < .001
blocks = [box(*r) for r in plan['walls'] + plan['supports'] + list(plan['rooms'].values())]
cars = []
for bounds, heading in plan['stalls']:
    stall = box(*bounds)
    assert floor.covers(stall)
    width, length = bounds[2]-bounds[0], bounds[3]-bounds[1]
    if heading in (90, 270):
        width, length = length, width
    assert width >= 1.9 and length >= 4.8
    assert all(stall.intersection(o).area < .0001 for o in cars + blocks), bounds
    cars.append(stall)
print(len(cars), 'candidate stalls')
for bounds in plan['accessible']:
    stall = box(*bounds)
    assert floor.covers(stall) and all(stall.intersection(o).area < .0001 for o in cars + blocks)
    cars.append(stall)
strip = box(*plan['access_strip'])
assert all(strip.intersection(o).area < .0001 for o in cars + blocks)
assert strip.distance(box(*plan['rooms']['liftLobby'])) < .31
assert b[2] == plan['lower_height']

# Fillet successive perpendicular tangents. Test a full vehicle, not a point.

obstacles = prep(unary_union(blocks + cars))
body = box(-1.0, -.95, 3.8, .95)  # rear axle, as in car.py
radius = 5.2
west, east = plan['aisles'][0]
south = plan['aisles'][1][0][1]
xi, xo = ramp['inbound_x'], ramp['outbound_x']
assert xi < a[0] < xo
route = [(xi, a[1]), (xi, west[1]), west, (west[0], south),
         (east[0], south), east, (xo, east[1]), (xo, a[1])]


def sample(x, y, angle):
    car = translate(rotate(body, angle, origin=(0, 0), use_radians=True), x, y)
    assert not obstacles.intersects(car), (x, y, angle)


def straight(u, v):
    dx, dy = v[0]-u[0], v[1]-u[1]
    n = int(dist(u, v)*10)+1
    for i in range(n+1):
        sample(u[0]+dx*i/n, u[1]+dy*i/n, atan2(dy, dx))


start = route[0]
for u, v, w in zip(route, route[1:], route[2:]):
    h = atan2(v[1]-u[1], v[0]-u[0])
    k = atan2(w[1]-v[1], w[0]-v[0])
    sign = 1 if sin(k-h) > 0 else -1
    end = v[0]-radius*cos(h), v[1]-radius*sin(h)
    straight(start, end)
    cx, cy = end[0]+radius*cos(k), end[1]+radius*sin(k)
    for i in range(91):
        angle = h+sign*i*pi/180
        sample(cx+sign*radius*sin(angle), cy-sign*radius*cos(angle), angle)
    start = v[0]+radius*cos(k), v[1]+radius*sin(k)
straight(start, route[-1])
print('Lower loop swept in plan')
# Trace the centre of the shared access aisle to the lobby threshold.
path = LineString([(strip.centroid.x, strip.bounds[3]),
                   (strip.centroid.x, plan['rooms']['liftLobby'][3])])
walk = path.buffer(.75, cap_style=2)
assert all(walk.intersection(o).area < .0001 for o in blocks + cars)

# Vertical budget only. Do not infer a beam survey from surface heights.
# A-01a General Note 19 requires field verification throughout the garage.
target = plan['design_headroom']['metres']
assert abs(target - 7 * .3048) < 1e-9
assert ramp['clear_height'] is None, 'Review measured clearance separately'
x0, y0, x1, y1 = floor.bounds
xs, ys = np.meshgrid(np.linspace(x0, x1, ceil((x1-x0)*10)+1),
                     np.linspace(y0, y1, ceil((y1-y0)*10)+1))
depth = dt.ground(xs, ys) - plan['lower_height']
tight = np.unravel_index(depth.argmin(), depth.shape)
assert abs(ys[tight]-1494) < .001 and abs(xs[tight]+291.94) < .1
assert abs(dt.ground(-291.94, 1494)-plan['lower_height']-depth[tight]) < 1e-6
# Keep the original centimetre-rounded BR terrain tie for both comparisons.
br_depth = round(float(dt.ground(*b[:2])), 2) - b[2]
for label, height, expected in [('vehicle trial', 2.1, (.682, .292)),
                                ('design target', target, (.648, .258))]:
    margins = round(br_depth-height, 3), round(float(depth[tight])-height, 3)
    assert margins == expected, (label, margins)
    print(label, height, 'm, BR and minimum allowances (m)', margins)
print('First grid minimum', round(float(xs[tight]), 2), float(ys[tight]))
print('UNVERIFIED overhead clearance')


record = dt.REC['toa-12283']
mapped = record['origin']
anchor = record['game'][0]
assert abs(dist(mapped, anchor)-1.1743) < .001
data = json.loads(Path(__file__).with_name('out').joinpath('downtown.json').read_text())
nearby = [(p[0], shape) for p in data['placements']
          if -340 < p[1] < -290 and 1455 < p[2] < 1525
          for shape in dt.outline(*p[:4], p[5])]
head = plan['headhouse']
assert head['survey'] == mapped and head['game'] == anchor
assert abs(dt.ground(*a[:2])-a[2]) < .01
assert abs(dt.ground(*b[:2])+2.51) < .01
# Building records use local north. Downtown map coordinates increase south.
local = Polygon([(u, -v) for u, v in record['ring']])
assert translate(local, *mapped).equals(dt.BUILD['toa-12283'].poly)
for origin, expected_gap in ((mapped, 1.47), (anchor, .30)):
    footprint = translate(local, *origin)
    assert abs(footprint.area-record['area']) < .2
    gap = min(footprint.distance(s) for m, s in nearby if m == 'bollard_pipe')
    assert gap > 0 and round(gap, 2) == expected_gap, (origin, gap)
    print('Anchor', origin, 'west bollard gap', round(gap, 2))
    for side, sign in [('north', -1), ('south', 1)]:
        x = origin[0]+head['passage_offset']
        y = origin[1]+sign*3.5
        approach = LineString([(x, y), (x, y+sign*3)]).buffer(.75, cap_style=2)
        assert not approach.intersects(footprint)
        assert not any(approach.intersects(s) for _, s in nearby)
        print(side, 'landing', round(x, 2), y, 'clear of modeled props')

# Reserve the entire two-way opening and its straight apron, not only tyres.

half = ramp['width']/2
apron = box(a[0]-half, a[1]-5, a[0]+half, b[1])
conflicts = [(bay['x'], bay['y']) for bay in data['bays']
             if apron.intersects(bay_poly(bay))]
assert not conflicts, conflicts
fixtures = [m for m, shape in nearby if shape.intersects(apron)]
assert not fixtures, fixtures
print('Full ramp and 5 m apron clear of downtown solids and parking')
