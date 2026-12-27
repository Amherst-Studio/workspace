"""Check the plan independently of the downtown placement score."""
import json
from math import dist
from pathlib import Path

from shapely.geometry import box

plan = json.loads(Path(__file__).with_name('boltwood.json').read_text())
floor = box(*plan['bounds'])
assert dist(floor.bounds[2:], floor.bounds[:2]) > 70
for axis, feet in enumerate((227, 122)):
    assert abs(floor.bounds[axis+2] - floor.bounds[axis] - feet*.3048) < .001
for name, predicted, observed in plan['registration']['controls']:
    error = dist(predicted, observed)
    print(name, round(error, 2), 'm')
    assert error < 1.5
ramp = plan['ramp']
a, b = ramp['profile']
assert a[0] == b[0] and a[1] < b[1] and a[2] > b[2]
assert abs((b[2]-a[2]) / (b[1]-a[1]) - ramp['grade']) < .0001
assert abs(ramp['width'] - 27*.3048) < .001
blocks = [box(*r) for r in plan['walls'] + plan['supports'] + list(plan['rooms'].values())]
cars = []
for bounds, heading in plan['stalls']:
    stall = box(*bounds)
    assert floor.covers(stall)
    assert all(stall.intersection(o).area < .0001 for o in cars + blocks), bounds
    cars.append(stall)
print(len(cars), 'candidate stalls')
