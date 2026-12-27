# Road clearance · #455 and #415

18 placements moved, none removed. [Individual decisions](review.tsv) cover
the 13 track hits, 142 entrance contacts, 69 crossing contacts and one
clearance-bar control on main at `b11a927a`. Of those 225, 207 stay.
The full baseline has 3,586 distinct results including the bar. The other
3,361 are context only. The full check prints a reason for every stay,
including those paving, island and grade results.

PR #421 used an earlier parking layout with 141 entrance contacts. The
downtown parking update on main changed the wheel stops touching flat559
from three to four. The ledger pairs the two shifted stops by bay position,
retains p908 as p907 and marks the additional p889 with a dash. Its pr421
column gives the old index within the same export, including objects
renumbered downstream. Positions are east and south in metres on main
and in this change. Gaps are signed metres to the nearest sedan sweep.

## Reproduce

From the repository root with Python 3.11+, NumPy and Shapely 2, run

```sh
uv run --no-project --with numpy --with shapely python -B town/tools/check_road_clearance.py --all --verify --before
uv run --no-project --with numpy --with shapely python -B town/tools/check_road_clearance.py --all --verify
uv run --no-project --with numpy --with shapely python -B town/tools/test_road_clearance.py
```

The first command translates the 18 changed footprints back in memory.
Its 3,586 measurement lines match the independent run on main with #421
at `9e2f7ccd` before integrating the two draft branches. The second uses
the checked-in exports, including moved objects now outside all layers.
Omit both review flags for an exploratory scan of a new layout.

## Before and after

| Export | Solids | Trees | Lane | Connector | Entrance | Crossing |
|---|---:|---:|---:|---:|---:|---:|
| Malls | 2,983 | 2,768 | 7 → 0 | 1 → 0 | 1 → 1 | 0 → 0 |
| Downtown | 3,225 | 0 | 0 → 0 | 0 → 0 | 40 → 32 | 31 → 31 |
| Campus | 4,767 | 3,664 | 0 → 0 | 0 → 0 | 8 → 8 | 35 → 35 |
| Streets, 206 squares | 42,291 | 15,846 | 5 → 3 | 0 → 0 | 93 → 93 | 3 → 3 |
| Total | 53,266 | 22,278 | 12 → 3 | 1 → 0 | 142 → 134 | 69 → 69 |

Contacts count once per footprint per layer. Survey contacts fell from
94 to 93. State strips stayed at six, grade at one, islands at 955 and
crossing nodes at zero. Drive paving went from 2,982 to 2,977, including
three posts now on generated paving outside street polygons. Paving
includes lots and service areas. It does not establish a traffic route.

## Placement decisions

* Keep all eight mall posts in their original order. Four guard the fixtures
  from #428. Rear post p2020 moves 3.85 m to the service margin. The three
  parallel posts p3778–3780 move together 7.10 m to the opposite verge,
  the shortest passing group offset sampled on a 5 cm radial grid at 3°
  intervals with a 0.35 m street margin. The near side meets the building.
  All eight clear the street polygon by at least 0.35 m and the nominal
  sweep by at least 1.71 m. The offset bar support p3762 stays at +0.713 m.
* Keep the #435 mailbox setback. Move the isolated guardrail 0.77 m away
  from way 675261236. It overlapped 0.625 m² of survey pavement and now
  clears the sweep by 0.725 m. Walls 2_1/p195 and p201 beside way 9057451
  and 2_2/p830 beside way 9057790 do not touch survey strips. Their track
  overlaps of 0.081–0.159 m remain unresolved. Review tracks 2540 and
  3384 against the corrected pavement before changing walls or paths.
* Subtract all intersecting solids together and erode the remaining drive
  polygon by 0.925 m. Each of aprons 2193, 2264 and 2362 previously split
  into two sedan-centre regions. Each now has one. The bench and planter
  moved together, as did the four bins. The transformer and loose items
  moved individually. Retain parking stops, edge clips and yard objects
  where the source ring lacks corresponding exported drive paving.
* For every touched crossing path and link, subtract all solids and erode
  by half the tested width. Require one component reaching both end caps
  within the remaining radius. All pass at 1.3 m. Ledger widths use the
  minimum across touched links, tested in 0.1 m steps up to 2 m. These
  model solid footprints only. Including raised islands as impermeable
  also flags umass-core/link2172 at 1.2 m. Leave the island equipment
  in place and verify the intended pedestrian route there.
* Placement replay against main changed coordinates only. Moved solids
  clear mapped building footprints by at least 2.19 m and protected ones
  by at least 2.70 m. No moved downtown or mall footprint intersects a
  protected front zone from dt.py. No roads, curbs or buildings changed.

## Measurement limits

The disc tests screen local width and connectivity. They cannot establish
turning space, actual pedestrian destinations or ADA compliance. No packed
map rebuild, game run, rendered alignment, collider comparison, overhead
clearance, sight-line replay or full vehicle corner sweep was performed.
Runtime substitutions, scattering, shrubs and models without solids are
outside the audit. The tree and terrain approximations below still apply.

* Follow `town/downtown/dt.py` and `town/streets/check.py` for scaled, rotated
  local solid rectangles. Tree discs approximate the basal radius from buried
  LOD0 bark vertices below −0.2 m in `town/flora/out3`, scaled to placed height.
  They omit branch spread, trunk lean and slope tilt.
* Decode `town/people/out/roads.bin` as written by `lanes.py`. Gap equals minimum
  footprint distance to 18,372 lane and 33,737 connector polylines minus 0.925 m.
  Negative means overlap. This width sweep omits body length and corner swing.
  Track IDs belong to this bake. Connector refs identify incoming and outgoing
  tracks, lane refs identify edge and lane.
* Pair `src/map.json` and `road-survey.json` by index (OpenStreetMap contributors,
  ODbL). Nearest way is spatial context. Apply `street-lines.json` corrections
  only to pavement. Taper `street-widths.json` across straight segments without
  end caps. Skip nine mismatched sample counts out of 2,634 rows.
  Widths on the affected mall service ways are unknown.
* Grade flags use bridges.json, road-bridges.json and road-layers.json
  with class half-widths. Terrain differences use a representative solid
  point plus offset and the closest track point on 4 m grids. Street
  squares lack these grids and terrain cannot establish deck heights.
