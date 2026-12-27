# Valley terrain and farm surfaces

The Unity player reads `Assets/StreamingAssets/Amherst/rural.json` alongside the survey. It applies the corrections to grading before bridges load. The rendered surface and the collision mesh sample the same heights. Border lighting uses the neighbouring triangles on both sides of each 144 m tile. Lowered bridge beds retain their own normals.

## Reproduce the terrain check

Use the matching restored Unity project, Python 3.11 or newer, NumPy, Shapely 2.1 or newer and Rasterio. Run from the workspace root. Keep the cache outside the repository. Use matching game and workspace revisions with the surveyed field update. The comparison uses two earlier terrain revisions. Fetch game main first if the Unity checkout lacks them. The aerial review also uses Pillow and SciPy.

```sh
stream=Unity/Assets/StreamingAssets/Amherst
work=$(mktemp -d)
cp "$stream/rural.json" "$work/expected.json"
git -C Unity show 8769c30e9e7d34fb9037601eaf745ddd49994d0f:Assets/StreamingAssets/Amherst/rural.json > "$work/previous.json"
git -C Unity show b4d7b4d8252e3cf870d375d35144443e91530712:Assets/StreamingAssets/Amherst/rural.json > "$work/verges.json"
python3 town/tools/check_terrain.py "$stream" --rural "$work/expected.json" --download-dem "$work/cache" --dem "$work/dem.npy" --csv "$work/tiles.csv"
python3 town/tools/terrain_review.py "$work/fine"
python3 town/tools/rural.py "$stream" "$work/dem.npy" "$work/rural.json"
cmp "$work/rural.json" "$work/expected.json"
python3 town/tools/test_terrain.py "$stream" "$work/dem.npy" --rural "$work/expected.json" --previous "$work/previous.json"
python3 town/tools/test_crossings.py "$stream" "$work/verges.json" "$work/expected.json" "$work/crossings.csv"
```

The terrain check caches 24 GeoTIFFs and checks dimensions, orientation, bounds, coordinate system and sample validity. Reuse the cache for comparisons. A new edition of a public service or a different geometry library can change a bake. Inspect any differences before updating the game. A route reorder, road-width edit or change to footprints or grading calls for a fresh bake.

## What to inspect

The CSV has one row for each of the 218 × 150 tiles, from (-72,-59) to (145,90). X points east and Y south. The playable rectangle spans 31.392 km by 21.6 km. The first two height columns give the largest absolute rise over a cardinal 3 m edge assigned to each tile. The next column gives the largest edit. With --dem, the next column compares the ungraded game survey with the independently aligned LiDAR at 576 points per tile. The final four columns give the maximum rise along a 4.24 m mesh diagonal before and after edits, then counts of 3 m cells with a cardinal rise of at least 2 m where the corresponding ungraded cell rose less than 0.9 m. A high value deserves inspection. It may reflect survey dates, canopy, quarrying or changes to a road.

The independent check compared 18,835,200 elevations. The median absolute difference was 0.37 m and the 95th percentile was 2.18 m. The solver considers sharp transitions near grading on gentler underlying slopes where the reference surveys agree within 0.8 m at the northwest 6 m sample. It excludes mapped building buffers, bridge approaches, mapped lakes and selected custom sites. Each correction is at most 0.75 m.

The broad pass keeps a 4.4 m buffer beyond the widest pavement on a route. The refinement tests all six triangles touching a vertex against the wider end of each adjacent road segment with 10 cm clearance. It updates one of three independent groups at a time, limiting each movement by the six neighbouring heights. The bridge pass matches Overpasses.cs, where deck approaches and beds replace some grade values even outside the bridge footprint. Those vertices stay fixed.

| Common grid including bridge grading | Cells rising ≥2 m over 3 m | Of those, on gentler ground |
| --- | ---: | ---: |
| No rural corrections | 277,358 | 1,370 |
| Before verge refinement | 276,998 | 1,264 |
| Verge refinement | 276,625 | 1,227 |
| 1 m survey review | 276,475 | 1,080 |
| Exposed road cuts | 276,356 | 963 |

The 8,393 edits cover 862 tiles and create no new cells at the 2 m threshold. The regression check inspects every changed edge in either bake, including diagonals and tile borders. It compares slopes against the preceding bake using 1.5 m per 3 m, scaling that limit by the diagonal length. The totals precede local landscaping, water, bridge decks and runtime colliders. They include real hills and deliberate road cuts. Use the per-tile counts to select places for on-foot and vehicle tests.

## Review of the 1,227 flagged cells

[The review table](terrain_review.csv) records the strongest east or south edge in each flagged cell of the preceding bake. Heights and rises are in millimetres. Each endpoint carries its own constraint. B marks a bridge grade, P pavement, S a structure or water buffer, C custom terrain, D a disagreement at the older 6 m comparison point and R a location open to review. Preserve both constraints when they differ.

