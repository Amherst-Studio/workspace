# Putting Lake Wyola into the game

Everything is new; no old map file changes. Coordinates are the game's: map metres, x east, **y south**, heights as in the game (USGS elevation less 95). The lake stands at **158.54**. Pictures in `../review/lake`: `stretch_from_water`, `stretch_along_shore` (the place of LAKE.md), `beach`, `dam`, `boat_ramp`, `cove_with_reeds`, `road_through_wood`, `lakeview_road`, `from_the_air`, `boat_poses` (poses out of the simulation), `plan`. They come from a plain viewer (`view.py`), not from the game.

## Before anything else
1. **The edge is not proven.** The repository has no heights or roads near y -8400, so the join is computed from the same survey the game uses. On the build Mac: cut out what `edge/REQUEST.md` lists, put it at `edge/edge.npz`, run `ground.py` (it bends the new ground to the old over 150 m) and `check.py`. Until then expect up to about 20 cm of step at y -9300.
2. **Which house is the friend's** is open. It is one line of data, see "The stretch" below.

## Files
| File | What it holds |
|---|---|
| `out/ground/height.bin` | `LKH1`, i32 cells; per cell i16 cell x, i16 cell y, 49 x 49 i16 in cm, rows southward, 3 m apart. Two triangles a square, split from north-east to south-west, as in the game. Lake bed included |
| `out/ground/grading_add.bin` | between y -9300 and the old road end the ground exists already: these are **additions**, records as in `grading.bin` (i32 key, 48 x 48 i16 in mm). Add them where a key exists |
| `out/ground/far.bin` | `LKF1`, i32 x0, y0, width, height, step 24, count; heights i16 in 5 cm, kind u8 (1 evergreen, 2 broadleaf, 3 water, 4 marsh), height of the wood u8 in 20 cm, then one u8 a cell: 1 = the fine strip is here, leave the square out. Hills to look at only: draw them at height plus wood. On the border of the strip the wood is 0, so that they close on the ground |
| `out/ground/surface.bin` | asphalt, concrete, gravel as half-metre fields, `GWK1` as in `town/geo/GEO.md` |
| `out/ground/cover.bin` | `LKC1`, i32 cells, i32 72; per cell i16 x, i16 y, 72 x 72 u8 at 2 m: 0 wood floor, 1 meadow, 2 lawn, 3 marsh, 4 sand, 5 water, 6 yard, 7 bare |
| `out/ground/trees.bin` | `LKT1`, i32 cells; per cell i16 x, i16 y, i32 first, i32 trees; then 12 bytes a tree: kind u8, seed u8, x and y u16 in cm from the cell's corner, height u16 cm, heading u16 (65536 a turn), rank u16 (0 the tallest). 40,488 trees, tallest first: draw the first n of a cell by distance. Kinds in the order of `cover.json` "trees", models in `town/flora/out3` |
| `out/land.json` | level, cells of the strip, lake, islands, ponds (own levels), streams (x, y, height of the surface), roads in the form of `town/map`, gravel lanes with their widths, the join |
| `out/lake.json` | everything that stands there, in the form of `town/campus/out/campus.json`. Its `about` names the added fields: `houses`, `hidden`, `water`, `docks`, `boats`, `swim`, `areas`, `clear`, `ends`, `spill` |
| `out/houses/*.npz` | 384 buildings as in `town/geo` (two levels, windows and doors as kit pieces in `pieces`, colours by `scheme`), the houses of the stretch, dam, culvert |
| `out/buildings.json` | the outlines behind them, form of `town/geo/records/buildings.json`, for maps and collision |
| `out/models/*.npz` | 35 models: docks, small craft, signs, beach and garden things |

`*.npz` of `out` itself (`land`, `cover`, `far`) are for the scripts only.

## Order of loading
1. Heights, far ground, additions to the grading. 2. Surfaces and cover. 3. Water. 4. Houses, then `placements`, `bays`, `walks`, `wires`, `shrubs` with the campus loader. 5. Trees, leaving out those inside a `clear` outline.

## Water
- Draw `water` from `lake.json`, not the lake outline of `land.json`: the sheet reaches 8 m under the bank, so the ground itself cuts the water line. It does not do so at the dam, where the ground below lies lower than the lake.
- Depth at a point = 158.54 less the ground. Clear to about 2.5 m: sand and stones show near the shore, then it goes dark green.
- Ponds and streams have their own heights. `spill` is the crest of the dam: a film of water runs down its steps.
- Things in the water (docks, raft, buoys, reeds) carry a height above the lake **bed** that puts their zero at the lake level.
- The boat floats by itself: [boat/README.md](boat/README.md) has the C# core and how to hang it in. The dock pieces of `town/phone/boat` do not need to.

## Walking and driving
- Docks: `docks` gives the middle line, width and deck height over the lake; walk there, tie up there.
- The culvert under Locks Pond Road stands in the ground; the road over it is the terrain.
- The boat ramp goes into the lake at 13 %.
- 12 roads lead out of the strip. Each ends 12 m before the rim at a `sign_closed` (list `ends`). The barriers are invented.

## The stretch of LAKE.md
`out/friend.json` holds `at`: x and y on the shore line, and the compass heading toward the water. After a change:
```
cd town/geo && sh ../lake/rebuild.sh friend
```
It moves the four houses, docks, boat, garden, path, cars and trees; hides the houses of the record that stood there; fits foundations, posts and stairs to the ground; and tests the result. The first place was chosen by a rule in `place.py` (room, slope, far from park, dam and ramp, fewest houses), **not** by comparing with real houses. The place needs about 90 m of shore and 47 m of depth. Then run `./run.sh py ../lake/boat/test_lake.py`: it tries whether the boat lies well at the new dock.

## Cost
At most 101,000 near triangles in any 100 m square without trees (limit 120,000). A middle house has 2,800 with windows, the largest 10,800; far levels under 600. The heaviest items are reeds (412 near, 28 far): switch them at 40 m.

## Tested, inferred, not proven
- **Tested** (`check.py`): all 55 roads hang together; no crack against the far ground; no step or kink in the drive (steepest place 15 %); no house in water, on a road or in another; every wall reaches the ground; every dock starts dry and ends in 0.39 to 1.43 m of water; nothing stands in houses, on roads or in the lake; triangle limits; no names in the records.
- **Inferred**: house fronts, drives, kinds of trees, the lake bed between the published contours.
- **Invented**: colours, windows, gardens, all but 21 of the docks, boats, poles, field walls, signs, barriers, the inside of the dam (its place and length are real).
- **Not proven**: the join at y -9300 and y -8400; frame time in the game; how the ground looks with the game's own textures.

## Making it again
`sh ../lake/rebuild.sh` from `town/geo` (about five minutes; needs the public raw data of `fetch.py`). One picture: `./run.sh py ../lake/view.py out.jpg X Y HEADING`.

Source line for the credits: *USGS 3D Elevation Program (public domain); MassGIS, MassDOT, MassDEP, MassWildlife.*
