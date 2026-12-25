# Putting the people into the game

**Use the simple rules as the default; the network is an option.** Both read the same 76 numbers and return the same three, so a switch
decides. Over 200 simulated minutes the network had nearly half the near misses (2.8 against 5.3 per person-hour), half the wall touches and
calmer turns, but bumps were not clearly fewer (0.26 against 0.39 per km, within the noise) and it left 8 people stuck for more than 8 seconds, the rules none.
Full table: `review/comparison.txt`.

**Known weak point: cars.** In 100 simulated minutes downtown with 96 people, moving cars touched people 108 times with the rules, 112 with the network and 71 with the
random walk (campus: 27, 38, 4). The new people cross streets on their way, which the random walk seldom does, but the counts are not set against the number of
crossings and the cause was not looked into. The cars and drivers are the simulator's own; watch this first with the game's traffic.

Read `port.py` next to this page: it is the whole body step in plain loops, made to be carried over to C# line by line.
`life.py` is the day and is mostly plain loops too. Where this page and the code differ, the code is right.

## Units and axes

Game map metres, x east, **y south**; seconds; m/s; radians, 0 = east, growing towards south. "Right of the walker" is heading + 90 degrees.
The town clock `now` is in minutes since midnight. Unity: map x -> world x, map y -> minus world z (or as the game already does it), heading -> yaw = 90 degrees + heading in degrees.

## Files in `out/` (1.1 MB)

| File | What |
|---|---|
| `ways-<area>.json` | `nodes` `[[x,y],..]`; `links` `[a, b, kind, half width, [x,y,x,y,..]]`, the last list being the bends between node a and node b; `cost` felt metres per metre for each kind |
| `places-<area>.json` | `columns` names the fields of `places`: type, x, y, node (index into the ways), facing (out of the door, or the way a bench looks), size (draw), building (record id or null). `types` has for each type `open` [from, to] in hours (past 24 is after midnight), `pull` at 0, 3, 6 .. 21 h, `stay` [min, max] minutes |
| `ground-<area>.bin` | `'GRN1'`, int32 width, int32 height, float32 x0, y0, step (0.5), all little-endian, then raw deflate of width x height bytes, row 0 north, column 0 west; cell = floor((x - x0) * 2), floor((y - y0) * 2). Low 3 bits: 0 open, 1 building, 2 street, 3 other asphalt, 4 sidewalk. Bit 3 (value 8): a real walk or path |
| `life.json` | `kinds`: pace [mean, spread], likes per place type, dislike of grass, stops per minute, far (m); `mix` of kinds (`umass` for umass-core); `group` of each place type; `again` minutes until a need is full; `rules`: the numbers of the simple rules |
| `mind.npz` | The network (only if it is used) |

Link kinds: 0 walk, 1 verge (beside a street without a sidewalk), 2 over a parking lot, 3 crossing, 4 to a door, 5 over grass.
No link passes through a building and only kind 3 enters a street. `<area>` is `downtown` or `umass-core`.

## At load

1. Read the files. For each link keep its points a, bends, b and its length.
2. Mark as wall: building cells, plus the cells of the game's own lamps, trees and benches.
3. Make two fields, the distance in metres from each cell centre to the nearest marked cell centre, at most 6: `Dw` for walls, `Ds` for street cells. A 13-step pass along the columns, then along the rows, on squared distances is enough (`reach` in `ground.py`).

Memory per area: 3.5 to 3.8 million cells; as 16-bit millimetres 14 to 15 MB for the two fields, plus 4 MB for the ground bytes. Load only the area the player is in.
One way of a person: at most 2,300 points of x, y, half width, kind (about 250 on average, 4 KB).

## Order of work

```
10 times a second:
  1. follow(): every walking body moves its place s along its way to the nearest point just ahead
  2. inputs(): the 76 numbers for every walking body, from the state of the last step
  3. rules() or network(): acceleration, turn, stand
  4. step(): all bodies move at once; then walls; then pairs nearer than 0.36 m are pushed half way apart each
  5. friends waiting inside a door step out if it is free
  6. cars move;  7. arrivals
once a second, after the tenth step:  8. the day (below);  9. bodies are handed out and taken back
every frame: draw between the last two steps (0.1 s behind, always smooth); walk cycle from the drawn speed
```

Work: rules are a few hundred operations per person. The network is 3.3 million multiplications a pass, 33 million a second. No garbage is needed: all arrays have 96 fixed rows.

