# Valley terrain and farm surfaces

The Unity player reads `Assets/StreamingAssets/Amherst/rural.json` alongside the survey. It applies the corrections to grading before bridges load. The rendered surface and the collision mesh sample the same heights. Border lighting uses the neighbouring triangles on both sides of each 144 m tile. Lowered bridge beds retain their own normals.

## Reproduce the terrain check

Use the matching restored Unity project, Python 3.11 or newer, NumPy, Shapely 2.1 or newer and Rasterio. Run from the workspace root. Keep the cache outside the repository. These commands read the exact [terrain input](https://github.com/Amherst-Studio/game/commit/8769c30e9e7d34fb9037601eaf745ddd49994d0f) into scratch space for comparison with the Sprint 32 stream. Fetch game main first if a shallow checkout lacks that commit.

```sh
stream=Unity/Assets/StreamingAssets/Amherst
work=$(mktemp -d)
git -C Unity show 8769c30e9e7d34fb9037601eaf745ddd49994d0f:Assets/StreamingAssets/Amherst/rural.json > "$work/expected.json"
git -C Unity show 950c6fb01428ee9adfe644e1037ecaed3dcb159d:Assets/StreamingAssets/Amherst/rural.json > "$work/previous.json"
python3 town/tools/check_terrain.py "$stream" --rural "$work/expected.json" --download-dem "$work/cache" --dem "$work/dem.npy" --csv "$work/tiles.csv"
python3 town/tools/rural.py "$stream" "$work/dem.npy" "$work/rural.json"
cmp "$work/rural.json" "$work/expected.json"
python3 town/tools/test_terrain.py "$stream" "$work/dem.npy" --rural "$work/expected.json" --previous "$work/previous.json"
```

The terrain check caches 24 GeoTIFFs and checks dimensions, orientation, bounds, coordinate system and sample validity. Reuse the cache for comparisons. A new edition of a public service or a different geometry library can change a bake. Inspect any differences before updating the game. A route reorder, road-width edit or change to footprints or grading calls for a fresh bake.

## What to inspect

The CSV has one row for each of the 218 × 150 tiles, from (-72,-59) to (145,90). X points east and Y south. The playable rectangle spans 31.392 km by 21.6 km. The first two height columns give the largest absolute rise over a cardinal 3 m edge assigned to each tile. The next column gives the largest edit. With --dem, the next column compares the ungraded game survey with the independently aligned LiDAR at 576 points per tile. The final four columns give the maximum rise along a 4.24 m mesh diagonal before and after edits, then counts of 3 m cells with a cardinal rise of at least 2 m where the corresponding ungraded cell rose less than 0.9 m. A high value deserves inspection. It may reflect survey dates, canopy, quarrying or changes to a road.

The independent check compared 18,835,200 elevations. The median absolute difference was 0.37 m and the 95th percentile was 2.18 m. The solver considers sharp transitions near grading on gentler underlying slopes where the reference surveys agree within 0.8 m at the northwest 6 m sample. It excludes mapped building buffers, bridge approaches, mapped lakes and selected custom sites. Each correction is at most 0.75 m.

The broad pass keeps a 4.4 m buffer beyond the widest pavement on a route. The refinement tests all six triangles touching a vertex against the wider end of each adjacent road segment with 10 cm clearance. It updates one of three independent groups at a time, limiting each movement by the six neighbouring heights. The bridge pass matches Overpasses.cs, where deck approaches and beds replace some grade values even outside the bridge footprint. Those vertices stay fixed.

| Common grid including bridge grading | Cells rising ≥2 m over 3 m | Of those, on gentler ground |
| --- | ---: | ---: |
| No rural corrections | 277,358 | 1,370 |
| Previous bake | 276,998 | 1,264 |
| Current bake | 276,625 | 1,227 |

The 7,988 edits cover 844 tiles and create no new cells at the 2 m threshold. The regression check inspects every changed edge in either bake, including diagonals and tile borders. It compares slopes against the preceding bake using 1.5 m per 3 m, scaling that limit by the diagonal length. The totals precede local landscaping, water, bridge decks and runtime colliders. They include real hills and deliberate road cuts. Use the per-tile counts to select places for on-foot and vehicle tests.

## Land cover and sources

- [MassGIS LiDAR terrain](https://www.mass.gov/info-details/massgis-data-lidar-terrain-data) supplies the independent bare-earth check. The game keeps its USGS 3DEP base heights. The exporter samples the 2013–2021 float DEM in WGS84 at the centres of the game survey pixels.
- [MassGIS 2025 spring aerial imagery](https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery) supplies [colour-infrared field evidence](https://massgis.maps.arcgis.com/apps/mapviewer/index.html?layers=7fe956c5efa34ddf9755623e17a32141). The 64 sampled bearings and 19 visible lane segments in rural.py use original zoom 17 pixels, X east and Y south. Each bearing identifies one point inside the field. Compare the original tile at [zoom 17](https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025_CIR/MapServer/tile/17/48447/39113) using the last two URL components in Y, X order. A bearing describes the local texture and can vary within a parcel. Lane width is an estimated 3.2 m. Segments do not imply a connection beyond the image, a routing link or public access.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. The route indices reference the matching road survey and 336 entries tagged as loose surfaces. Field runs encode direction clockwise from north plus one, reserving zero for no field. Where individual rows were not measured the estimate follows the long side of the minimum rotated field rectangle. Rows use a visual spacing of 1.8 m.
- The existing NOAA C-CAP pixels separate cultivated fields, pasture, grassland and woodland. A planting run is only a candidate. The game checks the original farm fill and cultivated class at each tuft and still applies the usual building and pavement exclusions. [Existing farm structures](../geo/FARMS.md) have their own modelling pipeline.
