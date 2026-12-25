# Putting the people into the game

Everything the game needs is in `out/`. The Python files are the exact reference: where this page and the code differ, the code is right.
`sim.py` holds the body side (`wishes`, `step`), `life.py` the day, `net.py` the network.

Coordinates are game map metres: x east, **y south**. Angles are radians, 0 = east, growing towards south, so "right of the walker" is +90 degrees.

## Files

| File | What |
|---|---|
| `ways-<area>.json` | `nodes` `[[x,y],..]`; `links` `[a, b, kind, half width, [x,y,x,y,..]]`, the last list being the bends between node a and node b; `kinds` names the kinds; `cost` felt metres per metre for each kind |
| `places-<area>.json` | `columns` names the fields of `places`: type, x, y, node (index into the ways), facing (out of the door, or the way a bench looks), size (draw), building (record id or null). `types` has for each type `open` [from, to] in hours (past 24 is after midnight), `pull` at 0, 3, 6 .. 21 h, `stay` [min, max] minutes |
| `ground-<area>.bin` | `'GRN1'`, int32 width, int32 height, float32 x0, y0, step (0.5), then raw deflate of width x height bytes, row 0 north. Low 3 bits: 0 open, 1 building, 2 street, 3 other asphalt, 4 sidewalk. Bit 3 (value 8): a real walk or path |
| `mind.npz` | The network, see below |

Link kinds: 0 walk, 1 verge (beside a street without a sidewalk), 2 over a parking lot, 3 crossing, 4 to a door, 5 over grass.
No link passes through a building and only kind 3 enters a street.

At load, build two distance fields from the ground file, both in metres and capped at 6: `Dw` to the nearest wall cell (buildings, plus the
game's own lamps, trees and benches: mark their cells as wall) and `Ds` to the nearest street cell. `ground.reach` shows a cheap way.

## The day (once a second, all people, also those without a body)

```
minute += 1/60
for each party (1 to 3 people):
  walking, no body:   s += pace * 0.96;  at the end: arrive
  walking, with body: s = progress of its first body;  now and then: change their mind (a new way from the next node),
                      stop for 3-14 s, or stop with someone they know who passes within 3.2 m (10-45 s)
  inside or seated:   when its time is over: choose the next place, find the way, set out
```

- **Next place**: weight = likes(kind, type) x need x pull(type, hour) x sqrt(size + 20) x exp(-distance / far) x 0.04 if among the last 7. Need rises from 0.08 to 1.6 as time passes since the last visit to that group of places. Draw one by weight. A fifth of the trips get a stop near the middle of the way. Joggers and dog walkers go round through far points.
- **Way**: A* over link length x cost x (1 + 0.45 x random per person, trip and link) + 7 for a crossing; links of the last trip count 1.7 times. This is why nobody walks the same way twice. Then cut small loops, round the corners (not on crossings), and resample to one metre: `Town.route`, `Town.smooth`.
- **Random numbers**: `rnd(seed, person, trip, purpose)` is a small integer hash. Same seed, same day; there is no state to save.
- **Bodies**: at most 96. Give a body to parties that come out of a door, or that walk in from more than 90 m away; never let one appear in view. Take it back beyond 127 m. Friends step out of a door one after another, when 0.95 m are free and no stranger is within 1.7 m; the same 1.7 m go for anyone coming out.
- Bus stops and benches keep their people in sight (`facing` gives the seat's direction); all other places take them in.

## The step (10 times a second, all bodies at once)

```
I = wishes()                       # 96 columns of 76 numbers, zero where there is no moving body
O = network(I)                     # one pass; O[0] acceleration/3, O[1] turn/3, O[2] yield
if O[2] > 0:  a = -min(v / 0.1, 3.5)            # stand and wait; tell cars, play the waiting pose
else:         a = clamp(3 * O[0], -3.5, 1.8)
v = clamp(v + a * 0.1, 0, 3.6)
limit = 1.1 + 1.7 / max(v, 0.45);  if v < 0.05: limit = 1.5
w = clamp(3 * O[1], -limit, limit)
heading += w * 0.1;  x += v * cos(heading) * 0.1;  y += v * sin(heading) * 0.1
if edge distance to a wall < 0.18: push out along the slope of Dw, at most 0.15
if two people are nearer than 0.36: push each half way apart
remember a and w (inputs last_acc and last_turn)
```

Draw between the last two steps, so the picture is 0.1 s behind and always smooth. Take the walk cycle from the drawn speed.

## The network

Input `(1, 76, 1, 96)`, output `(1, 3, 1, 96)`. Four 1x1 convolutions with ReLU between them, none after the last:
76 -> 128 -> 128 -> 64 -> 3, 34,819 weights. In `mind.npz`: `w0`..`w3` (in x out), `b0`..`b3`, `sizes`, `input_names` (order),
`input_scale` (what a metre, m/s or radian is divided by), `input_is_one_minus` (these are 1 - value / scale), `output_names`, `output_scale`, `step_seconds`, and `test_in` (20, 76, 1, 96), `test_out` (20, 3, 1, 96).
For a Core ML or MPSGraph convolution, transpose each `w` to (out, in, 1, 1). Inputs are clipped to -3..3.

Column order of the inputs. "Forward" and "right" are in the frame of the body's own heading.

| Channels | Meaning | Divide by |
|---|---|---|
| 0 mask | 1 for a walking body; seated, waiting-at-a-stop and empty columns are all zero | 1 |
| 1-2 near | point on the own way 1.5 m + 0.8 s x speed ahead, moved to the own lane: forward, right | 3 |
| 3-4 far | the same 5 m + 1.5 s x speed ahead | 8 |
| 5 speed, 6 wish | speed now; wished speed (0 while stopping on purpose) | 2 |
| 7 lane | metres right of the own lane, clipped to 3 m | 2 |
| 8 half | half width of the way, at most 4 | 4 |
| 9-10 | last acceleration, last turn | 3 |
| 11 kerb | 1 - metres to the next crossing / 6, not below 0 | - |
| 12 crossing | 1 while on a crossing | - |
| 13 cross_left | metres of crossing left, at most 14 | 14 |
| 14 end | 1 - metres to the end of the way / 6, not below 0 | - |
| 15 patience | seconds stuck without a reason / 4, at most 1 | - |
| 16-27 ring | 1 - free metres / 5 at 0, 18, -18, 40, -40, 65, -65, 95, -95, 130, -130, 180 degrees (plus = right). A street counts as a wall unless crossing | - |
| 28-63 | nearest six people (those behind count 1.7 times as far), each: forward / 4, right / 4, relative speed forward / 2, right / 2, 1 - distance / 4, 1 if a friend. Zero beyond 8 m | |
| 64-75 | two cars, the most pressing first, each: forward / 20, right / 20, speed forward / 10, right / 10, gap / 6, 1 if it conflicts. Zero beyond 45 m | |

- **Lane**: `Sim.lane`. People keep right by up to 0.95 m, spread out on wide paths; friends walk side by side 0.78 m apart where there is room, else in a row.
- **Gap**: the time a car needs to the line this body crosses, minus the time this body needs to that spot. A car conflicts when the gap is above -1.3 s and it arrives within 14 s. A car that has stopped does not count.
- **Ring**: seven steps along the ray through `min(Dw, Ds) - 0.25`; see `Yard.rays`.

The network keeps working in 16-bit floats (`Net.half`; checked in closed loop by `check.py`).

## If the network is not wanted

`rules()` in `sim.py` reads the same numbers and returns the same three outputs. Everything else stays as it is, so the game can switch
between the two at any time, also as a fall-back on a machine without a Neural Engine.
