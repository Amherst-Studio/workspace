# The ground of the campus: what the loader must know

`out/campus.json` has the same form as `town/downtown/out/downtown.json`, so one loader serves both. Its `about` block explains every field. Models named in `models` are in `town/downtown/out/models` or `town/campus/out/models`; names that start with `game/` are the game's own.

## What is new against the downtown file

| Field | Meaning |
|---|---|
| `walks` | `{m, h, edge, use, p}`. All paved ground outside the streets of the map, as outlines without holes, cut on a 48 m grid. Drape them on the terrain. They replace the paved and walk cells of the map. `use`: `walk` or `drive` (lots and service drives). `edge`: `plain`, `steel`, `soldier course`, `brick band` or `curb` |
| `paths` | `{w, m, c, p}`. Centre lines with their widths, for people to walk along. `c`: `main`, `walk`, `side`, `trail`, `crossing` |
| `lawn` | Old paved ground of the map that is grass now. Paint it as lawn before the walks |
| `trees`, `shrubs` | `[name, x, y, heading, height, seed]`. Names are folders of `town/flora/out3`. Scale the model to the height |

Flags on flat shapes:

- `step`: a riser of a flight of steps. Its top is **level**: set it to the highest terrain point under the strip, less 6 cm, and let the front face reach 30 cm down. Everything else is draped.
- `street`: a curb along a street of the map. Leave it out where the game draws its own curb.
- `raised`, `bed`: the soil of a planter or a bed. Plants in a raised planter carry that height in their own height field.
- `flush`, `ramp`, `crosswalk`: a lowered curb, a curb ramp, a crossing bar.

Order of drawing on the ground: terrain, `lawn`, `walks`, then `flats` by rising `h`. `joint` strips (18,000) matter only near the player: leave them out beyond about 40 m.

Near triangles stay under 120,000 in every 100 m square without the trees. Trees come on top, and the far level matters most there.

## Rebuild and check

From `town/geo`:

```bash
./run.sh py ../campus/build.py
./run.sh py ../campus/net.py
./run.sh py ../campus/shape.py
./run.sh py ../campus/place.py
./run.sh py ../campus/check.py --list
```

The caches in `out/cache` are not in the repository. After a change in `net.py` delete `net.pkl`, `shape.pkl` and `paved.pkl` there; after a change in `shape.py` the last two. `place.py --planting` keeps the paving and does only the planting. Pictures: `./run.sh py ../campus/pick_views.py`, then `town/campus/shots.sh`.

| File | Does |
|---|---|
| `net.py` | the net of walks: surveyed lines, a way from every door, widths from how much each walk is used |
| `shape.py` | outlines from the net: rounded junctions, plazas, lots, drives, what becomes lawn |
| `paving.py` | surfaces, joints, edges, crossings, steps, parking bays, short cuts |
| `planting.py` | everything that stands on it: beds, trees, lamps, benches, service yards |
| `check.py` | the tests of `CAMPUS.md` |
| `models/` | makers of the 22 models that downtown did not have |

## Where it comes from

**Surveyed**: lines of the walks, the pond, most parking lots, streets and buildings (OpenStreetMap, © OpenStreetMap contributors, ODbL 1.0), and the terrain.

**Inferred**: widths of the walks (from the traffic between doors), doors (from the finished models, else from where walks end), drives from lots to streets, steps where a walk is steeper than one in eleven, walks added so that every door is reached.

**Invented**: surfaces and joints, parking bays, all planting, and everything that stands on the ground. No real sign, name or logo is copied.
