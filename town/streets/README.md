# The ground along the streets: what the loader must know

Everything between the road and the houses of Amherst and Hadley, outside the two parts that were finished before (downtown and the campus). `out/streets.json` has the form of `town/campus/out/campus.json`, so one loader serves both. Its `about` block explains every field.

The whole is over 20 MB, so the rows are in `out/squares/<i>_<j>.json`, one file for each square kilometre, each complete in the same form. `out/streets.json` holds `about`, all `models`, the list `squares` (file, box, number of homes) and the table `streets`. Its other lists are empty. A row belongs to the square where its first point lies, so a long drive can reach into the next square: load the neighbours too.

## What is new against the campus file

| Field | Meaning |
|---|---|
| `walks[].kind` | `sidewalk`, `drive`, `lot` (parking of flats) or `front walk` |
| `walks[].src` | `recorded`, `inferred` or `invented` |
| `zones` | `{m, p}`: colour areas of the grass for the ground shader. `m`: `mown`, `meadow`, `worn`, `shade`. Paint mown and meadow first, then shade, then worn, all under the paving |
| `streets` | one row for each stretch of a street side: `sidewalk` (width in metres, or 0), `surface`, `strip` (grass between curb and sidewalk), `curb`, and where each word comes from (`sidewalk_from`, `curb_from`) |
| flat `apron` | the part of a drive in the street land |
| flat `berm` | a lip of asphalt instead of a curb stone |
| flat `rim` | the dark line of soil along an asphalt walk, 7 cm wide. It lies under the walk (`h` 0.01) |
| flat `seam` | the tar joint where a drive meets the street, a strip 14 cm wide on the edge of the street. It covers the safe margin of 4.5 cm between the two. Draw it over both |

## How light each surface must be

A walk must stand out from the road. These are linear reflectances, also in `about.surfaces`:

| Surface | Lightness | Where |
|---|---|---|
| `concrete`, `concrete_curb` | 0.33 | walks, steps, some drives and aprons |
| `granite` | 0.35 | curbs, flagstone walks |
| `gravel` | 0.27 | farm drives |
| `asphalt_old` | 0.18 | **every asphalt walk and sidewalk**, and old drives: gray, dry and worn |
| `brick` | 0.10 | some front walks |
| `asphalt` | 0.08 | drives and lots, the same as the road |
| `asphalt_patch`, `dirt` | 0.06 | aprons; the rim of asphalt walks |
| `asphalt_new` | 0.05 | drives sealed lately |
| `tar_seal` | 0.03 | the seams |

- No walk has the material `asphalt`. In the table `streets` the word `asphalt` still says what a sidewalk is made of.
- Most sidewalks outside the centre are asphalt on record (2009 survey), so they stay asphalt. Only their look has changed.
- Give an asphalt walk a crisp edge: draw the `rim` first, then the walk over it.

## Things to do in the loader

- `walks` take the place of the drives, private walks and sidewalks the game draws now. Paint `lawn` first: it is old paved ground that is grass now.
- Curbs carry `street: true`. Leave them out where the game draws its own curb.
- Narrow lanes (road type 0) are still drawn by the game. The drives here end at them.
- `trees` are the yard trees near the houses. Where the game has a tree of its own nearer than 4 m, keep one of the two.
- `joint` strips matter only near the player: leave them out beyond about 40 m.
- `placements` repeat a few models many times. Draw them as instances.
- `doors` holds one point for each home: the foot of the front steps.

## Rebuild and check

From `town/geo`:

```bash
./run.sh py ../streets/build.py
```

```bash
./run.sh py ../streets/homes.py
```

```bash
./run.sh py ../streets/base.py && ./run.sh py ../streets/lay.py && ./run.sh py ../streets/ways.py && ./run.sh py ../streets/place.py
```

```bash
./run.sh py ../streets/check.py --list
```

`data/` holds the public records in compact form, so `fetch.py` is needed only to renew them. `homes.py` is needed only when the buildings change (`data/homes.json.gz`). The caches in `out/cache` are not in the repository: delete `rows.pkl` and `surveyways.pkl` after a change in `base.py`. Pictures: `./run.sh py ../streets/pick_views.py`, then `town/streets/shots.sh`.

| File | Does |
|---|---|
| `fetch.py` | reads the public records and keeps only outlines |
| `homes.py` | runs the game's own house builder to learn where doors, steps, porches and garages are |
| `base.py` | streets, homes, lots, water and protected sites in one frame |
| `lay.py` | sidewalk, grass strip and curb of every street side |
| `ways.py` | a drive and a front walk for every home |
| `yard.py`, `world.py` | what stands and grows on each lot, with the rules of `town/campus/plan.py` |
| `place.py` | puts it together, keeps the triangle limit across squares, writes the files |
| `check.py` | the tests |
| `pick_views.py`, `view.py`, `render.py`, `shots.sh` | the pictures in `town/review/streets` |
| `models/` | makers of the 15 new models |

