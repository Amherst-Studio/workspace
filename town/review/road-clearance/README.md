# Road clearance · #415

Baseline and result are identical at base `660be3fa`. No scene edits. The eight mall
bollards intersect generated sedan paths. The clearance bar support clears by 0.713 m.
These are plan measurements, with no confirmation of runtime hazards.

From the repository root, use Python 3.11+, NumPy and Shapely 2. Run without
`--all` for track overlaps and mall bars only.

```sh
uv run --no-project --with numpy --with shapely python -B town/tools/check_road_clearance.py --all
uv run --no-project --with numpy --with shapely python -B town/tools/test_road_clearance.py
```

## Coverage

| Export | Solid placements | Trees | Lane | Connector | Entrance | Crossing |
|---|---:|---:|---:|---:|---:|---:|
| Malls | 2,983 | 2,768 | 7 | 1 | 1 | 0 |
| Downtown | 3,226 | 0 | 0 | 0 | 39 | 31 |
| Campus | 4,767 | 3,664 | 0 | 0 | 8 | 35 |
| Streets, 206 squares | 42,291 | 15,846 | 5 | 0 | 93 | 3 |

Counts are unique footprints per layer. Layers can overlap. Use zero-based
`p` placement or `t` tree indices within each JSON export. Coordinates are placement
origins in metres east and south. Downtown's young tree prefabs count as props.
The scan uses every declared solid, including movable-looking props that may be
omitted or replaced at runtime. Empty solids, shrubs and runtime scattering are outside scope.

## Mall review

| Placement | x | y | Nearest track | Gap (m) |
|---|---:|---:|---:|---:|
| 3776 | -2873.684 | 3446.948 | 11343 | -0.8196 |
| 3778 | -2860.157 | 3471.574 | 11343 | -0.7480 |
| 3782 | -2851.528 | 3442.670 | 44627 | -0.7416 |
| 3779 | -2862.719 | 3467.875 | 11343 | -0.7009 |
| 3780 | -2865.281 | 3464.175 | 11343 | -0.6532 |
| 3824 | -3418.239 | 3814.829 | 15978 | -0.6353 |
| 2020 | -3129.378 | 3599.128 | 11358 | -0.4957 |
| 3819 | -3438.167 | 3821.025 | 15978 | -0.3813 |
| 3762 | -2717.877 | 3481.435 | 11724 | +0.7130 |

Track 44627 turns left from 11341 to 11342. Seven bollards and the bar carry
drive-through flags from `town/malls/small.py`. Placement 2020 is a rear placement.
All eight bollards sample street cells in `town/map/malls.npz`. The bar's local
solid spans −1.45 to −1.15 m on X. Its support samples open ground and touches
0.087 m² of generated drive paving. All nine sample terrain differences within
0.007 m of their closest track point. None has a matched width on the nearest
service way or a mapped grade flag. Verify actual drive-through routing, front
prop substitution, collider alignment and overhead clearance in the game.

## Other leads and interpretation

* Streets guardrail `-1_-3/p205` overlaps by 0.0178 m and intersects survey
  pavement. Walls `2_1/p195`, `2_1/p201`, `2_2/p830` and mailbox `2_3/p101`
  overlap by 0.0806, 0.1588, 0.1079 and 0.3054 m, yet fall outside the corrected
  pavement strips. Check track alignment before moving roadside objects.
* The 12,206 entrance polygons from mouths, aprons and drive/gravel rings
  touch 135 props and six trees. The 578 crossing corridors from campus paths
  and generated pedestrian links touch 54 props and 15 trees. Check remaining
  usable width on site. No footprint touches the separate 1 m vicinity of
  1,367 survey crossing nodes. Nodes alone cannot describe a crossing.
* The checker reports the largest positive intersection per layer as feature
  ID and m². Of 955 island contacts, 670 are contained without a higher-priority
  flag, 283 straddle edges and two have other flags. Paving alone cannot prove
  obstruction. The 2,375 pavement-only results include parking and drive surfaces.
  Grade or placement offsets put 36 contacts in level review, including downtown
  transformer `p3662` near tunnel way 354595962.

## Measurement limits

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
  end caps. Skip nine mismatched sample counts out of 2,634 rows. Town survey
  strips touch 94 footprints, MassDOT strips six, class and same-street estimates
  zero. Edge estimates use local interpolated width. Width gaps remain unknown.
* Screen bridge and tunnel ways via `bridges.json`, `road-bridges.json` and
  `road-layers.json` with class half-widths. Terrain differences use the 4 m grids
  in `town/map` at a representative solid point plus placement offset versus the
  nearest track point. Street squares lack these grids. Terrain cannot establish
  deck heights. No geometry, images, runtime checks or acceptance claims accompany this audit.