The review command checks 130 additional MassGIS windows against all 2,454 endpoints. Cache these separately from the broad survey. Each 1 m sample sits at a lattice point. The CSV also records the median of its 5 × 5 neighbourhood. Only D and R points qualify for another look. The point and median must both agree with the ungraded height within 0.8 m. The rise between endpoints must be under 0.9 m in both comparisons. The bake checks live exclusions again and bounds each movement against all six mesh neighbours. If the source survey, grading or roads change, review the flagged set again.

Of the original cells, 147 fell below the threshold, 48 improved but still reach it and 1,032 stayed unchanged. The remaining count includes deliberate grade changes. A cell count alone cannot establish walkability.

## Exposed road cuts

The next pass looks at the remaining 1,080 cells on 203 tiles. The local point and median need not agree with the old coarse survey. Each new offset must move the current graded height toward both observations and stop at or before the closer one. The 75 cm cap, bridge locks, building and shore buffers, custom sites and pavement exclusions still apply. The solver limits movement against all six adjacent mesh edges in half millimetres so a rounding difference cannot move a step onto the next triangle.

The bake adds 158 offsets. Of the 1,080 cells, 117 now fall below 2 m and 32 more have a smaller maximum rise. The other 931 retain their previous maximum. The comparison script checks both directions of the grid from each original cell. Its CSV includes all 1,303 steep edges, including both edges of 223 cells. A row name such as `c907S` identifies the south edge starting at review location 907.

## Connecticut River crossings

The older blue land-cover pixels could block a car or a pedestrian without a rendered river surface. The riverbank bake uses nine connected reaches from the source map, removes the mapped island park and farm overlaps, and preserves the existing estuary. It fits a plane through the median MassGIS heights in 43 strips along the river. The 95th percentile error across those strip medians is 9 cm. The plane describes a representative stage. Seasonal water levels and underwater depths are not surveyed here.

Run from the workspace root after the terrain comparison above. The game directory must contain the selected `rural.json` and restored map assets. The river grades depend on that stream, the survey, route widths, grading, footprints and bridge locks. Rebuild and retest when any of those inputs change.

```sh
python3 town/tools/riverbanks.py "$stream" "$work/dem.npy" "$work/riverbanks.bin"
python3 town/tools/test_riverbanks.py "$stream" "$work/riverbanks.bin" --dem "$work/dem.npy"
```

The compressed RIV1 file carries the river level and slope, signed coast distances in decimetres, bed adjustments in millimetres and surface triangles. The water mesh follows the zero contour of the same triangles used for shore contact. Mapped island and farm interiors above river stage override the old blue mask. The normal cut limit is 2.2 m. In the upstream reaches the original survey often places water about 2 m above the MassGIS surface. Where the independent sample is within 50 cm of the fitted stage and inside the mapped channel, the bake can cut up to 4.4 m to accommodate that difference and the underwater bed. Upward changes are capped at 75 cm. It leaves road triangles and bridge anchors in place. The checker reads every page and triangle, tests shoreline coverage between grid points, checks the original estuary mask, and compares every changed edge with the preceding terrain. Counts for the river test include the baked river relief and precede the remaining authored sites.

For game QA use a graphics-enabled test player with `-detail -shotTour` and `AMHERST_SHOTS` set to a CSV from `test_crossings.py`. Divide the list into geographically adjacent batches to bound streaming memory. The crossing mode records both walking directions without screenshots. The coast mode starts the car at 9 m/s along a supplied eye-to-aim segment. Keep coast endpoints within the mapped road and allow for the full length of the car. Check log coverage, forward progress, lateral drift, height steps, resets, obstacles, impact counts and speed losses. The survey completion message only confirms that every row ran.

## Tributaries

After verifying the main river, use the matching player stream and DEM to check the five mapped tributaries. The small channels use local terrain estimates for the surface. Their low banks can stay dry. Keep the channel geometry and the player contact data together.

```sh
python3 town/tools/streams.py "$stream" "$work/dem.npy" "$work/streams.bin"
python3 town/tools/test_streams.py "$stream" "$work/streams.bin"
```

## Driving the approaches

The [approach list](terrain_drives.csv) links each of the 1,080 review cells to a nearby road segment. Test the off-road edge separately on foot. The car follows a short, straight course between two points on the road. Its path can be up to 27 m from the flagged grid corner. Road IDs refer to the matching routes.bin. Spot IDs refer to terrain_review.csv.

After generating crossings.csv, export both directions for each approach to a fresh directory.

```sh
python3 town/tools/terrain_drives.py "$stream" "$work/crossings.csv" "$work/drives" --pairs 15
```

The exporter validates coverage, road alignment and the automatic return margin before writing 626 runs in paired batches. Use each CSV as the ShotTour list. Keep the full player log. An impact, map-rule response, loss of wheel support, abrupt speed change, unexpected starting position or incomplete run warrants a closer look. Inspect the actual deck at overpasses. The grade of the ground under the deck can be very different. On the Power Plant Road approach the garage footprint is closed. The mapped service road ends at the building.

## Farm polygons and tracks

