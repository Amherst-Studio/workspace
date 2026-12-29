# Amherst water fleet

The target is the Massachusetts municipality of Amherst. This independent source pack is for building water, banks, bridges and culvert geometry. The existing map extends outside town. Preserve the Connecticut River, lakes, hand-authored areas and bridges elsewhere. Fort River at the Norwottuck trail and South East Street uses Amherst-Studio/game #225. The continuous channel follows that hand-authored alignment under the original trail deck.

## Rebuild the game assets

Run from this directory using Python 3.11 or newer with Shapely 2.1 and the workspace src folder present. A full bake uses survey.bin and grading.bin from the restored Unity map. Set GAME to your game checkout. Generate a new file for comparison before replacing an asset.

```sh
export AMHERST_TERRAIN="$GAME/Assets/StreamingAssets/Amherst"
export AMHERST_RIVER_ASSET="$GAME/Assets/StreamingAssets/RiverAtlas.bytes"
export AMHERST_FORT_ASSET="$GAME/Assets/StreamingAssets/FortFlow.bytes"
python3 -B check.py
python3 -B jobs/verify.py
python3 -B bake.py "$AMHERST_TERRAIN" "$(mktemp -d)/RiverAtlas.bytes"
python3 -B fort.py "$AMHERST_TERRAIN" "$(mktemp -d)/FortFlow.bytes"
python3 -B -m unittest discover -s tests
```

