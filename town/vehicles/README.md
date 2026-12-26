# Vehicle models, wave 1

Nineteen vehicles, each made by one script in `models/`, written to `out/<name>.npz`. The brief is `VEHICLES.md`. Everything is generated: no downloads, no maker's shapes, names or logos.

```
town/geo/run.sh py ../vehicles/build.py [name ...]        # build, write out/, out/index.json and the "shape" block of specs.json, check
town/geo/run.sh py ../vehicles/check.py [name ...]        # check only
town/geo/run.sh blender ../vehicles/render.py van --color 1 --age 3 --lod 0 --turn door_fl=60,back_l=100 --views front,back,side,seat
```

Pictures of all: `town/review/vehicles/<name>.jpg` (front, back, side, seat, beside a person of 1.8 m).

## The nineteen
Width includes mirrors or bars. The last column gives usual figures for the kind, from general knowledge; it cites no source and should be checked before anyone quotes it. The scooter is about 2 cm longer than its range, the dirt bike 3 cm longer and 2 cm wider, the wagon as tall as the low end; the check allows for this.

| Vehicle | Triangles near / middle / far | Length, width, height (m) | The real kind |
|---|---|---|---|
| `bike_town` | 8,948 / 1,418 / 196 | 1.82, 0.61, 1.04 | ISO 4210 city bicycles; 700C x 40 tyre |
| `bike_road` | 8,989 / 1,260 / 190 | 1.66, 0.45, 0.98 | UCI rules: 1.85 m at most; usual 56 cm frames; 700C x 25 tyre |
| `bike_mountain` | 8,841 / 1,140 / 182 | 1.92, 0.76, 1.02 | usual size L hardtails; 29 x 2.25 tyre |
| `pickup` | 30,085 / 3,889 / 454 | 5.68, 2.21, 1.86 | usual full-size regular cab long bed trucks of the 1990s and 2000s: 5.6 to 5.9 m long, 2.0 m wide without mirrors, 1.85 to 1.92 m high, 3.4 to 3.6 m wheelbase |
| `van` | 31,066 / 3,860 / 487 | 5.95, 2.38, 2.54 | usual full-size high-roof vans: 5.9 to 6.0 m long, 2.02 to 2.06 m wide without mirrors, 2.5 to 2.7 m high, 3.66 to 3.75 m wheelbase |
| `sedan` | 44,955 / 5,774 / 469 | 4.82, 2.11, 1.46 | published sizes of a common 2012 mid-size sedan: 4.80 m long, 1.82 m wide without mirrors, 1.47 m high, 2.776 m wheelbase, 1.58 m track |
| `hatchback` | 31,932 / 4,240 / 451 | 4.04, 1.82, 1.39 | usual compacts of the period: 3.9 to 4.1 m long, 1.66 to 1.70 m wide without mirrors, 1.40 m high, 2.45 to 2.50 m wheelbase |
| `suv` | 34,747 / 4,663 / 463 | 4.70, 2.06, 1.69 | usual compact and mid-size crossovers: 4.6 to 4.8 m long, 1.83 to 1.88 m wide without mirrors, 1.68 to 1.75 m high, 2.66 to 2.75 m wheelbase |
| `motorcycle` | 17,963 / 2,688 / 286 | 2.08, 0.82, 1.28 | usual standards of the 1990s: 2.1 to 2.2 m long, 0.75 to 0.80 m wide, seat 0.78 to 0.80 m high, 1.43 to 1.47 m wheelbase |
| `scooter` | 14,435 / 2,055 / 298 | 1.92, 0.76, 1.25 | usual small scooters: 1.75 to 1.90 m long, 0.68 to 0.74 m wide, seat 0.76 to 0.79 m high, 1.25 to 1.33 m wheelbase |
| `townbus` | 32,959 / 4,112 / 639 | 12.51, 3.07, 3.36 | usual 40-foot low-floor buses: 12.2 to 12.5 m long, 2.59 m wide without mirrors, 3.1 to 3.3 m high, 7.1 to 7.2 m wheelbase |
| `police` | 34,916 / 4,677 / 531 | 4.94, 2.00, 1.54 | usual police sedans: 4.8 to 5.1 m long, 1.83 to 1.93 m wide without mirrors, 1.45 m high plus 0.1 m of light bar |
| `ambulance` | 34,652 / 4,646 / 575 | 5.95, 2.38, 2.67 | usual high-roof van ambulances: 5.9 to 6.0 m long, 2.02 to 2.06 m wide without mirrors, 2.65 to 2.85 m high with lights, 3.66 to 3.75 m wheelbase |
| `fireengine` | 38,635 / 6,863 / 749 | 9.88, 3.01, 3.15 | usual pumpers: 9.1 to 10.1 m long, 2.49 to 2.54 m wide without mirrors, 3.0 to 3.3 m high, 4.7 to 5.3 m wheelbase |
| `taxi` | 34,792 / 4,457 / 487 | 4.85, 2.00, 1.58 | usual mid-size sedans: 4.8 to 4.9 m long, 1.83 to 1.86 m wide without mirrors, 1.45 m high plus the roof sign |
| `wagon` | 34,314 / 4,585 / 467 | 4.84, 2.00, 1.48 | usual mid-size wagons: 4.7 to 4.85 m long, 1.76 to 1.85 m wide without mirrors, 1.47 to 1.53 m high with rails, 2.65 to 2.8 m wheelbase |
| `muscle` | 33,384 / 4,898 / 587 | 4.98, 1.92, 1.32 | usual big coupes of 1968 to 1973: 4.75 to 5.05 m long, 1.88 to 1.95 m wide without mirrors, 1.29 to 1.35 m high, 2.74 to 2.92 m wheelbase |
| `dirtbike` | 16,782 / 2,419 / 298 | 2.23, 0.86, 1.42 | usual 250 enduro machines: 2.1 to 2.2 m long, 0.80 to 0.84 m wide, 1.2 to 1.28 m high at the bars (mirrors stand 0.15 to 0.2 m higher), seat 0.89 to 0.95 m, 1.42 to 1.48 m wheelbase |
| `schoolbus` | 34,116 / 5,066 / 682 | 11.43, 2.99, 3.20 | usual full-size school buses with a hood: 10.8 to 11.8 m long, 2.44 m wide without mirrors, 3.0 to 3.3 m high, 6.4 to 7.0 m wheelbase |

