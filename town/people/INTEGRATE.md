# Putting the people into the game

**Use the simple rules as the default; the network is an option.** Both read the same 76 numbers and return the same three, so a switch
decides. Over 200 simulated minutes the network had nearly half the near misses (3.2 against 5.6 per person-hour), half the wall touches and
calmer turns, but bumps were not clearly fewer (0.34 against 0.49 per km, within the noise) and it left 8 people stuck for more than 8 seconds, the rules none.
Full table: `review/comparison.txt`.

**Cars.** Tried with a copy of the game's drivers of today (`csharp/Test/DriversToday.cs`), 60 unseen scenes of 10 minutes per area, 96 people, the simple rules:

| | as first delivered | now |
|---|---|---|
| touches of a moving car per 1,000 crossings, downtown / campus | 5.8 / 5.1 | 0.4 / 0.4 |
| the same per person-hour | 0.19 / 0.12 | 0.01 / 0.01 |
| people who walked through a standing car | 2,111 / 600 | 6 / 15 |
| standing at the kerb for a car, s per person-hour | 8 / 14 | 64 / 98 |
| standing in the street for a car, s per person-hour | 3 / 7 | 24 / 48 |
| wait at a kerb, median and worst, s | 1.0, 24 / 1.9, 109 | 2.2, 429 / 5.3, 467 |
| speed of the people, m/s | 1.11 / 1.23 | 1.08 / 1.18 |

The long waits are the price, and the worst ones happen where cars jam on a crossing: see "What the drivers must do". Full output: `review/cars.txt`.

**The C# is ready: `csharp/People13Core.cs`**, next section. The rest of this page says what it does. `port.py` is the same body step in plain Python loops and `life.py` the day.
Where this page and the code differ, the code is right.

## The C# core

One file, C# 9, .NET Standard 2.1, namespace `Amherst`, only `internal` types, no Unity type, no LINQ, nothing static but constants and pure functions. It reads the three binary files, not the JSON.

```csharp
// on a background thread, once per area (0.4 s on the test machine; Read and Fields touch nothing shared)
Habits13 habits = Habits13.Read(streamOf("people-life.bin"));
Area13 area = Area13.Read(streamOf("people-downtown.bin"), habits);
area.Fields(lampsTreesBenches, count);                   // x, y, x, y ... in map metres
var people = new People13Core(area, habits, seed, hour);  // 2,400 parties, the first ways are planned here

// ten times a second
people.focusX = playerX;  people.focusY = playerY;       // a jump of more than 60 m hands the bodies out anew
people.world.Car(slot, x, y, heading, speed, intent);    // slot 0..63; NoCar(slot) when it is gone
people.Step(townClockMinutes);                           // no argument: the clock runs at real speed

// every frame
people.Plan(60);                                         // looks for ways, at most 60 junctions, 0.3 ms at worst
for (int i = 0; i < World13.People; i++) {
    Mover13 a = people.world.before[i], b = people.world.now[i];   // draw between the two
    if (b.here) Draw(b.id, a, b, people.Pose(i), people.KindOf(i));  // Walk, Jog, Wait, Chat, Sit, Phone
}
```

- **Who is it**: `world.now[i].id` is party x 4 + member and stays with the person; `party[bodyOf[i]]` has kind, key (for looks), size. A slot is reused, so tie a figure to the id, not to the slot.
- **One world**: people are 0..95 and cars 96..159 of the same `Mover13`: x, y, heading, speed, length, width, id, role, intent, here. People write their intent (Go, Wait, StepOut, Cross, Stop). Cars may write theirs: **a car with `Yield` is trusted**, people walk in front of it without waiting for it to stand.
- **Room for the drivers**: cars are plain records in the same arrays, so a driver step can run right after `Step` on the same `World13`, reading `now` and writing the car half. The people never write that half.
- **Clock**: the town clock decides opening hours and stays; pauses, chats and walking run in real seconds. After a jump of the clock by more than some minutes call `Start()` (0.1 to 0.3 s, may run in the background while no step runs).
- **Planning** in slices never changes what happens: ten minutes are the same to the last bit with small slices, large ones or none. What is not finished within the second is finished at the start of the next. Not on another thread while `Step` runs.
- **Extra walls** must be known when `Fields` runs. For a new wall make the fields again in the background on a second `Area13` and start a new core.
- **Memory**, measured: 11 to 12 MB for one area, 9 MB for the people and their ways (a pool of 6,000 pieces of 64 m). If the pool is ever empty the party goes inside for two minutes, a body with it; `lost` counts this (0 in the tests). Nothing is asked for after the constructor: 0 bytes in the test.