The job verifier checks the shared prototype. The game bake adds a separate reviewed set of seven structures using the [FHWA Massachusetts 2024 bridge inventory](https://www.fhwa.dot.gov/bridge/nbi/2024/delimited/MA24.txt), fields 008, 045, 049 and 052. Six road bridges use the full deck dimensions. A08027 is a culvert with an estimated width from the pavement. Support spacing, ground clearance and water levels remain game estimates. The existing road surface carries traffic.

FortFlow.bytes and RiverAtlas.bytes ship together. The atlas excludes the six Fort lines, connecting pool P642.0 and downstream polygon P10362.0. The dedicated export follows the Fort for 10.59 km from the upstream limit of the mapped line to the Amherst boundary. course.py connects the lines and extracts the polygon axis. stage.py fits a downhill profile excluding the road grades. roads.py finds crossings with the source road graph. fort.py fits the bed, preserves road contact and maps the ripple coordinates along the channel. The flow and depth model is for gameplay. It does not predict discharge or flooding.

FRT1 begins with the magic and three little-endian int32 counts. Grid nodes use two signed int16 indices in 3 m units, float32 bed, stage and two texture coordinates, then a byte with bit 0 for a water quad and bit 1 for a separate road surface. Six float32 values per planting station give position, tangent, half width and stage. Six per crossing give position, road direction, span and width. Norwottuck remains hand built. The export checks the four additional road crossings and centerline depth between every pair of stations.

The RIV1 file holds bounded bed adjustments in millimetres, six rail pairs and triangle batches grouped by 144 m tile and material. The player uses the same surface triangles for water queries. Flow is an estimate for shader animation. Intermittent channels, unresolved sites, marsh masks and nine basins with uncertain grades stay out of open water. Check the asset against the intended survey and grading files after terrain edits.

## Evidence

- [MassGIS municipal areas](https://services1.arcgis.com/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Municipalities/FeatureServer/1) queried for AMHERST. Town outline and clipping boundary.
- [MassDEP / MassGIS 1:25,000 hydrography](https://www.mass.gov/info-details/massgis-data-massdep-hydrography-125000), [source layers 0 and 1](https://services1.arcgis.com/hGdibHYSPO59RG1h/arcgis/rest/services/1_25_000_USGS_MassDEP_Hydrography/FeatureServer). Clipped to town. Stream arc 4, intermittent 5. Area codes 6 open water including wide river, 1 reservoir, 2 wetland. Wetlands and intermittent channels must not become uniformly deep blue water.
- [MassDOT Bridge Points](https://gis.massdot.state.ma.us/arcgis/rest/services/Roads/Bridges/FeatureServer/0). Preserve department IDs. Category can differ from structural form. 25 over water and two trail crossings over roads. Length is the source field, zero is unknown. Verify dimensions and units and road alignment before using it. No arch count, pier placement or invert depth inferred as survey facts. Treat year and structure codes as clues. Do not turn a culvert into a decorative open bridge.
- [MassGIS aerials](https://www.mass.gov/info-details/massgis-data-2023-aerial-imagery) and [lidar](https://www.mass.gov/info-details/massgis-data-lidar-terrain-data) can refine outlines. Use public data only. Distinguish what was checked from estimates. The USGS Stream Crossings Project select-sites layer yielded zero local points. No substitute designs.
- Game roads from src/map.json, © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright), indexed at workspace commit 16f87f29. Retain source attribution and ODbL for derived road data. No raw imagery. Local heights from the six-metre game survey, not measurements of the bottom. Snapshot 2026-12-28.

## Data contract

atlas.json contains game metres x east, second coordinate south. Longitude = x / 82350 - 72.515, latitude = 42.39 - south / 111090. Unity position (x, height, -south). IDs use source object ID plus clipped component index for lines and polygons. Stable within this snapshot. No coordinate order implies flow. A point in survey is [x,south,left12,left6,centre,right6,right12] with heights in metres relative to the game datum. Offsets use normal (-dy,dx) at positive distance. Interpolate only for layout. A DEM can contain decks, dry or flat surfaces. Do not lower a road to open a stream. Use a separate bed, road deck, opening and collision plan.

Structures have xy and roads = up to four [distance,src/map.json road index,road name,road class] hints within 80 m. Candidates are geometric point intersections of game roads and mapped linear channels over 40 m from any water inventory point. They can repeat, be off axis, be paths, be underground or be survey errors. Do not promote any to confirmed without evidence. The search can miss crossings close together and on wide polygons. Use all nearby data for context, emit only owned IDs, retain uncertainty.

## Job interface

Use portable Python 3.11+ and the standard library for generated tools and tests. Each worker owns only jobs/NAME.py and tests/test_NAME.py here. Load data via the path of this file. No import-time writes. Test with python3 -m unittest discover -s tests -p 'test_NAME.py' from this directory. Generate at runtime, no large checked-in result dumps. Record provenance and assumptions in the module docstring. No placeholder implementations.

Six spatial jobs named mill, eastman, central, fort, hop and south each implement build(atlas) returning a list of plain dictionaries, exactly one per owned id from streams, areas, structures and candidates. Respect owner even across boundaries. Each result includes id, status (ready, review or protect), evidence (list of strings) and notes (string). Include the following extra fields per record. Unknown dimensions may be null. 'ready' is an input for a prototype only.

- Streams add direction (1 in given order, -1 reverse, 0 unresolved), width_m (full width estimate or null), regime (flowing, intermittent or protected). Derive from survey, named network continuity and actual checks. Avoid reversing tributaries into headwaters. Flag slopes with poor survey support. Give meaningful per-reach rules and explicit overrides where evidence warrants them.
- Areas add treatment (open, river, wetland or protected). Preserve holes and distinguish wide channels from still water.
- Structures add form (truss, girder, slab, culvert, other or unknown), road_index (integer or null), bearing_deg (clockwise from north or null), span_m (or null). Verify against map alignments and nearby context. Set review or protect if uncertain. A08031 is the Norwottuck deck truss. A08004 is South East Street over Fort River, currently backed by road fill. A08015 is the separate bike crossing over that street. Protect existing custom geometry including Mill River and #225 and give a usable replacement plan for blocked openings.
- Candidates add disposition (inspect, duplicate, exclude). No automatic construction from an unverified point. Flag potential omissions on nominated road or trail geometry in the notes.

Four shared tools below own separate files, with no dependency on another session being finished. Test on realistic fixture inputs and the supplied atlas when possible.

- hydraulics.build(atlas, records) returns dict keyed by stream id, each with samples, flags and active. Each sample is [x,south,bed_y,water_y,vx,vsouth,width_m] in original survey order, velocity in m/s. Preserve connection levels, separate grade from channel, reject nonfinite output, flag assumptions. Dry, protected or unresolved channels require safe explicit handling.
- surface.build(atlas, records, channels) returns a list of mesh objects for water ribbons, banks and areas. Preserve wetland masks and holes. Include flow metadata and edge distance. Never silently fill protected or unresolved patches.
- structures.build(atlas, records) returns mesh objects for structural parts. Bridge decks and piers, truss/girder/slab members and culvert walls need distinct roles and open interior space. Use verified alignment and dimensions. No duplicate generation for protected or unverified records.
- Both mesh tools use dicts with id, role, vertices (lists of [x,y,-south] in Unity space), triangles (lists of index triples), material (name), and optional extra fields including flow. Avoid degenerate triangles.
- verify.run(atlas, records, channels, meshes) returns a list of human-readable issues. Also supply a command-line orchestrator for the above interfaces, reporting missing jobs, data gaps, count and bounds checks, export to a requested scratch path only and fail on unsafe results. No binaries or claims that Unity has consumed these meshes.