## What is invented
- **Every shape.** Each vehicle follows the proportions of its kind, not one make or model. No maker's name, badge or model number is on any of them.
- **Plates.** All read `00-` and a code of our own (`00-A01`, `00-E01` ...), in colours of no state, so that none can be somebody's real number.
- **Firms and liveries.** Valley Bus, Valley Taxi and Quabbin Parcel, with their colours, stripes and fleet numbers; the names were not checked against real firms. The words Valley and Ridge on two bicycles.
- **Town vehicles.** Only the names Amherst and Amherst Pelham Regional are real. The colours, stripes, lettering and numbers (Engine 1, A2, car 27, bus 42) are not those of the real departments or of the district. The bus shows a route 7 that is ours.
- **Interiors, equipment, dirt, rust and the choice of colours.**
- **Ratios and angles** in the metadata that are not sizes (steering ratio and lock, how far doors open, crumple depth) are plausible values, not measured ones.

## Where the models and the physics differ
Wheelbase, track and wheel radius of `shape` against the `physics` rows in `specs.json`, everything more than 3 cm apart. `compare.py` prints this table. Neither side was changed. Until the physics takes over the names of the models, its `fire_engine` is compared with `fireengine` and its `bus` with `townbus`.

| Vehicle | | Model | Physics | Model minus physics, cm |
|---|---|---|---|---|
| hatchback | wheelbase | 2.480 | 2.512 | -3.2 |
| hatchback | track, front | 1.450 | 1.513 | -6.3 |
| hatchback | track, rear | 1.450 | 1.494 | -4.4 |
| pickup | wheelbase | 3.520 | 3.683 | -16.3 |
| pickup | track, front | 1.680 | 1.717 | -3.7 |
| pickup | track, rear | 1.680 | 1.717 | -3.7 |
| van | wheelbase | 3.660 | 3.749 | -8.9 |
| taxi | wheelbase | 2.800 | 2.700 | +10.0 |
| taxi | track, front | 1.575 | 1.530 | +4.5 |
| taxi | track, rear | 1.575 | 1.540 | +3.5 |
| police | wheelbase | 2.800 | 3.025 | -22.5 |
| police | track, front | 1.575 | 1.700 | -12.5 |
| police | track, rear | 1.575 | 1.700 | -12.5 |
| police | wheel radius, front | 0.335 | 0.382 | -4.7 |
| police | wheel radius, rear | 0.335 | 0.382 | -4.7 |
| ambulance | wheelbase | 3.660 | 4.013 | -35.3 |
| ambulance | track, rear | 1.740 | 1.859 | -11.9 |
| fireengine | wheelbase | 5.000 | 4.763 | +23.7 |
| fireengine | track, front | 2.080 | 2.181 | -10.1 |
| fireengine | track, rear | 1.804 | 1.860 | -5.6 |
| townbus | wheelbase | 7.100 | 7.214 | -11.4 |

