# The Highlander's files

Build: `../../../_worktrees/geo/run.sh py highlander.py` (about 90 s). Check: `… py check.py`. Pictures: `… blender view.py renders photo,mid_back,…`.

| File | What |
|---|---|
| `highlander.bin` | all three levels, points and triangles, for the game |
| `highlander.json` | byte offsets, parts with pivots, seats, lamps, collision and so on |
| `highlander.npz` | the same triangles in car space, laid out like the other models (`pos0 nrm0 uv0 slot0 color0 colors0`, also `dirt0 part0`; 1 and 2 for the other levels; `slots parts meta`) |

Scripts: `shape.py` the body surface, `outside.py` panels and glass, `trim.py` lamps, grille, trim, wheels, `cabin.py` inside, `parts.py` shared small parts (text, wheel, seat, plate), `carkit.py` mesh tools and the writer, `slim.py` removes triangles nobody misses, `highlander.py` builds and writes.

The cabin has two front seats, three places on the split middle bench and two on the rear bench.
`third_left` and `third_right` follow the five original seat records. The ride still uses the
existing front and second-row entry points. The `rows`, `third` and `bench` cameras in
`view.py` show the rear seating. Run `check.py` on the regenerated files to test the cushion,
seatback and head restraint surfaces at both interior detail levels.

## Bytes of the .bin

Little-endian, no compression, no padding.

| At | Type | What |
|---|---|---|
| 0 | 4 bytes | `ACAR` |
| 4 | uint32 | version, 1 |
| 8 | uint32 | number of levels, 3 |
| 12 | uint32 | bytes per point, 48 |

Then for each level its points and after them its indices, at `lods[i].vertexOffset` and `lods[i].indexOffset` (bytes from the start of the file).

One point is 12 float32: position x y z, normal x y z, uv, colour r g b (**linear**, not sRGB), dirt 0 to 1 (road dust to mix over the colour). Indices are uint32, three per triangle, and count from the first point **of the level**.

`lods[i].submeshes` lists the pieces: `part`, `slot`, `vertexStart`, `vertexCount`, `indexStart`, `indexCount` (in points and indices, from the start of the level). A piece uses only its own points, so subtract `vertexStart` to make a mesh of it.

## Cabin textures

Running `highlander.py` bakes the cabin after simplification. To change only the materials,
run `cabin_finish.py` against the generated seven-seat files. The bake replaces its previous
output. `upholstery.py` creates the leather panels. The cut lines and wear are estimates
based on the grey upholstery in the driver's photo.

For files with `trimOffset`, read one pair of little-endian uint16 values per near-level
index starting at that byte. Divide by 65535 for UVs. The origin is at the lower left.
All three corners of an untextured triangle have zero UVs. Keep each pair with its
corner when reversing winding. Other levels retain their palette colours.

Three PNG files follow in order, each prefixed by its uint32 byte length.

| Map | Data |
|---|---|
| `cabin_colour.png` | sRGB base colour |
| `cabin_normal.png` | Linear tangent normal, green along increasing V |
| `cabin_finish.png` | Linear metallic in red, occlusion in green, smoothness in alpha |

Unity reads these from the binary. The Blender viewer uses the same three files beside
the NPZ and its `trimUV` coordinates. Keep the PNGs with the NPZ when moving the model.

## Space

Metres; x right, y forward, z up; origin on the ground midway between the axles. Points are **relative to the pivot of their part**; `parts[].pivot` is in car space, for child parts too (local place = own pivot minus the parent's pivot).

For Unity take (x, z, y) for positions, normals, pivots and axes. That mirrors the space, so:
- the corners of every triangle must be taken in the order 0, 2, 1 (the swap mirrors the space; in the old order every face looks inward and is lit from the wrong side);
- **every angle changes its sign**: turn by minus `openAngle` about the swapped axis.

## Parts

- `axis` and `openAngle` (degrees, right-hand rule): doors, hood, tailgate; closed is 0. `slide` times `travel`: windows down, strut rods out. `opensWith: tailgate`: move the struts by the same fraction as the tailgate.
- `wheel_xx` rolls and steers, `wheel_xx_hub` (brake disc and calliper) only steers. `steering` turns about its `axis`, `turns` degrees each way. `gear` tilts by `travelAngle` from P to L.
- `sunroof_glass`, `sunroof_shade` are modelled open; add `closedOffset` to shut them. `cargo_box` can be left out.
- `group: interior`: draw only near the car or from within. Levels 1 and 2 use fewer parts, with the same names and pivots.

## Slots

A slot is a kind of surface; the colour is in the points. `doubleSided` lists the slots to draw from both sides (thin rubber, frames, tyres, underside, plates, the clear box); all others from the front only. Transparent: `glass`, `glass_dark`, `glass_band`, `lens`, `lens_red`, `lens_amber`, `clear`.
Each `lamp_…` and `glow_…` slot is a surface of its own to switch on and off: headlamps low and high, fog, turn, tail, brake, reverse; dials, radio, compass letter, gear letters, roof lamps.
`paint` is metallic: dark wine in shade and clearly red in sun needs a strong clear coat over the given colour.

## The rest of the .json

`spec` published sizes; `wheel`; `seats` (hip point, facing, pose, eye, foot points, door); `playerCamera`; `handholds`; `lamps` (point, side, kind); `plates`; `exhaust`; `collisionBoxes` (6); `crumpleZones`; `lodDistances` (suggested).
