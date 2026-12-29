# World inspection

Run these checks on a restored workspace and a fresh output path. Use Python 3.12 with NumPy, SciPy, Pillow and Shapely 2.1+. Keep local reports outside version control.

## Terrain and buildings

Run `python3 town/tools/world_inspector.py STREAM OUT` on the player’s StreamingAssets/Amherst folder. The SVG shows valley tiles from north to south. Hover a tile for counts. Red means the rural adjustments introduced an edge rising at least 2 metres per 3 metres. Orange means an edge that steep sits on gentler survey terrain. Teal indicates other steep terrain, and pale tiles have no steep edges. Only a new threshold crossing fails this command. The heatmap uses the existing pre-site survey and bridge model in [terrain.md](terrain.md). Runtime landscaping, lake extensions, scenery and physics require player validation.

`edges.csv` lists the start coordinate in game metres and the direction of each suspect edge. Positive z points south. Cardinal and southwest edges are checked separately. The threshold scales with edge length. `shells.csv` identifies packed building indices with identical footprints, other overlaps over 0.25 square metres, missing near geometry, invalid rings or near geometry starting more than 25 cm above its building datum. Review these as candidates. A kit replacement can supply support, and footprint intersections can be intentional.

For each above-datum warning, `support.csv` checks the distinct positions referenced by near-mesh triangles against the graded survey. It uses the same diagonal and building datum calculation as the game. A negative minimum indicates that part of the mesh reaches below grade. This leaves possible downhill gaps, kit pieces, and site-specific landscaping for in-game review. A row marked `outside_survey` has an uncovered sample and no clearance estimate.

The road and edge planners omit buried service spurs listed in `overpasses.bin`. The player removes these links from its surface network. The route manifest lists the excluded IDs and preserves every other road index.

To prioritize the steep edges closest to roads, run `python3 town/tools/road_edge_probes.py STREAM OUT PROBES` with the inspector output and a fresh probe directory. Each edge within four metres of one or more road centerlines gets one crossing in `walk.csv`. The player tests both directions. Use `roads.csv` to find the matching road indices, nearest first. A crossing can hit the bank below a bridge. Check the actual driving surface before changing grade.

Run `python3 town/tools/dirt_probes.py STREAM OUTPUT --limit 12` to prioritize dirt-road drives. The tool samples the graded centerline every 75 cm or less. It selects the steepest sampled span per road and exports both driving directions for the highest-ranked roads to `coast.csv`. Check `grades.csv` for uncovered spans and `short.csv` for links below the player minimum. A steep grade alone does not establish a collision.

## Agriculture

Run `python3 town/tools/field_review.py STREAM OUT/fields.csv` to verify the packed field runs against the current parcel rules. Supply `--observations FILE` for a second imagery pass using the format in the module docstring. Retain the imagery edition with the report. Review uncertain cases before changing rows, trees or exclusions.

## Traversal and performance

Use `world_routes.py plan` to create batches and `world_routes.py check` to reconcile the corresponding TerrainProbe logs. See the module docstring for player flags. Include the crossing CSV from the terrain check for the additional walking cases. Inspect short-links.csv separately. Each straight probe covers one piece of a polyline. A complete set still needs human cornering and traffic tests.

Use the 100 cameras in `world_views.csv` and the guided drive with `world_perf.py`. Capture comparable baseline and candidate logs at matching quality, resolution and hardware. Keep the build revision and stream hashes alongside each log. A release player omits the test harness. Never use an older test player as evidence of final release performance.

## After each map update

Run the following after packaging. Export REVIEWED from the selected game commit before staging. STREAM is the final player’s StreamingAssets/Amherst directory. STAGE is the independent carriageway output. For a build without a separate road stage, omit that option.

```sh
python3 town/tools/world_release.py "$PROJECT" "$STREAM" "$REVIEWED" "$REPORT" --roads "$STAGE"
```

Use a fresh report directory. The command compares the complete map file list and SHA-256 values, checks the two project road resources against the stage, runs the protected building guard and farm pack check, then creates the map and field reports. The hash file appears only on success. This checks the streamed map. Unity bundles, renderer behaviour and physics require their own evidence.