Within 3 cm in everything: sedan, suv.
No physics row with wheels yet: bike_mountain, bike_road, bike_town, dirtbike, motorcycle, muscle, schoolbus, scooter, wagon.

Two of these are different kinds of vehicle, not inaccuracies: the physics row `police` has the size of a police SUV (5.05 x 2.00 x 1.78 m) while the model is a sedan; the row `ambulance` is a large box ambulance (6.9 m long) while the model is a high-roof van (5.95 m). If the game takes wheel positions from the physics, wheels will stand outside their arches in these two, and visibly off in the fire engine, pickup, town bus, taxi and van. The wheel centres of the models are the pivots of `wheel_fr`, `wheel_fl`, `wheel_rr`, `wheel_rl` under `shape.parts`.

## Known limits
- Rear twin wheels turn as one part. The springs do not move on cars; forks and swing arms do on the motorcycles.
- On the buses the metadata names a door only for the driver; passengers use the parts `door_f1`, `door_f2` and, on the town bus, `door_m1`, `door_m2`.
- Dirt and rust sit on the corners of the triangles, so they are soft-edged; there are no scratches or dents.

## Reading a file
Metres; x right, y forward, z up; the origin lies on the ground midway between the axles. For each level i = 0 (near), 1 (middle), 2 (far), three corners make a triangle, there is no index list:

| Array | What |
|---|---|
| `pos{i}` `nrm{i}` `uv{i}` | corner position, normal, texture coordinate in metres |
| `slot{i}` | material, an index into `meta.slots` |
| `color{i}` | index into `colors{i}`; an entry is `#rrggbb`, or `accent` / `trim`, to be replaced by the two colours of the chosen entry of `meta.colors` |
| `part{i}` | index into the keys of `meta.parts`, in their order |
| `age{i}` | two bytes: how much dirt and how much rust this corner takes at worst |
| `meta` | everything else, as JSON |

Faces are one-sided. Glass needs a see-through material; `lamp` faces glow when their lamp is on, and `meta.lamp_colors` tells from the colour which kind a face belongs to (head, tail, brake, turn, reverse, side, red, blue, white, plate, roof).

**Parts.** `pivot`, `axis`, `parent`, `kind`, `lim`. Kinds: `spin` (wheels), `turn` (degrees, right hand round the axis), `slide` (metres along the axis), `fixed`. A sliding door also has `out`: move it out by that much first, then back. Front wheels hang on `hub_fr` / `hub_fl`, which steer. The rear wheels of bus and truck are twins in one part (`twin`). A part may be absent at levels 1 and 2; its shape is then in `body`, closed.

**Ages.** `meta.ages` has four: clean, daily, tired, neglected, each with `dirt`, `rust` and `fade`. For one corner: fade the paint (slot `carpaint` only) towards grey by `fade`, mix in `rust_color` by rust byte x `rust`, then `dirt_color` by dirt byte x `dirt`. `render.py` does exactly this in `obj()`. Every colour names the age that suits it.

**People.** `seats` (point = hip, facing, pose), `handholds` and `footpoints` (they move with their `part`), `stand` (where to stand to get in), `doors` (which door belongs to which seat), `door_side`, `passengers`, `standing` (town bus).

**Rest.** `wheels`, `axles`, `steering` (ratio, lock), `lamps` (point, direction, kind, part; `flash` 0 or 1 is the phase of a flashing one), `plate`, `exhaust`, `collision` (at most six boxes), `crumple` (box, depth, parts that bend), `claim` (the real kind and the range its size must fall in), `water_gun` on the fire engine.

## What the check looks at
Every wheel and the steering a part of its own; a left and right hand point on the steering part and two foot points for the driver; every named door a part; `specs.json` equal to the model. Triangles per level; normals of length 1 that agree with their faces; pivots inside or beside their part; wheels touching the ground, centred on their pivot and as large as the metadata says, at every level; seats, holds, lamps inside the outline; collision boxes covering the vehicle; size within the range of the real kind; levels 1 and 2 keeping the outline.

## Shared code
`_kit.py` shapes and the file format. `_skin.py` smooth surfaces and panels cut from them, with gaps and rims. `_car.py` cars and vans. `_big.py` buses and fire engine. `_moto.py`, `_bike.py` two wheels. `_age.py` dirt and rust. `specs.json` has the form `vehicles.<name>.physics` and `vehicles.<name>.shape`; these scripts read and write only `shape`: sizes, `triangles`, `parts` (every wheel, door, steering part with pivot, axis, limits), `seat_points`, `handholds`, `footpoints`, `doors`, `stand`; `seats` there is their number.