Time on one core of the cloud machine (.NET 8, not Unity's Mono or IL2CPP, not an M1), 96 people and 52 cars:

| | simple rules | network |
|---|---|---|
| one step | 0.11 to 0.16 ms | 1.1 to 1.6 ms |
| the step with the once-a-second work | 0.24 to 0.34 ms | 1.3 to 1.8 ms |
| 99 % / 99.9 % of steps with planning under | 0.6 / 1.5 ms | 2.4 / 3.8 ms |

So the rules keep to 1 ms in all but a few steps in a thousand; **the network does not**, in plain loops on one thread.

`dotnet run -c Release --project town/people/csharp/Test` checks it all in about a minute: the recorded case, the hash, the 40 parties, the slices, ten minutes per area with the measures of `check.py`, time and memory.
`-- 4` takes four scenes each. `-- cars 3000 60 rules now` makes the table of touches; `before` gives the people as first delivered, `network` the network, `-jam` leaves cars that hold each other for good, `-w seed tick x y` prints what happened around a spot.
`dotnet build town/people/csharp/Core` compiles the file alone as C# 9 for .NET Standard 2.1 with warnings as errors.

### The binary files

Made by `python3 binary.py`. Little-endian; int and float have 4 bytes, double 8. Version 1; the reader refuses any other.

`people-<area>.bin`
```
'P13A'  int version  int width, height  float x0, y0  int n, then n bytes: raw deflate of width x height ground bytes (as ground-<area>.bin)
6 double                               felt metres per metre for each link kind
int nodes    each: int x, y            centimetres
int links    each: int a, b  byte kind  float half width  int bends, each int x, y (centimetres)
for each place type of people-life.bin, in its order:  2 double open, close  8 double pull  2 double stay min, max
int places   each: byte type  int x, y (centimetres)  int node  double facing, size
int mix      each: byte kind  double share      (the order matters: the draw goes through it from the first)
```
`people-life.bin`
```
'P13L'  int version  int groups, each double minutes until a need is full
int types    each: name  byte group                                name = byte length, then ASCII
int kinds    each: name  double pace, spread, grass, stops per minute, far, then a double (likes) for each type
int 12, 12 float: need look bend creep gapk tau gain wall wallk slow right brake            the simple rules
int 4,  4 float: late early line kerb                                                       look()
int sizes, each int;  then for each layer: float weights (in x out), float bias (out)       the network
```

## Units and axes

Game map metres, x east, **y south**; seconds; m/s; radians, 0 = east, growing towards south. "Right of the walker" is heading + 90 degrees.
The town clock `now` is in minutes since midnight. Unity: map x -> world x, map y -> minus world z (or as the game already does it), heading -> yaw = 90 degrees + heading in degrees.

## Files in `out/` (1.8 MB)

| File | What |
|---|---|
| `ways-<area>.json` | `nodes` `[[x,y],..]`; `links` `[a, b, kind, half width, [x,y,x,y,..]]`, the last list being the bends between node a and node b; `cost` felt metres per metre for each kind |
| `places-<area>.json` | `columns` names the fields of `places`: type, x, y, node (index into the ways), facing (out of the door, or the way a bench looks), size (draw), building (record id or null). `types` has for each type `open` [from, to] in hours (past 24 is after midnight), `pull` at 0, 3, 6 .. 21 h, `stay` [min, max] minutes |
| `ground-<area>.bin` | `'GRN1'`, int32 width, int32 height, float32 x0, y0, step (0.5), all little-endian, then raw deflate of width x height bytes, row 0 north, column 0 west; cell = floor((x - x0) * 2), floor((y - y0) * 2). Low 3 bits: 0 open, 1 building, 2 street, 3 other asphalt, 4 sidewalk. Bit 3 (value 8): a real walk or path |
| `life.json` | `kinds`: pace [mean, spread], likes per place type, dislike of grass, stops per minute, far (m); `mix` of kinds (`umass` for umass-core); `group` of each place type; `again` minutes until a need is full; `rules`: the numbers of the simple rules; `look`: those of looking for cars |
| `mind.npz` | The network (only if it is used) |
| `people-*.bin` | The same data for the C# core, see above |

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
party id, pause (seconds left standing on purpose), aside (seconds left keeping to the edge), stuck, round (metres aside to pass a standing car), room (metres to that car), last_acc, last_turn, and `walking` or seated.

- `pause` and `aside` count down by 0.1 after the inputs are made.
- `stuck` grows by 0.1 per step while speed < 0.25 with no pause and not waiting for a car (halt, or within 2.6 m of a crossing with a car whose gap is below 5 s); else it falls by 0.3, not below 0.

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
on or within 2 m of a crossing: push out of any car slower than 0.3 m/s (its body and 0.2 m), at most 0.15 m, by the nearer side
```

**Arrival**: less than 2.4 m of way left and (nearer than 1.05 m to its end, or less than 0.9 m left and nearer than 1.8 m).
At a bench or bus stop the body stays in sight and turns to `facing`; on a bench, member j sits (j - (size - 1) / 2) x 0.65 m along it. Anywhere else it disappears inside. The party has arrived when its last member has.

## Looking for cars

`halt` in `inputs` of `port.py`, `See` in the C#. It decides alone whether a person stands because of a car; the rules and the network only add to it.
For a person on a crossing or within 9 m of one, for every car:

- **The line** is the one the person really walks: parallel to the crossing, through the place they stand (at the kerb: through their lane). u = metres of the car to the line, m - me = metres of the person to the car's lane.
- The person is in the way from `tin` = (m - me - 1.2) / pace to `tout` = (m - me + 1.2) / pace. The car reaches the line in (u - 2.2) / speed and has passed after (u + 2.6) / speed. A car slower than 0.6 m/s that has not reached the line does not count, nor one with the intent Yield.
- **Danger** if the car comes before `tout` + 0.5 s and is not past before `tin` - 0.5 s. Then the person stands at the kerb (1.2 m before it) or before that lane (0.35 m before the strip, both plus speed^2 / 7).
- Someone already in the strip walks on and does not stop there, unless they stand beside the car's body.
- **A car that stands across the line** (slower than 0.3 m/s): lines within 3.1 m of its middle are shut. The person takes the nearest open line, at most 5.5 m off, steps aside first, keeping 1.75 m from the car, and then walks on; `round` holds this.
- A crossing that bends (two streets at a corner) is cut into straight pieces.

Why: the people of the first delivery looked once, at the kerb, and asked for 0.36 s between them and a car until they *enter* its lane, though they need 2 s to leave it. After that they never looked again. With the game's drivers **268 of 269 touches were a person walking into a car on a crossing, nearly always into its side, and three quarters of these cars did less than 2 m/s**: typically the driver had stopped for somebody, with the car across the crossing, and just drove on. In all but one the person had the last chance.

## What the drivers must do

Tried in the Python simulator with its own simple cars (`care` in `sim.py`; `python3 cars.py 3000 10 rules people` and `... both`), the people of now, 20 scenes:
drivers without these rules 56 touches in 8,198 crossings, with them **0 in 8,218**. Standing at the kerb fell downtown (49 to 21 s per person-hour) and rose on campus (75 to 108 s).
Rules 5 and 8 were not part of that trial. Distances are from the middle of a car 4.5 m long.

1. **Never stand on a crossing.** Today a driver stops at once when a person is less than 7 m ahead, often with the car across the crossing; people must then walk round it. Drive onto a crossing only if the car ahead is at least 7.5 m past its middle or faster than 3 m/s.
2. **Waiting line**: 4.2 m before the middle of the crossing, so the bumper stands about 2 m before the middle. Stop there also when the person is on the far part of it, not beside the first of several people.
3. **Look at the kerb, not only at the road.** Today people count only on the street and within 2.4 m of the car's path. Count also people on the street within 7 m of the path who walk towards it, and people who wait within 1.6 m of the kerb (intent Wait). In the trial 60 % of the drivers stopped for the waiting ones; the law asks for more, see `TRAFFIC.md`.
4. **Brake early**: stop for somebody who waits if they are farther than speed^2 / 5 + 3 m (27 m at 11 m/s, 13 m at 7 m/s), else drive on; for somebody walking towards the path if farther than speed^2 / 9 + 3.5 m. Begin when 2.2 m/s^2 would do; in need up to 7.5.
5. **Say so**: set the intent Yield as soon as you brake for somebody. People then walk at once instead of waiting until the car stands.
6. **Drive on** only when nobody ahead of the middle of the car is within 2.1 m of its path, or within 7 m and walking towards it. Most of today's touches are a car driving off beside a person.
7. **Turning**: at most 4 m/s into the new street, and only when nobody is on its first 11 m.
8. **Do not lock up.** In the code of today a car takes a junction after 9 s of waiting even if another holds it. Two such cars can meet in the middle and hold each other for good; the queues then fill the crossings. One must go back or be taken away.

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
| 1-2 near | point on the own way 1.5 m + 0.8 s x speed ahead, moved to the own lane (and `round`); while more than 0.5 m beside that line: the point next to the body on it: forward, right | 3 |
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
and if it is under 0.74 m (friends 0.52 m) bend away, to the right when it is head-on; ease off; keep a distance behind slower people; bend away from walls; stand when `halt` says so.

## The network (option)

Input `(1, 76, 1, 96)`, output `(1, 3, 1, 96)`: acceleration / 3, turn / 3, and stand if above 0. Four 1x1 convolutions with ReLU between them, none after the last:
76 -> 128 -> 128 -> 64 -> 3, 34,819 weights. In `mind.npz` (a zip of .npy files): `w0`..`w3` (in x out), `b0`..`b3`, `sizes`, `input_names` (order), `input_scale`,
`input_is_one_minus` (these are 1 - value / scale), `output_names`, `output_scale`, `step_seconds`, `test_in` (20, 76, 1, 96), `test_out` (20, 3, 1, 96).
For a Core ML or MPSGraph convolution, transpose each `w` to (out, in, 1, 1). Zero the inputs of columns without a walking body and ignore their outputs.
It holds in 16-bit floats: largest output difference 0.009, and similar results in one 3-minute closed-loop run per area. Not tried on a Neural Engine.

## Checking the port

1. `test/port-case.json` is one tick downtown. `bodies` (96), `cars`, `ways` (for the bodies that matter) and `posts` (cells to mark as wall) are the state before it. For the bodies in `expect`: `s` after follow, `round` after the inputs, the 76 `inputs`, `rules` [acceleration, turn, stand], `network` (the same three, already x 3, with halt), and `after` [x, y, heading, speed] after a step with the network's answer. `fields` has values of `Dw` and `Ds` at 14 points.
2. `hash` has five calls of mix and rnd. `life` has the first 40 parties of seed 7 at 11.8 h: kind, size, pace, key, home, work, place, state (0 inside, 1 walking, 2 seated), until, and for walkers the goal, the links of the way, its length in points and its middle point.
3. For the network alone: the 20 pairs in `mind.npz`.

`python3 port.py` passes 1 with differences below 0.0001. The C# core does it in 32-bit floats with differences below 0.0002. If only `inputs` differ, the column number tells what is wrong.

## Invented

Opening hours, pull, stay times and sizes of all places; what a building is used for where the record does not say; which side the doors are on where the record has no front,
and all exact door spots; shop and cafe doors along the downtown fronts; bus stops, benches and parked cars; all crossings (placed at junctions and where walks meet the road);
the verge ways beside streets without a sidewalk; the lamps and trees used in the simulator; the mix of people, their pace and habits; the car traffic; and the random walk, a copy
written from the brief because the game's own code is not here.

In `csharp/Test/DriversToday.cs` the routes, curves, giving way and the step of a car are the game's own code, word for word from `reference/`. What that code calls but the reference does not show is **rebuilt from the brief**:
signals (64 s round, 26 s green, two axes) and stop signs, the side offset of the lane, the distance kept to the car ahead, the speed in bends, the weights of the road classes, the size of a car, where cars appear (52 of them within 260 m, new ones from 140 m),
and that a car which has stood for 20 s without a signal or a person as the reason is taken away. Without that last rule more than half of the cars stand after a few minutes; the touches fall just the same (`review/cars.txt`, last part).
