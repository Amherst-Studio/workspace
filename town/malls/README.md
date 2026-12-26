# The malls on Route 9: lots, fronts, backs, verges

What stands and lies between the buildings round the Hampshire Mall and Mountain Farms, x -3500 to -2400, y 3200 to 4350. The brief is `MALLS.md`. The ordinary streets round the malls belong to `town/streets`: nothing here stands on or beside Route 9 itself except the plain sign bases at the drives.

## Files

| File | What it does |
|---|---|
| `out/malls.json` | the result, in the form of `town/downtown/out/downtown.json`, with `trees` and `shrubs` as in `town/campus`. `about` at its top explains every field |
| `out/models/*.npz` | the props at two levels of detail, made by `models/*.py`, built by `SITE=malls town/downtown/build.py` |
| `ground.py` | lots, walks and ways in, into `out/ground.npz` and `out/lots.json`. Run it first |
| `doors.py` | doors and docks of the finished models, and what those models have standing outside, into `out/doors.json`. Run it again when a model changes |
| `lay.py` | writes `out/malls.json`, fixed seed: great lots (`big.py`), store fronts (`fronts.py`), service yards (`service.py`), small lots and drive-through lanes (`small.py`), verges (`verge.py`), then `settle`, `finish` and `wear` of `town/downtown`. Five to twelve minutes |
| `ramps.py` | paving that rises to doors whose sill stands above the ground: the list `ramps`. `lay.py` calls it last |
| `kit.py` | helpers: trees, shrubs, islands, the paving outlines |
| `check.py` | the downtown tests on this file, with the differences named at its top. Exit 1 when one fails; `--list` prints every line |
| `view.py`, `render.py` | eye-height pictures of the places in `views.json`, into `out/shots` (not in git). The kept ones are in `review/` |

Run from `town/geo`: `./run.sh py ../malls/ground.py`, `doors.py`, `lay.py`, `check.py`, `view.py`, and `./run.sh blender ../malls/render.py <view>`. With `MALLS_CACHE=<file>` set, `lay.py resume` repeats only the finishing steps.

## For the machine that puts it into the game

- This replaces the painted bays, parked cars, islands, poles and corrals the game lays out in these lots now.
- `walks` is all paving outside the streets, in the same form as downtown and the campus. The map shows open ground there, so the same outlines are in `fill`; `lawn`, `beds` and `mouths` are empty.
- `trees` and `shrubs` name models in `town/flora/out3`. Scale the model to the height given.
- `raised` shapes are planted islands with a curb: a car cannot cross them.
- `lie` tilts a thing with the ground; trailers do that here.
- Models named without `game/` or `kit/` are in `town/malls`, `town/downtown` or `town/campus`; `models` has the file of each.
- `ramps`: triangles to walk on (`p`) and their upright edges (`side`). **Their z is in the heights of the terrain, not above it**, and they need a collider. Things standing on a ramp already have their height raised.
- The shapes with `pond` are the water of the retention basin.
- Everything else is as in `town/downtown/README.md`.

## Surveyed, inferred, invented

**Surveyed** (from `town/map/malls.npz`, the building records and the finished models): outlines of buildings, streets and lanes, ground heights, road classes, which buildings are hand-made, and the places of doors and docks where a finished model draws them.

**Inferred:** that the open ground between a store and its lanes is a lot; the shape of every lot, walk and way in; which side of a store is its back; the direction of the rows (square to the front they serve); the door in the middle of the front where a building has no finished model; that a bike path crosses the open land south-east of Mountain Farms (the map file shows none there: its line is ours); which place gets a drive-through lane, from its use.

**Invented:** every bay, aisle, island, tree, lamp, cart corral, arrow and crossing; how full each lot is; every object at the fronts and in the yards; trailers; bus stops, sign bases, flagpoles, pole lines and wires; the retention basin and its fence; every patch, crack and stain. None of it shows what really stands there.

## Known limits

- The finished models stand level and the ground does not. Where the ground is too low at a door, `ramps` mends it: at most 1 in 12, or a few steps where the ground falls away faster. Where it is too **high** (22 doors, 15 cm to 1.1 m, most of them back doors of Mountain Farms), the terrain itself has to be cut; `check.py --list` names them.
- The sill is read from the finished models. Doors of buildings without one, and doors outside the box, are not tested.
- Two scraps of paving, 49 and 207 m2, beside a restaurant and a small shop have no drive of their own.
- Trailers stand at some of the docks only. At the others the ground is too steep, the hood of the building is in the way, or the lane is too close.
- Corners of the street outline itself are kept as the map has them, also where a lot opens straight onto a lane.
- Pole lines run behind the stores, not along Route 9.