## What was laid out

| | |
|---|---|
| Homes served | 7,448, each with a walk from the foot of its steps to the street |
| Homes with a drive of their own | 7,035. 142 homes have none beside them: no room between walls, water or a protected site. The rest share one |
| Street sides described | 987 km: 142 km with a sidewalk, 83 km with granite curb, 118 km with an asphalt berm |
| Things on the lots | 88,000 instances of the shared and new models, 23,000 shrubs, 16,000 yard trees |

At 35 homes the walk goes to another entrance, because a deck, a neighbour's wall or a protected site closes off the front door (`doors[].kind` is `side` there). At 41 homes the game's front door opens into the building next to it; the walk goes to another door or to the middle of a free wall.

**Left out on purpose**: 320 records that the game shows as houses.

- 165 long greenhouses and tobacco barns on the lot of a home
- 119 houses with no street of the game within 400 m, most of them outside the two towns' street map
- 28 houses inside the ground of a protected building
- 8 faults of the records: a house inside another building, or in a pond

## The limits, as `check.py` tests them on the saved files

- At most 60,000 near triangles in any 100 m square, trees not counted. The squares are tested in steps of 5 m, and `place.py` keeps them under 58,000.
- Nothing of ours in a building, on a street, in water, on a protected site, or in the finished parts. No drive on a drive, no ground paved twice, no solid thing in another or on a walk.
- No colour area of the grass (`zones`, `lawn`) on a street, in water, on a protected site or in the finished parts. They do run on under the houses, which keeps their outlines simple.
- Each home is reached on foot: a body 50 cm wide walks from the front steps to the street over paved ground, with every hedge, wall, fence and other solid thing in its way.
- **One exception**: a sidewalk that is on record goes on in front of a protected house, within 6 m of the street and more than 1 m from the walls. Without that the sidewalks would have holes.
- The outline of the streets is built anew on each machine, and moves by up to 5 mm with the version of the geometry library (3 cm before `base.py` kept more points of it). So paving and colour end 4.5 cm before the street, and `check.py` fails if any is nearer than 2.5 cm. Only the curbs and the tar seams lie on the edge itself, on purpose. Tested against outlines from shapely 2.0.6, 2.1.1 and 2.2.0, and from a shifted grid: 0 overlaps.
- Overlaps under 0.03 m2 are rounding to the centimetre and are not counted.

The game's frame time was not measured here.

## Where it comes from

**Recorded**

- Amherst: drives, parking lots, sidewalks, private walks, fences, walls, hedges and single trees of the 2009 survey, with their edges made calm. The survey is from 2009: homes built later have inferred drives, and none of its fences.
- Sidewalks also from the state's road list (MassDOT) and OpenStreetMap; which side has a curb from MassDOT and the survey.
- Lots (MassGIS), heights (USGS), streets and buildings (the game's own map and records).

**Inferred**

- Material of nearly every curb, and curbs where nothing is recorded: from the type of street, the density of homes and the distance to the centre. 97 stretches where the state's list says no curb, but the sidewalk touches the road, got one.
- Surface of sidewalks that only the state's list or OpenStreetMap names.
- Drives without a record that lead to a garage the game shows; front walks without a record.
- Doors, steps and garages: from the game's own house builder, run on a 5 m height grid. The steps of a few homes can turn another way in the game.

**Invented**

- Drives of homes without a record and without a garage. This is most of Hadley, where no survey of drives was found.
- Surface of the drives (by age and size of the house), beds, shrubs, mailboxes, bins, leaf piles, pumpkins, fences of old farm lots, yard trees where the survey has none, and the colour areas of the grass. Each lot has its own fixed seed.

No owner names, sale data or house numbers are in the files. `check.py` looks for such words.

## The pictures

`town/review/streets/<place>_before.jpg` and `<place>_after.jpg`, 16 places. They are drawn in Blender, not in the game. *Before* is a reconstruction of what the game shows now: the old drives and walks on half-metre cells and a flat lawn. The houses are the game's own.

## Credits

Amherst 2009 landbase © Town of Amherst, University of Massachusetts Amherst and Infotech Enterprises Ltd., CC BY 4.0, changed. © OpenStreetMap contributors, ODbL 1.0. MassDOT road inventory. MassGIS property tax parcels. USGS 3DEP.