## State of a body

x, y, heading, speed, s (metres along its way), pace, habit (0.45 + 0.55 x rnd(key, 80), how far right it keeps), member (0, 1, 2) and size of its party,
party id, pause (seconds left standing on purpose), aside (seconds left keeping to the edge), stuck, last_acc, last_turn, and `walking` or seated.

- `pause` and `aside` count down by 0.1 after the inputs are made.
- `stuck` grows by 0.1 per step while speed < 0.25 with no pause and not (within 2.6 m of a crossing with a car whose gap is below 5 s); else it falls by 0.3, not below 0.

## The step

```
if stand:  a = -min(v / 0.1, 3.5)               # also tell cars and play the waiting pose
else:      a = clamp(acceleration, -3.5, 1.8)
v = clamp(v + a * 0.1, 0, 3.6)
limit = 1.1 + 1.7 / max(v, 0.45);  if v < 0.05: limit = min(limit, 1.5)
w = clamp(turn, -limit, limit)
heading += w * 0.1;  x += v * cos(heading) * 0.1;  y += v * sin(heading) * 0.1
d = Dw(x, y, between cell centres) - 0.25;  if d < 0.18: push out along the slope of Dw by min(0.18 - d, 0.15)
last_acc = a;  last_turn = w
```

**Arrival**: less than 2.4 m of way left and (nearer than 1.05 m to its end, or less than 0.9 m left and nearer than 1.8 m).
At a bench or bus stop the body stays in sight and turns to `facing`; on a bench, member j sits (j - (size - 1) / 2) x 0.65 m along it. Anywhere else it disappears inside. The party has arrived when its last member has.

**Cars**: use the game's own. A driver should brake for a person on the street in or walking into its lane, and stop about 3 m before them.
In the simulator 60 % of drivers also stop for someone who stands waiting within 1.6 m of the kerb. A car needs x, y, heading and speed.

## Random numbers

`rnd(k1, k2, ..)` is a hash, so there is no state to save and the same seed gives the same day. All in unsigned 32 bits:

```
x = 2166136261;  for each k: x = (x ^ k) * 16777619;  x ^= x >> 15
x *= 2246822519;  x ^= x >> 13;  x *= 3266489917;  mix = x ^ (x >> 16);  rnd = mix / 4294967296
```

A party's `key` is mix(seed, party id).

## The day (once a second, all 2,400 parties; no body needed)

```
now += 1/60
walking without a body:  s += pace * 0.96;  at the end: arrive
walking with a body:     s = the s of its first member still outside
    not pausing and rnd(key, floor(now*60), 70) < 0.05/60:              turn(): a new goal, new way from the next node ahead
    else last pause over a minute ago and
         rnd(key, floor(now*60), 71) < stops per minute / 60 and calm(): pause 3 + 11 * rnd(key, floor(now*60), 72)^2 seconds
inside or seated and now >= until:  leave()
two parties with bodies within 3.2 m, both calm(), no joggers, no chat in the last 4 minutes,
    rnd(key a, key b, 90) < 0.05:                                       both pause 10 + 35 * rnd(key a, key b, 91) seconds
```

