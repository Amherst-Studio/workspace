# Vehicle models, wave 1

Nineteen vehicles, each made by one script in `models/`, written to `out/<name>.npz`. The brief is `VEHICLES.md`. Everything is generated: no downloads, no maker's shapes, names or logos.

```
town/geo/run.sh py ../vehicles/build.py [name ...]        # build, write out/, out/index.json and the "shape" block of specs.json, check
town/geo/run.sh py ../vehicles/check.py [name ...]        # check only
town/geo/run.sh blender ../vehicles/render.py van --color 1 --age 3 --lod 0 --turn door_fl=60,back_l=100 --views front,back,side,seat
```

Pictures of all: `town/review/vehicles/<name>.jpg` (front, back, side, seat, beside a person of 1.8 m).

## The nineteen
Width includes mirrors or bars. For the ten cars and vans the last column gives the published sizes of one common real vehicle of the kind, which the body follows within a few centimetres; its shape, lamps, grille and badge stay our own. For the others it gives usual figures from general knowledge, cites no source and should be checked before anyone quotes it. The scooter is about 2 cm longer than its range, the dirt bike 3 cm longer and 2 cm wider; the check allows for this.

| Vehicle | Triangles near / middle / far | Length, width, height (m) | The real kind |
|---|---|---|---|
| `bike_town` | 8,948 / 1,418 / 196 | 1.82, 0.61, 1.04 | ISO 4210 city bicycles; 700C x 40 tyre |
| `bike_road` | 8,989 / 1,260 / 190 | 1.66, 0.45, 0.98 | UCI rules: 1.85 m at most; usual 56 cm frames; 700C x 25 tyre |
| `bike_mountain` | 8,841 / 1,140 / 182 | 1.92, 0.76, 1.02 | usual size L hardtails; 29 x 2.25 tyre |
| `pickup` | 36,980 / 4,284 / 483 | 5.88, 2.38, 1.93 | published sizes of a common 2010 full-size regular cab long bed pickup: 5.885 m long, 2.00 m wide without mirrors, 1.93 m high, wheelbase 3.67 m, track 1.70 m, overhangs 0.99 and 1.24 m, tyre radius 0.39 m, 255 mm wide |
| `van` | 38,960 / 4,268 / 527 | 6.03, 2.42, 2.79 | published sizes of a common 2015 high-roof cargo van with the long wheelbase: 6.03 m long (237.6 in), 2.065 m wide without mirrors (81.3 in), 2.80 m high (110.1 in), wheelbase 3.75 m (147.6 in) |
| `sedan` | 44,675 / 5,774 / 469 | 4.82, 2.11, 1.46 | published sizes of a common 2012 mid-size sedan: 4.80 m long, 1.82 m wide without mirrors, 1.47 m high, wheelbase 2.776 m, track 1.58 m, tyre 215/55R17 |
| `hatchback` | 44,558 / 5,873 / 474 | 4.20, 2.01, 1.49 | published sizes of a common 2010 compact five-door: 4.20 m long, 1.786 m wide without mirrors, 1.48 m high, wheelbase 2.578 m, track 1.539 / 1.514 m, tyre 205/55R16 |
| `suv` | 43,162 / 5,607 / 470 | 4.52, 2.11, 1.66 | published sizes of a common 2012 compact crossover: 4.529 m long, 1.819 m wide without mirrors, 1.654 m high, wheelbase 2.619 m, track 1.565 m, ground clearance 0.17 m, tyre 225/65R17 |
| `motorcycle` | 17,963 / 2,688 / 286 | 2.08, 0.82, 1.28 | usual standards of the 1990s: 2.1 to 2.2 m long, 0.75 to 0.80 m wide, seat 0.78 to 0.80 m high, 1.43 to 1.47 m wheelbase |
| `scooter` | 14,435 / 2,055 / 298 | 1.92, 0.76, 1.25 | usual small scooters: 1.75 to 1.90 m long, 0.68 to 0.74 m wide, seat 0.76 to 0.79 m high, 1.25 to 1.33 m wheelbase |
| `townbus` | 32,959 / 4,112 / 639 | 12.51, 3.07, 3.36 | usual 40-foot low-floor buses: 12.2 to 12.5 m long, 2.59 m wide without mirrors, 3.1 to 3.3 m high, 7.1 to 7.2 m wheelbase |
| `police` | 44,255 / 5,447 / 545 | 5.46, 2.15, 1.59 | published sizes of a common full-size American body-on-frame sedan of 2005 to 2011: 5.385 m long, 1.99 m wide without mirrors, 1.48 m high to the roof, wheelbase 2.91 m, track 1.60 m, tyre 235/55R17; a push bar in front and a light bar on the roof added |
| `ambulance` | 41,750 / 4,802 / 597 | 6.03, 2.42, 2.93 | published sizes of a common 2015 high-roof cargo van with the long wheelbase, fitted out: 6.03 m long, 2.065 m wide without mirrors, 2.80 m high and about 2.93 m with the lights, wheelbase 3.75 m |
| `fireengine` | 38,635 / 6,863 / 749 | 9.88, 3.01, 3.15 | usual pumpers: 9.1 to 10.1 m long, 2.49 to 2.54 m wide without mirrors, 3.0 to 3.3 m high, 4.7 to 5.3 m wheelbase |
| `taxi` | 44,134 / 5,199 / 501 | 5.39, 2.15, 1.62 | published sizes of a common full-size American body-on-frame sedan of 2005 to 2011: 5.385 m long, 1.99 m wide without mirrors, 1.48 m high to the roof, wheelbase 2.91 m, track 1.60 m, tyre 235/55R17; a roof sign added |
| `wagon` | 44,556 / 5,823 / 478 | 4.79, 2.11, 1.61 | published sizes of a common 2012 mid-size all-wheel-drive wagon: 4.79 m long, 1.82 m wide without mirrors, 1.615 m high with roof rails, wheelbase 2.745 m, track 1.53 m, ground clearance 0.213 m, tyre 225/60R17 |
| `muscle` | 40,216 / 5,980 / 554 | 4.86, 2.01, 1.30 | published sizes of a common big American hardtop coupe of 1970: 4.859 m long, 1.933 m wide without mirrors, 1.293 m high, wheelbase 2.794 m, track 1.53 m |
| `dirtbike` | 16,782 / 2,419 / 298 | 2.23, 0.86, 1.42 | usual 250 enduro machines: 2.1 to 2.2 m long, 0.80 to 0.84 m wide, 1.2 to 1.28 m high at the bars (mirrors stand 0.15 to 0.2 m higher), seat 0.89 to 0.95 m, 1.42 to 1.48 m wheelbase |
| `schoolbus` | 34,116 / 5,066 / 682 | 11.43, 2.99, 3.20 | usual full-size school buses with a hood: 10.8 to 11.8 m long, 2.44 m wide without mirrors, 3.0 to 3.3 m high, 6.4 to 7.0 m wheelbase |

