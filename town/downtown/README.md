# Downtown ground: alleys, parking, sidewalks

What stands and lies between the buildings of downtown Amherst, x -620 to -120, y 1280 to 1830. The brief is `DOWNTOWN.md`. The ring of `downtown.npz` outside that box is not done.

## Files

| File | What it does |
|---|---|
| `out/downtown.json` | the result: placements, flat shapes, parking bays, doors, wires, lot entrances, and the clean ground (`walks`, `lawn`, `beds`, `fill`). `about` at its top explains every field |
| `out/models/*.npz` | the props at two levels of detail, made by `models/*.py`, built by `build.py` |
| `ground.py` | the clean ground of the whole map, into `out/ground.npz` (nine minutes). Run it first; everything else reads it. `edges.py` does the work: borders are traced once, laid straight or along the wall and curb beside them, and rounded |
| `place.py` | writes `out/downtown.json` from the map, fixed seed. Order: sidewalks (`walks.py`), blocks (`blocks/`), what is in the way goes (`settle.py`), bare spots are filled (`finish.py`), age (`wear.py`) |
| `fill.py` | lays out lots, dresses backs, yards and drives |
| `car.py` | whether a 4.8 x 1.9 m car can drive into a bay from the street, with a 5.2 m turning circle and every other bay taken |
| `check.py` | the tests. Exit 1 when one fails; `--list` prints every line |
| `plot.py` | plan drawing of a part: `plot.py out.png x0 y0 x1 y1 [pixels per metre]` |
| `shots.sh` | eye-height pictures of the places in `views.json`, into `out/shots` (not in git). The kept ones are in `review/` |

Run from `town/geo`: `./run.sh py ../downtown/ground.py` (only when `edges.py` or `ground.py` changed), `./run.sh py ../downtown/place.py`, then `./run.sh py ../downtown/check.py`. With `SITE=malls` before them, the tools work on `town/malls`.

## For the machine that puts it into the game

- `walks` is all paving behind the curb line of the streets, in the form of `town/campus/out/campus.json`, so one loader reads both: `{m: surface, h: height above the terrain (0 here), edge: curb or plain, eh: height of that curb, use: walk or drive, p: [x, y, ...]}`, outlines without holes, cut on a 48 m grid. (`town/malls/MALLS.md` names a list form; this says the same with names.) Draw these in place of the 0.5 m cells for walk and other asphalt.
- `lawn`: old paved cells that are green now; those also listed in `beds` are strips along a wall, for a planted bed. `fill`: `{m, p}`, open cells that are paved now, or at rounded street corners part of the street.
- The streets keep their place. All earlier fields keep their names and meaning.
- `game/<name>` is a piece the game already has. `kit/<name>` is in `town/geo/out/kit`.
- `front: true` stands before a shop. Leave it out where the game puts its own there.
- `tree: true` may be swapped for one of the game's trees; `young_tree` is a stand-in with October leaves.
- `mouths` are entrances that cross a walk or verge the map shows as closed. They are drivable, and the game's own curb has to be left out there.
- `raised` shapes are planted islands with a curb. A car cannot cross them.
- `bays` are the slots for parked cars; `car` says whether one stands there.
- `lie` tilts a thing with the ground. Everything else stands upright and reaches `skirt` metres below its foot.

## Surveyed, inferred, invented

**Surveyed** (from `town/map/downtown.npz` and the building records): outlines of buildings, streets, paved areas and walks; ground heights; road names and classes; what each building is used for; which buildings are hand-made.

**Inferred** for the clean ground: that borders are straight or evenly curved between the points where the cells turn, corner radii (curbs 3 to 6 m, walks 0.5 to 1.5 m where there is room), that slivers under 0.6 m belong to what lies beside them, and short breaks in walks that are closed. Edges stay within 1 m of the surveyed cells except at 89 places, 1,054 m² together: mended breaks, paved gaps, lot entrances and corner radii.

**Inferred** from the shape of the map and the use of the buildings: which paved area is a lot, drive, alley or yard; which wall is a back; how rows of bays fit each lot; crossings at the junctions; the 25 lot entrances the map does not show; which walks have a brick band; curb parking on the main streets; what kind of thing stands behind which kind of business.

**Invented:** every single object and its place, every back door, meter, sign, patch, crack and stain, the paint in the lots, the number and kind of accessible, permit and charging bays, the pole lines and wires, the trees, and all names of places in the file (`Tavern slot`, `Town lot`, ...). None of it shows what really stands there.

## Known limits

- Nothing hangs on hand-made buildings and nothing solid stands within 1 m of them. Almost all shops are hand-made, so their meters, ducts and lamps are free-standing or missing. The back doors listed for them (`doors`) only say which spot is kept clear.
- Before the fronts of hand-made shops there are no street trees or tall lamps, only things below 1.7 m and thin sign posts.
- Two of the 23 accessible bays have the painted symbol but no sign, because a post would narrow the walk below 1.5 m or stand in the way of a car: (-349.9, 1445.4) and (-522.6, 1623.7).
- Where a kink, a wall and a curb meet within a few centimetres, one corner is mended by hand in `ground.py` (`unhook`).