- **calm**: not within 5 m before a crossing, not on one or at a door, more than 3 m from the start and 6 m from the end, half width above 0.75 m.
- **pick (next place)**: weight = likes(kind, type) x clamp((now - last visit to the type's group) / again, 0.08, 1.6) x pull(type, hour, straight between the 3-hour values; 0 when closed) x sqrt(size + 20) x exp(-distance / far); x 0.04 if among the last 7 places; x 6 for the own home, x 8 for a worker's own work; 0 within 35 m and for a bench somebody else holds. Draw with rnd(key, trip, 31).
- **stay**: min + (max - min) x rnd(key, trip, 40)^2 minutes; students stay in a hall until about ten to the hour.
- **leave**: pick a place. 22 % (rnd(key, trip, 66)) first go to a bench, cafe, shop or stop near the middle, then on. Joggers go through two far points, dog walkers through one, before the goal.
- **way**: A* over link length x cost x (1 + 0.45 x rnd(key, trip, 50, link)); + 7 per crossing; cost of grass from `life.json`; links of the last trip x 1.7; not straight back over the last link. The straight distance is the estimate. This is why the same way almost never comes twice: in a 14-hour day of 300 parties, one party per area did it once.
- **smooth**: points every metre; cut loops (jump from i to the furthest j up to i + 12 whose straight distance is below 0.62 x (j - i), never over a crossing); round corners six times with (before + 2 x self + after) / 4, but not on or next to crossings nor at the ends; half width at most 2.6, the least of the neighbours, averaged eight times; points every metre again. See `Town.route`, `Town.smooth`.

`Life.__init__` sets up the parties (kind, size, pace, home, work, first place, and 32 % already on the way). It takes 0.6 s in Python.

**Bodies**: at most 96. At the start the parties nearest the player get one. Later only those who come out of a door, or walk in from 90 to 115 m away;
nobody else may be within 1.7 m of the spot. Take a body back beyond 127 m. Friends step out one after another, when 0.95 m are free and no stranger is within 1.7 m.
A party without a body goes on living and is where it should be when the player comes back.

## The 76 inputs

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

All inputs are clipped to -3..3.

- **Lane**: `lane` in `port.py`. People keep right by up to 0.95 m, spread out on wide paths; friends walk side by side 0.78 m apart where there is room, else in a row.
- **Gap**: the time a car needs to the line this body crosses, minus the time this body needs to that spot. A car conflicts when the gap is above -1.3 s and it arrives within 14 s. A car that has stopped does not count.
- **Ring**: seven steps along the ray through `min(Dw, Ds) - 0.25`, capped at 5 m; see `inputs` in `port.py`.

- **Wish**: pace; for friends x clamp(1 + 0.45 x (mean s of the party - own s), 0.45, 1.28), counting 0.95 m per member where they walk in a row; x clamp(0.45 + way left / 3, 0.4, 1); 0 while pausing (half pace for the first moments, to get to the edge).
- Seated people and people inside a pause are seen by others like anyone else.

## The simple rules (default)

`rules()` in `port.py`, 30 lines, with the numbers from `life.json`. In words: turn to the near point; for each of the six, find the closest approach within 3.3 s,
and if it is under 0.74 m (friends 0.52 m) bend away, to the right when it is head-on; ease off; keep a distance behind slower people; bend away from walls; stand at the kerb while a car is too close.

## The network (option)

Input `(1, 76, 1, 96)`, output `(1, 3, 1, 96)`: acceleration / 3, turn / 3, and stand if above 0. Four 1x1 convolutions with ReLU between them, none after the last:
76 -> 128 -> 128 -> 64 -> 3, 34,819 weights. In `mind.npz` (a zip of .npy files): `w0`..`w3` (in x out), `b0`..`b3`, `sizes`, `input_names` (order), `input_scale`,
`input_is_one_minus` (these are 1 - value / scale), `output_names`, `output_scale`, `step_seconds`, `test_in` (20, 76, 1, 96), `test_out` (20, 3, 1, 96).
For a Core ML or MPSGraph convolution, transpose each `w` to (out, in, 1, 1). Zero the inputs of columns without a walking body and ignore their outputs.
It holds in 16-bit floats: largest output difference 0.009, and similar results in one 3-minute closed-loop run per area. Not tried on a Neural Engine or in C#.

## Checking the port

1. `test/port-case.json` is one tick downtown. `bodies` (96), `cars`, `ways` (for the bodies that matter) and `posts` (cells to mark as wall) are the state before it. For the 14 bodies in `expect`: `s` after follow, the 76 `inputs`, `rules` [acceleration, turn, stand], `network` (the same three, already x 3), and `after` [x, y, heading, speed] after a step with the network's answer. `fields` has values of `Dw` and `Ds` at 14 points.
2. `hash` has five calls of mix and rnd. `life` has the first 40 parties of seed 7 at 11.8 h: kind, size, pace, key, home, work, place, state (0 inside, 1 walking, 2 seated), until, and for walkers the goal, the links of the way, its length in points and its middle point.
3. For the network alone: the 20 pairs in `mind.npz`.

`python3 port.py` passes 1 with differences below 0.0001. In C# with 32-bit floats expect below 0.005. If only `inputs` differ, the column number tells what is wrong.

## Invented

Opening hours, pull, stay times and sizes of all places; what a building is used for where the record does not say; which side the doors are on where the record has no front,
and all exact door spots; shop and cafe doors along the downtown fronts; bus stops, benches and parked cars; all crossings (placed at junctions and where walks meet the road);
the verge ways beside streets without a sidewalk; the lamps and trees used in the simulator; the mix of people, their pace and habits; the car traffic; and the random walk, a copy
written from the brief because the game's own code is not here.
