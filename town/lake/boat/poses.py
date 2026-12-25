"""Places the skiff in poses taken out of the simulation, for a picture: python3 poses.py EYE_X EYE_Y HEADING OUT.json, then view.py ... --boats OUT.json"""
import json, sys
from trials import *
ex, ey, h = map(float, sys.argv[1:4]); a = math.radians(h); P = []
def show(b, right, ahead, turn): P.append([ex + math.sin(a) * ahead + math.cos(a) * right, ey - math.cos(a) * ahead + math.sin(a) * right, b.p[2], (h + turn) % 360, b.trim(), b.heel()]); print(sys._getframe().f_lineno, right, ahead, [round(v, 2) for v in P[-1][2:]])
c = Input(); c.gear = 1; c.throttle = 1.; b = boat(); run(b, c, 2.6); show(b, -8.5, 15, 90)                                            # starting: bow high
run(b, c, 12); c.steer = 20; run(b, c, 3); show(b, 6, 30, 70)                                                                          # in a bend: leans into it
c = Input(); c.running = False; b = boat(('paddler',)); b.people[0].to = (.6, -.75, .003); run(b, c, 15); show(b, .5, 11.5, 165)          # someone stands at the side
b = boat(('motor', 'rower')); b.water = .7; run(b, c, 40); show(b, 6.2, 12.5, 60)                                                         # full of water
b = boat(()); b.people = [Person(80, (0, y, .36)) for y in (-1.4, -.6, .2, .8)]; [setattr(p, 'to', (.6, p.at[1], .5)) for p in b.people]; run(b, c, 45); show(b, -2.8, 20, 100)   # turned over
json.dump(P, open(sys.argv[4], 'w'))