## What is invented
- **Every shape.** Each vehicle follows the proportions of its kind, not one make or model. No maker's name, badge or model number is on any of them.
- **Plates.** All read `00-` and a code of our own (`00-A01`, `00-E01` ...), in colours of no state, so that none can be somebody's real number.
- **Firms and liveries.** Valley Bus, Valley Taxi and Quabbin Parcel, with their colours, stripes and fleet numbers; the names were not checked against real firms. The words Valley and Ridge on two bicycles.
- **Town vehicles.** Only the names Amherst and Amherst Pelham Regional are real. The colours, stripes, lettering and numbers (Engine 1, A2, car 27, bus 42) are not those of the real departments or of the district. The bus shows a route 7 that is ours.
- **Interiors, equipment, dirt, rust and the choice of colours.**
- **Ratios and angles** in the metadata that are not sizes (steering ratio and lock, how far doors open, crumple depth) are plausible values, not measured ones.

## The models and the physics
`compare.py` sets wheelbase, track and wheel radius of `shape` against the `physics` rows in `specs.json` and prints everything more than 3 cm apart. Nothing is: the ten cars and vans were tuned again to their new bodies, and the fire engine and the buses already fitted. Bicycles, motorcycle, dirt bike and scooter have rows of their own kind (`physics/bikes.py`); `physics/test_shape.py` compares those too.

## Into the game
`fleet.py <game folder> [out] [ready/out]` packs the thirteen kinds of street car (twelve ready-made, and the white sedan, which `white.py` takes from `town/phone/acura` without badges and lettering) into `Assets/StreamingAssets/Cars18`: `fleet.bytes` (shapes, three levels each, and what the game must know about each car) and `sheet.bytes` (the shared texture). A car that is in `ready/out` is taken from there, else from `out`.

`turnfaces.py <in.bytes> <out.bytes>` turns the faces of the red sports car's models (`Coupe.bytes`, `Parked.bytes`; they are not in Git) that point the wrong way. The repaired files have to be put into `Assets/Resources/Afterhours/Cars` before a build and into the next asset release; `doors.py` gives the same list for them. The other cars have no such faces.

### Ready-made cars

The street cars are models by [Daniel Zhabotinsky](https://sketchfab.com/DanielZhabotinsky), CC BY 4.0, listed with their pages in [ready/cars.json](ready/cars.json). The credit in the game's `Credits.txt` has to stay. The downloads are not in this repository; get the glTF version of each from its page and unpack it into a folder of its own named as in `cars.json`. Then, for a folder `raw` with those and an empty folder `out`:

1. `ready/ready.py raw out` turns them the game's way, cuts out the front doors, leaves badges and real number plates away, and lays all textures on one sheet.
2. `blender -b -P ready/seen.py -- out` finds what can be seen from outside.
3. `ready/thin.py out` makes the middle and far versions.
4. `blender -b -P ready/preview.py -- out suv picture near 40` draws one, here with the door open by 40 degrees.
5. `fleet.py <game folder> out-of-our-own-cars out` packs them.

Each script names the Python packages it needs at its top or in its imports; run them with `uv run --no-project --with ...`.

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
