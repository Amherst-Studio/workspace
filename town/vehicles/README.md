# Vehicle models, wave 1

Nineteen vehicles, each made by one script in `models/`, written to `out/<name>.npz`. The brief is `VEHICLES.md`. Everything is generated: no downloads, no maker's shapes, names or logos.

```
town/geo/run.sh py ../vehicles/build.py [name ...]        # build, write out/, out/index.json and the "shape" block of specs.json, check
town/geo/run.sh py ../vehicles/check.py [name ...]        # check only
town/geo/run.sh blender ../vehicles/render.py van --color 1 --age 3 --lod 0 --turn door_fl=60,back_l=100 --views front,back,side,seat
```

Pictures of all: `review/<name>.jpg` (front, back, side, seat, beside a person of 1.8 m).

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
Triangles per level; normals of length 1 that agree with their faces; pivots inside or beside their part; wheels touching the ground, centred on their pivot and as large as the metadata says, at every level; seats, holds, lamps inside the outline; collision boxes covering the vehicle; size within the range of the real kind; levels 1 and 2 keeping the outline.

## Shared code
`_kit.py` shapes and the file format. `_skin.py` smooth surfaces and panels cut from them, with gaps and rims. `_car.py` cars and vans. `_big.py` buses and fire engine. `_moto.py`, `_bike.py` two wheels. `_age.py` dirt and rust. In `specs.json` these scripts write only the `shape` block of each vehicle.