[Field decisions](parcel_fields.csv) follow the 591 farm polygons in map order. These are land-use shapes. One farm business can have several shapes. Each row records the area inside the playable rectangle, a zoom 17 tile and a pixel near the centre of the largest inscribed circle. A separate visual review in 24 Codex Cloud batches classified the centre. R indicates parallel rows, G grass or pasture, O open ground with unclear texture, T trees, B buildings or yard and U uncertain. A visual reading describes that point alone.

The second measurement uses 64 × 64 pixel windows spaced 32 pixels apart within each tile. Centres must be at least 18 m inside the shape and match both the farm fill and cultivated cover. The script measures the orientation of repeated texture with a Fourier transform and averages doubled angles so opposite row directions agree. It requires six or more directional patches, a mean vector length of at least 0.95 and a visual row bearing within 12 degrees. The script preserves 64 earlier directions, accepts 85 additional bearings and leaves 442 estimates based on shape. A row direction says nothing about crop type or season.

The commands below replay the image measurements against the stored visual readings. Download missing tiles once or use a cache of original 256 × 256 JPEGs named `detail-X-Y.jpg`. If a shape or aerial changes, inspect the location again. A changed field decision requires a fresh rural.json bake.

```sh
python3 town/tools/parcel_fields.py "$stream" "$work/aerial" "$work/fields.csv" --download-missing
cmp "$work/fields.csv" town/tools/parcel_fields.csv
git -C Unity show f94633d2a4e92c371686a021b572ab6bdaa9c5fc:Assets/StreamingAssets/Amherst/rural.json > "$work/before-fields.json"
python3 town/tools/test_parcel_fields.py "$work/expected.json" --previous "$work/before-fields.json"
python3 town/tools/test_field_tracks.py "$stream" --rural "$work/expected.json"
```

The 58 lane traces cover 8.82 km, including 39 additional traces. The checker tests the 1.6 m half-width and one metre of blending against roads, pavement, buildings and water. It also checks which tiles need each segment, including shared borders. The game uses the same surface for the tyre tracks, grip and grass clearance. No lane creates a fence or collider. Cultivated fields grow in raised rows and mapped pasture grows in uneven stands. Lawns, road verges, building buffers and maintained playing fields keep their existing exclusions.

## Build handoff

Use a game revision with the 58 lane traces and both water streams. Refresh the [38 Amherst farm exteriors](../geo/FARMS.md#amherst-agricultural-buildings) in the same shell directory used for the release pack. A cached shell directory from before [workspace #409](https://github.com/Amherst-Studio/workspace/pull/409) can still give both reviewed barns house geometry. Before packing, rebuild these two shells into the staging directory used by the packer. Set SHELLS to the absolute path of that staging directory.

```sh
town/geo/run.sh py town/geo/engine/compile.py --out "${SHELLS:?set the staging shell directory}" ma-111099_904418 ma-112340_906565
```

Repack the town and regenerate its ground edges together. After staging the game stream and restoring assets, set `player_stream` to the player's `StreamingAssets/Amherst` directory and run the check below. Use the expected file from the reproduction steps or export it from the newer game revision selected for release.

```sh
python3 town/tools/check_terrain_pack.py "$player_stream" "$work/expected.json"
```

The check reads the actual near and far triangle counts at both record origins in `fabric.bin` and compares `rural.json` byte for byte. A later redesign or landmark replacement needs fresh visual review and updated reference counts. This check does not validate the rest of the archive or change the release pin.

## Land cover and sources

- [MassGIS LiDAR terrain](https://www.mass.gov/info-details/massgis-data-lidar-terrain-data) supplies the independent bare-earth check. The game keeps its USGS 3DEP base heights. The exporter samples the 2013–2021 float DEM in WGS84 at the centres of the game survey pixels.
- [MassGIS 2025 spring aerial imagery](https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery) supplies [colour-infrared field evidence](https://massgis.maps.arcgis.com/apps/mapviewer/index.html?layers=7fe956c5efa34ddf9755623e17a32141). The first 64 sampled bearings and all 58 visible lane segments in rural.py use original zoom 17 pixels, X east and Y south. Each bearing identifies one point inside the field. Compare the original tile at [zoom 17](https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025_CIR/MapServer/tile/17/48447/39113) using the last two URL components in Y, X order. A bearing describes the local texture and can vary within a parcel. Lane width is an estimated 3.2 m. Segments do not imply a connection beyond the image, a routing link or public access.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. The route indices reference the matching road survey and 336 entries tagged as loose surfaces. Field runs encode direction clockwise from north plus one, reserving zero for no field. Where individual rows were not measured the estimate follows the long side of the minimum rotated field rectangle. Rows use a visual spacing of 1.8 m.
- The existing NOAA C-CAP pixels separate cultivated fields, pasture, grassland and woodland. A planting run is only a candidate. The game checks the original farm fill and cultivated class at each tuft and still applies the usual building and pavement exclusions. [Existing farm structures](../geo/FARMS.md) have their own modelling pipeline.
