# Putting the rooms into the game

Nothing here has run in Unity. `check.py` and Blender are the only judges so far.

## What there is

| file | content |
|---|---|
| `out/<room>.json` | everything the game needs to know about a room |
| `out/<room>.npz` | the room as one mesh: arrays `pos0 nrm0 uv0 slot0 color0 colors0 ao0`, three corners a triangle; `meta` lists the slot names |
| `out/models/<id>.npz` | things that stand there three times or more, drawn as instances (`instances`: id, x, y, z, yaw, scale) |
| `tex/*.png` | five surfaces with detail maps in the form of `town/geo/tex`, the shared sheets `print` and `decal`, one sheet `sign_<room>` a room |
| `lib.py`, `props/`, `rooms/` | the builder, its models, one script a room |

The mesh form is that of `town/geo` with **three differences**: its own slot list (`SLOTS` in `lib.py`), uv that is already divided by the texture's size (0 to 1 is one tile, or a place on a sheet), and the extra array `ao0`.

## Frames

Room frame: metres, origin at the middle of the door on the outer face of the wall, at floor height. **+X right of somebody walking in, +Y into the building, +Z up.** Faces are counter-clockwise from their front.

- To Unity: `(x, y, z)` becomes `(x, z, y)`. That mirrors the mesh, so the triangle order stays as it is.
- Room to map: turn by `place.heading` (compass, the way one walks in), move to `place.x`, `place.y` (map, y grows to the south). `place.floor` is the floor above z = 0 of the outer building model.
- `yaw` is counter-clockwise from above, in degrees; 0 looks to -Y, at the door wall. Unity: a mesh turns by `-yaw`; a person or camera who looks along `yaw` gets `180 - yaw`. Both are relative to the room.

## Materials

| slot | template | notes |
|---|---|---|
| grain boards tile tin weave plaster brick concrete | Lit | vertex colour, grey texture and detail map as in `town/geo`; the fourth number in `SLOTS` is the strength of both |
| paint gloss metal chrome leaf | Lit | vertex colour only |
| print, sign | Lit | sheet times vertex colour; mip maps on, no wrap |
| decal | LitDecal | sheet with alpha; lies 2.5 to 6 mm off its surface |
| pane | LitTransparent | glass; casts no shadow |
| glow | LitEmissive | vertex colour is the light's colour; about 3 by day, 6 at night in my pictures |

Multiply `ao0 / 255` into the vertex colour as `(0.45 + 0.55 ao) ^ 0.7`. The baked shade is what keeps corners from floating without screen-space tricks. Leaves, pages and cloth have single faces: use a double-sided material for `leaf` and `weave`.

## Lights

`lights` holds place, colour, `lumen`, radius of the source (`size`), `range` and whether it is worth a shadow map. At most 8 a room, at most 2 with shadows. The lumens are balanced among themselves; the exposure is not tested. Lit lamps are `glow` faces too, so a room seen from the street can do with those and one or two lights.

## Doors

`access.way` is `fade` for all four rooms. At `place`, offer "go in": fade out, load, put the player at `spawn`, fade in; the way back is the same door. **No outer model is changed.**

| room | how sure is the door |
|---|---|
| The Lookout | measured on the outer model: opening -0.84 to 0.84 m, mine is 0.85 to each side; the wall plane is within 3 cm |
| Antonio's Pizza, Amherst Books, Jones Library | the building is a hand-made original that is not in this repository. The door lies on the surveyed outline to the centimetre, but **where along the wall, and how high the floor is, are guesses.** Compare on the build machine and correct `place`. |

**A neighbour reaches into Antonio's:** 32 faces of `toa-9583`, by the look of it an outside ladder, pass through the room near x 2.7, y 8.4, z 2.6. Hide that model, or those faces, while the player is inside.

The room stands at its true place, so its windows should show the real street. That works if the walls of the outer model vanish from inside, as single-sided faces do. The "Lit" template is double-sided, so this needs a look; else hide the outer building while the player is inside.

## Loading

Load at 40 m from `place`, drop at 60 m, off the main thread. The shared sheets and surfaces can stay. Things given three times or more share one mesh; draw them with `RenderMeshInstanced`.

## People and doings

- `walk`: where the middle of a person of 25 cm radius can be, one outline with holes. All `spots` and `actions` lie on it; a seat is at most 75 cm from it or from the next free seat of the same bench.
- `boxes`: collision, turned boxes with foot and top. Walls come from `outline`.
- `spots`: `sit` with seat height, `stand`; `who` is customer or staff, `does` says what for.
- `actions`: buy (with `goods`), read, look, talk, take, place, return, draw. `activity` ties one to `town/activities`: in the library Hattie's book can now go back over the desk, and into its gap.
- `hours`, `sound`, `stories` (what a player may notice, and where).

A closed room should still show a lit window or none; what a passer-by sees is up to the street side.

## Checks

    cd town/geo
    ./run.sh py ../interiors/rooms/lookout.py            # build; this drops the baked shade
    ./run.sh blender ../interiors/render.py bake lookout
    ./run.sh py ../interiors/check.py                    # all rooms: limits, overlaps, reach, facing, doors
    ./run.sh blender ../interiors/render.py view lookout /tmp/%.jpg door 1600 64 day    # or - for all four, or night

The last run:

    antonios    18202 triangles  33 groups  17.5 MB  8 lights  11 seats   17.1 m2 to walk  door fade, on the surveyed outline, off by 0.00 m
       note  32 faces of the neighbour toa-9583 reach into the room around x 2.7, y 8.4, z 2.6: hide them while the player is inside
    books       38156 triangles  31 groups  17.5 MB  8 lights   5 seats   67.2 m2 to walk  door fade, on the surveyed outline, off by 0.00 m
    library     30312 triangles  29 groups  15.4 MB  8 lights  17 seats   60.6 m2 to walk  door fade, on the surveyed outline, off by 0.00 m
    lookout     36667 triangles  26 groups  15.4 MB  8 lights  20 seats   29.9 m2 to walk  door fade, outer door -0.84..0.84 m, wall plane -0.03 m
    all good

Megabytes are reckoned, not measured: BC4 for grey, BC7 for the rest, with mip maps. Surfaces are shared, so four rooms together need far less than the sum.

## Measured, inferred, invented

- **Measured:** the outlines, the door, windows and floor height of the Lookout, everything in the table above.
- **Inferred:** the other three doors, floor heights and ceiling heights; the light values; that the street shows through the windows.
- **Invented:** every room, all goods, prices, notes, posters and books. The names Antonio's Pizza, Amherst Books and Jones Library are on the map. Nobody's real shop was looked at.
