# Amherst · The Long Way Home

## Decision

Build the main game as an Apple Silicon application in Unity 6.7 LTS, using C#, HDRP and Metal. The goal is to let someone revisit Amherst at a familiar pace, with no subscription, asset purchase or per-play service charge. The [Unity Personal plan](https://unity.com/products/unity-personal) is proprietary and subject to Unity’s eligibility conditions. The project uses the free tier. Nothing in the driving simulation needs a map key or a live web service.

The browser game is an offline companion and shares its map and some models with Unity. The earlier Godot files under `native/` are retained for reference. Its data directory serves as staging for the shared map pack. The Unity player has no Godot runtime dependency.

## LindenBrookside

The [native build](Amherst%20LindenBrookside.app) comes from the verified local source version `.source-versions/linden-brook-02`. Its parent for the build overlay is `linden-pond-01`. The working Unity tree stays on Gables after each build. [The build and verification guide](scripts/field/brook/README.md) records the two passes, 150 player captures, source and asset checks, and test limits.

Street identifiers and surveyed geometry stay fixed. Traffic advances by the distance its axle travels along the offset lane. The [motion check](scripts/field/brook/LANE.md) exercises the curve on Pine Street and a same-street join near Eastman Lane. The two school paint meshes are separate surface overlays. Original property geometry, collisions, grades, all 23 streams and the UnityFS data archive match the previous release. The [blue house survey](scripts/field/brook/research/4579/return/README.md) records a remaining approach conflict. Its partial solution stays outside the player.

## LindenPond

[The signed release](Amherst%20LindenPond.app) carries Hawthorn’s exact archived UnityFS data and all 23 streams. The [release notes and validation](scripts/field/linden/README.md) describe the car materials, steering, pedestrian contact, Pine Street traffic, garden and Puffer’s Pond activity. The sandbox test walks from State Street, then uses a northern test location to exercise the second shore. The player stores beach records separately from route and chapter progress. All runtime changes are versioned in [the Linden overlay](scripts/field/linden/pond/) and the installed project is in `.source-versions/linden-pond-01`. A plain build from the restored working Unity directory will produce the older Gables world.

## Hawthorn

The [Hawthorn project](scripts/field/hawthorn/README.md) replaces one specific Cherry Lane house and its site contacts using measured town structure 4591 and the 2015 roof returns. The [migration contract](scripts/field/gables/migration/README.md) ties the source ID, retired deck, actual packed replacement, walks and collision geometry together. The former house, raw proposal, adjusted texture coordinates and final player are separate artifacts. Preserve each when changing future emitters.

## Gables

[Gables](Amherst%20Gables.app) keeps the original seven house and deck meshes when the Cherry props retire at 795 m. The renderer assigns every property one owner, splitting 51,208 authored triangles from the original packets after contact extraction. The old home slots remain reserved to prevent the skyline and distance passes from drawing competing roofs. The 87 buried post extensions address lower distant terrain. The [native evidence](scripts/field/gables/QA.md) and [repeatable checks](scripts/field/gables/README.md) cover the seven houses individually. The streams, public roads, controls and save format are unchanged. Use `npm run check:gables` to verify this signed release.

## Bend

[Amherst Bend](Amherst%20Bend.app) preserves the [Streetside source](.source-versions/streetside-release-01/), including the road profile, private and public contact surfaces, property geometry and all 23 streamed files. The player now renders six more driveways and seven private walks against their own terrain grids beyond the previous 795 m cutoff. It groups scattered leaves by ground cell. A local texture made from the actual dry ground keeps the curved intersection legible when the active tile retires. The correction reuses the original horizon positions and normals. The [field report](scripts/field/bend/README.md) explains the road texture, the known distant building changes and which 1080p tests ran.

Use `npm run check:bend` for the Bend reference. Its [proposed neighbor](scripts/field/bend/SHELL.md) is an independent geometry study. Do not place the new model over the old collision data. Follow the [placement audit](scripts/field/bend/placement/README.md) and [registration notes](scripts/field/bend/REGISTRATION.md) together when creating the next pack.

## Streetside

[Streetside](Amherst%20Streetside.app) preserves the [Porchlight inputs](.source-versions/porchlight-release-01/) and keeps the surveyed Cherry Lane sidewalk, curb, gutter, five grates and driveway 1083 aligned across terrain changes. Public walk contact remains in the original streamed tile. Each render fragment follows the terrain under it. The runner checks two earlier signed builds for known failures before evaluating the new one. See the [street evidence and reproduction steps](scripts/field/stroll/README.md), [localized texture correction](scripts/field/stroll/ATLAS.md) and [next property evidence](scripts/field/stroll/next/README.md).

Run `npm run check:stroll` for the frozen Streetside release. Use `npm run check:porchlight` to test the frozen earlier release. The new full-rain and wet-pavement controls run only in the dedicated camera tour. Ordinary walking, driving, weather controls and save files retain their prior behavior.

## Porchlight

[Porchlight](Amherst%20Porchlight.app) keeps 175's surveyed house visible across the 795 m Cherry Lane cutoff. The new renderer partitions the original triangles after their siding and wet normals are assigned. It retires the old gray placeholder for this one property. Nine terrain variants retain the private walk and driveway. Buried edges keep the gallery, posts, steps and walls in contact with coarse terrain. The [field tests](scripts/field/porch/README.md) verify an unchanged underlying map, an unchanged active house and signed replays at both properties. See [public pavement](scripts/field/porch/STREET.md) for a separate unresolved change at the curb.

Use `npm run check:porchlight` for that build. The stage timer activates only in scripted tests. The new version retains the same manual controller, map, progression, controls and saves.

## Eastbank

[Eastbank](Amherst%20Eastbank.app) preserves the [Ridgewalk baseline](.source-versions/ridgewalk-release-01/) and revises one building in cell (4, −8). The [property record](scripts/field/east/record.json) connects state building 117144_905893 to town structure 4571, the deck, the front walk, and the measured section of the drive. The [survey](scripts/field/east/README.md) explains the evidence, inferred finishes and retained exceptions. The authored shell follows nine corners and four separately fitted roof slopes. Read the mapped collision ring and lift from the same triangles that the camera sees. Near the front and rear doors the view moves to eye level to clear the walls. The driving controller and save format are unchanged.

Keep the per-property survey, generator and reference captures together. Use the isolated bake and verify its output against the installed ten files before making a player. The distant shell and deck keep their identity across the earlier cutoff. Nine terrain variants support the private pavement at distance. Ground color, brush occupancy, car placement and siding use distinct, tested inputs. Rebuilding the entire atlas or globally changing the driveway rules would alter unrelated properties. Use `npm run check:east` for the frozen Eastbank game and `npm run check:ridge` for the frozen earlier player.

## Ridgewalk

The signed [Ridgewalk build](Amherst%20Ridgewalk.app) introduces a second Cherry Lane property rebuilt from town survey lines, a fitted roof and real paths. Its [site data](scripts/field/ridge/plan.json) belongs to record 116928_906223. Keep its surveyed footprint, collision ring, stairs, angled sections, deck and garden in sync through [the release checks](scripts/field/ridge/README.md). The inherited landcover boundary is pinned separately to keep unrelated soil and road colors stable. The stairs use the existing loaded walking surfaces with short transitions at each riser. A dedicated tree variant clears the lower stair view while retaining the measured tree position and height.

Use `npm run check:ridge` against the Ridgewalk player and its original captures. Hearth is the frozen source baseline. The [next site survey](scripts/field/ridge/NEXT.md) identifies an overlap immediately east of the starting point. Keep the current project, manual control model and save schema for that work.

## Hearth

The 175 Cherry Lane approach uses the [private walk and retaining lines](scripts/field/hearth/APPROACH.md) from the 2009 Amherst landbase. The render and pedestrian paths now share the same 172 driveway and 55 approach triangles. A local query interpolates those triangles under the walker and never changes the street surface or wheel physics. The stair solver follows each horizontal cap and eases movement over 135 mm at its leading edge. The porch floor is 339.5 mm above the house datum. The existing rear route and twelve contact boxes are unchanged.

The [painted siding](scripts/field/hearth/SIDING.md) reuses the measured house mesh and loads its own detail coordinates. HRT1 stores four length-prefixed sections for the boards, entrance and garage, [foundation planting](scripts/field/hearth/OVAL.md), and local ground samples. The gate validates the original packed lot ranges against the Lookout snapshot. A separate material instance corrects the reflected horizontal axis on the nine loop houses. Curtain folds, room lights, trim, wreath, hardware, garden species and autumn color are artist interpretations. Keep those choices separate from the surveyed walls, walk, driveway and grades.

## Lookout

The [Lookout player](Amherst%20Lookout.app) adds the four measured sidewalks at Main and Whitney to the two outer rings of the road paint renderer. [The handoff notes](scripts/field/junction/LOOKOUT.md) explain coverage, tests and limits. The mesh packet is prepared from the same property-specific walk geometry for each of the three coarse height grids. Publish and draw use the paint renderer's active grid. The release adds no new near collision, road geometry, saved state or route data.

## Main Street at the Whitney streets

[Amherst Junction](Amherst%20Junction.app) follows the signed Whitney release. [The site record](scripts/field/junction/README.md) links measured outlines, seven eastern and twelve western roof planes, approach paint, drive and walk contacts, and signed-player evidence. The two 144 m cells at 3,10 and 3,11 differ from the prior world. The other 32,698 compressed cells match byte for byte. The source remains in local metres. Both near and distant models share the same surveyed rings, textured faces, roof sections and exterior dimensions. The earlier building addresses reserve their sites before shared skyline loading. No change to personal saves.

The crossing records bind the two direction-specific OSM stop IDs to the two measured walks. Traffic uses the active floor and on-foot state. A waiting driver restarts the existing stop timer while a walker occupies either approach. A newly released car rechecks the crossing while it can still brake ahead of the stripe. The 2.55 m front allowance and braking at 7 m/s² are game assumptions. Main Street and unrelated controls retain their existing behavior. These checks cover one player and the existing traffic system.

## Harvard Avenue at North Whitney Street

Whitney adds [two individually measured exteriors](scripts/field/whitney/entry/ENTRY-EVIDENCE.md) and [a reconstructed intersection](scripts/field/whitney/README.md). Its [property record](scripts/field/whitney/entry/replaces.json) binds three obsolete stock placements to two town structures. The near bake rejects any unrecognized placement or collision box. The distant model uses the same geometry functions and material coordinates. The shared house list and sill table are derived after the geometry bake. The skyline now reserves the old addresses before loading shared houses, so a stale placement list fails during loading. Drivers and pedestrians use the same terrain and the new building outlines.

One world block changed against Strong. The 144 m grid, heights, road profiles, route graph and saved-state format are unchanged. [Recorded comparisons](output/whitney-homes/report.json) cover the two buildings at street level, from the driveway, along both side entries and above the roofs. [Street controls](output/whitney-pairs/report.json) cover the stop approaches and crossing. The asset and capture checks are available through `npm run check:whitney`. All captures for Whitney use a fixed simulation step without the HUD. They do not measure the native 1080p presentation rate.

## Strong Street at Wildwood Driveway

Strong starts from the Westgate snapshot. The exit on road 809 has its own [measurements](scripts/field/strong/EVIDENCE.md), [construction control](scripts/field/strong/TIES.md) and [utility placements](scripts/field/strong/placements.json). An oblique stop line uses the intersection with the outbound lane as the stop reference. Its visible sign has a separate measured anchor. The pedestrian crossing is level with the street. The raised crossing by the school remains on 808.

The change affects world tile (0,1), its paint and walk records, the corresponding curb masks, one vehicle control and a small distant ground patch. The [packed comparison](output/strong-check/signed-verified.json) compares every other cell with Westgate and checks protected geometry inside the changed cell. Placement of pole 11677 consumes the former tree candidate's random draws. Omitting those draws changed 45 later variants or poses. The [planting replay](scripts/field/strong/check-stand.py) checks all 115 surviving candidates.

Run `npm run check:strong` with the locally captured inputs to check the signatures, packed geometry, sampled film and both vehicle traces. The [release checklist](scripts/field/strong/README.md) explains how to repeat the native sessions. The Mac build script also verifies the UnityFS directory, aligned extent of every compressed block and absence of unfinished data files before promoting the reserved preview. An incomplete incremental PlayerDataCache previously survived signing and prevented startup.

## Wildwood west driveway and raised crossing

Westgate builds on the frozen Schoolyard pack. The [station ledger](src/wildwood-drive-registration.json) moves three points of road 808 in the native graph, including the junction with the service drive. The original map stays intact. [Measurements and checks](scripts/field/crossing/README.md) distinguish the historic design from what was visible in 2025. Widths, paint, wheel and foot support, signs and both banks use the same local alignment. The table uses ten node elevations on the existing 3 m terrain grid. Suspension and handling stay unchanged.

The comparison with Schoolyard covers each world and marking cell, the route graph, grade overrides, walk masks, building geometry and both sign positions. A native survey drives a limited update to the distant pavement texture. The previous Wildwood ground test runs against Schoolyard first. The crossing test then compares that exact release with current output. The bend test can also reconstruct the earlier Crosswalk trial from local snapshot `crosswalk-control-01`.

## Wildwood west approach and release checks

Use [Schoolyard](scripts/field/README.md) and local version `schoolyard-release-01` for the west approach. Wildwood's earlier checks describe its own release. The control for this change is `wildwood-release-02`. The [packed comparison](output/field-release-checks/scope.json) isolates the change to world cell (0,2). The 144 m coordinate grid, route graph, mission data, full campus source, distant campus mesh, individual building files and user saves retain their original formats. The road graph stays separate from both diagnostic walking traces. Neither trace changes live navigation. The registration test shares FootSpeed with Walk so a five-centimeter test step still travels five centimeters.

The [registered survey](scripts/wildwood/walk-west.json) provides the measured SWALK 7330 contour, grade, source provenance and projection into school coordinates. Keep the explicit hall joint and small inferred landing with this property. The forward and reverse checks retain the original camera stations and the historical trace. Do not adjust the building wall to meet an assumed entrance. The [two sign records](scripts/field/posts.json) document separate offsets from the 2011 design. The [parking renderer](Unity/Assets/Amherst/FieldLines.cs) verifies both halves of the packed geometry and uses opaque original triangles if the filter is unavailable. The shader change applies to the local ground bake. Fifteen JPEG blocks carry the distant update.

The next joint at the driveway needs both sidewalks, crossing limits and observed paint considered together. The current west cap covers part of the first bar. Keep this separate from the two internal crossings. Retain the source footprint, building exceptions, access, signed player and repeatable cameras as checks on any further revision.

## Wildwood Elementary arrival

The [release checks](scripts/wildwood/README.md) use `grove-release-01` as the control. The signed build matches `wildwood-release-01`. The `wildwood-release-02` snapshot adds clearer walking directions to the notes. Keep the [school-local survey frame](src/wildwood-parking.json) separate from the three registered changes to [lane 2277](src/wildwood-registration.json). Apply each transformation once. The [route check](scripts/wildwood/check-route.mjs) compares both graph compilers, including their separate stop sets, and accounts for the exact 42 triangles of duplicate road paint.

The [packed comparison](scripts/wildwood/check-pack.py) checks the native data against the previous release. Only cells (0,1), (1,1) and (0,2) change in the world stream. The close school mesh, road markings, walk masks and [distant ground image](scripts/wildwood/GROUND.md) have their own checks. The [flagpole](scripts/wildwood/FLAG.md), [west approach](scripts/wildwood/receipt.json), [picnic area](scripts/wildwood/picnic.json) and [classroom doors](src/wildwood-doors.json) retain separate evidence and uncertainty. The bus removal is scoped to a verified native layer. The browser keeps its old scenery.

## Grove at 497

The [Grove installer](scripts/exit-court/install.mjs) replaces only the former shop at the anchor of [Amherst structure 3515](scripts/exit-court/3515/packet.json). The close and distant house both belong to cell (0, −3). Its 1714 apron and 1703 extension use (1, −3). The 7 m adjacent tile search is too short to carry the entire apron from the house tile. [GroveRoof](scripts/exit-court/far.mjs) stores one address and two blocks. Each swaps when the corresponding close tile leaves the active grid. Both preserve 58 glazing keys, 216 roof triangles and measured wall corners. All 36 deck guards, the 24-vertex wall and walkable surfaces are checked in the [native tests](Unity/Assets/Amherst/GroveWalk.cs).

The 2009 walk and site coordinates, 2015 elevations, 2025 aerial observations and design assumptions are [separate records](scripts/exit-court/3515/SOURCES.md). The [verge correction](scripts/exit-court/lawn.mjs) affects the upper bits of the green channel only. It leaves walking distances, ground data and road traction intact. The [packed comparison](output/grove-confirmed/check-grove.json) checks the exact storefront removal against Court Drive and all previously present world surfaces. [Grove checks](scripts/exit-court/GROVE.md) cover image registration, recording and limitations. Use the matching source version for historical tests.

## Court Drive at 497

Court Drive continues East Court through parking areas 111 and 179. The [source record and tests](scripts/exit-court/README.md) separate the municipal boundaries from inferred paint and small connecting surfaces. The joint uses the same clipped coordinates and height plane on both sides. Shoulder tint is suppressed only inside independently checked asphalt. This keeps the rise toward the junction, all vehicle contact surfaces and navigation intact. Two of the 32,700 cells differ from the frozen East Court release. All earlier faces in those two cells remain, and the distant roof asset is identical. See the [packed comparison](output/park-drive-verified/check-exit.log).

Use the matching source snapshot to reproduce older release tests. The `court-drive-release-01` snapshot still contains a storefront at 3515. The [survey and assembly](scripts/exit-court/3515/) first appear in the Grove player. The Wildwood comparison uses the preserved `grove-release-01` snapshot.

## East Court at 497

The [East Court installer](scripts/next-court/install.mjs) checks the previous instance and collision ring against [structure 3528](scripts/next-court/3528/packet.json). One tile, (1, −4), owns both sides of x = 144 m. A single builder generates the close mesh and EastRoof.bytes. The distant mesh retains all roof sections and stair treads. The [pack verifier](scripts/next-court/check-east.py) compares the stream with the frozen Courtyard version and checks a single model replacement, component signatures, areas, collision and travel clearances. The existing StreetFleet meshes reuse the existing palette. Residential glass uses keys 256 through 506 for the second court, leaving lower keys on the previous branch.

The [parking surface](scripts/next-court/parking.mjs) follows the same graded triangles as walking. It shares a vertex with the public walk transition. The [paint union](scripts/next-court/aisle.mjs) resolves coincident hatch intersections before quantization. The release added a close camera fallback and sources grass exclusion from walkable surfaces at patch creation. [Release notes and checks](scripts/next-court/README.md) separate fixed-clock visuals from foreground performance.

## Courtyard at 497

The [property packet](src/court) pins the previous instance, collision ring, five roof sections, private walks, four decks, two lights and wall to town structure 3531. The [assembly](scripts/court/assemble.mjs) requires the original records to match before replacing the one generic exterior. It appends precise geometry in the original 144 m cell, keeps the same geographic anchor and preserves the other houses. Unity draws the separate CourtRoof block only when the detailed cell is absent. The two distances share identical roof positions, roof texture coordinates, private front paths and asphalt. Distant walls, lights, windows, deck rails and masonry use fewer faces.

Each loaded block indexes the actual extents of its rotated building and prop footprints after attachment. A third-person foot camera sweeps its arm against those extents including adjoining cells. It refines concave intersections against their original rings, retracts immediately and eases back out when clear. The walking and driving contacts retain the original map scale. At service drive 3438 the approach line shifts up to 65 cm around surveyed wall 1110. The GPS marker stays on the original road.

[Release procedure and evidence](scripts/court/README.md) cover the original Village Park player, the changed court and the next-building study. Camera capture uses a fixed time step. Only a foreground run can establish the 1080p frame-time target.

## Village Park

[Village Park](Amherst%20Village%20Park.app) retains Homeward’s building and road graph records. This iteration updates the bus bays and crossings on East Pleasant Street, the mouth of 497 and the first section of its walk and parking strip. The [two surveys](scripts/park/SOURCES.md) distinguish recorded evidence from estimates. The road edge is asymmetric here. A single half-width around the mapped center would cover part of a narrow divider and miss pavement on the opposite side.

The pack uses the existing 144 m terrain pages and the same walk contact mesh for the raised path. A signed distance field softens the transition from asphalt to the verge. The shoulders use 33 local height overrides. The driving lines retain the previous grade. A local correction moves the eastbound guided path clear of six parked vehicles. The custom pin uses the existing map and save format. No general change to manual vehicle handling was made.

[Release checks](scripts/park/README.md) compare the packed changes with the frozen Homeward release, exercise fixed-step steering, verify the entrance on foot, sweep both player cars along the guided line, and match before and after camera positions. Foreground frame pacing remains a separate test.

## Homeward

[Homeward](Amherst%20Homeward.app) retains the Pavement street network and the previous player controls and save format. The [175 record](src/cherry-home.json) keeps the source footprint intact and adds a separately identified garage fit. The [floor plan](scripts/home-plan.mjs) produces the visible shell dimensions and 12 solid shapes. The [collision adapter](scripts/homeward/porch-contact.mjs) accepts either the two known older solids in the complete group or a regenerated source that already contains the fit. Unexpected combinations fail the build. The [street check](scripts/check-scenery.mjs) independently verifies the packed results. The registered road surface, terrain and original survey polygons remain intact.

Retain detailed geometry and evidence by property. Keep measured wings, rotated garages, entrances, rooflines, walks and exceptions through every distance level. Changes need an explained per-property comparison to a preserved source and player, including the collision and ground surfaces. A footprint does not establish a facade. [Homeward verification](scripts/homeward/README.md) includes the measured and inferred dimensions, source versions, reproduction commands and matched cameras.

## Pavement

Use [the Pavement player](Amherst%20Pavement.app) with its [street and property report](scripts/pavement/README.md). The 144 m streamed cells still own the world and road surfaces. The updated loop uses a single sampled curve for the asphalt boundary and the bent stone blocks. A tenth of a metre of extra material sits underneath the stone so that bilinear filtering does not expose a line of turf. The road width, routes and wheel-contact grade are unchanged.

For a property edit, preserve the current app and take a [versioned local snapshot](scripts/source-snapshot.py) first. Keep survey identifiers, source date, measured transforms and authored exceptions alongside each property. Match complete near geometry, appearance, walkways, colliders and distant silhouettes by individual ID. Separate measured facts from guesses. Keep the detailed source even if a far view uses fewer triangles. Reusable trim, shaders and windows may serve several homes. The individual house, its wings, entrance and lot remain specific to the site. [Loop signatures](scripts/pavement/property-signatures.json) and [neighbor signatures](scripts/pavement/neighbor-fingerprints.json) record the accepted baseline. A changed property needs a reviewed difference against the old record, an explanation and matched native views before updating that record.

The new [keyboard drive](Unity/Assets/Amherst/ManualDriveCheck.cs) exercises the regular physics path and a [separate measured reference line](scripts/pavement/driver-line.csv). Manual input here means script-controlled key states. The longer ReturnCheck uses guidance. Keep the two results separate. There was no change to handling, physics timing, save data or missions in this release.

## Daybreak

This version keeps the Afterhours player rigs. It updates town structure 4592, six Wildwood light fixtures, the curbside vehicle meshes and the grass clearance mask. The neighborhood survey calls [bay_plan.py](scripts/bay_plan.py) to register the house in its own wall coordinates, including the asymmetric garage and the 37 cm entrance projection. [loopfront.py](scripts/loopfront.py) connects driveway 1091 and walk 2456. Refresh `architecture.mjs`, `public-walks.mjs`, `cherry.mjs`, `loop-packets.mjs`, `campuses.mjs` and `asphalt.mjs` after this set of changes. The Cherry Lane close-up meshes and streamed collision walls come from separate files, so updating the world alone leaves stale visible geometry.

The lamp model is static. It uses a 12-corner rigid fit to the existing school with two additional corners for comparison. The sidewalk check samples the ground mask after the random displacement of each grass clump. It uses the border of the same 290 × 290 texture field as woodland placement and consumes the same number of random draws. Main Street traffic now uses normal-aware mesh simplification and modeled license plates, with the original lane width envelope.

Use [check-daybreak.sh](scripts/check-daybreak.sh) for the packaged and geographic checks. The UnityFS check uses local Homebrew LZ4. The independent roof tests compare the packed triangles with the reserved returns and the archived geometry of the original house. [verify-daybreak.sh](scripts/verify-daybreak.sh) runs the street, school and house cameras, then the HUD, film and timing tests. Pass a fresh lowercase output prefix on every run. [Production review](AFTERHOURS.md) lists remaining issues.

## Afterhours

[TravelImport](Unity/Assets/Editor/TravelImport.cs) and [TravelBake](Unity/Assets/Editor/TravelBake.cs) turn the three source characters into skinned prefabs with HDRP materials and four clips each. The runtime in [Travelers](Unity/Assets/Amherst/Travelers.cs) samples animation by accepted distance, blends at footfall, places the feet on the local grade, and solves for the wheel with the driver's arms. The three rigs share a movement interface. The active body switches between the walking and driving mounts. Seated scale and reach are adjusted for each car. Switching a pose is still instantaneous. The car and traveler preferences use a separate key so previous player saves remain readable.

[MotorPool](Unity/Assets/Amherst/MotorPool.cs) switches between the touring coupe and Valley GT with one chassis. Each car has its own wheel pivots, steering assembly, materials, paint and lamp states. Walking past 57 m selects the reduced parked model. Returning inside 49 m restores the detailed car. Both GT representations use the same lamp strip. [Fleet](Unity/Assets/Amherst/Fleet.cs) batches the six other vehicles in three levels of detail. It reads the new Traffic packet. The original LocalFleet resource supplies the bake palette. [LookAround](Unity/Assets/Amherst/LookAround.cs) uses the regular gameplay camera with a continuous clearance envelope around nearby trunks. HDRP discards stale temporal history on camera cuts.

### Regenerating the artwork

The active project is `Unity/`. The other Unity project inside `Afterhours/` is an unfinished source experiment. The native application runs without either editor, Node, Python or a network connection.

1. On a machine with the source art, run `TravelBake.Cook` in the project's Unity Editor to regenerate the poses and prefabs. Keep the original FBX and body/head maps under `Unity/Assets/Afterhours/`. The [notices](Unity/Assets/StreamingAssets/CastNotices.txt) travel with the player.
2. For a clean vehicle tool install use Node 22 with the root and `Afterhours/tools/` lockfiles. Three.js 0.180.0 supplies the Draco decoder, and meshoptimizer 0.24.0 handles simplification. The local source inputs include `Afterhours/work/458.glb`, `Afterhours/work/decoder.cjs`, Roadster and LocalFleet. The [fleet cook](scripts/motor-traffic.mjs) can fetch missing traffic GLBs and checks the SHA-256 digests.
3. Run `node scripts/motor-bake.mjs`, `node scripts/motor-traffic.mjs` and `node scripts/motor-check.mjs .cache/cast-cars/baked`. Keep a copy of the active resources before updating the five byte files in `Unity/Assets/Resources/Afterhours/Cars`. Preserve the Unity metadata. Check the live resources with `node scripts/motor-check.mjs`.
4. Use `AMHERST_PREVIEW=bridges scripts/unity.sh build` only with the temporary output name free. Verify the signature and keep the last working bundle before giving the new preview its release name. [verify-afterhours.sh](scripts/verify-afterhours.sh) takes a fresh output prefix. It checks the packaged geography and source assets, exercises the native window, records a fixed 30 Hz clip and runs a separate ordinary-speed 1,424 m HUD trace. Keep the Mac free of concurrent players or editor workloads for timing.

### Four neighborhood corrections

[The revised plans](scripts/maple_plans.py) retain the old site keys and change local wall and roof geometry at two Sheerman Lane houses, one Emily Lane house and one Cherry Lane house. The angled garage has its own coordinate frame. [The registration check](scripts/check-maple.py) reads the deployed world packet and intersects its collision shapes with the town structures. The reported building center errors measure agreement with that fitting source. The roof check uses spatial bands of returns reserved from the new fit. The [installed report](output/maple-study/installed.json) and [lot report](output/maple-study/player.json) cover different checks. Keep [the four Cedar plans](output/maple-study/cedar-plans.json) for baseline reruns. `scripts/cedar-survey.py --maple` evaluates the updated geometry in its own directory.

After changing footprints, run the architecture, public-walks and asphalt generators in build order and run `npm run check:map`. The three rising private stair surfaces have exact geometry checks alongside the campus and library steps. Each level also has a native foot-height probe. All 144 municipal tree positions in the four-street sample remain present. Two inferred crowns were excluded near the adjusted building and one other peak survived the curb and frontage filters.

## Cedar

[Outdoor records](scripts/orchard-records.py) retain the original town IDs and project points in metres east and south. The [deck generator](scripts/orchard-decks.mjs) fits the old step and deck outlines against the modeled walls and local ground. The [terrace](scripts/orchard-court.mjs) and [gardens](scripts/orchard-garden.mjs) share the same ground. Five surveyed trunks have laser returns above ground. The lawn shading and mowing pattern use the fourth channel of the existing YardSurface texture.

[CherryLane.cs](Unity/Assets/Amherst/CherryLane.cs) reads step heights, oriented barriers, trunks and the terrace perimeter from the same lot geometry as the mesh. The walker can climb eight outdoor stairways and landings. The covered pool is blocked. The native [lot check](output/cedar-final-yards/run.txt) verifies 56 floor samples, 72 barriers and five trunks. A [separate sweep](output/cedar-study/steps.json) tests 1,872 points against the packed planks and buildings. The native test requires the trunk to remain in the active grove with a solid collider. This caught a verge clearance filter removing tree 7334 and a shrub substitution at tree 7327. Individually verified trunks now retain tree geometry while still honoring paving masks.

The [footprint audit](scripts/cedar-survey.py) compares 75 model plans on Cherry, Emily, Sheerman and Weaver with unique 2009 structures. The median intersection over union is 0.742 and the median center separation is 1.39 m. The largest separation is 3.11 m. The [table](output/cedar-study/footprints.json) keeps the original overlap separate from a diagnostic translation that only compares shapes. No coordinates were shifted by this check. On Emily Lane, the town classified 3494 as an outbuilding beside 3493. The [aerial check](output/cedar-study/emily.jpg) compares the packed building collision rectangles with the survey and 2025 aerial. Footprint discrepancies can include construction changes, source registration and modeling errors.

With the existing local survey and Unity staging files, use the following commands to regenerate and verify this section. For a new bake, rebuild the Mac player before running the camera tests. Keep the prior app and use a fresh output prefix. Run the drive with the other players closed.

```sh
node scripts/cherry.mjs
node scripts/loop-packets.mjs
node scripts/check-orchard.mjs
npm run check:map
.cache/alignment/tools/bin/python scripts/cedar-survey.py
node scripts/cedar-reference.mjs
scripts/verify-cedar.sh cedar-retest frames
node scripts/cedar-board.mjs cedar-retest
scripts/verify-cedar.sh cedar-retest drive
```

The [original Cedar trip](output/cedar-ride/trip.csv) includes 9,059 focused updates from Cherry to the Sheerman loop and back via Emily. The monotonic clock measured 153.17 s. Unity's delta sum differed by 73.78 s, so use the wall column for intervals. Frame 17 took 844.26 ms with zero reads, zero queued tiles and 0.033 ms of streaming. A presentation wait of 828.47 ms appeared three rows later. The counters have different reporting delays. These measurements alone cannot establish the cause of the stall. The final two trunk fixes were tested separately in the camera tours.

## Main Street

[Main Street](scripts/main-plan.mjs) covers the paired road segments between Pleasant and Churchill. The graph retains intersections and turn restrictions. A cubic spline defines the center and directional offsets in metres. The paint generator samples the spline and stores 247 stations with through, opposing and left turn positions. The route builder detects the westbound turn onto South Pleasant and guides the car into its lane before the solid separator. The existing terrain remains underneath. [Curb and parking geometry](scripts/main-street.mjs) uses separate edges on each side and the same height function as the car. The bank in [district.mjs](scripts/district.mjs) inherits the mapped outline and roof height. Its distant mesh comes from the same source.

The [static checks](scripts/check-main.mjs) read the shipping sidewalk and road-marking triangles and compare them with town points. The [camera list](scripts/main-views.csv) adds 21 fixed views, seven car positions and two lighting or weather views. Run `node scripts/check-main.mjs --run=main-final` against the matching player capture to test nine body points for sidewalk overlap and oriented boxes for separation from parked vehicles. Of 16 generated routes, ten enter the test area. The remaining six report no samples. This check covers guided paths with parked cars and excludes live traffic behavior.

For a short, normal-speed HUD test use `AMHERST_PREVIEW=main scripts/verify-window.sh main-retest -mainDrive` with a fresh output name. The test checks the turn lane en route, destination, speed and clearance on South Pleasant Street. It skips save data. Use `node scripts/main-board.mjs` for matched comparison frames from Arcade and Main Street.

## Arcade

The [Town Hall model](scripts/town-hall.mjs) uses the seven surveyed roof peaks, recessed windows and separate arched bays. The near mesh has 56,961 triangles. The [distance model](scripts/belfry.mjs) retains 14,175. Both use the same glazing. Masonry uses tag −31 and crosswalk stone uses −26 so the intersection checks can still distinguish them. Both tags select the same granite texture.

[Stop placement](scripts/transit-sites.mjs) uses the side of the network point, local road width, a nearby footprint and prop check, available roof observations and graded ground. The modelled placement is approximate. The four original OSM extracts contain 80 PVTA nodes. The garage has no nearby access road in this network. Lot 25 has a sign only. Stop IDs and available route references are map data, with no live schedule. [Transit](scripts/transit.mjs) bakes the geometry and one 2048 px sign atlas. The [runtime](Unity/Assets/Amherst/Transit.cs) loads a 3,854,228 byte geometry file once and culls stops outside 210 metres. Only the shelter glass blends the weather sky with the view through it. It needs no additional camera. The bench, glass, posts, bike docks and shelter floor have local collision or walk support.

The [Arcade capture list](scripts/arcade-views.csv) supplies 20 fixed cameras to the offscreen tour. It also checks an eastbound car position, probes a path into the Town Hall shelter in 10 cm increments and checks the bench, glass, pole and bike for collisions. The largest rise or drop on that path measured 10.7 cm. [The comparison](output/arcade-study/streets.jpg) uses both full frames at matching scale. The 25 Arcade captures include a stationary chase camera, evening and rain. They establish appearance at those views. Sustained driving performance remains unverified for this build.

## Belfry

The Mac build targets 60 updates per second during play and 30 in menus or after six seconds at rest. [DisplayPacing](Unity/Assets/Amherst/DisplayPacing.cs) uses every second and fourth refresh respectively on the 120 Hz panel. It checks the display rate again every two seconds. The engine still runs on elapsed time. Other monitors can produce different rates. Resolution, draw distance and foreground mesh quality stay fixed. F3 records one peak per 100 ms for ten seconds. It pairs each interval with the preceding update's streaming and road time. A coincident event does not establish why the frame was late.

The [tree shadow pass](Unity/Assets/Amherst/TreeShadows.cs) separates the visible trees from their shadow casters. A sweep along the sun direction keeps off-camera trees whose shadows can reach the scene. The last cascade uses the same branch skeleton with fewer small stems. A staggered threshold from 50 to 65 m avoids switching a whole stand at once. This optimization applies to ordinary trees. Pruned trees and small plants still use their own render paths.

The [distance model of Town Hall](scripts/belfry.mjs) uses 11,599 triangles selected from the 51,565-triangle nearby model. The baker checks the source mesh against the packaged town block. Its windows, roof tiles, stone and clock share the foreground materials. The [camera comparisons](scripts/belfry-views.csv) use 8 cm pairs and a narrow field of view to make changes visible. The separate driving-height views are for composition checks.

The foreground still uses 49 blocks of 144 m each. [ApproachPaint](Unity/Assets/Amherst/ApproachPaint.cs) reads the same mapped triangles in two further rings. These extend 792 m from the center of the center block, at least 720 m along either axis from the player. The worker reads only incoming markings or those changing between 6 m and 12 m height grids. It never changes the live GPU set. Publication reuses the other mesh slots and skips off-camera tiles at draw time. There are 72 fixed slots with up to 6,144 triangles each. Raw vertex and index capacity is about 28 MiB plus 7.5 MiB of shared staging. These are buffer sizes, not total memory usage. The distant ground still sits 54 cm below the foreground to avoid overlapping surfaces. Small changes in grade, trees and sidewalk detail remain visible across the boundary.

### Measurements

The [Belfry performance report](output/belfry-study/profile.md) includes fixed-camera GPU samples and the continuous drives. The worst campus intervals varied between repetitions, including when the tile queue stayed empty. A test-only macOS activity request and a separate software frame limit both allowed long stalls. Neither experiment shipped. The 3.96 km downtown run completed all 210 foreground replacements. Crossroads was also drawing near the end. The graph records this shared load and cannot establish a speed comparison between releases. The [marking audit](output/belfry-study/checks.txt) separately verifies uploaded vertex counts, including a camera placed over the maximum-load cell.

### Reproduction

Run `npm run check:map` for the data checks. Run `python3 scripts/gpu-study.py NAME --offscreen` to measure a fixed view with individual passes removed, or `--paced` to check the active, parked and resumed rates in a native window. Use a fresh NAME each time. Offscreen runs use the camera's 1920 × 1080 target. Device percentages include all applications and the display compositor. GPU times come from Unity's FrameTimingManager. The tests never open the player's save.

Run `AMHERST_PREVIEW=belfry scripts/verify-window.sh NAME -booksDrive` to measure a drive with the HUD enabled, then `python3 scripts/check-handoffs.py NAME` and `node scripts/check-approach-paint.mjs NAME` to check the foreground transitions and each set of distant markings. The historic Crossroads raster paint can be reproduced with `--flat-paint` on the background street baker. Use a separate copy for historical builds.

## Crossroads

The [Mac player](Amherst%20Crossroads.app) keeps a seven by seven window of 144 m blocks. An ordinary drive can have three reads outstanding. A map jump still sets up immediate contact with the ground under the car. Crossroads keeps the existing terrain heights, lane graph, close texture resolution and sight distances.

### Driving measurements

The [downtown comparison](output/verge-study/pacing.png) measures elapsed wall time between updates on the M1 Pro, with Metal, display sync, 1920 × 1080 and the HUD enabled. Each build drove from Cherry Lane to Amherst Books at normal speed. Both runs crossed 30 block boundaries and replaced 210 blocks. The frame after each upload captures the time spent publishing it. The CPU timer also includes road logic and street lookup. It excludes background reads. The update rate and physical display presentation can differ.

| 3.96 km to Amherst Books | Amity Street | Crossroads |
|---|---:|---:|
| Updates per second | 78.40 | 77.66 |
| Updates over 33.33 ms | 0 of 27,261 | 0 of 27,002 |
| Longest update anywhere | 25.11 ms | 26.84 ms |
| Median main-thread streaming and road work on arrival | 1.520 ms | 1.089 ms |
| 95th percentile of that work | 2.476 ms | 1.877 ms |
| Longest update following an upload | 24.96 ms | 18.38 ms |

The [Crossroads trace](output/crossroads-books/handoffs.txt) shows a maximum travel of 3.43 m while a row changed. A block can retire one update before another arrives, leaving 48 live. The [raw comparison](output/verge-study/pacing.json) shows a reduction in upload work on this route. One pass per build does not establish a general speedup.

The [campus comparison](output/verge-study/campus.png) uses a different baseline, the original local `Amherst.app`. Both players drove the same seven gates along Campus Center Way at 1080p on the same Mac. The two runs started and finished at the same coordinates. The [measurements](output/verge-study/campus.json) show smaller peak streaming work with a higher median update time in Crossroads. [Earlier](output/roadbed-ride/timings.txt) [runs](output/roadbed-repeat/timings.txt) of this route had occasional intervals longer than 90 ms. Neither fresh run reproduced those stalls, so their cause remains unresolved.

| 319 m to the campus garage | Original Amherst.app | Crossroads |
|---|---:|---:|
| Updates per second | 98.40 | 92.51 |
| Median update | 9.20 ms | 10.43 ms |
| 95th percentile update | 13.16 ms | 14.60 ms |
| Longest update | 17.68 ms | 16.97 ms |
| Peak main-thread streaming and road work | 9.756 ms | 1.340 ms |
| Updates over 33.33 ms | 0 of 3,703 | 0 of 3,481 |

The [delayed-loading test](output/crossroads-delay/handoffs.txt) withheld ready terrain for eight updates at each of two crossings along a 389 m drive. All 49 blocks remained live during each artificial delay. The player advanced at most 3.55 m before the new row was complete. The [full run](output/crossroads-delay/timings.txt) had 3,423 updates and a maximum interval of 24.87 ms.

### Work moved off the driving thread

The [terrain reader](Unity/Assets/Amherst/StreetGrid.cs) prepares the position, normal, tangent and UV at each of 2,401 vertices. It sums triangle cross products, weights each face tangent by its corner angle and projects the sum onto the shared tangent plane. Each reader owns a reusable interleaved array. Unity receives one vertex buffer, the shared triangle order and explicit bounds. The mesh stays readable for tyre contact after the reader moves on.

At Mill Street the visible riverbed changes after loading. That block still uses Unity’s normal and tangent solver after cutting the bed. The bridge deck keeps a separate collision mesh. The [native comparison](output/verge-study/surface.json) covered 579 loads, including repeat visits. Vertices, UVs and indices matched the original method. Maximum normal and tangent vector errors were both below 0.000001. The optional `-checkGrid` flag constructs a second mesh for comparison in test mode only.

### Keeping the street visible

The [offline pass](Unity/Assets/Amherst/GroundSurvey.cs) renders 4,927 ground pages using the player’s terrain compositor. A [compiler](scripts/verges.mjs) filters the pages into the existing 8,192 × 8,192 valley texture. It uses the old projection and fills missing areas with the original background. The central 42 by 48 cells also carry the fitted walk and road marking triangles. Eight vertical samples per texel and integrated horizontal coverage preserve small strips of paint. The 1.2 GiB survey stays outside the app. The runtime uses the same number of background textures and the same mesh as Amity Street.

The [storefront compiler](scripts/storefront-shells.mjs) derives four instanced meshes from the existing local kit. The [placement file](output/verge-study/shops.json) contains 3,201 groups in 209,016 bytes including the model data. The campus garage already has its own model, leaving 3,200 generic placements at runtime. Three groups shared identical transforms at several heights. The game selects the tallest variant at both distances to avoid overlapping surfaces. This choice is unverified against building surveys.

The [six comparisons](output/verge-study/streets.jpg) use identical, elevated camera pairs in both builds. Each pair moves 8 cm across a loading boundary. The [measurement](output/verge-release/differences.json) counts pixels with a mean absolute RGB change above 16 on a 0–255 scale at 640 × 360. All six pairs improved. These are magnified views, sensitive to foliage movement, lighting and subpixel camera shifts. They do not measure driving speed. Fine markings, small props, roof materials and the clock tower can still change visibly.

### Repeating the checks

The map compiler reads an existing survey under `.cache/verges/survey` or the path selected by `AMHERST_GROUND`. A fresh checkout without a survey builds the base valley first. If the input hashes change, rebuild the base with `node scripts/houseline-streets.mjs --base-only` after preparing the world data. Build the preview player from the current source and assets. The survey script verifies its signature and compares the streaming files. Use a new output folder for each capture. Rerun the survey after changing materials or the terrain compositor, even when the packed map is unchanged.

```sh
AMHERST_PREVIEW=bridges scripts/unity.sh build
export AMHERST_GROUND=".cache/verges/$(date -u +%Y%m%dT%H%M%SZ)"
scripts/survey-verges.sh "Amherst Bridges.app"
node scripts/houseline-streets.mjs --survey
node scripts/storefront-shells.mjs
npm run check:map
AMHERST_PREVIEW=bridges scripts/unity.sh build
```

The commands below use the released player. Each test writes to a new folder, requests a native 1920 × 1080 game window and uses the game’s test mode, which leaves player progress alone. Run one player test at a time.

```sh
export AMHERST_PREVIEW=crossroads
run="crossroads-$(date -u +%Y%m%dT%H%M%SZ)"
scripts/verify-window.sh "$run-books" -booksDrive
python3 scripts/check-handoffs.py "$run-books"
python3 scripts/branch-timing.py --route books --out "output/$run" amity-downtown "$run-books"
node scripts/amity-pacing.mjs "output/$run" --crossroads
scripts/verify-window.sh "$run-campus" -garageDrive
AMHERST_PREVIEW= scripts/verify-window.sh "$run-original" -garageDrive
node scripts/crossroads-timing.mjs "$run-original" "$run-campus" "output/$run"
scripts/verify-window.sh "$run-delay" -rotaryDrive -delayTerrain
python3 scripts/check-handoffs.py "$run-delay"
```

## Amity Street

### Loading detailed blocks

The near window still spans seven blocks in each direction. Each block covers 144 m. The game can look 38 m ahead for up to three reads. Speculative work stays outside the visible tile count. Ordinary driving never waits synchronously on an unfinished read. A destination jump still prepares the closest nine blocks immediately for tyre contact.

On the approach to downtown, three adjacent blocks exceed the 98,304-vertex limit for a standard reader. The first benchmark showed a collection after prefetching this row. This timing alone does not identify its cause. The new [reader pool](Unity/Assets/Amherst/Streaming.cs) compares the decompressed size less the pixel page and length field with the available storage. It tries the smallest free buffer that fits. Two hold 196,608 vertices each and one holds 393,216. The exact size check still takes place after reading the header. If nothing fits, the worker uses temporary storage. Delayed and discarded reads return loans through the same path as visible blocks.

This trades memory for fewer large allocations while moving. The three larger readers reserve 48 MiB of array payload in total for packed data, positions, normals, UVs, indices and the first material list. Other material lists can grow. This figure excludes the existing smaller pools, object overhead and GPU storage.

Each [worker](Unity/Assets/Amherst/BlockUpload.cs) now validates and combines the material index lists and computes bounds for each draw and the whole block. The main thread copies the three vertex channels and a single contiguous index buffer to Unity, supplies the draw ranges and frees the CPU copy. Small blocks keep 16-bit indices. Precomputed normals, UVs, walks, winding and empty material slots stay intact. The stream timer includes street lookup and the road update. It excludes worker CPU time and GPU presentation.

### Measured streaming performance

The [matched drives](output/amity-study/pacing.png) used the Mac player on an M1 Pro, Metal, vertical sync, 1920 × 1080, with the HUD enabled. Each drove 3.96 km from Cherry Lane to Amherst Books. All 30 boundary crossings completed, with 210 block uploads per run. Wall intervals count game updates and do not independently measure display presentation. Each upload is associated with the interval ending on the following update.

| Measure | Rooflines | Amity Street |
| --- | ---: | ---: |
| Updates per second | 77.73 | 78.40 |
| Updates exceeding 33.33 ms | 0 of 27,026 | 0 of 27,261 |
| Longest update | 33.29 ms | 25.11 ms |
| Main-thread streaming and road work on uploads, 95th percentile | 4.45 ms | 2.48 ms |
| Peak streaming and road work on uploads | 9.39 ms | 4.37 ms |
| Entire update on uploads, 95th percentile | 18.02 ms | 17.27 ms |
| Longest update on an upload | 22.79 ms | 24.96 ms |
| Managed collections | 20 | 11 |

The new game borrowed the larger buffers 26 times with no bypass on this drive. At least 48 of 49 blocks stayed active. A full row change took up to 250 ms spread across updates, during which the car traveled at most 3.57 m. The longest single upload interval increased even as main-thread work declined. An [earlier test of the pool](output/amity-study/first/pacing.json) before adding the 98 distant buildings had a 30.31 ms peak. These are individual runs and performance can vary.

[Original drive](output/amity-base-books/timings.txt) · [Final drive](output/amity-downtown/timings.txt) · [Block changes](output/amity-downtown/handoffs.txt) · [Paired measurements](output/amity-study/timings.json)

The [delayed handoff check](output/amity-proof-delay/handoffs.txt) held completed blocks for eight updates at each of two East Pleasant Street boundaries. All 49 old blocks stayed active during both holds. Fourteen replacements followed with a maximum update interval of 17.52 ms during the changes. The test delays publication after reads and does not simulate every form of storage or GPU contention.

### Buildings across a boundary

The [downtown compiler](scripts/shop-horizon.mjs) reuses the street models for 98 buildings. It locates each complete position stream in its packed cell before simplification. The distant mesh retains every tagged roof and window, the main walls, large trim and rooftop equipment. This reduces 316,413 triangles to 65,918 across 22 cells, including 977 roof and 14,672 glass triangles. The game loads a 4.53 MiB color-only resource and submits one draw for each visible distant district cell. When a full block replaces it, the matching address keys suppress the old boxes. The separate Town Hall representation still loses much of its facade at distance.

The [four matched views](output/amity-study/downtown.jpg) each move the camera 8 cm across a loading boundary in the earlier Rooflines build and again in Amity Street. The change detector downsamples to 640 × 360 and counts pixels whose mean absolute color difference exceeds 16 on an 8-bit scale. The metric includes lighting, camera motion and foliage. It is a visual comparison. Driving performance is measured separately.

| Approach | Rooflines | Amity Street |
| --- | ---: | ---: |
| East | 19.98% | 11.71% |
| West | 24.19% | 16.18% |
| South | 17.08% | 10.51% |
| North | 28.75% | 20.46% |

[Full image measurements](output/amity-range-after/differences.json) · [Per-building triangle counts](output/amity-study/district.json)

### Jones Library

Search for **Jones Library** or **43 Amity St** in the map. The route targets the westbound approach on Amity Street. The camera points toward the doorway when jumping to the site. The original 16 chapter stops keep their IDs. The visit covers the exterior.

The [model](scripts/jones.mjs) uses the earlier layout with the stone front, two side porches and glazed courtyard. The same dimensions define the 18,629-triangle street model and the 2,939-triangle distant model. The [skyline loader](Unity/Assets/Amherst/Skyline.cs) excludes the former generic building. Foliage and masonry details still change with distance. Adjacent downtown buildings can still simplify visibly. See the [near view](output/amity-district/close.png) and [far view](output/amity-district/long.png) taken 8 cm apart at the loading boundary.

The [roof comparison](output/amity-study/fit.json) uses 6,194 returns from the same 2015 USGS data used to fit the model. After trimming edges and rejecting mixed or sparse squares, the test samples the topmost triangle at each of 1,063 one-metre cell centers. Median absolute error was 2.568 m for the original flat placeholder, 0.238 m for the new street model and 0.237 m for the distant model. This measures fit to a historical survey. Details such as stone courses, vegetation and furnishings are approximate. The [matched game views](output/amity-study/compare.jpg) show the change in context.

The ordinary map bake builds the landmark directly. For a quick rebuild, [rebuild-amity.mjs](scripts/rebuild-amity.mjs) takes the directory containing the original Rooflines world and index. It checks the old storefront hash and replaces just its triangle range. The [independent check](scripts/check-jones.py) compares the other 32,699 compressed blocks, the original address polygons, street and sign data, land-cover channel and all neighbouring triangles in the edited block.

### Repeating the checks

Use a fresh output prefix for each test. The interactive player shares progress across builds. The verification scripts disable saves.

```bash
python scripts/roof-points.py amity
python scripts/check-jones.py 'Amherst Rooflines.app/Contents/Resources/Data/StreamingAssets/Amherst'
scripts/verify-amity.sh library-check views
scripts/verify-amity.sh distance-check ranges
scripts/verify-amity.sh downtown-check books
node scripts/amity-pacing.mjs output/downtown-check-report
scripts/verify-amity.sh slow-check delay
AMHERST_PREVIEW=amity scripts/verify-window.sh jones-ride -jonesDrive
```

The Python survey checks use the roof environment with NumPy, Shapely, pyproj, laspy and LAZ support. The window tests run in real time. The delay mode holds completed incoming blocks for eight updates at each boundary. It checks that every outgoing block remains live during the hold.

## Rooflines

### Houses that stay in place

The [Mac captures](Amherst-Rooflines.html) compare Wayside with Rooflines. Choose a view and step the camera forward by 8 cm. In the older build, changing a 144 m block could instantly turn a plain wall into a whole row of windows. The previous skyline also used different roof heights, colors and proportions. Houses within the 7 × 7 detailed area kept their full geometry even when their shutters occupied a fraction of a pixel.

The [site compiler](scripts/houseline-sites.mjs) reads the final world file. It keeps each house's original model number, position, heading and scale. [Checks on the packed data](output/houseline-study/checked.json) matched all 22,422 entries to their ground levels and former silhouettes across 6,429 blocks. The eight entries that overlap the bespoke Cherry Lane group yield to that group when it is visible. The [signed build](output/houseline-study/verification.txt) retains every Wayside street, terrain, collision and address file in StreamingAssets.

[Rooflines.cs](Unity/Assets/Amherst/Rooflines.cs) keeps a small table of house positions separate from the streamed ground. The camera chooses the full model or its lighter counterpart based on distance and building width. The change occurs at about 123–192 m. Crossing a block boundary alone cannot change which model is selected. The 19 × 19 block skyline retains the lighter models beyond the detailed area. Terrain, steps, plantings, signs and collisions still load locally.

The [art compiler](scripts/houseline-kit.mjs) projects the original glass, paint, trim and shutters onto [one shared sheet](Unity/Assets/Resources/HomePaint.png). Dormers, gables, chimneys, eaves and porches stay three dimensional. The [28 paired models](output/houseline-study/kit.json) total 62,767 triangles at full detail and 2,695 at distance, before instancing. Individual buildings share these designs. This change preserves their appearance in the game. Matching each actual house still needs separate evidence and artwork.

### Streets, woods and distance

The [background compiler](scripts/houseline-streets.mjs) samples the same centerlines and widths used for driving. It also samples [587,460 white and yellow marking triangles](output/houseline-study/streets.json) in the central area, rejecting paint outside the represented road surface. This gives a faint lane pattern ahead of the detailed geometry. The center of town uses 1.125 m per texel. The surrounding area uses 6 m and the outer valley uses 12 m. [Horizon.cs](Unity/Assets/Amherst/Horizon.cs) applies that mapping on the background worker. The texture is already resident, so driving into a new block does not trigger another image decode. The 8192 × 8192 DXT1 texture with 14 mip levels occupies about 42.7 MiB of encoded pixels. The earlier 2616 × 1800 RGBA texture used about 24 MiB. These are storage estimates from texture format and dimensions, not a total memory measurement.

The near trees used to extend to 540 m, while the distant forest reached full size at 429 m. Dense groups appeared or disappeared as their owning block loaded or retired. In [the updated renderer](Unity/Assets/Amherst/Neighborhood.cs), the nearby crowns taper across the same 336–429 m band used by [the distant forest](Unity/Assets/Amherst/RidgeForest.cs). Near and far coverage use the same horizontal distance. The distant trees represent groups, so solitary street trees may still change shape. The [sources](CREDITS.md#rooflines-and-distant-streets) describe what comes from the map and what is artistic interpretation.

### Boundary tests

The [three pairs](output/houseline-study/compare.jpg) use elevated, narrow-angle cameras to magnify the transition. The [test script](scripts/houseline-difference.mjs) checks that each pair crosses exactly one grid line with an 8 cm move. It downsamples both 1080p frames to 640 × 360. A pixel counts when its average absolute RGB change exceeds 16 out of 255. Lower values indicate fewer large changes. The values include small camera shifts, moving vegetation, atmosphere and temporal antialiasing. They do not give a percentage of pop-in removed from ordinary gameplay.

| Area | Wayside | [Roads and houses](output/houseline-v2/differences.json) | [Rooflines with tree transition](output/houseline-v3/differences.json) |
| --- | ---: | ---: | ---: |
| Clifton Avenue | 6.42% | 4.70% | 1.75% |
| McClellan Street | 6.98% | 6.54% | 1.61% |
| Sunrise Avenue | 8.21% | 6.23% | 2.72% |

There are still visible changes in the ground and markings. Compare the pavement [just before](output/houseline-v3/south-far.png) and [just after](output/houseline-v3/south-near.png). Some distant nonresidential buildings still have plain sides.

### Rooflines verification

The [map checks](output/houseline-study/map-tests.txt), [roadbed samples](output/houseline-grade/run.txt), [shore and dam checks](output/houseline-shore/run.txt) and [16-stop tour](output/houseline-tour/run.txt) passed. The [24 matched tour frames](output/houseline-study/tour.txt) passed the comparison with Wayside. The [20 additional cameras](output/houseline-v3/run.txt) checked that the visible housing table and live block transforms agreed wherever a shared house was present.

The [route report](output/houseline-study/trips.json) compares one Wayside and one Rooflines drive per route on the M1 Pro, using Metal, a 1920 × 1080 window, vertical sync and the regular HUD. The [pace log](output/houseline-study/pacing.txt) measures wall time between Unity updates. Screen presentation can differ. The measurements cover departure through the final stop. They exclude startup and the stationary departure photo.

| Drive | Updates/s in Wayside | Updates/s in Rooflines | Worst interval in Rooflines | Block replacements | House triangles saved |
| --- | ---: | ---: | ---: | ---: | ---: |
| [East Pleasant Street](output/rooflines-rotary/handoffs.txt) | 83.6 | 84.4 | 24.22 ms | 14 | 76.1% |
| [Henry Street](output/rooflines-henry/handoffs.txt) | 75.2 | 78.0 | 24.94 ms | 63 | 70.4% |
| [Cherry Lane to Puffer’s Pond](output/rooflines-pond/handoffs.txt) | 68.3 | 69.6 | 29.21 ms | 154 | 62.7% |

Across the three Rooflines runs, all 28,002 recorded updates were within 33.33 ms. The same was true of the three Wayside baselines. The [pond trace](output/rooflines-pond/profile.png) shows slower intervals near the shore. The campus, rain, manual turns and higher speeds could give different results. Earlier development builds on the East Pleasant route averaged 80.7 and 80.3 updates per second. These samples are too small to attribute a rate change to any individual adjustment.

The last column estimates how much geometry the shared residential kit submitted, before GPU culling. For each visible house, the test compares the new triangle count to its full model within the loaded blocks or a 14-triangle silhouette beyond. It uses the same visible sites for both counts and excludes the bespoke Cherry Lane group. The light model can cost more than the old blank outline. That raised the estimate in 1,733 individual updates on the pond trip. Across that entire trip, the estimate fell from 52,921 to 19,714 residential triangles per update. The [per-update data](output/rooflines-pond/trip.csv) separates these counts from elapsed time.

### Reproducing the Rooflines checks

The standard `npm run bake:unity` builds the placements and textures after the road and sill files. The [placement check](scripts/check-houseline.mjs) decodes the model data, tests its texture coordinates and compares every site with the packed house and ground records. To recheck the signed releases, use fresh names for each run. The first command runs two offscreen players in sequence. The three drives use separate visible 1080p windows and turn off progress writes.

```sh
bash scripts/verify-houseline.sh new-roof-check
AMHERST_PREVIEW=rooflines scripts/verify-window.sh east-pleasant-run -rotaryDrive
AMHERST_PREVIEW=rooflines scripts/verify-window.sh henry-run -henryDrive
AMHERST_PREVIEW=rooflines scripts/verify-window.sh puffer-run -windowRide
python3 scripts/check-handoffs.py east-pleasant-run henry-run puffer-run
python3 scripts/valley-pacing.py east-pleasant-run henry-run puffer-run
```

The [interactive page](Amherst-Rooflines.html) uses [measurements](output/houseline-study/readings.js) generated by `python3 scripts/houseline-report.py` from the named release captures. The [static board](output/houseline-study/compare.jpg) uses the same full frames via `node scripts/houseline-board.mjs`.

## Wayside

### Placing the streetlights

The [street comparison](output/wayside-study/compare.png) uses matching Mac cameras on Belchertown Road and South East Street. The last row shows the same East Pleasant Street lamp at two times of day in Wayside. The [12 aerial views](output/wayside-study/alignment.jpg) overlay historical town locations on later MassGIS imagery. They help check placement in relation to lanes and verges. Aerial views alone cannot confirm individual lamps or wiring.

The [survey filter](scripts/wayside-survey.py) starts with 8,490 historical pole and light records. It keeps the original positions, measures distances from the variable-width game roads and excludes conflicts with paths, buildings, pavement, earlier poles and nearby sites. The [result](output/wayside-study/survey.json) adds 817 plain timber poles, 274 with lights and 243 stand-alone lights along 191 streets. The nearest new post center is 1.22 m from the modeled road edge. These are selected sites from 2009. [Sources and attribution](CREDITS.md#wayside-lights-and-poles)

The [model generator](scripts/wayside.mjs) infers short connections between neighboring poles. Twelve of 547 candidate spans failed the terrain check. The [packed resource](output/wayside-study/packed.json) contains 535 spans of four wires each. The [Mac test](output/wayside-southeast/run.txt) projected all endpoints and found at least 4.94 m between the modeled wires and terrain at the sampled points. It checked ground contact for each post and collisions at the active posts. Wire runs, equipment, transformer sites, dimensions and lamp designs are artistic estimates. Many poles have no modeled connection. These checks apply only to the game.

### Loading nearby streets

[Wayside](Unity/Assets/Amherst/Wayside.cs) reads a single [256,868-byte resource](Unity/Assets/Resources/Wayside.bytes) with ten shared meshes and placement records for 649 map blocks. Only the index, records, vegetation clearances and shared models persist across trips. The [terrain worker](Unity/Assets/Amherst/Streaming.cs) builds transforms for requested blocks. Each cable follows the slope between two anchors using a transformed instance of one curved mesh. The game culls shapes outside the camera, switches to lighter post geometry past 153 m and draws the remaining instances in batches. The collision footprints retire with the block. Lamp lenses glow at sunset without extra shadow maps or reflection updates. They do not cast pools of light on the road.

The [tree clearances](Unity/Assets/Amherst/WireTrees.cs) extend across neighboring blocks so the approach direction does not determine which side of a tree gets trimmed. The shorter side faces the wires. The tree shapes retain the autumn colors and have three detail levels. Individual branches can still overlap a line.

### Wayside tests

The [signed Mac player](output/wayside-study/verification.txt) retains the Sidewalks street and terrain files. The new resource is compiled into the player. The [library test](output/wayside-library1/run.txt) validated two 49-block windows, road markings and mesh reuse. The [roadbed check](output/wayside-grade/run.txt) covered 11,313 contacts on 19 roads. The [water test](output/wayside-shore/run.txt) checked shorelines and reservoir approaches. The [tour](output/wayside-tour/run.txt) passed 16 stops, traffic signals, the walk at Puffer’s Pond, a postcard and all chapters.

The [timing runs](output/wayside-study/pacing.txt) used an M1 Pro running Metal at 1920 × 1080, with the HUD visible and vertical sync on. The player counts wall time between successive Unity updates from departure to stop. The render counter advanced once per interval. Display presentation times were unavailable. The main-thread measurement includes streaming, street lookup and road updates. The last column is its 95th percentile on updates that uploaded a block.

| Route | Blocks replaced | Updates per second | Over 33.33 ms | Longest interval | Main thread p95 |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Cherry Lane to Puffer’s Pond](output/wayside-pond/handoffs.txt) | 154 | 68.3 | 0 / 16,421 | 30.21 ms | 4.12 ms |
| [South East Street at sunset](output/wayside-southeast/handoffs.txt) | 70 | 82.6 | 0 / 6,310 | 23.58 ms | 1.37 ms |
| [Campus Center Way](output/wayside-campus/handoffs.txt) | 21 | 80.5 | 0 / 3,029 | 19.54 ms | 2.25 ms |

The [pond comparison](output/wayside-pond/profile.png) includes an earlier Valley run on the same route. That run averaged 61.7 updates per second with 19 over budget. In [Wayside](output/wayside-pond/timings.json), 63 of 78 speculative requests became required, at most three reads were pending, and the longest block change finished within 3.72 m of driving. While replacing a block the game kept at least 48 of 49 loaded. It averaged 47.7 updates per second across the slowest 30 updates near the pond.

On the [same seven campus checkpoints](output/wayside-study/campus.txt), peak time in streaming and road checks fell from 17.85 and 25.56 ms in the two original Amherst.app runs to 2.54 ms in Wayside. Sidewalks peaked at 2.45 ms. Mean update rate fell from 89.3–89.6 in the original to 81.4 in Sidewalks and 80.5 in Wayside. The runs were recorded at different times and include other map and rendering changes. They cannot establish which change affected the mean. These short trips do not guarantee a minimum across the whole world.

During a separate [North Hadley Road stress test](output/wayside-delay/handoffs.txt), the game held incoming blocks for eight moving updates on each of two approaches. All 49 blocks stayed loaded throughout both delays. The player then replaced 14 blocks without an update over 33.33 ms during the changes. The [24 matching tour views](output/wayside-study/tour-check.txt) also passed the visual regression check against Sidewalks. The camera checks can catch large changes but cannot rule out a brief pop between views.

### Reproducing the field checks

The regular `npm run bake:unity` uses [the filtered records](src/wayside.json). To repeat the optional source import, first stage the streets, driveway and walk data and place the 2009 archive at `.cache/alignment/Amherst_MA_Basemap_2009.lpk`. Then run the following from the project root.

```sh
uv run --no-project --with pyogrio --with pyproj --with numpy --with shapely python scripts/wayside-survey.py
node scripts/wayside.mjs
npm run check:map
node scripts/wayside-reference.mjs
```

These commands test the released Wayside app in sequence. Choose unused run names. The drive script reserves each output directory.

```sh
AMHERST_PREVIEW=wayside scripts/verify-window.sh east-trip -southeastDrive
AMHERST_PREVIEW=wayside scripts/verify-window.sh pond-trip -windowRide
AMHERST_PREVIEW=wayside scripts/verify-window.sh campus-trip -garageDrive
AMHERST_PREVIEW=wayside scripts/verify-window.sh delayed-trip -bridgeDrive -delayTerrain
python3 scripts/check-handoffs.py east-trip pond-trip campus-trip delayed-trip
python3 scripts/valley-pacing.py east-trip pond-trip campus-trip
python3 scripts/branch-timing.py --route pond pond-trip
python3 scripts/branch-timing.py --route southeast east-trip
python3 scripts/branch-timing.py --route campus campus-trip
```

## Sidewalks and road markings

### What changes on the street

The [comparison](output/publicways-study/compare.png) uses full 1920 × 1080 frames from two Mac players with the same cameras. Montague Road and Sunderland Road have separate ladder crossings, breaks in the lane paint and four concrete landings. Two side entrances lost unsubstantiated stripes. The [survey fit](output/publicways-study/walks.jpg) compares nine sites with the MassGIS spring 2025 aerial. The southern fork and the east parking entrance use the newer alignment. No regulatory signs, signal phases, street connections or driving heights changed.

The [town import](scripts/public-walks.py) uses historical sidewalk polygons and their surface types, clips them to the game's actual street edges, and excludes modeled walks, buildings and sites with newer plans. It connects short breaks across mapped driveways only when a centerline reaches a sidewalk on both sides. End widths, driveway links and curb ramps are estimates. The [sources](CREDITS.md#street-sidewalks-and-the-library-crossings) span different dates. There is no claim of complete or current legal coverage.

The [packed-data check](output/publicways-study/coverage.json) found new surface in 676 blocks. It sampled 21.61 km of new coverage along the town's 53.94 km plow inventory. That measurement excludes the separately modeled raised walks. The new paths follow the terrain, so they do not create a physical curb step. The [checker](scripts/check-public-walks.mjs) verifies both duplicated pixel rows, every retained curb field, both ladders and four landings. It sampled 1,185,177 points on street centers and 34 cm inside the edges, with zero samples inside the new paths.

### Streaming

[WalkFields](Unity/Assets/Amherst/WalkFields.cs) reads a 10,664-byte directory for 888 compressed pages. Each reader seeks to the requested block and expands one 290 × 290 RGBA page. The first two channels retain curb shading and plant exclusions. The last two store distances from asphalt and concrete edges. [GroundMix](Unity/Assets/Resources/GroundMix.shader) applies them when the ground texture is composed, with no separate sidewalk renderer. The block keeps its pages through detail changes. [Streaming](Unity/Assets/Amherst/Streaming.cs) reclaims them on retirement or discarded reads and retains up to twelve spare pages shared with driveway data. Map jumps can still read synchronously.

Each reader also owns [marking buffers](Unity/Assets/Amherst/RoadFurniture.cs) for up to 12,288 vertices. It uses the 49 × 49 ground grid already computed for this block. Positions outside the grid still sample the terrain directly. Oversized runs get temporary arrays. The renderer uploads only the used range, then returns storage. [Live validation](output/publicways-library1/run.txt) compared 47,700 vertices to fresh projection, including UVs, indices, tangents and normals. It checked pavement bytes and marking counts in two 49-block windows. [Two deliberately delayed handoffs](output/publicways-delay/handoffs.txt) retained all 49 blocks through each eight-update delay.

### Driving tests in Sidewalks

The [signed Mac build](output/publicways-study/verification.txt) contains the tested data. Tests ran in a 1920 × 1080 Metal window on the M1 Pro, with the HUD visible and vertical sync enabled. [Timing](output/publicways-study/pacing.txt) measures wall time between successive Unity updates. The app's render counter advanced once per interval. The trace cannot measure what the display presented. All three trips followed the same 3.54 km route, with 28 changes to the loading window and 196 block replacements per trip.

| Run | Mean fps | Over 33.33 ms | Longest interval | Main thread p95 on upload | Late during replacements |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Branch](output/montague-trip/handoffs.txt) | 68.8 | 10 / 18,871 | 45.9 ms | 4.16 ms | 3 |
| [Sidewalks 1](output/publicways-trip/handoffs.txt) | 68.9 | 6 / 18,896 | 96.4 ms | 4.90 ms | 0 |
| [Sidewalks 2](output/publicways-repeat/handoffs.txt) | 70.0 | 2 / 19,213 | 55.4 ms | 4.25 ms | 0 |

On [both Sidewalks runs](output/publicways-repeat/profile.png), the main thread reused marking buffers for 77 of 80 nonempty reads from startup through arrival. This avoided about 19 MB of cumulative array allocations per trip. Of 377 curb, sidewalk and driveway page requests, 281 reused an existing page. The two runs saw 17 collections each, compared to 20 in Branch. The 95th percentile of main-thread work during uploads was higher in Sidewalks.

All [eight late updates](output/publicways-study/late.csv) followed frames with an empty required queue and no block change, promotion, demotion, collision or horizon event. Three had speculative reads outstanding. GPU samples are asynchronous. The [repeat check](output/publicways-study/repeat.csv) found a peak of 21.0 ms within 16 m of the first run's 96.4 ms pause on the second pass. The trace does not identify the root cause.

The shorter [Campus Center Way comparison](output/publicways-study/campus.txt) is mixed. The back-to-back Branch and Sidewalks runs averaged 90.9 and 81.4 fps. Mean streaming plus road lookup took 0.048 and 0.046 ms. Present wait averaged 5.92 and 7.06 ms. Neither pass exceeded 33.33 ms. The new player's slower average there is still unexplained.

The [roadbed run](output/publicways-grade/run.txt) covered 11,313 contact checks on 19 roads, the [shore run](output/publicways-shore/run.txt) covered the reservoir approaches, and the [tour](output/publicways-tour/run.txt) exercised all 16 stops, the signal sequence, the pond walk and the return to the car.

### Reproduction

The checked-in [geometry](src/public-walks.json) is the normal input. To refit from the original records, place the 2009 archive at `.cache/alignment/Amherst_MA_Basemap_2009.lpk` and run these steps with Node 22 and uv after `scripts/architecture.mjs` has baked the world and curb margins.

```sh
uv run --no-project --with pyogrio --with pyproj --with numpy --with shapely python scripts/public-walks.py
node scripts/public-walks.mjs
node scripts/roads.mjs && node scripts/name-posts.mjs
npm run check:map
```

The regular `npm run bake:unity` includes the packing and validation steps. Use an unused output name for each native drive. Run one test at a time.

```sh
AMHERST_PREVIEW=sidewalks scripts/verify-window.sh walk-drive -branchDrive
python3 scripts/check-handoffs.py walk-drive
python3 scripts/branch-timing.py --out output/walk-drive montague-trip walk-drive
AMHERST_PREVIEW=sidewalks scripts/verify-window.sh walk-delay -bridgeDrive -delayTerrain
python3 scripts/check-handoffs.py walk-delay
```

## North Amherst Library and streamed geometry

### How a block arrives

The [reader](Unity/Assets/Amherst/WorldData.cs) inflates a block on a worker. Previously each new streetscape allocated a packed byte array, a duplicate floating-point array, several vertex arrays, a winding index array and per-material lists. The [new reader](Unity/Assets/Amherst/MeshStaging.cs) lends each job its own packed bytes, positions, normals, UVs and material lists. It reads the payload as a span, flips each triangle as it fills the material list and uploads just the current vertex range. This avoids a second copy of the source floats and prevents the tail of an earlier mesh appearing on a smaller block.

Ordinary driving has at most three pending reads. A map jump may also need a synchronous read. The four staging slots each retain up to 98,304 vertices, approximately 5.25 MiB of packed and vertex storage apiece, plus index lists. Larger blocks use exact-size temporary arrays. Oversized index lists are dropped on return. Geometry lives in the engine after upload. Sidewalks, ramps and treads stay with their block because the player may walk on them long after the next read. A canceled prefetch gives up its packet only after its worker finishes.

The [native size-change test](output/montague-walk2/run.txt) compared pooled and separately allocated meshes on six successive reads. All 597,777 positions, normals, UVs and ordered indices agreed. An oversized downtown block bypassed the pool. All 3,930 vertices of the first block’s walking surfaces stayed unchanged. The saved byte counter measures the payload of four reused arrays on successful reuses. It excludes list capacity and the two eliminated copies. It is a cumulative allocation estimate, not the reduction in resident memory.

### Campus Center Way

For a comparison with the original Amherst.app on the same Mac, I repeated the 319 m Campus Center Way route twice in each binary. All four runs used a 1920 × 1080 native window with the HUD and vertical sync on. Each passed the same seven checkpoints. The [four-run table](output/montague-study/campus.txt) compares fresh measurements. The older historical run with 183 long frames did not reproduce under current conditions.

| Measure | Amherst.app | Amherst Branch.app |
| --- | ---: | ---: |
| Peak streaming and road lookup CPU time | 17.85 and 25.56 ms | 2.45 and 2.32 ms |
| Longest update interval | 30.00 and 33.34 ms | 20.98 and 20.85 ms |
| 95th percentile update interval | 13.58 and 13.15 ms | 14.67 and 14.69 ms |
| Average fps | 89.6 and 89.3 | 89.2 and 89.4 |

The largest spikes fell while typical frame times were slightly higher. These builds differ in map content, renderer and streaming changes over multiple revisions. Use the library trip below to compare the latest two revisions.

### Frame pacing on Montague Road

Two native 1920 × 1080 runs with the HUD and vertical sync on followed the same 3,538 m from Cherry Lane. The [first run](output/montague-first/timings.txt) used the initial library mesh and the previous loader. [Branch](output/montague-trip/timings.txt) used the revised library exterior and staging buffers. This comparison includes both changes. Each row in the driving trace represents the interval between Unity updates. It cannot establish when a particular pixel reached the display.

| Measure | First run | Branch |
| --- | ---: | ---: |
| Average fps | 68.2 | 68.8 |
| Garbage collections during motion | 50 | 20 |
| Main-thread streaming and street checks on upload frames, p95 | 4.235 ms | 4.159 ms |
| Slowest upload CPU time | 7.324 ms | 5.141 ms |
| Frames above 33.33 ms | 4 of 18,712 | 10 of 18,871 |
| Longest update interval | 41.55 ms | 45.87 ms |
| Slowest 30-update stretch | 47.3 fps | 49.6 fps |

The [staging counter](output/montague-trip/run.txt) recorded 161 reuses in 168 eligible reads since startup, avoiding 367,583,832 bytes of cumulative array allocation. The [28 changes of neighborhood](output/montague-trip/handoffs.csv) replaced 196 blocks while keeping 48 or 49 live. The [intervals above budget](output/montague-study/late.csv) include three after a tile was added and one after texture promotion. Six had no pending work or transfer. One coincided with a collection. The two runs show a reduction in allocation pressure. They do not establish a reduction in isolated dropped frames.

All [13 matched stills](output/montague-study/fixed.txt) passed the image comparison with Valley. The [gameplay tour](output/montague-study/screens.txt) also checked 23 matching views. Its moving shot after 210 updates differed in position by 0.548 m. The fixed check of that bend uses the earlier position in [both players](scripts/staging-views.csv).

### What changed at the fork

The [North Amherst Library](https://www.joneslibrary.org/394/North-Amherst-Library) now occupies the former stock house site in tile (-10, -17). The [model](scripts/montague.mjs) uses the 2009 municipal outline, 2015 lidar and [reference material listed in the credits](CREDITS.md#north-amherst-library-at-8-montague-road). The new site replaces one large collision box with 13 smaller footprints. The steps, old portico and north entrance use the same walking surfaces as the rendered model. The interior remains closed. Search by the name or **8 Montague Rd** for a stop in the travel lane on Montague Road. The camera looks toward the old entrance on arrival.

[Roof fit](output/montague-study/survey.json) uses 431 eligible lidar returns and 78 retained one-metre squares. Median absolute error on those same squares was 1.285 m on the previous house, 0.252 m on the new close model and 0.239 m on its distant silhouette. This is a fit to the source for the historic wing. The [2024 renovation](https://www.amherstma.gov/DocumentCenter/View/72700/PRESS-RELEASE---Ribbon-Cutting-at-the-North-Amherst-Library-05-13-2024) postdates those returns. The new roof height, entry ornament, planting and individual parking spaces are interpretive. Both the residential roofs and civic profile are drawn in this tile at distance. The remaining 32,699 compressed map tiles match Valley exactly, as do this tile’s terrain pixels and road IDs. The retired house’s sill was the only change to the sill register.

Run `scripts/verify-branch.sh` with a fresh output prefix to repeat the guided trip, 13 matched camera views, address lookup, exterior walk and mesh tests. The two app bundles must be present. For the survey, use `scripts/roof-points.py montague` with its listed dependencies, then `scripts/check-montague.py` with NumPy and Shapely. An optional first argument supplies the prior build’s StreamingAssets/Amherst directory for the paired checks.

## Forests across the valley

At Atkins Reservoir the forest used to end in a straight line on the hills beyond the islands. The old land cover stopped at the county boundary. An initial attempt to add trees across the water [exposed the gap](output/range-first/two-islands.png). The Mac game now uses all four county rasters that intersect the playable rectangle. See [the same cameras in both builds](output/valley-study/compare.png).

[Comparing the grids](scripts/compare-cover.py) [retained all 432,029,452 previously classified square metres](output/valley-study/coverage.txt), filled another 246,037,732 and left 16 unclassified. [Comparing the packed map](scripts/check-valley.mjs) with the earlier one showed [identical geometry and metadata in all 30,224 original cells](output/valley-study/compare.txt). The road graph, survey, elevations and reservoir data also matched. Three newly covered cells along the northern edge contain [1,696 additional pixels of island land inside mapped water outlines](output/valley-study/islands.txt).

[ValleyTrees](scripts/valley-forest.mjs) stores two bytes per 12 m patch. A patch may contain one representative crown. Of [2,918,469 placements](output/valley-study/trees.txt), 16,102 use a local lidar height. Other heights come from the land-cover class and a seeded variation. Roof, paving and water exclusions remove candidates. An [original tree atlas](scripts/tree-line.mjs) provides eight pairs of branch profiles. Nearby trees still have their own models, shade and collision rules.

The [horizon worker](Unity/Assets/Amherst/Horizon.cs) retains the current view while preparing a new terrain mesh and [forest pages](Unity/Assets/Amherst/RidgeForest.cs). Each point on the distant surface sits 54 cm below the common height field to prevent flickering between overlapping meshes. Moving the camera no longer changes the height of that point to imitate trees. A single step east, west, north or south reuses 678 out of 709 pages. Crowns rise into the existing near trees from 336 to 429 m and taper away between 1,590 and 1,980 m. The [water shader](Unity/Assets/Resources/StillWater.shader) blends the shoreline reflection with the open reservoir between 260 and 660 m. The smaller ponds keep their previous settings.

The [camera check](scripts/check-valley-camera.sh) uses the native player at 33 fixed positions. Seven pairs straddle tile lines by 3 mm on each side. [The image check](scripts/check-woodline.mjs) counts pixels where any channel differs by more than 32 levels out of 255. Water, foliage, traffic and temporal sampling also change between frames. This diagnostic alone cannot establish that every transition is invisible.

### Keeping tree placement off the driving thread

[Streaming.cs](Unity/Assets/Amherst/Streaming.cs) allows up to three reads at once. The same job samples the shoreline and prepares [trees and shrubs](Unity/Assets/Amherst/Woodland.cs) in two ordered groups. At attachment the renderer inserts both groups in their old positions relative to the authored trees. The nine blocks around Cherry Lane still follow the original sequence because the specific parked cars and trees there affect where another trunk can go. On the far hills the worker also groups the tree transforms by their branch profile. The camera can reuse a whole group except at the near and far fade bands.

Run `scripts/check-valley-camera.sh` to compare the background work against the original order on the main thread. This extra work runs only with `-checkGrowth` and stays out of drive measurements. [The test log](output/range-pooled/run.txt) recorded at least 269,054 matching species and transforms across 900 tile loads. The 33 cameras had the same crown counts before and after this optimization. At the Atkins overlook the [previous build](output/range-before/changes.txt) showed 26,068 pixels above the threshold versus [3,812 in Valley](output/range-pooled/changes.txt). The island, dam and farm cameras recorded more changes in the new build.

### Waiting for the next neighborhood

A delayed read used to remove another old block on every frame it spent waiting. On the [first drive after moving tree placement](output/valley-final/handoffs.csv) that left 46 blocks around the car at 878.5 m. Valley retains the old blocks until a completed replacement is ready. It releases the farthest outgoing block, then uses that slot for the new one on the next update. It can have 48 or 49 blocks during an ordinary handoff. Teleports and initial load start separately.

To test delayed publication, run `AMHERST_PREVIEW=valley scripts/verify-window.sh hold-bridge -bridgeDrive -delayTerrain` and then `python3 scripts/check-handoffs.py hold-bridge`. Pick a fresh output name for another run. In the [North Hadley Road test](output/pool-delay/handoffs.txt) all 49 blocks stayed in use through each eight-update wait. The car crossed the two boundaries, swapped 14 blocks, cleared all five route gates and [stopped at the pin](output/pool-delay/arrival.png). This is a scheduling stress test. The ordinary timed runs omit the delay and the extra placement checks.

[The packaged map](output/valley-pool/verified.txt) matched all 20 staged data files. [Roadbed checks](output/pool-grade/run.txt) exercised 11,313 points across 19 roads and compared 31,014 indexed searches with full searches. [Water and dam checks](output/pool-shore/run.txt) tested five water interiors and both islands in Atkins Reservoir. At Winsor Dam, all 2,792 lane samples cleared the car, all 2,792 edge samples touched the barrier and the car [arrived at the overlook](output/pool-shore/arrive.png).

### What the player measured

[The drive log](output/valley-pool/run.txt) counts buffer reuse from startup through arrival. Each read gets exclusive use of a 49 × 49 vertex array and two plant lists. Once those have been copied, the next job can reuse them. The 288 × 288 pixel map and the live grove stay with the block until it retires. The test reused 166 pixel pages, 215 read buffers and 154 groves. When a speculative read becomes irrelevant, the main thread waits for it to finish in the background before recycling its storage. [Unity’s instanced rendering API](https://docs.unity.com/en-us/engine/6000.7/script-reference/unityengine/graphics/rendermeshinstanced) accepts the list and a start index so each batch of distant trees can skip a copy.

These are individual passes over the same [2.68 km drive](output/valley-pool/profile.png) on Apple M1 Pro, Metal, 1920 × 1080, with HUD and vertical sync enabled. Each trip took about 240 seconds. Timing covers departure to stop and excludes initial loading. The upload column measures the 95th percentile of time on the main thread for streaming, street lookup and traffic controls on the 154 updates that attached a block.

| Player | Mean fps | Upload p95 | Longest frame | Over 33.33 ms |
| --- | ---: | ---: | ---: | ---: |
| [Puffer](output/puffer-road/timings.txt) | 63.6 | 7.66 ms | 41.23 ms | 5 / 15,286 |
| [Valley with distant forests](output/valley-pond/timings.txt) | 61.7 | 9.53 ms | 49.77 ms | 19 / 14,835 |
| [Background preparation](output/valley-final/timings.txt) | 62.3 | 7.11 ms | 53.19 ms | 21 / 14,990 |
| [Retain the old block](output/valley-road/timings.txt) | 62.4 | 6.23 ms | 58.37 ms | 18 / 15,006 |
| [Valley release with reused buffers](output/valley-pool/timings.txt) | 61.7 | 5.85 ms | 42.38 ms | 19 / 14,842 |

[The frame analysis](scripts/valley-pacing.py) matches an interval to the work immediately preceding it. Before reuse, all three late intervals after an upload also showed a collection counter increase. [In the release](output/valley-pool/pacing.txt) two late intervals followed a tile upload and 17 followed an update without a streaming event or a pending tile. None coincided with a collection. This association alone cannot establish what caused a specific delay. The [last 33 m](output/valley-pool/sections.txt) still averaged only 44.6 fps and accounted for six long frames. [Individual timings and coordinates](output/valley-pool/late.csv) make it possible to revisit each of these locations.

To repeat the driving test with a fresh output name, run `AMHERST_PREVIEW=valley scripts/verify-window.sh my-valley-ride -windowRide`, then `python3 scripts/check-handoffs.py my-valley-ride` and `python3 scripts/valley-pacing.py puffer-road my-valley-ride`. The [separate tour](output/pool-tour/run.txt) exercises 16 stops, traffic lights, braking, the walk to the water, a postcard, returning to the car and all chapters. Offscreen tests do not establish normal driving performance.

## The drive to Puffer’s Pond

[Amherst Puffer](Amherst%20Puffer.app) uses the same tile ring, road page sizes, tree models, shadow reach, camera range and weather controls as the Loop build. It changes how each new tile finds roads and how much shadow texture the renderer processes.

### Road searches during streaming

The [tile preparation job](Unity/Assets/Amherst/Streaming.cs) now builds [road segment lists](Unity/Assets/Amherst/WorldData.cs) alongside the terrain sample grid. Each 144 m tile has 36 squares, each 24 m wide. If a tile contains fewer than 12 road segments, the original linear scan is cheaper to set up. The game also uses the full scan for queries outside the tile and for deck selection at bridges.

At the center of each square, find the distance to the nearest road segment. Moving to any point in that square can increase that distance by at most the square’s radius. Any competing segment can get closer by at most the same amount. Keep all segments within twice that radius of the best distance, with 25 cm of extra clearance. Preserve the original order to retain the same winner in a tie. Compute the exact projection, width and heading for the query point. The game releases the lists with the tile.

The [native road test](Unity/Assets/Amherst/RoadbedCheck.cs) compares this path against the original full scan. It tests subcell corners and interiors, tile edges, mapped vertices, bridge approaches and wheel paths. All 31,014 comparisons matched exactly. Across 160 indexed tiles the lists retained 69,179 of 477,108 possible segment entries. This ratio describes the data in the lists. The [trip timings](output/puffer-road/comparison.txt) measure the actual change in the game.

### Tree shadows at the south beach

The final 33 m of the original drive missed 50 of 160 frame deadlines while the tile queue was empty. In a separate offscreen test at 1920 × 1080 on the M1 Pro the parked camera took 29.65 ms of GPU time with the full scene and 13.14 ms without instanced scenery shadows. Omitting the leaves alone gave 14.83 ms. These tests overlap and their savings cannot be added. The temporary diagnostic switches are absent from the playable build.

[Lighting](Unity/Assets/Amherst/Lighting.cs) uses four 1280 × 1280 shadow maps for the sun, with cascade boundaries at 7%, 19% and 43% of the same 108 m reach. The maps were previously 2048 × 2048. This trades fine shadow definition for lower shading cost. The screen still renders at 1920 × 1080. The settings remain fixed while driving. A [stationary comparison](output/park-suns/game.log) measured 30.17 ms and 20.85 ms respectively. For performance in motion see the [native driving tests](output/puffer-road/sections.txt).

Run `scripts/verify-puffer.sh` to repeat the 139 m approach and complete drive. The script runs the signed player with the HUD and display synchronization enabled, checks focus, requires a complete stop at the south beach and keeps the normal save separate. [The chart](output/puffer-road/profile.png) groups frame intervals in 50 m sections. Each dot in the lower panel represents the streaming portion of a frame that attached a tile, including street lookup and controls. Durations overlap with other work and differ from elapsed time between updates.

### Preparing shaders before the drive

The [first long run](output/puffer-full/sections.txt) with the new shadows and road index showed two isolated pauses, 699 ms on the approach from Cherry Lane and 676 ms approaching Pine Street. Neither update had a pending tile. The [macOS log for that player](output/puffer-full/metal.txt) recorded Metal shader compilations around both times. This is evidence of a possible first-use compilation problem. The log does not isolate every cause of a slow frame.

Following [Unity’s graphics state warmup guidance](https://docs.unity3d.com/6000.7/Documentation/Manual/shader-prewarm.html), a development player traced 75 graphics states across 66 shader variants on this Mac. The [small state collection](Unity/Assets/Resources/ValleyDrive.graphicsstate) describes the camera views along the drive, several school and campus stops, walking, the map and the weather effects. [Startup](Unity/Assets/Amherst/Homecoming.cs) checks the platform and graphics device, schedules those jobs and waits for completion before handing over the car. Other platforms and missing resources skip this step. The [release run](output/puffer-road/run.txt) recorded all 75 completed in 0.339 seconds. The [Metal log](output/puffer-road/metal.txt) recorded compile activity during startup and none from departure through arrival. The longest frame was 41.23 ms. Since the OS driver cache persists across launches, measurements on one machine cannot separate this change from driver caching.

To refresh the collection when shaders or graphics settings change, use an unused preview output and run `AMHERST_TRACE=1 AMHERST_PREVIEW=bridges scripts/unity.sh build`. In that development player, use `-amherstTest -offscreenTour -timingProbe -traceAmherst -force-metal -screen-fullscreen 0 -screen-width 320 -screen-height 180` and set `AMHERST_OUTPUT` to a fresh folder. Check the captured state count, then import the output as `Assets/Resources/ValleyDrive.graphicsstate` in the Unity project. The capture code only compiles into development players. Rebuild without `AMHERST_TRACE` for a normal game and verify that the state counts agree in the test log.

### Grantwood Drive and North Cemetery

[The registration pass](scripts/grantwood-survey.py) fits seven East Pleasant vertices against 65 cross sections. It uses the mapped road edges, the two white edge lines and the middle of the yellow paint. It keeps the Pine Street endpoint fixed, moves the Grantwood junction with its connecting streets and carries the travel lane widths into the adjoining segments. The western line opens at Rolling Ridge Road and the eastern line at Grantwood. The two lines across the street from those turns remain continuous. The placement pass also reconciles two duplicate poles with the overhead line. See [data credits](CREDITS.md#grantwood-drive-to-north-cemetery) for the scope and dates of the sources.

Run `node scripts/check-grantwood.mjs 'Amherst Puffer.app'` to compare the packaged road data with the staged copy and test five shared nodes, the line openings and the surface profile. The 66 withheld measurements sample other rows of the same aerial image. They measure agreement with the painted road in that image. They cannot establish current conditions or survey accuracy. The [roadbed test](output/puffer-grade/run.txt) also includes 381 vehicle clearance checks at four entrances.

## Returning to Cherry Lane

[Amherst Loop](Amherst%20Loop.app) keeps the 144 m tile grid, drawing distances, tree transitions, shadow settings, collision and original road geometry. It changes which work runs on a driving frame.

* [Terrain](Unity/Assets/Amherst/Horizon.cs) uses one reusable vertex array. A worker computes the positions, UVs, triangle normals and bounds of the hills. It combines normals at shared vertices. The player keeps showing the previous mesh until the new one is ready and a frame has no road tile work. A new cell supersedes a stale result. The main thread uses a [single buffer upload](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/Mesh.SetVertexBufferData.html). Explicit jumps still wait for the immediate view.
* [Neighborhood](Unity/Assets/Amherst/Neighborhood.cs) tests buildings and props individually before combining them for instanced drawing. Extending the camera planes along the direction of the sun retains nearby shadow casters. [Ten sets of face ranges](scripts/loop-packets.mjs) allow Unity to cull parts of Cherry Lane separately. The generator checks all 205,610 triangles exactly once. Splitting the geometry and changing texture copies alone produced no measurable gain in average frame rate on the first two runs.
* When a road page moves to the smaller pool, [Streaming.cs](Unity/Assets/Amherst/Streaming.cs) copies its existing mip levels if formats match and the device supports [texture copies](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/Graphics.CopyTexture.html). The fallback uses a blit. Moving in the opposite direction still recomputes the full texture.

The [test driver](Unity/Assets/Amherst/ReturnCheck.cs) starts at home with the HUD active, takes Emily Lane to the loop on Sheerman and comes back without moving the camera by hand. It checks the bend twice and waits for all 49 tiles on return. To repeat the window test, use `AMHERST_PREVIEW=loop scripts/verify-window.sh another-loop -loopReturn` with a new output name. To compare the saved runs, use `python3 scripts/check-return.py return-base return-slices return-cull return-final` and `python3 scripts/check-streaming.py return-base return-final`. Event 32 denotes a hill upload and must occur by itself during normal travel. Measurements include the full start-to-start interval. The loop face column is an upper bound from mesh bounds, not a GPU counter.

The [baseline](output/return-base/timings.txt) adds the same route instrumentation to the Drive version. [Stage two](output/return-slices/timings.txt) separates the island and houses and reuses texture mip levels. [Stage three](output/return-cull/timings.txt) adds individual visibility checks. The [release](output/return-final/timings.txt) also moves terrain preparation to the worker and adds the street signs. These are separate runs on one M1 Pro with an older copy idle. Cache state, other processes, power and thermals can all affect comparisons.

### Testing the cell boundaries

The [school trip](output/loop-wildwood/comparison.txt) is a second drive with the same endpoints and camera settings as the earlier run with the large hitch. On the M1 Pro the slowest interval fell to 42.98 ms near the same bend. The preceding update spent 0.06 ms in the streaming section and recorded no tile work. As the GPU can be several frames behind, this does not establish what caused that particular delay. The maximum update interval on the [return trip](output/return-final/comparison.txt) was 41.62 ms.

[The boundary check](scripts/check-handoffs.py) follows each queue from the first removal to the frame after its last upload. Every count change has to match the recorded tile event. On the [school trip](output/loop-wildwood/handoffs.txt) the car traveled up to 4.32 m while replacing a row, and on the [neighborhood trip](output/return-final/handoffs.txt) up to 3.81 m. Replacements take several frames and do not suspend motion. The minimum resident count was 48 tiles. These checks measure timing and residency. They cannot exclude all texture changes or visible seams.

Use `scripts/verify-loop.sh` to record fresh results. Both runs use the signed standalone player without loading or changing the shared save. Use `node scripts/check-return-views.mjs return-old return-new` to compare the [18 reference views](output/return-new/views.txt). The separate [street name check](output/return-posts-after/views.txt) uses `scripts/wayfinding-views.csv`. A changed pixel count includes temporal antialiasing and moving vegetation. Inspect changed areas in the source images.

## Streaming while driving

[Amherst Drive](Amherst%20Drive.app) uses the same map as School Walk. A [rolling 7 × 7 grid](Unity/Assets/Amherst/Streaming.cs) selects 144 m squares. The far building and terrain renderers and the near camera distance stay in place.

* A maximum of three pending or completed packets can occupy the asynchronous read queue. When the current square is filled, the scheduler looks 38 m ahead along recent travel and requests the nearest incoming cells. A turn drops obsolete results as they complete. Each job projects terrain and [road paint](Unity/Assets/Amherst/RoadFurniture.cs), builds the normal arrays for the paint and prepares meshes in memory. The main thread applies the Unity objects.
* When driving, the scheduler alternates releasing old blocks and attaching ready ones. Two spare textures per size can be reused. Some time still goes to mesh uploads, object creation, vegetation and the horizon. There is no hard time limit for attaching a single block.
* The land cover texture is 512 px per side on distant tiles. Road tiles within 185 m of their nearest edge use 1024 px. Promotions happen on available frames, with demotion beyond 258 m to prevent toggling at one distance. The original ground fields stay with the tile, so promotions leave signs, planted trees, collision and parking unchanged. Paint remains separate geometry. Ground contact is prepared near the player and retained until tile eviction.
* Starting and jumping to a destination are different. Both still load the nine surrounding tiles synchronously to establish collision before the next simulation tick. Performance on a moving route cannot predict map-jump time.

[Comparison](output/stream-wildwood/comparison.txt) · [Baseline frame data](output/schoolpath-ride/trip.csv) · [New frame data](output/stream-wildwood/trip.csv). The 1080p test used a normal window and the HUD, with another game copy open. A memory inspection overlapped the baseline near its largest hitch. It was omitted from the repeat run. Both intervals are retained. The two runs show observed behavior, and cannot isolate the effect of the code from caching or other activity on the Mac.

Run `scripts/verify-streaming.sh` for both trips or `python3 scripts/check-streaming.py schoolpath-ride stream-wildwood` to analyze the existing CSVs. The streaming interval includes street lookup and traffic control updates. The separate wall clock measures start-to-start frame intervals. The comparison looks at the half second immediately after each tile crossing. The event column is a bit mask with retirement 1, attachment 2, promotion 4, demotion 8 and ground contact 16. Prefetch hits count requests already in the queue when the car crossed a tile boundary. They include jobs still decoding.

## Strong Street to Chestnut Street

The [route](scripts/schoolpath-plan.mjs) links the Wildwood drop-off crossing, the side of the elementary school, the three tennis gates and the middle school drive. The [aerial comparison](output/farmroad-study/route.jpg) shows the walk in gold. The middle school canopy uses four separate supports and a recessed wall for collision. The walk passes under the canopy. The original roof footprint closed off that sidewalk.

[Wildwood Drive](scripts/wildwood-drive.mjs) defines a local axis for paving and lane paint. It returns to the map at each end and keeps the maximum offset at 33 cm. The straight section has two 10 ft travel lanes and two 5 ft bicycle lanes. The [paint generator](scripts/schoolpath-paint.mjs) uses local strokes for the rider symbols and the East Pleasant approach lettering. The [footways and signs](scripts/schoolpath.mjs) use draped triangles and an atlas. Material tag −29 carries the sign faces, and −30 reuses worn asphalt with pedestrian support. No change to input, acceleration or suspension is included.

**Verification.** Run `npm run check:map` after baking. [School checks](scripts/check-schoolpath.mjs) decode packed tiles and lane markings, checking the sign roots against pavement and the walk exclusion mask, face counts, letter strokes and 114 cross sections through the main approach. These are geometry checks against the reconstruction. See the [source limits](CREDITS.md#strong-street-to-chestnut-street).

Run `scripts/verify-schoolpath.sh` against the signed release to exercise the player in both directions. It feeds the shipped walk controller 5 cm increments along an authored test line with sampled streaming and six full-size captures each way. This fast traversal checks clearance and changes of height. It provides no frame-rate measurement. `node scripts/schoolpath-plate.mjs` rebuilds the comparison map from the local cached 2025 imagery. The [camera list](scripts/schoolpath-views.csv) defines identical poses for both versions in the [gallery](Amherst-Views.html#walkway-entrance).

## Amherst College and the Main Quad

[Amherst Quad](Amherst%20Quad.app) preserves the road graph. The [campus survey](scripts/quad-survey.py) samples the town’s paved polygons across Johnson Chapel Road, Quadrangle, Mead Drive and both parts of Barrett Hill Road. The width fit uses 386 cross sections. It excludes parking flares and uses estimated widths where the survey ends. The 315 m by 242 m ground plan distinguishes lawn, two kinds of walks, parking, shoulders and lanes. It includes 79 mapped tree positions supported by the laser scan and 16 estimated from canopy peaks. The [aerial comparison](output/quad-study/overlay.jpg) shows where paths, pavement and roof outlines differ from the 2025 image.

The [site builder](scripts/quad-site.mjs) verifies each generic building mesh before replacement and retains neighboring triangles. It stages eleven [building exteriors](scripts/college-row.mjs) and a separate distant mesh. The runtime excludes their old silhouettes. The stairs reuse the paved walking surface. [Curbside validation](scripts/check-curbside.mjs) matches all 286 tread triangles to the authored geometry and tests the remaining sidewalks against the terrain. The [native check](output/quad-entry/run.txt) samples sixteen risers at Johnson Chapel and seven at Charles Pratt. It also tests four searches from Cherry Lane, route endpoints, clearances and vehicle orientation.

[Roof comparison](output/quad-study/quad.txt) measures the highest covered triangle at the center of each interior one-metre survey cell. In 5,083 cells covered by both the Commons and Quad meshes, median absolute difference fell from 3.695 m to 0.406 m. The 90th percentile fell from 8.049 m to 1.608 m. Ten samples without paired coverage are excluded. This evaluates fit to the same 2015 data used in modeling. The Octagon and parts of Frost Library still show sizable local errors. See [source limitations](CREDITS.md#amherst-college-and-the-main-quad).

The [native grade check](output/quad-grade/run.txt) found no changes above three percentage points across 1,520,070 samples. It separately compared 5,340 surface contacts on ten roads. The [window drive](output/quad-drive/timings.txt) measured 3,932 update intervals with the HUD on. The [16-stop tour](output/quad-tour/run.txt) is a separate offscreen test.

The checked-in map inputs support the normal bake. To refit the campus first, use the local survey environments and town landbase from the earlier street work. The roof comparison needs the retained Amherst Commons.app baseline. The display name Amherst Bridges.app below is the staging target. The release used incremental bakes of the affected grade, bridge, road, signal, architecture, apron, garden and doorstep layers followed by npm run check:map.

```sh
gis=.cache/alignment/tools/bin/python
.cache/roof-scan/venv/bin/python scripts/roof-points.py quadrangle
"$gis" scripts/quad-survey.py
npm run bake:unity
node scripts/quad-plate.mjs
AMHERST_PREVIEW=bridges scripts/unity.sh build
"$gis" scripts/check-quad.py "Amherst Bridges.app"
AMHERST_PREVIEW=bridges scripts/verify-corridor.sh "quad-views-$(date +%s)" quadviews
AMHERST_PREVIEW=bridges scripts/verify-window.sh "quad-window-$(date +%s)" -quadDrive
```

For the destination checks, run the staged player with -amherstTest -offscreenTour -timingProbe -quadCheck and a fresh AMHERST_OUTPUT directory. Use -roadbedCheck in place of -quadCheck for the separate grade check.

## Downtown and campus parking

The [Commons build](Amherst%20Commons.app) keeps the existing metric road graph. [Commonwealth Avenue](scripts/commonwealth-width.py) takes 175 normal cross sections of the town pavement on two ways and continues the widths through three adjoining road segments. The fitted profiles range from 13.129 to 14.282 m. The 0.036 m median and 0.269 m p95 absolute differences measure how closely the interpolation fits the input observations. The historic source cannot establish current curb locations. The lane and crossing passes must run in order because changing a width moved one crossing station pair.

[Parking geometry](scripts/parking-plan.py) clips historic paint to supported paved areas. Downtown corrections at Amity, Spring, Main and Town Hall and reconstructed rows beneath campus canopies get negative source line IDs. Of 21,230 line runs, 18,527 come from clipped historic marks and 2,703 from the fitted rows. The school-specific assets take precedence at Wildwood. Look for landbase exclusions 990 and 999 and OSM area indices 812 and 933. Preserve the map snapshot when using these indices.

[The native kit](scripts/parking-kit.mjs) fits steelwork and supports to the driving surface. Each of the 45 solar roof planes is shared with [the camera and rain](Unity/Assets/Amherst/SolarShelter.cs) through shelter.bin. Paving and contact shading use existing apron and garden pages. The [installed-data audit](output/bays-study/installed.txt) matched all 4,109 new parked cars and 449 supports, checked vehicle footprints against other cars, fixed solids and mapped access points, and found paint at all 71,013 sampled points. See the [driveway and garden checks](output/bays-study/contacts.txt), [six map searches](output/bays-lookup/run.txt), [25 comparison pairs](Amherst-Views.html#bay-spring) and [full tour](output/bays-tour/run.txt).

The [native road audit](output/bays-grade/run.txt) sampled 1,520,070 grade changes with a peak of 2.8817 percentage points. The 5,340 separate contact samples across ten roads found a maximum collider height difference of 0.189 mm. These are internal surface checks. Neither establishes real-world elevation accuracy. The [windowed drive](output/bays-drive/timings.txt) measured monotonic update times at 1080p with the HUD enabled over 408.2 m, with p99 of 27.33 ms and maximum of 32.92 ms. GPU timing counters were unavailable. This is one route and does not measure presentation intervals on the display.

To rebuild using the existing plan, keep src/parking.json and src/commonwealth.json and use the normal bake. To refit those plans first, use the existing staged world.bin and index.bin, the pinned town archive and the OSM extract at .cache/complete.json, then run the two Python builders with the project GIS environment. The separate plate builder uses cached aerials or the configured MassGIS tile service.

```sh
gis=.cache/alignment/tools/bin/python
"$gis" scripts/commonwealth-width.py
"$gis" scripts/parking-plan.py
npm run bake:unity
node scripts/parking-plates.mjs
AMHERST_PREVIEW=bridges scripts/unity.sh build
"$gis" scripts/check-parking.py "Amherst Bridges.app"
"$gis" scripts/check-aprons.py "Amherst Bridges.app"
AMHERST_PREVIEW=bridges scripts/verify-corridor.sh "commons-views-$(date +%s)" bayviews
AMHERST_PREVIEW=bridges scripts/verify-window.sh "commons-window-$(date +%s)" -springDrive
```

The preview name is the build script's staging target. This release uses Amherst Commons.app. The native player accepts -parkingCheck and -roadbedCheck with -amherstTest -offscreenTour -timingProbe and a fresh AMHERST_OUTPUT directory. The release used incremental bakes of the grade, bridge, architecture, road, walk signal, apron, garden and doorstep data followed by npm run check:map, the installed-data checks and native runs.

## Side streets and residential entrances

[Amherst Side Streets](Amherst%20Side%20Streets.app) builds on Reservoirs. Compare [24 pairs of game captures](Amherst-Views.html#lot-jeffrey-east), the [turnaround in the aerial](output/apron-study/jeffrey.jpg) and the [driving view](output/aprons-road/arrival.png). The [source notes](CREDITS.md#side-streets-and-residential-entrances) distinguish the survey from the visual interpretation.

The previous Jeffrey Lane path cut across the centre of the island. A 20-segment ring now connects the approach to both sides. Navigation, traffic, the map and the pavement use the revised network. Six guided paths in both directions combined passed [40,284 vehicle body samples](output/aprons-j6/run.txt). The [surface test](output/aprons-grade/run.txt) found no grade changes above three percentage points across 1,520,070 samples and checked 5,340 wheel contacts on ten roads.

The landbase adds 3,429 paved drives, 554 gravel drives and 4,706 private walks beyond the lots already modelled in detail. Where the surveyed driveway meets a named road and the edge discrepancy is at most four metres, the bake fits a connection. The 3,500 inferred connections, 284 corner adjustments, 11 end adjustments and 12 grass islands need individual review as newer surveys become available. The older Maplewood extension was omitted after checking the 2025 aerial. The [paving tests](output/apron-study/checks.txt) compare the bake with its source polygons and adjacent tiles. They cannot tell whether a particular driveway is still there today.

GroundMix samples one packed distance texture per populated 144 m cell. The 1,915 pages use half-metre spacing and one extra texel per side, including shared edges. The garden layer streams 1,618 pages with lawn and foundation shading at one-metre spacing. The bake tests the full footprints of 850 additional parked vehicles against driveway polygons and excludes paved areas for 1,586 mailboxes. It leaves the measured terrain intact.

The native house bake replaces kit indices 24–37 and 50–63 with detailed entrances, windows, dormers and railings. The [foundation fit](output/apron-study/sills.json) uses the final terrain triangles, adjusts both near and distant heights and preserves horizontal positions. Across the full map the number of generic house instances with a sampled threshold at or below grade fell from 2,577 out of 22,423 to zero. The bake added steps at 17,681 buildings. It skipped 513 runs too close to a road and 226 outside the rise limits. Sloping lots can still need custom foundations or retaining walls. The samples do not establish the appearance or accessibility of every entrance.

The [native window test](output/aprons-road/timings.txt) ran at 1920 × 1080 on the M1 Pro with the HUD enabled. Across 324.7 m it averaged 63.0 fps. Wall times at the 95th and 99th percentiles were 28.18 and 41.82 ms. The slowest frame took 51.77 ms. The slowest consecutive 30 updates averaged 34.3 per second. Check the [separate gameplay tour](output/aprons-tour/run.txt) for stop, signal, walking and mission coverage. A town-wide 1080p performance pass remains open.

For an incremental rebuild from the existing road, elevation, landbase and house packs, use the project GIS environment with Shapely, NumPy, pyogrio and pyproj. A full architecture bake already invokes native-houses. The last window test opens the game. Use a fresh preview output and keep older playable copies separate.

~~~sh
gis=.cache/alignment/tools/bin/python
"$gis" scripts/town-aprons.py
"$gis" scripts/apron-sites.py
node scripts/native-houses.mjs
node scripts/sashes.mjs
node scripts/atlas.mjs
node scripts/aprons.mjs
node scripts/apron-gardens.mjs
node scripts/sill-fit.mjs
node scripts/apron-plates.mjs
npm run check:map
AMHERST_PREVIEW=bridges scripts/unity.sh build
"$gis" scripts/check-aprons.py 'Amherst Bridges.app'
tag=$(date -u +%Y%m%dT%H%M%SZ)
AMHERST_PREVIEW=bridges scripts/verify-corridor.sh "apron-$tag" apronviews
AMHERST_PREVIEW=bridges scripts/verify-window.sh "residential-$tag" -apronDrive
node scripts/check-neighborhood-views.mjs
~~~

## Reservoir shores and Winsor Dam

[Amherst Reservoirs](Amherst%20Reservoirs.app) includes the four streets build. Use the [29 comparisons](Amherst-Views.html#reservoir-crest) to review the banks, dam and water in different light. The [west approach](output/waters-study/west.jpg) and [crest](output/waters-study/winsor.jpg) use [MassGIS 2025 aerial imagery](https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery). The aerial images stay in the review tool.

The ODbL source in `src/reservoirs.json` keeps both inner and outer rings of 24 OpenStreetMap features in local metres. Clipping to this world leaves 45 islands. Puffer’s Pond and Campus Pond retain their separate shoreline models. The Python bake writes a compressed grid of 5,043 nonempty 144 m cells with signed shoreline distances on a 3 m lattice near the banks, deep-water shortcuts, and protection near roads. The 166 water sectors contain 76,654 triangles. Keep the inner rings through the ground and horizon bakes so distant trees and underlying terrain agree with the water. Water levels approximate the flat interiors sampled from the USGS elevation grid. The low relief of the two Atkins islands, bank slopes, riprap and shrubs are interpreted. The [Atkins aerial](output/waters-study/atkins.jpg) helps check island position.

Winsor Dam Road retains both mapped endpoints on route 1282. The runtime expands seven stations to 31 using intermediate positions along the centre between the visible edges in the aerial. The traffic and guided paths follow the corrected bend. A grade blend joins the approaches. Parapets have contact surfaces and the instanced bank stones are decorative. Crest travel is an in-game choice.

To repeat the incremental bake with the existing elevation, road and survey packs, use the project GIS environment with NumPy and Shapely 2.2. The preview build writes Amherst Bridges.app. Use a fresh output name for each run. The window test launches a visible game window.

```sh
gis=.cache/alignment/tools/bin/python
"$gis" scripts/reservoirs.py
node scripts/architecture.mjs
node scripts/horizon.mjs
node scripts/reservoir-atlas.mjs
npm run check:map
AMHERST_PREVIEW=bridges scripts/unity.sh build
"$gis" scripts/check-reservoirs.py 'Amherst Bridges.app'
run=$(date -u +%Y%m%dT%H%M%SZ)
AMHERST_PREVIEW=bridges scripts/verify-corridor.sh "lakes-$run" reservoirviews
AMHERST_PREVIEW=bridges scripts/verify-window.sh "crest-$run" -crestDrive
node scripts/check-neighborhood-views.mjs
```

The mesh overlap check against its own source polygons measures packing and triangulation fidelity. It cannot independently verify real shorelines. The [shore test](output/waters-native-shore/run.txt) checked both dry Atkins islands, five blocked water interiors and 2,792 lane and barrier pairs. The [road test](output/waters-native-grade/run.txt) checked 1,520,028 road samples and 5,340 contacts on ten roads. The [game tour](output/waters-tour/run.txt) visited 16 stops. The [window run](output/waters-drive/timings.txt) recorded 4,827 focused updates at 1920 × 1080 in 74.5 s. The slowest 30 consecutive updates took 877 ms. The worst single interval was 72.24 ms. This stretch does not establish sustained town-wide performance.

## Four streets near home

Cherry Lane, Emily Lane, Sheerman Lane and Weaver Circle share 66 reconstructed lots beyond the nine homes by the island. The source for the ground plan is the [Amherst 2009 landbase](https://www.arcgis.com/home/item.html?id=8ac63f8b93674729b2c7c0a3bb53ac39). Keep the native east and south axes in metres. A drive entrance can be nearer a different street than the one it actually joins. `valley-lots.py` uses the recorded apron and the width of the road at the contact. Two houses on Emily share a drive. The 65 pavement shapes include an approach from East Pleasant. One unpaved connector is represented using the asphalt surface.

Of 66 private walks, 57 use a town walk record and nine are inferred. Walks and garage entries account for steps and roof spans. The garage solver fitted 55 openings, including 16 on side or rear walls. These placements are estimates. Eleven homes have open drives. Walk clearances constrain the placements of cars, mailboxes, hedges and trees. The game packs 232 trees for this area, of which 144 have a municipal location and 88 use lidar crown positions as an estimate. Species and heights of boundary planting are illustrative.

Use the town archive, terrain and roof sources described below. On this Mac the local Python environments have the required GIS packages. For a full pack after the generator steps use `npm run bake:unity`. To rebuild just the affected layers from the existing base pack, run the following from the root.

```sh
.cache/roof-scan/venv/bin/python scripts/roof-points.py orchard
gis=.cache/alignment/tools/bin/python
"$gis" scripts/valley-lots.py
"$gis" scripts/register-valley.py
"$gis" scripts/valley-planting.py
node scripts/architecture.mjs
node scripts/asphalt.mjs
npm run check:map
AMHERST_PREVIEW=bridges scripts/unity.sh build
"$gis" scripts/valley-probes.py
"$gis" scripts/check-valley-lots.py "Amherst Bridges.app"
AMHERST_PREVIEW=bridges scripts/verify-corridor.sh verify-four-streets frontageviews
AMHERST_PREVIEW=bridges scripts/verify-window.sh verify-four-schools -wildwoodDrive
```

Use new output directory names on repeat runs. The preview build is called `Amherst Bridges.app` during testing. The verified copy is saved as `Amherst Four Streets.app`. To repeat the private walk checks without touching the user save, run the native player with the generated probes.

```sh
export AMHERST_OUTPUT="$PWD/output/walk-$(date +%s)"
mkdir "$AMHERST_OUTPUT"
export AMHERST_WALK_TEST="$PWD/output/frontages-study/probes.csv"
"Amherst Four Streets.app/Contents/MacOS/Amherst" -amherstTest -offscreenTour -screen-width 320 -screen-height 180 -force-metal -screen-fullscreen 0 -logFile "$AMHERST_OUTPUT/game.log" -laneWalk
grep '^AMHERST' "$AMHERST_OUTPUT/game.log"
```

[The player report](output/frontages-study/player.json) compares six installed map files against the staged files, decodes their pavement triangles and measures area of intersection divided by area of union. Against the source plan, the combined driveway score went from 0.22039 to 0.95171. The fitted triangles cover 97.472% of the original driveway area. This is agreement with a historical design input. The ground may have changed since 2009. [The atlas](Amherst-Streets.html) shows both meshes on a separate [2025 aerial](https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery). To reproduce the comparison keep the earlier index and world in `.cache/frontages/source` and run `node scripts/frontage-atlas.mjs` after the player report. The paired camera folders are `output/frontages-before` and `output/frontages-green`.

[Road heights](output/frontages-grade/run.txt), [walking clearances](output/frontages-walk/run.txt) and [Wildwood frame intervals](output/frontages-school/timings.txt) cover separate tests. Use the monotonic wall intervals for performance. The Unity delta total diverged by 42.8 seconds over the 255 second drive. The slowest update occurred at zero speed with no change in collection count, 0.036 ms of streaming and 7.99 ms of presentation time. Those measurements do not explain the 833.8 ms interval. Preserve the 1080p target and investigate the stall separately.

## Nine lots around the Cherry Lane island

Run `python scripts/loopfront.py` using the local town archive and the Shapely environment used for `amherst_2009.py`. The generator transforms `TOA09_DRIVEWAY` records 1077, 1078, 1082, 1083, 1085, 1090, 1091, 1092 and 1094 to the metric game grid. The eastern spur and interior service area fall outside the nine home lots. The generator keeps the surveyed shape up to the road edge and adapts the other end to each modeled garage. Three garages have inferred side entries. Eight paths use the town walk shapes directly. The path around the planting bed at home is custom and covers 62% of its 2009 reference. It has the largest departure from the walk records.

With `src/loopfront.json` in place, run `python scripts/register-valley.py` and `npm run bake:unity`. The same paving boundaries guide sidewalk breaks, curb cuts, footpaths, planting clearances, parked cars and leaf scatter. The loop centerline and through route are unchanged. The archived town plan measures agreement with the source used for reconstruction. The [2025 image](Amherst-Roads.html#green) supplies a second visual check.

For a separate Mac build use `AMHERST_PREVIEW=bridges scripts/unity.sh build` with the preview closed. Before renaming it run `AMHERST_PREVIEW=bridges scripts/verify-corridor.sh <folder> loopfrontviews`, then `python scripts/check-loopfront.py output/<folder>/run.txt`. The test matches three asset hashes read by the running player, unions the packed triangles in plan view and checks each connection. The [result](output/loopfront-study/player.json) gives intersection over union of 92.6% for driveways and 83.6% for private walks. All five parked vehicle rectangles clear the paving edge by at least 20 cm. If present, `.cache/loopfront/source/Cherry.bytes` provides the previous comparison. Run `node scripts/loop-reference.mjs` for the overlay and `node scripts/check-neighborhood-views.mjs` for gallery integrity. The [20 camera pairs](Amherst-Views.html#loopfront-drive) compare the East Pleasant and Cherry Lane builds.

The signed test copy is now `Amherst Cherry Lane.app`. The [16-stop test](output/loopfront-final-play/run.txt) and [road grade check](output/loopfront-final-grade/run.txt) passed. The [windowed drive](output/loopfront-pond/timings.txt) covered 2,682 m with the HUD on, averaging 44.6 fps over 243.1 s. Use elapsed wall time for this run. The window had focus for 1,743 of 10,845 samples and the Unity clock differed materially from wall time. Both intervals over one second occurred while unfocused. The longest focused interval was 367 ms. A full focused rerun is needed for performance acceptance. The [trace](output/loopfront-pond/trip.csv) includes focus for each update.

## East Pleasant Street

The northbound path runs 902 m from Eastman Lane to Grantwood Drive. Its endpoints remain on the original graph. The intervening 31 centerline points move as shared nodes, including the Cherry Lane and Van Meter Drive junction. Sheerman Lane extends along its existing first segment. Two driveway endpoints follow the shift. The route search, road grade, paint, verge, terrain mask and collision tests use the adjusted geometry. Earlier side-street corrections still apply.

For a fresh fit, run `node scripts/pleasant-ortho.mjs` and `python scripts/pleasant-survey.py` with the environment and town archive used by `amherst_2009.py`, plus ffmpeg. The fit uses 150 stations. Another 149 stations on the same imagery are reserved for checks. These nearby samples share positional uncertainty. At those locations the median difference between centerline and white-line midpoint changes from 0.681 m to 0.056 m. The 95th percentile is 0.171 m. Both white lines and the double-yellow center were present at all 149 transects through the player paint triangles. See [the player measurements](output/pleasant-study/player.json) and [the visual comparison](output/pleasant-study/comparison.png).

Run `python scripts/roof-points.py avenues` in the 3DEP environment and `python scripts/pleasant-fronts.py` in the town environment to regenerate the canopy and utility sources. The foliage pass accepts 243 crowns, including 28 positions coincident with town records. It filters candidates against road edges, buildings, drives and hardware. A matching footprint in Neighborhood.cs suppresses extra procedural trees in this strip only. The continuous pole line adds ten positions, including one formerly covered by the general street fixtures. The wood rail, stone, hedge and light styles are estimates. The revised shoulder stops outside the east signal landing. The scene remains a reconstruction across several source dates.

After `npm run bake:unity`, build the player with `scripts/unity.sh build` when the existing copy is closed. For a separate build use the existing `AMHERST_PREVIEW=bridges` switch. This exports to `Amherst Bridges.app`. That signed preview was renamed to `Amherst East Pleasant.app` after the drive checks. Run `node scripts/check-pleasant.mjs "Amherst East Pleasant.app"` and `node scripts/pleasant-study.mjs` to compare the packaged bytes, measure transects and generate the reference sheet. The scene test is `scripts/verify-corridor.sh <new-folder> pleasantviews`. The drive test is `scripts/verify-window.sh <new-folder> -pleasantDrive`. Set `AMHERST_PREVIEW=bridges` before renaming the test copy, or use these commands directly with a fresh standard build.

In two HUD-on, display-synchronized Mac tests the car traveled 793 m past all nine checkpoints and stopped at the pin. The [first run](output/pleasant-window/timings.txt) averaged 48.8 fps and its slowest 30 updates took 1.113 s near Cherry Lane. The [repeat](output/pleasant-repeat/timings.txt) averaged 64.0 fps and its slowest 30 took 0.692 s farther south. These runs do not establish a stable 30 fps floor. The engine also checked [1,520,031 grade probes](output/pleasant-grade/run.txt) and completed the [16-stop test](output/pleasant-play/run.txt).

## Garage approaches and road surfaces

The [garage model](scripts/garage.mjs) uses the mapped footprint, the [survey medians](src/garage-survey.json) and an authored concrete screen. The measured top-deck sample contains 13,317 returns. The mesh has 45,374 triangles. The garage remains visible across cell changes. The rooftop uses the game's instanced car fleet. The earlier generic building is suppressed in both the local tile and the skyline. The exterior preserves the footprint as a collision boundary. Service-lane cover, walls and bollards are scenery. No parking interior or through route is simulated.

The [local reference](output/roadbed/reference.jpg) marks two different places. Their 11.25 m difference in game height is neither a vertical clearance nor a claim of survey precision. The centerlines and station heights come from distinct sources. The last measured service height is extended below the cover where ground returns are unavailable. The [local terrain adjustment](scripts/garage-bed.mjs) blends into the surrounding grade.

### Reproduction

1. The saved inputs include [road layers](src/road-layers.json) and [garage observations](src/garage-survey.json). To refresh them with the original cached survey sources, use `python3 scripts/road-survey.py`, then run `python3 scripts/roof-points.py garage` and `python3 scripts/garage-survey.py` in the lidar environment.
2. The Unity bake runs `road-grades.mjs`, then `bake-bridges.mjs` before any draped scenery. The latter starts with base terrain, applies deck approaches and the garage cut and runs [two passes of the shared vertex solver](scripts/vertical-curves.mjs). The first fits adjacent lanes and nearly collinear road ends. The second samples at a different spacing, then limits residual curvature using corrections of at most 9 mm at a vertex in the last step. The solver can make much larger changes during its first two passes. Protected bridge vertices stay fixed. Survey elevations and horizontal road coordinates are unchanged.
3. `graded-height.mjs` exposes the base to the initial fit and the finished lattice to the driveway, building and walkway generators. Rebuild scenery after changing either the grade grid or the height overrides. The game loads these offsets into its shared three-meter lattice. Its separate pond and river bank edits run afterward.
4. Run `npm run check:map` and build the player with `scripts/unity.sh build`. Use `scripts/verify-corridor.sh NAME roadbed` for 20 repeatable views, `scripts/verify-window.sh NAME -garageDrive` for the timed approach and `python3 scripts/film-drive.py NAME garage` for a silent fixed-step movie. Give each run its own output name. The finder test includes Garage. The native test flags `-amherstTest -offscreenTour -timingProbe -roadbedCheck` enable [grade sampling and contact probes](Unity/Assets/Amherst/RoadbedCheck.cs).
5. To reproduce the road chart, set `AMHERST_RIDE_TRACES` to `output/roadbed/prior-lines.json` or `output/roadbed/current-lines.json` and run `node scripts/check-ride.mjs PATH_TO_GRADING_BIN` for the corresponding player. Keep the matching overpasses file beside each input. Then run `node scripts/roadbed-report.mjs`. The aerial comparison is generated with `node scripts/garage-reference.mjs`.

### Evidence and limits

The comparison measures the difference between two successive slopes in percentage points, using the same road stations and fixed intervals on both sides. A constant uphill grade reads zero. On sharp bends, distances along the inside and outside of the lane differ. These are geometry checks, not measurements of suspension travel.

| Sample | Earlier maximum | Current maximum | Earlier above 3 | Current above 3 |
| --- | ---: | ---: | ---: | ---: |
| All 944,098 surface observations | 17.46 | 2.82 | 242 | 0 |
| 712,990 through and residential observations | 7.42 | 2.82 | 66 | 0 |
| 11,092 observations on selected home, school and pond streets | 2.61 | 1.15 | 0 | 0 |

The [previous report](output/roadbed/previous.txt) and [current report](output/roadbed/current.txt) also retain all 944,162 raw observations. The extra 64 are terrain above two mapped underground service dead ends, which have no drivable exit at the far tip. Both comparisons apply the same exclusion. The player now removes those edges from surface rendering, links and map snapping. The [unfiltered locations](output/roadbed/current.geojson) retain the 32 above-threshold points on those hillsides. The maximum of the raw series increased to 63.05 points there.

The [native player](output/roadbed-grade/run.txt) sampled three tracks at 2.55 m spacing, compared with two tracks at 2.73 m offline. The highest of 1,520,025 samples was 2.8817 points. [5,340 live raycasts](output/roadbed-grade/contact.csv) across ten road records matched the calculated contact height to within 0.19 mm. The [bridge test](output/roadbed-bridgetest/run.txt) covers both levels at 27 overpasses. Those checks do not establish every street, driveway or sign as accurate.

Two 1920 × 1080 Metal runs, with the HUD and display sync on, averaged [76.8 fps](output/roadbed-ride/timings.txt) and [78.3 fps](output/roadbed-repeat/timings.txt). Both drove about 319 m on Campus Center Way. Frame times at the 95th percentile were 36.21 and 33.35 ms, with maximums of 93.64 and 92.06 ms. The slowest 30-frame windows averaged 28.4 and 28.5 fps. A steady 30 fps across the whole map remains unproven. The [movie](output/roadbed-film/garage.mp4) uses 1,156 fixed simulation steps and is not a timing measurement.

## Geographic model

The horizontal origin is 42.39° N, 72.515° W. Multiply longitude difference by 82,350 and latitude difference by −111,090 to obtain local east and south in meters. Unity uses east, elevation and north as X, Y and Z. A Unity unit represents a meter. This local approximation preserves neighborhood scale. The source data is a snapshot and can differ from the town as remembered.

The packed area spans about 31 by 21 km. The western side reaches Hadley and the eastern side includes the Winsor Dam approach and a section of Quabbin. The map does not cover the entire Quabbin watershed. The packed roads retain all source centerline vertices after clipping and rounding to 0.1 m. Footpaths may be simplified. Road widths generally follow road class, with a municipal width override for Cherry Lane in the Mac build. Driveways, curbs and lane markings are approximations. The Mac route planner excludes reverse edges for identified one-way streets. Manual driving allows the driver to choose a direction. The browser prototype has older routing behavior. Some service roads are included. The simulation does not model legal access, every intersection rule, private gates, all bridges, or every pathway. Do not use it for navigation.

The [source database](src/map.json) contains 9,088 road and path records, 26,774 building records and 2,438 area records. The native pack retains 26,764 in-bounds building centers, 5,506 road records, 56,170 connected navigation nodes and 16 curated destinations. Building outlines are simplified. Many houses use rotated rectangles aligned to their original footprint. The position of number 175 comes from a mapped building on Cherry Lane. The starting car sits on the road. Facades, yards, signs, school buses, foliage and the beach furnishings are interpretations. No Street View imagery, extracted commercial 3D geometry or proprietary game content is used.

Both games use [USGS 3DEP bare-earth elevations](https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer) at full vertical scale. The native player uses a 5,500 × 3,900 grid spaced 6 m apart. The WebGL companion takes every second sample in both axes for 12 m spacing. The grid spacing describes the game sampling interval. Local survey resolution and age vary. The native terrain mesh uses a 3 m grid interpolated from those 6 m samples. Heights are rounded to 5 cm for storage. Subtracting a common 95 m reference elevation preserves all height differences. The ground controls building anchors, car pitch, character placement and the camera. Inside the mapped Puffer’s Pond polygon, the native water surface is leveled to an estimated elevation of 66 m, or −29 m in Unity. Other water follows the ground mesh and bridges still need individual treatment.

The previous version used smoothed 30 m Mapzen terrain and compressed the vertical relief to 64 percent. The [interactive profile](Cherry-Lane.html) compares 673 stations sampled along the same main Cherry Lane road. The elevation range rose from 10.9 to 15.4 m. The maximum horizontal separation between the older and updated centerlines was about 0.21 m on the long segment and 0.10 m on the short one. Retaining the extra points only made a small geometric correction. This comparison does not independently validate junction topology or prove that the roads have stayed the same since childhood.

### What shapes a neighborhood

The Mac edition uses [NOAA C-CAP land cover for Massachusetts](https://coast.noaa.gov/htdata/raster1/landcover/bulkdownload/hires/ma/) from summer 2016. [scripts/cover.py](scripts/cover.py) verifies four county raster hashes and reprojects the 1 m source from EPSG 5070 to the same grid as the roads. It retains the original Hampshire classifications, then fills empty cells with Franklin, Worcester and Hampden data. The 31.392 × 21.6 km rectangle has 32,700 packaged cells with land cover. The browser uses the previous lightweight scenery system.

In the Mac tiles, RGB identifies the base surface and alpha carries the source classification. GroundMix treats paved ground, open lawns, crops and forest floor differently. The woodland classes guide tree groups, species mix and understory. Canopy coverage estimates where tree crowns existed. Individual trunks, species, colors and site artwork are generated. Selected areas also use historical estimates of canopy height. Roads, buildings and signs have clearances. The driveway at the starting house and the Wildwood entrance have their own paving adjustments. The imagery classification also includes roofs and can overstate paved areas near buildings. No road connectivity is inferred from the raster. Outside the mapped county area, tree placement falls back to a procedural distribution.

A near 7 × 7 cell region supplies individual buildings and trees. A second layer holds simple roof and wall silhouettes for 26,764 building locations out to nine cells from the camera, about 1.3 km along the axes. [Horizon.cs](Unity/Assets/Amherst/Horizon.cs) extends the terrain to a 7 km camera limit, clipped by the available terrain bounds. The distant layer samples the same ground every 6 m at the seam, every 12 m up to 1,296 m and at intervals of up to 144 m in the distance. The [land-cover grid](scripts/horizon.mjs) supplies terrain tint. Woods now have a separate [distance layer](Unity/Assets/Amherst/RidgeForest.cs). Fine terrain, trees, façades and reflections can still change with distance.

With the local road extract available, the map check compares both Cherry Lane ways to their raw OpenStreetMap coordinates and compares neighbors using shared source node IDs. The packed graph retains the East Pleasant Street and Van Meter Drive junction, both ends of the divided section, Weaver Circle, Emily Lane and the closing junction at the loop. This tests consistency with the extract, independently of the placement of visual details. The [street profile](Cherry-Lane.html) can hide the road and building layers. 672 of 673 samples along the longer Cherry Lane way coincide with hard surfaces in the independent 2016 raster. C-CAP combines roofs, driveways and roads in one category, so the check cannot prove lane width or intersection accuracy.

### Trees and shore

The [canopy survey](scripts/woodland.py) processes four areas from the USGS project used for roofs. The woodland subset includes 14,248,065 samples around Puffer’s Pond and along the approach from Cherry Lane. Each unclassified return is measured against the 6 m terrain before road grading. A 5 × 5 m window must have at least nine high returns, three with additional returns in their pulse and six occupied square metres. The second highest metre cell reduces sensitivity to isolated spikes. Only land cover classes 9, 10 and 13 qualify. Wires, overlapping roofs, old survey dates and canopy overhang still introduce errors.

[The compact survey](Unity/Assets/Resources/Crowns.bytes) stores 32,395 estimates in 197 tiles. Each 7.2 m patch holds one candidate at most, with local metre coordinates and height quantized to 20 cm. The median estimate is 21.2 m. Runtime checks for building clearances, road shoulders, water and open lawns can exclude candidates. The number of estimates therefore differs from the live tree count. Missing measurements retain generated vegetation. A crown can span many cells and its highest point can be metres from the trunk.

[Canopy](Unity/Assets/Amherst/Canopy.cs) generates the same leader, branches and leaf groups at three detail levels. Close views have curved stems and folded leaf clusters. Distant views simplify the geometry. Low shrubs have a separate mesh. [Roadside plants](Unity/Assets/Amherst/Roadside.cs) update their projected height every frame as they fade between 18 m and 29 m. The scatter positions are cached for each 6 m patch. [Shore](Unity/Assets/Amherst/Shore.cs) shares the waterline distance with the ground material and extends low brush visibility across the pond. Ground shading is baked into the streamed tiles. The beach openings and shrubs are artist estimates.

To reproduce the data, use a local Python environment with NumPy, laspy, lazrs and pyproj. The compact survey ships with the project. Only a data rebuild needs the source blocks.

```sh
for area in woodland orchard downtown landmarks
do
    python3 scripts/roof-points.py "$area"
done
python3 scripts/woodland.py
node scripts/check-woodland.mjs
node scripts/foliage.mjs
node scripts/campuses.mjs
```

## Native road layers

The [road compiler](scripts/roads.mjs) joins the OSM way and point [extract](src/road-survey.json) to the 5,506 drivable road records. The compiled profile contains 781 one-way records. Seventeen records have no way match and use class defaults. Exact lengths, lane counts, bike lanes, painted arrows and stop placement still depend on the completeness and age of the data. The browser companion retains the earlier roads.

The game streams centimeter-scale paint triangles clipped to the same 3 m terrain triangles as the physics surface. The tile packet stores local positions at 2.5 mm increments. That precision keeps stripes joined during rendering and says nothing about real-world survey accuracy. The game uses white lane dividers and stop lines, paired yellow centerlines, yield triangles, turn arrows and multiple crossing patterns. Local adjustments include the Cherry Lane entrance, Eastman, Chestnut, the Wildwood driveway, the Kellogg median and a shoulder buffer on Route 9. The [road comparison](Amherst-Roads.html) reads [overlays](scripts/marking-overlay.mjs) computed from the final paint file. It uses MassGIS tile coordinates without manual alignment.

The compiled district records hold 952 marked crossings, 176 stop and six yield approaches, 948 street-name posts, 169 one-way or do-not-enter signs and 404 speed sign faces. The [Amherst inventory](https://services.arcgis.com/fvEtUQQPvELjRlqy/arcgis/rest/services/SpeedZones/FeatureServer) supplies 176 of the speed faces on 170 posts, using records marked confirmed with a numeric regulatory speed. The layers last reported edits in November 2024. Some posts are moved to clear the modeled pavement, by up to about 5.9 m. Outside town, signs are inferred from mapped limits. The [speed compiler](scripts/apply-speeds.mjs) matches named streets and direction to the town’s posted zones. It applies the 25 mph default to residential streets with missing or older generic 30 mph tags. It keeps directional samples for 74 records with changes along the way. The dashboard, background traffic and guided driving share that lookup.

There are 209 active signal approaches in 60 geographic groups after combining the downtown junctions. Two former internal stop bars are gone. At a crossing, the game assigns the main axis and perpendicular traffic alternating 19 second slots. Each has 14.5 seconds of green, 3.5 seconds of yellow and one second of clearance. This is an original simulation. The [pedestrian cycle](#crossing-east-pleasant) can extend the all-red interval at 40 of those junctions. Detector logic, protected turns and real controller settings remain unverified. A comparison to the MassDOT dataset found game approaches within 14.9 m of all 18 operating state records in the extraction rectangle. This measures proximity and cannot establish that all approaches, permissions or phases are correct.

The data still lacks a complete inventory of local parking signs, school schedules, temporary controls, accessible pedestrian signals, turn restrictions and pavement condition. Class widths can misalign paint with individual lanes. The road compiler excludes the blinker, emergency and bicycle-only controls from the normal signal cycle. A further 27 stop points do not coincide with a drivable graph node. They are omitted to avoid creating speculative controls on nearby roads. These choices preclude a claim of street-by-street legal accuracy.

## Runtime

- `WorldData.cs` reads the navigation graph, elevation field, shared mesh kit and tile offsets. A* searches the connected graph and respects the approach segment of each destination. Travel distances come from route lengths. Street search and map pins snap to the connected network.
- `Neighborhood.cs` holds a moving seven by seven grid of 144 m cells. On first load and after a jump, it waits for the central three by three. Worker tasks decompress other records, then the main thread uploads a cell per frame. Resources leave the active set at the outer boundary. Repeated houses and trees use instanced draws. Tree branches use a bark texture and three foliage detail levels. Landmark meshes stay resident and switch on near their respective sites.
- Tile records contain local road identifiers, building bounds, instances, special geometry, signs and a land-use raster. GroundMix combines the raster with asphalt and grass textures. Distinctive locations can be replaced with models without moving the map or rebuilding the routing graph.
- `Homecoming.cs` owns car and walking movement, cameras, local progress and guided travel. `Journeys.cs` handles five trips, free exploration, discoveries and a photo collection. `Menus.cs` and `Dashboard.cs` draw the journal, pause screen, route preview, local radar and full map. `Soundscape.cs` synthesizes motor, wind, shore and bird sounds.
- The car uses a 1,490 kg rigid body with four [Unity WheelColliders](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/WheelCollider.html) at 100 Hz. Spring and damper settings, traction by surface, speed-dependent steering and handbrake slip live in [Handling.cs](Unity/Assets/Amherst/Handling.cs). The brake and reversing lamps respond to driving input. The guided ride uses a separate path follower and observes stop and light states. Background cars follow nearby through roads, continue across compatible segment boundaries and react to stop lines and signals. They are scenery with local yielding, without full traffic simulation or vehicle collisions. Walking uses an original nine-part figure with articulated knees and elbows. There are no building interiors, crowds or historic reconstructions.

## Performance and art direction

The target machine is an M1 Pro Mac with 16 GB of unified memory. Aim for 30 fps or better at 1920 × 1080, preferably 60, with 4–6 GB or less of runtime memory. Those are design goals. Use measurements from the built player. Editor performance and browser frame rates are separate.

The first art pass uses autumn color, a photographed sky, sunlight, atmospheric perspective and procedural buildings. Higher fidelity needs authoring time. Prioritize the Cherry Lane loop, Wildwood and both schools, then South Beach. Use [Blender](https://www.blender.org/) for bespoke meshes, hand-authored LODs and animated vehicles. Work from personal photographs supplied for this purpose or art with documented reuse rights. Keep [Poly Haven](https://polyhaven.com/license) and [ambientCG](https://ambientcg.com/index.php) asset licenses with the project. Future optimization work includes profiling tile uploads, simplifying distant blocks together, compressing material sets and baking appropriate static lighting. These additions are planned.

## Visual reference

The original PlayStation 3 edition of GTA V is the visual reference. The [launch-day comparison](https://www.gamingreality.com/2013/09/gta-v-xbox-360-vs-ps3-screenshot.html?m=1) labels the PS3 shots individually. [Digital Foundry’s footage](https://www.youtube.com/watch?v=oBgKB523_RA) labels the PS3 panel on the right. Use the original console shots to judge depth, material wear, shadows, architecture, vegetation and street clutter. No game models, textures, characters or screenshot imagery enter this project.

The [July 2013 gameplay stills](https://www.gtaboom.com/gameplay-video-quick-reference-screencap-list-4cde) come from the [PS3 capture confirmed by Rockstar](https://www.gamespot.com/articles/gtav-gameplay-trailer-captured-on-ps3/1100-6411234/). They are an additional lighting and detail reference. For repeatable comparisons, use the Mac player's unedited `cherry.png`, `drive.png`, `home.png`, `school-2.png` and `beach.png` in output/survey. The survey captures are offscreen views with the HUD hidden. Earlier on-screen UI examples are in output/unity. Exclude unverified gallery images, remasters and PC mods. The current art is stylized and still has repetitive landscaping, simple character motion, sparse traffic and limited material variation. There is no equivalent street-by-street PS3 scene for a direct match.

## Unreal comparison on this Mac

[Unreal 5.8 City Sample](https://www.unrealengine.com/learning/city-sample-gets-a-major-update-with-pcg-and-unreal-mcp-workflows) has real advantages in procedural road layout, foliage tools and world partitioning. Its updated sample uses Nanite foliage. [Epic’s macOS requirements](https://dev.epicgames.com/documentation/en-us/unreal-engine/macos-development-requirements-for-unreal-engine) list software Lumen on M1, Nanite and Virtual Shadow Maps on M2 or later, a 16 GB minimum and at least 32 GB recommended. The M1 Pro in use here has 16 GB. Epic’s [City Sample project documentation](https://dev.epicgames.com/documentation/en-us/unreal-engine/city-sample-project-unreal-engine-demonstration) also describes a much larger reference machine with 64 GB of RAM and DirectX 12. That guidance pertains to the sample and is separate from the base editor requirements.

The check found 46 GiB free, about 10 GiB occupied by the Unity editor and 1.8 GiB in the project’s regenerable Library. The installed Xcode is 27.2. I did not verify a matching Unreal toolchain or an exact installer size from Epic Launcher. Removing Unity would recover around 12 GiB and leave the same graphics and memory limits. There is no Unreal benchmark for this machine. The practical choice remains the running Unity player. For future art, [Fab’s Standard License](https://www.fab.com/eula?lang=en) permits use with compatible tools. Check each individual listing’s price, file formats and license before use. No paid artwork or Unreal-only content has been added.

## Site artwork

The Cherry Lane loop loads a separate mesh made by [scripts/cherry.mjs](scripts/cherry.mjs). Nine houses replace generic ones in their source positions. The custom mesh adds porches, railings, divided windows, siding, rooflines, chimneys, garages, planting, drain grates, fences, mailboxes, overhead lines and leaf litter. These details are original interpretations. At the starting house a segmented collision footprint allows entry onto the front porch and into the garage recess. The car uses a licensed exterior mesh and game-specific materials with fixed sky reflections. The road uses a detail map with packed normal and gloss channels. The same branch layout drives all three canopy meshes. Transitions are staggered across 134–171 m and 231–296 m. Small ground plants fade in from 29 m.

[scripts/campuses.mjs](scripts/campuses.mjs) uses the local building boundaries at Wildwood, the regional middle school and the regional high school. The entrance slabs follow the approach elevation. The shoreline details follow the mapped lake polygon. The pack includes original brickwork, window and doorway details, railings, plants, reeds and picnic tables. [scripts/traveler.mjs](scripts/traveler.mjs) generates the hiker. These models are artistic approximations.

### Photo review

The [before and after viewer](Amherst-Views.html) uses game captures. The previous views already contain updated elevation. This isolates the subsequent scenery changes. Public visual references included [another home on Cherry Lane](https://www.zillow.com/homedetails/101-Cherry-Ln-Amherst-MA-01002/56255170_zpid/), [Wildwood in 2016](https://onlyintherepublicofamherst.blogspot.com/2016/04/the-high-cost-of-education.html), [South Beach in 2015](https://headinthecloudsamherst.blogspot.com/2015/07/all-in-summer-day-at-puffers-pond.html), [the state pond page](https://www.mass.gov/info-details/puffers-pond) and [North Pleasant Street](https://www.loopnet.com/Listing/7-N-Pleasant-St-Amherst-MA/26730960/). They informed proportions, the school entrance, foliage and open spaces. The project includes none of the photographs. The [starting home reference](https://www.homes.com/property/175-cherry-ln-amherst-ma/k6qknefc4leg2/) informed the siding, porch, shutters and recessed garage. The exact dimensions and historic appearance remain uncertain. Downtown still lacks much of its actual detail.

## Lighting verification

The original Mac renderer moved a real-time reflection probe every 16 m and rendered it in stages. While driving, the road and car sometimes brightened and dimmed again in one or two frames. The road and vehicle materials use a fixed sky reflection. This omits reflections of passing buildings and trees on those materials. The sun, foliage shadows and light preset switch remain active.

The offscreen test measures at least 1,180 frames at 960 × 540 and reduces each to 160 × 90 samples. The diagnostic counts isolated bright frames exceeding both neighbors by more than 2.5 on a 0–255 brightness scale. On approximately the first 400 m of guided travel, five full-frame mean spikes and twelve car-region spikes occurred with the old renderer. The same test recorded zero for both measures after disabling the moving probe, then zero again on the revised terrain. The stationary brightness range was under 0.2 on the same scale in all three runs. This is a local regression check. It cannot rule out every visual artifact or determine what appeared on a particular display.

When the first version of the denser woods went in, the offscreen steering test recorded a brief obstruction about 280 m from the start. The saved frames show low branches crossing the chase camera. Street trees now have a 1.6 m minimum setback from the nominal road edge, a higher canopy and reduced spread. The retest used ordinary throttle and steering physics with automated inputs and guided travel disabled. The car traveled 595 m in 1,180 frames. Across the first 400 m there were zero isolated brightness peaks over the threshold in the full image, car and road regions. This is separate from the earlier guided test. The camera can still intersect scenery when driving off-road.

Use `scripts/unity.sh light my-run` and then `node scripts/lighting.mjs my-run` to repeat the comparison. In this workspace, `node scripts/lighting.mjs before sky survey-light` reads all three saved runs. To drive using scripted throttle and steering inputs, run `scripts/unity.sh light manual -manualDrive` followed by `node scripts/lighting.mjs manual`. The folder contains a static contact sheet sampled every 2 m. The saved steering tests here are `manual-woods`, `manual-trace` and `street-trees`.

The full-speed 1080p offscreen test on the M1 Pro before the foliage and distant terrain changes measured 5,612 frames over 189.3 seconds for the remaining ride after the short initial sample. That was 29.6 fps on average with a 95th-percentile frame time of 80.5 ms and a maximum of 207.5 ms. The test omits HUD, sound and player saves. It is sensitive to computer load and window scheduling.

In the previous 25-cell 1080p offscreen player on the same M1 Pro, the first 210 frames of guided driving averaged 59.9 fps. Over the remaining 186.7 seconds the player rendered 5,568 frames, averaging 29.8 fps. The 95th-percentile frame took 76.9 ms and the maximum was 141.0 ms. The shore sample averaged 29.7 fps. This falls short of a steady 30 fps and shows occasional stalls. Two single runs cannot isolate the performance cost of any individual rendering change. The app defaults to a 1600 × 900 window. The offscreen benchmark overrides that render size. The final test completed arrival, the walk to the beach, the saved test postcard, re-entry into the car, all 16 destination checks and five trip chapters. Only the first journey was driven end to end. Later destinations used the map jump mechanism.

## Previous road release checks

On the M1 Pro, the [49-cell 1080p offscreen run](output/road-drive/result.txt) began with a 210-frame guided driving sample at 56.4 fps. The following 235.8 seconds to State Street averaged 27.6 fps over 6,516 frames. The 95th-percentile frame took 79.9 ms and the slowest frame took 226.9 ms. The shore sample averaged 21.2 fps. An earlier [short test of the same build](output/survey/road-build.txt) measured 54.1 fps initially and 41.6 fps at the shore. Conditions vary and the full drive remains below the performance target. Both tests omit HUD, sound and player saves.

In the manual controller test all four tires touched the road. Speed reached 10.84 m/s after two seconds. Braking from there took 5.86 m. The separate [throttle and steering run](output/final-streets/report.txt) covered 503.9 m at 960 × 540 with a maximum centerline offset of 3.09 m. Over the first 400 m it recorded no single-frame brightness peaks above 2.5/255 in the image, car or road regions. This test can miss smaller local artifacts or gradual changes. The [static driving sequence](output/final-streets/drive-sheet.png) is sampled every two meters.

The guided car stopped with its center 3.05 m before the Eastman stop line and proceeded on green. Other checks exercised the amber and clearance states, an all-way stop and continuation across a split in East Pleasant Street. The [packed map checks](output/survey/road-data-check.txt) compare generated controls and speed plates to their sources. Full-scale timing, restrictions and sign placement remain unverified outside these checks.


## Road grades and reconstruction

The [offline grade compiler](scripts/road-grades.mjs) reads all 5,506 drivable polylines. A local least-squares plane fits 2.5 m stations with extra weight against excessive cross-slope. Nearby roads contribute to one surface at junctions. Millimeter corrections taper off into the USGS field at road edges. Two final passes [ease sharp bank transitions](scripts/smooth-banks.mjs) and [limit abrupt grade changes along lanes](scripts/smooth-ride.mjs). The original survey stays unchanged. Mesh vertices, paint, camera and wheel contacts use the same 3 m triangulation. The in-game surface differs from the bare-earth profile on the older Cherry Lane comparison page.

The terrain pass estimates the approaches on 102 of the 129 tagged OSM bridge ways. The 27 ways that pass over other roads now have independent deck and underpass surfaces, described in the Route 116 section below. The network retains its original mapped connectivity. WorldData.Survey still returns the raw heights.

The [grade test](scripts/check-grades.mjs) samples successive 3 m slopes along the same centerlines before and after the correction. Across 430,394 comparisons, the 95th percentile of absolute change fell from 3.35 to 0.55 percentage points. Across 4,833 samples on local sections of Cherry Lane, East Pleasant, North Pleasant, State, Strong and Main, it fell from 1.81 to 0.39. The maximum network change still reaches 12.84 points. The test identifies outliers for review. It measures geometric smoothness only.

An [independent lane test](scripts/check-ride.mjs) starts 86 cm into each road, samples every 2.73 m and offsets the line by 1.36 m to either side. The [first pass](output/valleyroads/ride-before.txt) and [final pass](output/valleyroads/ride-after.txt) use identical sample locations and the same town widths. Of 944,162 comparisons, changes over three percentage points fell from 1,375 to 551. The subset around home, the schools and the pond went from three to zero in 11,090 comparisons. These are terrain checks. They cannot establish suspension response.

The [remaining samples](output/valleyroads/grade-sites.geojson) fall on 131 road records. The test uses centerline spacing to maintain a consistent comparison. As a check on turns, the report also divides rise by the actual straight-line distance along the offset path. Of the 551 flagged points, 505 still exceed three points using this method. These are individual measurements, sometimes on opposite sides of the same bend. Regenerate with `AMHERST_GRADE_REPORT=output/valleyroads/grade-sites.geojson node scripts/check-ride.mjs`.

[Architecture](scripts/architecture.mjs) restores the native data pack, adds Town Hall and 99 interpreted façades and replaces two buildings on East Pleasant with [site models](scripts/eastman.mjs). North Fire Station has a round tower, three large apparatus bays, a smaller bay and a glazed entrance. The UMass police building has a two-story glazed lobby, brick wings and three flagpoles. The [source notes](CREDITS.md) distinguish building records from visual references. Window positions, wall finishes and heights are estimates.

[Streetscape](scripts/streetscape.mjs) adds 23,778 sections, 818 street trees, 497 lamps and 925 drains. [Six vehicle models](scripts/fleet.mjs) populate 1,600 background spaces and 49 downtown curb spaces. Moving traffic still uses the earlier vehicle. The [scenery test](scripts/check-scenery.mjs) checks preserved metadata, geometry and placement against the earlier survey pack. Of 1,401 modified cells, 1,188 contain terrain edits affecting 6,743,846 pixels. The check enforces road corridors, including a 5.1 m maximum distance on Cherry Lane, and preserves land-cover classification.

[Amherst tour](https://www.youtube.com/watch?v=EF6hwfJYFns) excerpts near 6:42, 8:50, 8:56 and 11:10 informed signal surroundings, separated sidewalks, grass verges, streetlights and tree spacing. The right-hand PS3 panel of [Digital Foundry’s 2013 comparison](https://www.youtube.com/watch?v=_fbYyMq4cGU), especially the street scene around 0:50, provided a qualitative reference for distance haze, silhouettes, curb detail and vehicle scale. These are visual references only. The Mac game still needs more variation, local detailing and activity to approach that visual standard.

## Atmosphere and frame timing

The native build has three photographed sky cubemaps for sunset, fair daylight and cloud cover, with fixed lighting for each weather and time combination. Y cycles conditions, T selects time. A world-space rain mesh, audio mix, wet pavement mask and reduced wet grip respond to the rain setting. Weather selection is saved. Lighting changes when explicitly switched. Rain amount ramps up and down. There is no automatic forecast or full day-night cycle.

The player defaults to 1920 × 1080 with vertical sync. Telemetry is opt-in. Use `scripts/unity.sh quiet -realtimeRide` for a full-speed route and `python3 scripts/drive-report.py survey` to combine the first sample with the remainder. This renders the game camera into a 1920 × 1080 offscreen target with the HUD suppressed. Frame intervals measure player updates, including stalls. GPU timings from FrameTimingManager can overlap frames. Neither the offscreen rate nor GPU timing alone establishes a displayed frame-rate floor. For manual steering brightness checks, use `scripts/unity.sh light my-light -manualDrive` then `node scripts/lighting.mjs my-light`. These 960 × 540 readbacks are for testing flashes only.


## Street evidence and pond

The [width compiler](scripts/widths.mjs) compares street names, position within 6 m and local heading at intervals of at most 5 m. It uses 701 of 736 town pavement records to profile 478 road records on 263 streets. Of 165.37 km with profiles, 157.78 km have direct matches at sample stations. Shared endpoints and width transitions are blended. Other areas use inferred widths, including the East Pleasant taper between Eastman and Olympia, or general road-class values. Divided or ambiguous carriageways are excluded from automatic matching where a shared width could double the pavement.

The game uses these widths for the Mac ground raster, paint, grading, curbs, nearest-road distance and lane placement. The three CHERRY LN records agree on 24 ft or 7.3152 m. The return loop inherits that width and remains unmarked. On State Street the 2022 inventory has two lanes while the game follows the mapped one-way designation near South Beach.

[Downtown parking](scripts/curb-parking.mjs) fits 70 of 669 town points to selected parallel stalls on North and South Pleasant, moving centers up to 2.5 m for clearance. The site pass also places 15 benches, 82 trash cans and six recycling bins after clearance checks. Local parking restrictions, ramp locations and sidewalk coverage remain incomplete.

The [pond material](Unity/Assets/Resources/StillWater.shader) renders a water surface on top of a sloped bed near the mapped boundary. Traveling wave components perturb the sky reflection. Short wavelengths fade when too small to resolve at distance. The shader projects a reflected ray into the opaque camera image and refines the lookup once using scene depth. It falls back to the sky cubemap and a procedural bank color near the screen edges. Reflections of offscreen trees are approximate. In rain the near water adds expanding rings that fade below pixel resolution. The beach profile blends into the unmodified survey. Depth, weather, current and shore facilities are interpreted for the game.


## Four streets near Cherry Lane

[Compare the game builds](Amherst-Views.html) at the same camera positions or open the [street and roof map](output/orchard-study/neighborhood.svg). The 66 sites are grouped by nearest street, which can differ from a mailing address. The groups contain 24 on Cherry Lane, 18 on Sheerman Lane, 17 on Emily Lane and seven on Weaver Circle. The nine existing loop models remain separate. The public records represent several dates. This is an approximation of the neighborhood, with no single year of reconstruction.

The [survey](scripts/neighborhood-survey.py) aligns each state building polygon to its dominant wall directions. It fits adjoining rectangles, then separates some continuous spans at changes of ridge or story. Of 223 roof sections, 191 retained a numerical fit for ridge position, slope and peak. Others use simplified roof pitches and a height estimate. The [house compiler](scripts/hillside.mjs) also limits steep pitches where an eave would enter the hillside or cross a garage opening. The new models keep independent collision boxes for each volume. The player can pass through decorative shrubs, railings and some porch geometry.

Across 66 sites, the median intersection over union between the collision plan and its state outline rose from 78.61% to 99.97%. That measures how closely the code reproduced its own source. The outlines are derived from aerial records and do not verify the present-day walls. Roof overhangs sit beyond the collision boxes. In particular, an angled wing at site 27 on Emily Lane is still approximated with rectangular sections, reducing overlap from 99.51% to 84.34%. Site 38 on Weaver Circle reached 92.56%. The remaining sites exceed 95%.

The [height check](scripts/compare-neighborhood.py) casts vertical rays into the final tile geometry and the earlier instanced kit. One in five laser points was withheld from the numerical plane fit. The survey also informed the manual placement of splits, so these points are useful for checking the reconstruction but cannot certify its real-world accuracy. Of 10,478 filtered returns, 10,429 intersected both models and 20 missed the new one. Absolute error for matched points fell from 2.15 m to 0.20 m at the median and 5.10 m to 2.32 m at the 90th percentile. The median improved at 65 of 66 sites. Site 8 on Cherry Lane changed from 0.772 m to 0.777 m, a slight regression. The [full table](output/orchard-study/fit.json) retains the difficult roofs and misses. Tree cover, changes since the 2015 survey and complex roof shapes can all affect the comparison.

[Local site plans](scripts/house-sites.mjs) provide 65 approximate drives. The game clips the asphalt to the ground triangles and the road profiles. The small seam reaches up to 5.8 cm into nominal pavement at sampled vertices. Grass, leaves, mailboxes, grates and trees are visual details. The ground classification in the alpha channel, graded road heights and centerlines are unchanged. The [independent pack check](scripts/check-hillside.mjs) reads both the streamed scene and Roofscape.bytes and checks their detailed wall and roof positions. The distant mesh retains the main shape and drops fine details such as windows, chimneys and dormers.

To repeat the measurement from cached or online records, run the following commands at the project root. For an ordinary rebuild, the fitted records in src are sufficient. The native build reads no survey service during play.

```sh
uv run --no-project --with numpy --with pyproj --with 'laspy[lazrs]' python scripts/roof-points.py orchard
uv run --no-project --with numpy --with 'shapely>=2' python scripts/neighborhood-survey.py
node --max-old-space-size=3400 scripts/architecture.mjs
npm run check:map
uv run --no-project --with numpy --with 'shapely>=2' python scripts/compare-neighborhood.py
node scripts/neighborhood-map.mjs
```

## Downtown roofs

The [survey loader](scripts/roof-points.py) uses the [USGS source](CREDITS.md#downtown-and-landmark-roof-survey) through depth nine of the public Entwine hierarchy. It clips to local bounds, retains preexisting return classifications and ignores withheld points. The downtown sample contains 5,848,716 points. The separate landmark sample contains 2,192,577. Both are subsets of an older survey, so newer buildings can disagree.

The [height estimator](scripts/roof-heights.py) insets each downtown outline by 1.5 m. It compares last returns above ground with the game’s 6 m USGS bare-earth surface at the center. This survey does not identify building returns as a separate class. The estimator checks return density, coverage, height spread and plausibility against mapped floors. It uses the median for 23 buildings. The [audit](src/downtown-roofs.json) also records 61 complex profiles, ten coverage failures, five implausible heights and the separately modeled Town Hall. The other 76 ordinary buildings retain estimated heights.

The downtown compiler uses the same target elevation for the detailed roof and its distant silhouette. The [geometry check](scripts/check-roofs.mjs) unpacks both files to compare their roof vertices against the expected elevations. Matching heights reduce jumps at a distance. The far silhouette still simplifies the footprint and façade, so the change in detail remains visible.

The [landmark check](scripts/landmark-heights.py) casts vertical rays against the shipped geometry at the centers of 1 m squares. It uses at least three last returns per square, a spread under 1.25 m and a 1 m setback from the footprint. The [earlier results](output/roofline/landmarks.json) below are differences against selected samples in the historic survey. A small median can hide a missing roof wing. A positive signed difference means the game is higher.

| Site | Matched squares | Median absolute difference | 90th percentile |
| --- | ---: | ---: | ---: |
| Cherry Lane starting house | 104 | 0.53 m | 0.89 m |
| North Fire Station | 526 | 1.16 m | 3.84 m |
| UMass police building | 690 | 1.14 m | 1.32 m |
| Wildwood | 5,259 | 0.23 m | 0.79 m |
| Regional middle school | 7,765 | 0.28 m | 4.47 m |
| Regional high school | 12,019 | 4.18 m | 7.04 m |
| Town Hall | 401 | 2.82 m | 4.32 m |

One interior sample at Town Hall missed the surface. The high school showed the largest discrepancy. The regional schools have since been rebuilt. The older table is retained for comparison.

The height table and manifests are already in the project. To resample from public blocks, run the following from the project root. Repeating the third command updates the compilation inputs. The last command compares a built map to the cached samples.

```sh
uv run --no-project --with 'laspy[lazrs]' --with pyproj --with numpy python scripts/roof-points.py downtown
uv run --no-project --with 'laspy[lazrs]' --with pyproj --with numpy python scripts/roof-points.py landmarks
uv run --no-project --with shapely --with numpy python scripts/roof-heights.py
uv run --no-project --with shapely --with numpy python scripts/landmark-heights.py current-study
```

## Regional school reconstruction

[School survey](scripts/school-survey.py) records robust local heights in a fixed 95 m vertical datum. The [measurements](src/school-survey.json) retain the footprints of the sampling windows, counts and height spread. The large, uncertain middle school north-link sample was excluded. The [models](scripts/regional-schools.mjs) approximate the visible wings with individual roof surfaces, ribs, windows, parapets, ducts, canopies and letters. The high school uses a glass pyramid and metal ribs beside the brick auditorium. The middle school uses a blue canopy, red window frames and a separate office entrance.

The [new comparison](output/school-study/landmarks.json) casts the same vertical rays through both versions. The paired figures use only 1 m squares with a surface in both versions. The USGS data used for fitting also feeds this check, so the figures describe how closely the models fit the historical observations. They cannot establish current survey accuracy. Tree cover, open courtyards, building changes, OSM outline errors and unmodeled roofs can all affect the results.

| School | Common squares | Earlier median absolute gap | New median | Earlier 90th percentile | New 90th percentile | No current surface |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Middle | 7,634 | 0.27 m | 0.06 m | 4.40 m | 0.47 m | 131 |
| High | 11,916 | 4.18 m | 0.03 m | 7.03 m | 0.27 m | 103 |

The [separate outline check](scripts/school-outlines.py) projects upward triangles larger than five square meters in the detailed models and compares their union with [state building polygons](output/school-study/outlines.json). The [comparison plan](output/school-study/roof-comparison.svg) shows 95.54% intersection over union for the middle school and 96.10% for the high school. Centroids differ by 0.18 m and 0.37 m respectively. The recorded shapes use 2011 imagery. The state layer was withheld from the modeling process, but upstream map data may share historical sources. The coverage metric does not measure entrances, driving surfaces or visual fidelity.

The native [campus layer](scripts/campuses.mjs) packs detailed geometry into Places.bytes and the wing silhouettes into SchoolDistance.bytes. The close model activates at 570 m and stays active to 625 m. Its simpler counterpart extends to 1,500 m. The distant renderer skips the previous two boxes. The [school checks](scripts/check-schools.mjs) sample 20 rooftop positions at both distances. Distance switches can still reveal differences in detail. The classroom wings and the theater use inferred profiles. Interior rooms are outside this model.

Both native journal stops project onto the source road graph. The high school stop follows Regional High School Drive. The middle school stop is on the drive from Chestnut Street. The OSM collision footprints are preserved, so alcoves, canopy posts and fine façade changes can disagree with the walking boundary. GO THERE turns the camera toward the entrance while the vehicle stays aligned with its approach.

The [road viewer](Amherst-Roads.html#arms) projects triangles from the finished meshes onto 2025 MassGIS coverage. The school overlays show large roof surfaces, the concrete, white and yellow paint and the arrival point. Thin features are enlarged for legibility. Colored bands at the entrance crossings use the more recent aerial view where older photos show different markings. Curb shapes, hatch spacing, individual trees, vehicle placement and signs remain approximate. The simulation cannot certify traffic control compliance.

To regenerate from the cached laser sample use the commands below. The packaged JSON files already contain the fits and glyphs. The optional final argument to landmark-heights.py is a previous snapshot directory with world.bin, index.bin and Places.bytes for paired school comparisons.

```sh
uv run --no-project --with numpy python scripts/school-survey.py
uv run --no-project --with fonttools --with 'shapely>=2.1' python scripts/school-letters.py
node scripts/architecture.mjs && node scripts/campuses.mjs && node scripts/cherry.mjs
node scripts/check-schools.mjs
uv run --no-project --with shapely --with numpy python scripts/school-outlines.py
uv run --no-project --with shapely --with numpy python scripts/landmark-heights.py current-study
node scripts/road-reference.mjs && node scripts/school-reference.mjs
scripts/verify-schools.sh
```

## Road and building verification

The [road viewer](Amherst-Roads.html) shows eleven locations, seven with town width comparisons and three with school mesh overlays. The [packed map checks](output/homeward/geometry.txt) compare 19,816 cross-sections of the half-meter ground raster to the intended profiles. Median absolute error is 0.156 m and the 95th percentile is 0.459 m. Boltwood Walk and Bridle Path each have one sample over 1 m. This checks the implementation against its design. Field accuracy requires independent evidence.

Cherry Lane has a median width of 7.425 m over 377 dedicated samples. At 58 vertices the town inventory has a median separation of 0.58 m from the game centerline. The largest separation of 16.79 m occurs where the town inventory ends inside the loop. The game retains the mapped curve around the island.

### Frame timing on the M1 Pro

#### Native window with the HUD visible

The [M1 Pro run](output/window-pond/run.txt) used Metal, HDRP, vertical sync and a 1920 × 1080 game window. The [departure](output/window-pond/departure.png) and [arrival](output/window-pond/arrival.png) screenshots show the active navigation display. The [raw samples](output/window-pond/trip.csv) measure the full guided route. After loading and settling, the camera stayed in chase view and the player ran with sound, saves and manual controls disabled. The console time includes the short pause for the arrival capture after timing ended.

The [228.8 s drive](output/window-pond/timings.txt) averaged 65.5 player updates per second. The 95th and 99th percentiles were 24.85 and 25.23 ms. Of 14,982 updates, 12 exceeded 33.33 ms and none of those were consecutive. The slowest took 41.81 ms. The longest moving window of 30 updates lasted 787.72 ms near the pond, equivalent to 38.1 updates per second. The GPU timing estimate was 21.11 ms at the 95th percentile and 48.54 ms at maximum. These timings differ from the offscreen test. Use the windowed result for this guided evening ride. Other locations, weather, user driving and the worst individual frame remain separate concerns.

#### Shoreline and woodland measurements

The [first woodland drive](output/woodland/timings.txt) showed a repeatable hitch along State Street. The player refreshes roadside plants every 6 m. Near the pond each grass group triggered many distance queries against 67 water polygon edges. [Streets](Unity/Assets/Amherst/Streets.cs) now precomputes 21,025 signed distances once on the existing background loader. It uses the same 3 m nodes as terrain collision and water geometry. The diagnostic compares every stored value against a direct polygon query. Plant positions between nodes retain the same triangular terrain interpolation.

[State Street timings](output/state-street/comparison.json) cover the final approach, roughly 115 m. In comparable continuous rides, the 99th percentile for CPU time in the draw call fell from 64.06 ms to 7.84 ms. Total player intervals above 33.33 ms on that segment fell from 26 of 678 to 2 of 713. None of the latter exceeded 66.67 ms. The later short replay started at rest, after clearing an inferred trunk in the arrival camera. The slope still hides the bottom of the sign from this angle. The [arrival comparison](Amherst-Views.html#state-street) shows both views.

The [offscreen test with the grid](output/shore-grid/run.txt) passed all 16 stops, signals, the beach walk, postcard and car re-entry. The [full ride](output/shore-grid/intervals.txt) took 228.8 seconds, with 16,336 updates and eight isolated intervals exceeding 33.33 ms. The 95th percentile was 17.55 ms. The GPU timing estimates were higher, with a 95th percentile of 40.92 ms. A separate beach sample included a 133.72 ms interval after the postcard sequence. The [400 m lighting check](output/shore-grid-light/test.txt) found no isolated positive spikes over 2.5/255 in the frame mean, car or road regions. The test uses the manual controller at 960 × 540. It covers one route and one lighting preset.

To repeat the guided drive without the offscreen camera, run [scripts/verify-window.sh](scripts/verify-window.sh) on macOS. It requests 1920 × 1080, checks the actual window resolution, shows the ordinary HUD and keeps vertical sync on. It disables manual input, sound and saves in the diagnostic player. Screenshots happen before timing starts and after it stops. This measures intervals between player updates. The test does not count physical panel refreshes or cover every weather and traffic combination.

#### Driving home to the pond

The previous [native player](output/lane-stream/run.txt) ran with HDRP on Metal. The [full drive](output/lane-stream/timings.txt) includes the initial warmup. It took 228.8 seconds with 16,933 player updates, averaging 74.0 per second. The 95th percentile was 17.28 ms and the 99th percentile was 24.91 ms. A total of 37 exceeded 33.33 ms. The longest was 74.97 ms at the start. A separate post-arrival sample included a 132.86 ms interval. These measurements come from the 1920 × 1080 offscreen test with the HUD hidden. They measure player updates, not displayed frames. The GPU timing estimates exceeded 33.33 ms at the 95th percentile. The ordinary 1080p gameplay target still needs verification.

The [Cherry Lane section](output/lane-stream/cherry-timing.json) includes the approach to East Pleasant Street. It covered 7,281 updates over 98.33 seconds with eight late updates. The [regional comparison](output/lane-stream/regions.json) isolates two places with slow frames. At the first bend out of the loop, maximum time spent in the main thread streaming call fell from 31.77 and 33.76 ms on two earlier runs to 9.54 ms. The maximum interval through that spot fell from 41.65 and 41.92 ms to 25.03 ms. A 270.48 ms outlier on the approach to the pond did not recur in either follow-up. Its cause remains uncertain.

[WorldData.Read](Unity/Assets/Amherst/WorldData.cs) decodes the fixed geometry in the same background job that decompresses the cell. It prepares positions, winding, normals, material groups and texture coordinates in managed arrays. [Neighborhood](Unity/Assets/Amherst/Neighborhood.cs) creates the Mesh on the main thread, sets its bounds once and releases the arrays. The [13 camera comparisons](output/loaded-homes/comparison.txt) use a reduced 240 × 135 grid from the actual 1080p captures. Their mean absolute channel differences were below 0.34 on a 0–255 scale.

The [lighting sample](output/lane-stream-light/test.txt) recorded 1,414 frames at 960 × 540 while scripted steering and throttle went through the manual controller. During the first 400 m, no isolated positive spike exceeded 2.5 on a 0–255 scale in the frame mean, car or road sample. This leaves longer changes, smaller patches, other weather and more distant routes untested.

#### Prior school drive

The [earlier school test](output/homeward-art/run.txt) drives from Wildwood to the regional middle school and on to the high school, using the normal guided controller with no skips inside either leg. The 1920 × 1080 target is rendered offscreen on Metal with vertical sync enabled and the HUD hidden. The [recorded intervals](output/homeward-art/rides.json) include the interval immediately after the test captures a still at the middle school.

| Guided route | Route length | Player updates per second | 95th percentile | Intervals over 33.33 ms |
| --- | ---: | ---: | ---: | ---: |
| Wildwood to middle school | 1,662.7 m | 86.66 | 16.57 ms | 6 of 13,470 |
| Middle to high school | 760.9 m | 92.59 | 16.66 ms | 4 of 7,107 |

Across both legs, 10 of 20,577 intervals exceeded 33.33 ms. No two late intervals were consecutive. The longest interval was the first sample of the second leg in two separate runs, 132.43 ms in the [earlier build](output/schoolroute-art/ride-4.csv) and 128.33 ms in the [current one](output/homeward-art/ride-4.csv). Each was immediately after a synchronous screenshot write. This timing suggests test overhead but does not establish the cause. The next longest interval in the current run was 46.12 ms. No interval has been removed from the rates above.

The [school build pond drive](output/schooldays/timings.txt) ran at 1920 × 1080 in HDRP on Metal with vertical sync on, an offscreen game camera and the HUD hidden. The 228.8 s run averaged 75.0 updates per second including warmup. The 95th percentile was 17.19 ms. Of 17,172 intervals, 31 exceeded 33.33 ms, including two over 66.67 ms. The largest was 75.17 ms. This run preceded the last school striping and landscaping changes. The [lighting check](output/schooldays-light/test.txt) found no isolated peak above 2.5 out of 255 in the sampled whole-frame, car and road brightness over the first 400 m. This limited sample cannot rule out every local flicker. Neither test measures sustained onscreen frame delivery with the HUD.

The [earlier downtown 1920 × 1080 drive](output/townroof/timings.txt) ran for 229.4 seconds at an average of 39.7 player updates per second, including the starting sample. Of 9,109 intervals, 2,295 exceeded 33.33 ms. The 95th percentile was 49.97 ms. The worst interval reached 254.76 ms. The renderer used Metal and HDRP, with the game camera offscreen, the HUD hidden and synchronization enabled. The Mac session was locked at the end of this test. The measurements do not establish a 30 fps floor during normal play.

[Telemetry](Unity/Assets/Amherst/PlayCheck.cs) separates player intervals from CPU wait, streaming and GPU estimates. Unity reported 1,426 samples with more than 33.33 ms spent waiting to present a frame, one with this much time in the streaming section and 147 with this much GPU time. FrameTimingManager measurements can overlap and arrive several frames later. They cannot be added together or assigned directly to a particular hitch.

Before the downtown height changes, the [synchronized test](output/valleyroads/timings.txt) averaged 38.6 updates per second. An [unsynchronized diagnostic](output/valleyroads-probe/timings.txt) using the same geography averaged 73.9. Its 95th percentile was 17.45 ms, with 47 late frames and a 329.56 ms maximum. These tests make display scheduling worth investigating. The comparison does not isolate the cause of all slow frames. The diagnostic flag `-timingProbe` is effective only in a test with an offscreen target. The regular game retains vertical sync. The player and the [capture test](scripts/check-captures.mjs) reject featureless frames. A separate batch-mode trial produced black images and was excluded.

The [downtown player test](output/townroof/run.txt) passed the signal stop and release on East Pleasant, all 16 destinations, the beach walk, a postcard and the return to the car. The [lighting test](output/townroof-light/test.txt) uses scripted steering through the manual controller with a 960 × 540 render target. The run produced 1,256 frames and covered 405.2 m. In the first 399 m sampled for isolated peaks, the largest increase over both adjacent frames was 0.90 on a 255-point scale around the car. The test excludes prolonged changes, small bright areas and other routes.

### Earlier Cherry Lane release

The [M1 Pro Metal player test](output/homecoming/run.txt) passed all 16 destinations, a moving signal approach at Eastman, the walk to the beach, saving a postcard and returning to the car. The [combined driving sample](output/homecoming/timings.txt) includes warmup and both recording boundaries. In 228.9 s, 17,972 frame intervals averaged 78.5 updates per second. The 95th percentile was 16.77 ms. The recorded GPU 95th percentile was 30.2 ms. The camera rendered offscreen at 1920 × 1080 with no HUD. Displayed performance during normal play still needs measurement.

31 intervals exceeded 33.33 ms. The two longest, 144.92 and 74.96 ms, were the first entries of trip.csv and start.csv. The first follows a synchronous PNG capture in [PlayCheck](Unity/Assets/Amherst/PlayCheck.cs). Keep both in the totals. The largest remaining interval was 70.55 ms, with several other slow frames near State Street. Profiling with capture disabled would isolate the cost of the test itself.

The [separate brightness check](output/homecoming-light/test.txt) used scripted steering through the manual driving controller at 960 × 540. Over the first 400 m, the largest single-frame brightening bracketed by two darker frames was 0.86 on a 255-point scale in the road region. All three measured regions stayed below the 2.5 threshold. Small glints, sustained changes, other weather and other routes are outside this check.

## Hampshire Mall and the Route 9 entrance

The [site survey](scripts/hadley-survey.py) rotates the state records, the local laser sample and mapped footprints into one metric frame. It compares the combined mall and theater with MassGIS structure 113698_901191. Their intersection covers 97.35% of their union. The market comparison gives 92.20%. Neither comparison measures the accuracy of a facade or the age of a storefront. Of 4,927,734 local returns, only unclassified last returns inside one-metre inset outlines enter the wing fits. The [table](src/hadley.json) stores median roof elevation, sample count and the polygon used by the game. The 2025 bank outline has no corresponding roof returns in the older flight.

[Buildings](scripts/hadley-buildings.mjs) generates the fitted roof planes, party walls, storefronts and rooftop equipment. [Parking](scripts/hadley-lots.mjs) follows the driving terrain, including the diagonals of its triangles. Vehicles, lamp bases, bollards and walls have collision geometry. Landscape edges and trim are visual. Occupancy, signs, colors, stalls, turn paint and door details are interpretations of mixed-date records. No interior is playable. [Shop glass](Unity/Assets/Resources/MarketGlass.shader) uses the selected weather sky and two depths of simulated display lighting. No mobile reflection probe is used. The visible room details are shader effects.

The [tile compiler](scripts/hadley.mjs) replaces seven generic anchors. It distributes the close geometry and distant roof planes across streaming cells. [Skyline](Unity/Assets/Amherst/Skyline.cs) skips the old shapes and draws the far version until each close tile appears. The checked [map pack](output/hadley-verification/map.txt) includes all 133 roof polygon vertices in both representations. The [change comparison](output/hadley-verification/changes.txt) identifies 18 modified world tiles, a single paint tile and two adjusted stop controls. The route graph, schools and all other map tiles stayed byte-identical.

The [Route 9 test](output/hadley-final/run.txt) advances the ordinary guided driver through a red and green cycle with deterministic timing. The [red-light capture](output/hadley-final/signal.png) shows where the car stops. The separate windowed performance run leaves the signal clock untouched. The cycle is a game approximation. The model has no claim to a surveyed inventory of current traffic devices.

The project includes the derived JSON and the Unity data. To refit from source, run `python3 scripts/roof-points.py hadley` followed by `python3 scripts/hadley-survey.py` with NumPy, laspy, lazrs, pyproj and Shapely 2.1 available. The second command requires a matching lidar manifest. The optional `python3 scripts/school-letters.py` uses FontTools and Shapely for the shared sign glyphs. Run `node scripts/architecture.mjs`, `node scripts/roads.mjs` and `npm run check:map` before building the Mac player. The player needs no online service or Python environment.

## Wildwood Elementary on Strong Street

This reconstruction represents the familiar school before redevelopment. The exterior references span different years and the result does not depict one exact day. [References and data licenses](CREDITS.md#wildwood-elementary-on-strong-street) cover the model, map and separate comparison tools.

### From the road to the doors

The [old crossing view](output/wild-before/wild-gate.png) faced a bank of classrooms. The [same camera now](output/wild-final/wild-gate.png) looks at the recessed vestibule. The arrival point moved about 52 m along the original graph. The car faces along the drive and the camera initially looks at the doors. The [game overlay on the 2025 aerial](Amherst-Roads.html#wild) reads actual triangles from the road packet and the campus mesh. The red dot marks the stop.

The [access roads](scripts/roads.mjs) keep their source centerlines. The painted entrance follows the flared pavement across the school driveway. A second crossing spans the western service road. The upper and lower legs of the pedestrian route meet the green in the drop-off loop. These dimensions are visual estimates. The crossing types, stall count, arrows and sign positions have not been field verified.

### Geometry and checks

The [survey fit](scripts/wildwood-survey.py) uses the map axes and an elevation datum 95 m below the source elevations. The roof is split along the ridges and valleys and around eight court openings. The classroom folds, gym and raised hall have separate fits. Both campus meshes reuse the resulting triangles. Near and distant models exchange at the same distances as the regional schools. The mesh order is Wildwood, middle school and high school in both files. The detailed pack also includes the shore as its fourth mesh.

| Check on the packaged player data | Result |
| --- | --- |
| [2011 MassGIS roof outline](output/wild-measure/roof-comparison.svg) | 7,252.8 m² in common out of 7,338.9 m² combined, or 98.83% overlap |
| [Paired lidar comparison](output/wild-measure/landmarks.json) | 5,249 overlapping squares. Median absolute difference fell from 0.23 to 0.03 m. The 90th percentile fell from 0.78 to 0.09 m. Ten squares lack a current surface |
| [School checks](scripts/check-schools.mjs) | Both roof meshes, open courts, graph connection, parked car corners, pavement, approach paint and 135 glass panes |
| [Native capture test](output/wild-final/run.txt) | Entrance and equipment collision probes, car and eye-level cameras, clear sky, rain and fog |

The overlap uses a separate historical record. The height check reuses the survey behind the fit. Neither metric measures facade accuracy. The [2025 overlay](output/road-reference/wild-paint.png) is north up and unshifted. Its source aerial can differ from the historic footprint. The school sign, tree placement, exterior materials, gym doors and play equipment involve interpretation. The windows have simulated depth and weather-dependent reflections. No school interior is modeled. The rides, slides, swings and basketball equipment are static. Collision boxes around larger props leave the passage across the main walk open.

### Reproduce the checks

The derived JSON is included. With the landmark survey cache restored by the existing point extraction process, Python with NumPy and Shapely 2.1 or newer can refit the roof. The two optional arguments to the height check are an output name and a flat directory containing a prior world.bin, index.bin and Places.bytes for a paired comparison.

```sh
python3 scripts/wildwood-survey.py
node scripts/architecture.mjs && node scripts/roads.mjs && node scripts/campuses.mjs
npm run check:map
python3 scripts/school-outlines.py --wildwood
python3 scripts/landmark-heights.py wild-measure
node scripts/school-reference.mjs wild
scripts/unity.sh build
scripts/unity.sh quiet -wildwoodTour
scripts/verify-window.sh wildwood-timing -wildwoodDrive
```

Use a new timing folder name on each run. The normal-speed drive uses the visible 1920 × 1080 game window with the HUD and display synchronization on. It runs without user input or save writes. No screenshots are taken in the timed interval.

### Wildwood ride on the M1 Pro

The [native trip](output/wild-window/run.txt) started on Cherry Lane and stopped at the new Wildwood destination. [Frame samples](output/wild-window/trip.csv) span about 2.87 km, summing distances between recorded car positions. The 1920 × 1080 Metal window had the HUD and display synchronization on. The [timing report](output/wild-window/timings.txt) covers 213.4 seconds, 14,680 intervals, 68.8 fps on average and a 25.05 ms 99th percentile. The three intervals above 33.33 ms were isolated. The worst was 41.21 ms. The slowest 30 consecutive updates ran at 42.8 per second. These are measurements of one guided trip on this build.

[Full-map checks](output/wild-measure/map.txt) and [the change report](output/wild-measure/delta.json) cover the map graph, the other campus meshes, the shore and the affected stop. [Player checks](output/wild-grid/run.txt) exercised the 16 trips, journal chapters, return to car and a moving red-light stop. The [ordinary driving test](output/wild-light/report.txt) applied throttle and steering through the game controller and measured a separate offscreen 960 × 540 render. No isolated upward spikes exceeded the test threshold in the first 400 meters. That test covers one stretch of Cherry Lane. It does not measure frame rate or prove lighting stability elsewhere.

## Street corners and traffic

[Compare the entrance on Chestnut](Amherst-Views.html#curb-north-ramp) and [inspect the game geometry on the state aerial](Amherst-Roads.html#high). The [corner builder](scripts/chestnut-corners.mjs) fits the broad school entrance, curved concrete path, two ladders and grass verges using the spring 2025 MassGIS overhead view. The paths meet the adjacent generated slabs. [Road paint and controls](scripts/roads.mjs) share the positions of the stop bars. The orientation of the crosswalks follows the landings. The projected overlay reads the walking triangles from the compressed player data and the stripes from the paint packet. The widths, curb heights, finish, exact pole positions and stripe spacing remain estimates. Nothing here establishes legal compliance or historical accuracy.

[The sidewalk fit](scripts/walkways.mjs) searches the Town of Amherst plow routes on the same side of each street. It requires a similar heading, penalizes offsets along the path and limits lateral change as it enters or leaves a match. [The bake](output/curb-final/streets.txt) matched both ends of 5,733 panels representing 9.18 km across 106 records. The 23,739 generated panels also include inferred sections. Absence from the plowing inventory does not establish absence of a sidewalk. The 510 rust-colored warning tiles are interpreted details at crossing approaches. They do not represent 510 independently surveyed ramps. The hand-built school corner has a separate concrete finish. The on-foot controller samples the same clipped sidewalk triangles as the renderer, leaving the road height and driving physics unchanged.

[The original vehicle generator](scripts/coachwork.mjs) and [surface builder](scripts/car-mesh.mjs) produce a sedan, wagon, hatchback, pickup, sports saloon and SUV. The [native renderer](Unity/Assets/Amherst/Fleet.cs) batches shared shells, tires and glass by model and distance. The wheel angle follows simulated travel. Moving vehicles have separately lit bulbs, and their brake lamps respond to slowing and waiting. Windows use a weather-dependent sky reflection and approximate the horizon. The seats, pillars and mirrors are geometry. The player car uses its existing model and handling.

[The 22-view Mac tour](output/curb-release/run.txt) includes 180 timed frames per stationary view at 1920 × 1080 on Metal. North Pleasant averaged 87.6 fps, the mall lot with 180 visible vehicles averaged 111.3 fps, and North Pleasant in rain averaged 85.2 fps. The traffic test placed a wagon on the northbound lane and observed the normal controller bring it to a stop with its brake lamps on. Test traffic placement and the camera poses only run under the diagnostic flags.

### Street checks on the M1 Pro

The [packing comparison](output/curb-release/delta.json) checked 30,224 tiles. It found changes in 129 world tiles. The street graph, grade adjustments, terrain heights, building bounds, parking transforms and town speed records were retained. Only the tile at (2, 5) changed the surface raster and the paint packet. Street furniture elsewhere can move as the generator clears the new ramps.

[Walk fit](scripts/walk-fit.mjs) samples the 387 plowing lines at intervals of 25 cm or less. [The measured overlap](output/curb-release/fit.json) grew from 4,541.9 m to 6,366.3 m out of 53,940.9 m. This counts line length inside the generated street slabs. It excludes separate campus surfaces, ground-level paths, asphalt and curb stones. The 9.18 km fit figure above counts panels with nearby, aligned records before enforcing setbacks. A match can remain outside the panel after applying those constraints. Neither measure verifies a townwide sidewalk network. In particular the source contains no samples within 245 m of the Cherry Lane loop.

The [Hadley test](output/curb-window/run.txt) used a native 1920 × 1080 window, HUD and display synchronization. [The trip](output/curb-window/timings.txt) included 9,404 updates over 95.7 s. Mean throughput was 98.2 fps, p95 was 14.12 ms and the slowest update was 28.46 ms. [The other player checks](output/curb-grid/run.txt) included wheel contact and braking, the 16 destinations, a signal stop and release, the pond walk and postcard. The [offscreen lighting test](output/curb-light/results.txt) used ordinary steering and throttle inputs. Across its first 400 m, no isolated bright frame exceeded the adjacent frames by more than 2.5 out of 255 in the full view, car or road samples. These tests preceded a diagnostic-only adjustment to the initial Chestnut camera and car pose.

To rebuild just this pass from the existing elevation and town data, run the following from the project root. A full bake includes these generators as well.

```sh
node scripts/bake-fleet.mjs
node scripts/walk-finish.mjs
node scripts/architecture.mjs
node scripts/roads.mjs
npm run check:map
scripts/unity.sh build
```

The [continuous 1080p school drive](output/curb-school-window/run.txt) followed the usual guided route from Cherry Lane to Wildwood with the HUD on. [Across 14,777 frame intervals](output/curb-school-window/timings.txt), the average was 69.2 fps, p95 was 20.22 ms and p99 was 25.09 ms. Five isolated frames took longer than 33.33 ms. The maximum was 45.93 ms. These two continuous driving tests preceded the map search update.

### Finding intersections

[Street search](Unity/Assets/Amherst/StreetFinder.cs) ranks matching names by text match and straight-line distance to the representative point of each road section. From the Cherry Lane start, the first Chestnut Street record in the old file order was 10 km west of the junction. The map now selects the nearby Amherst section. The distance in the list is straight-line distance. The selected map card reports the length of the driving route.

The **&** and **@** separators ask for a shared road vertex. The search looks for an approach on the first street with at least 11 m available within that section, observing its one-way designation. It places the pin up to 30 m before the junction. A road crossing without a shared node will not match. Short sections can also prevent a match. Where there are multiple matches with the same label, the closest approach wins.

The [native search test](output/curb-search/run.txt) entered **Chestnut & Regional**, generated a 3,629 m route preview from the starting house, selected the approach and checked the car's street, heading and lateral clearance. It checked that **Regional @ Chestnut** returns the southern approach, that two unrelated names do not produce a junction and that **North Pleasant & Kellogg** leads to the [downtown signal](output/curb-search/kellogg.png). The test exercised the search callbacks, route preview and instant arrivals. It did not time a continuous trip to either search result.

The [post-search regression](output/curb-verified/run.txt) checked all 16 destinations on the new player. It includes a [daytime view from the Cherry Lane loop](output/curb-verified/day-0.png), [Wildwood](output/curb-verified/school-2.png), [the Chestnut stop](output/curb-verified/chestnut.png) and [Puffer’s Pond](output/curb-verified/water.png). It advances the guided ride in accelerated steps between checks. Use the continuous windowed drives for frame timing.

## Mill Street and South Beach

The two stops at Puffer’s Pond serve different purposes. **Waterfall** in street search creates a map pin on Mill Street. The camera turns toward the dam on arrival. The first postcard still uses the south shore on State Street. Named saves, the original 16 destinations and the browser prototype keep their previous formats.

The [local map extract](Unity/Assets/Resources/MillSurvey.json) records east and south coordinates in metres. The scene uses the [town’s record](https://www.amherstma.gov/1319/Puffers-Pond-Dam) for the approximately 34.14 m length, the 15.24 m low crest and its 0.1524 m step. The wall follows the bearing of the mapped straight edge and extends into the bank to meet the recorded length. The bridge lies roughly 39 m downstream. Its 26.4 m map segment has one shared lane between two-way approaches. The exposed water drop in the game is about 5.13 m, estimated from local levels. The maximum structural height in the record includes more than the visible fall.

The spring aerial informs the narrowing road, east walkway and white edges near the crossing. Railing sections, bench and gate placement, the board, the small sign text, walk widths, individual rocks and vegetation are interpretations. The State Street stop remains at its existing approach. The ground path now follows the mapped bend east of the old path. The Lester Trail has a short mapped segment near Mill Street. The downstream channel extends to the first major bend beyond the bridge. Other reaches, a complete sign survey, parking inventory, all-season water levels and a full recreation of the conservation area remain open work.

### Terrain and water

The [site generator](scripts/mill-river.mjs) produces a 3 m local grade patch, a [material atlas](scripts/mill-materials.mjs) and six mesh sections. A zero patch entry preserves the original bank. The elevation lookup is shared with tyres and walkers. Over the channel the visible road deck follows the original road triangles and uses the same ground material and UVs. The bridge retains the original collision plane. The visible bed drops under the road. The raised walk and rail collision use linear offsets from the bridge centreline. This setup supports travel over the bridge. There is no traversal below it.

The [cascade](Unity/Assets/Resources/Falls.shader) uses a curved sheet with travel time stored per vertex and a gravity term of 4.905 times time squared. Flow breakup and foam use continuous noise. The [pool shader](Unity/Assets/Resources/StillWater.shader) reflects a simplified cascade in its rippled surface after sampling the opaque scene. The pool and waterfall respond to the existing sky, fog and weather. River sound is filtered procedural noise faded by distance and governed by the sound toggle. Water flow and sound are aesthetic approximations.

### Reproduction

The full native bake includes the terrain and site layers. For a local rebuild with the existing prepared map, run the following from this directory.

```sh
node scripts/architecture.mjs
node scripts/roads.mjs
node scripts/mill-river.mjs
npm run check:map
scripts/unity.sh build
scripts/unity.sh quiet -millTour
```

Use a new output name with `scripts/verify-window.sh mill-repeat -millDrive` to time the uninterrupted guided ride. The map menu is captured before timing starts. The test player runs with user saves disabled. For the overlay viewer run `node scripts/road-reference.mjs mill`, `node scripts/road-reference.mjs state` and `node scripts/cherry-overlay.mjs mill`.

The [height and coverage test](scripts/check-mill-river.mjs) probes the two roads at five lateral offsets and checks the downstream channel, bank coverage, map points, mesh lengths and low-crest width. [Map results](output/mill-final/map.txt) and [render checks](output/mill-final/run.txt) cover different aspects. The bridge tour checks a route from home, 55 lane and railing positions, weather changes and the view from both sides. The [comparison](Amherst-Views.html#mill-bridge) uses the previous native build at matching positions except where the downstream viewpoint moved inside the new railing.

### Mill Street ride on the M1 Pro

The [window run](output/mill-window/run.txt) traversed a 2,635 m guided route from Cherry Lane to the [bridge](output/mill-window/arrival.png) with the HUD visible, Metal, HDRP and vertical sync. The [frame log](output/mill-window/trip.csv) spans 219.6 s of travel. The player log also includes settling and the arrival screenshot. The [timing summary](output/mill-window/timings.txt) gives 65.5 fps on average at 1920 × 1080 across 14,391 frames. Frame times were 24.75 ms at the 95th percentile and 25.15 ms at the 99th. Three isolated frames exceeded 33.33 ms. The maximum was 33.95 ms. The slowest 30 consecutive frames took 679.26 ms. The target is 30 fps at 1080p or better, with individual frame misses reported separately.

The [final mission test](output/mill-verified/run.txt) also completed the State Street arrival, a walk via the revised gate, the beach photo, vehicle re-entry, all 16 destinations and all five chapters. It uses accelerated steps between locations and is unsuitable for estimating frame rate. The separate [wet waterfall sample](output/mill-final/run.txt) tested a stationary offscreen camera over 125 frames. These runs do not establish performance at every location or in every weather condition. Test mode mutes audio.

## Cherry Lane loop reconstruction

[Twenty paired views](Amherst-Views.html#green-circle) show the player at identical coordinates before and after this change. The [overlay](Amherst-Roads.html#green) projects the fitted plan sections, road envelope, tree estimates and the packed driveway triangles onto the spring 2025 reference. The green outlines are the sections used for the survey. The starting house retains the separately modeled walkable porch, recess and railings. OpenStreetMap, the town and the state use different source dates and sometimes disagree. The [width view](Amherst-Roads.html#loop) keeps the town line visible for comparison, including the endpoint that lies inside the island.

The nine primary roof fits and 13 of 14 secondary fits use measured ridges and slopes. One small rear section relies on a fallback. The [survey](scripts/neighborhood-survey.py) reads the footprint orientation and separates changes in height at garage wings. The hipped pair uses the maximum of the distances along two axes to define a sloped plane on each end. The two roofs on the main house at 175 keep the hand-built eaves and change their peak elevations. The [test](scripts/compare-loop.py) looks for the highest triangle at each of 1,576 held-out sample positions in the packed player meshes. Median absolute difference fell from 1.266 to 0.183 m and the 90th percentile from 3.101 to 2.238 m. Both meshes covered all the sample positions. [Results by site](output/loop-study/fit.json) include the remaining errors. This test reuses the 2015 survey and the choice of wing boundaries reflects inspection of the same survey. It cannot establish current roof heights, yard appearance or facade accuracy. Outlying returns can be trees or chimneys.

[House placement](scripts/loop-sites.mjs) defines nine center paths. Each gets a variable-width apron, clipped to the curb and tessellated on the terrain triangles. The largest overlap into the nominal road measured at driveway vertices was 4.93 cm. The driveway overlay sits 2.6 cm above the collision ground to avoid depth conflicts. The [map tests](output/green-final/map.txt) check the eight replacement house plans against 20 collision rectangles. The [player test](output/green-verified/run.txt) checks the recessed garage, the steps at 175, the pond walk, photograph, car, signals and 16 destinations.

[CherryLane.cs](Unity/Assets/Amherst/CherryLane.cs) replaces automatic planting on the island with 39 estimated crown peaks 4.66 to 23.83 m tall and a seeded understory. The source gives no identity for individual trees. The model places trunks beneath canopy peaks. Five original stationary vehicles share the traffic renderer, slope alignment and collision dimensions. New glass on the loop and the surrounding 66 surveyed homes samples the weather cubemap. Curtains, warm light and filtered blinds vary per window.

The [lighting diagnostic](output/green-light/pulses.txt) measured 1,424 frames along the first 400 m with ordinary throttle and steering inputs. For each frame it measures how far the average luminance rises above or dips below both immediate neighbors. The full frame, car, road and sky had no isolated change above 2.5 out of 255. A reduced 960 × 540 render target feeds a 160 × 90 luminance readback. Local shimmer, longer oscillations or a flash elsewhere can evade this detector. Only the separate HUD-on drive is used for the 1080p performance figures.

### Reproducible checks

The fitted record files and player resources are included. With the existing map pack and project dependencies, use the following steps for a local rebuild. Keep the prior Cherry.bytes for the before/after check. The survey steps need NumPy, Shapely and the orchard cloud from scripts/roof-points.py orchard. That download additionally needs laspy, lazrs and pyproj. The optional reference viewer uses the state service metadata from scripts/road-reference.mjs.

```sh
python3 scripts/neighborhood-survey.py --loop
python3 scripts/loop-canopy.py
node scripts/architecture.mjs
node scripts/cherry.mjs
node scripts/loop-reference.mjs
npm run check:map
scripts/unity.sh build
scripts/unity.sh quiet -greenTour
```

Use `python3 scripts/compare-loop.py PATH_TO_PRIOR_CHERRY_BYTES` after fitting. The standard capture writes to output/survey. Keep the named reference pairs in their original directories for the [gallery check](scripts/check-neighborhood-views.mjs).

### Two full native drives to State Street

The [first run](output/green-window/timings.txt) and [repeat](output/green-repeat/timings.txt) used the signed Mac player, M1 Pro, HDRP on Metal, 1920 × 1080, vertical sync and a visible HUD. A guided car drove the same 2,690 m route to Puffer’s Pond. Both runs kept the same window dimensions throughout. The duration column covers the frame samples from departure to stop. The arrival screenshot and settling time happen afterward.

| Run | Duration | Average | 99th percentile | Above 33.33 ms | Above 66.67 ms | Longest frame |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| First | 228.95 s | 62.6 fps | 25.30 ms | 33 of 14,342 | 3 | 197.98 ms |
| Repeat | 229.06 s | 62.9 fps | 25.29 ms | 24 of 14,412 | 5 | 228.09 ms |

The [route comparison](output/loop-study/trips.txt) shows 53.5 and 53.8 fps for the first 400 m. The final 400 m had three frames above 66.67 ms on each run. One pair fell roughly 7 m apart. The longest pause in each sample coincided with a peak near 199 ms in the display wait counter, while other pauses show peaks on the main thread. The [Unity frame timing API](https://docs.unity.com/en-us/engine/6000.0/script-reference/unityengine/frametimingmanager) returns delayed samples. The [comparison](scripts/compare-drives.py) reads a window of rows around each event. Those nearby values are diagnostic clues. The traces do not establish a specific driver, engine, scene or system cause. Average performance clears the target on this route. A reliable 33.33 ms maximum remains unverified.

The [packed data comparison](output/loop-study/changes.json) found changes to 19 of 30,224 tiles. Collision and ground colors changed in the two tiles containing the loop. Seventeen more contain architectural mesh changes for neighboring residences. Traffic and street tags in the packed terrain tiles remained unchanged. The source route graph, paint, terrain survey and grade adjustments matched the previous player byte for byte. The [66 neighboring homes](output/loop-study/adjacent/fit.json) retained their 0.196 m median roof-height error on paired returns.

To reproduce with fresh output names, run these commands consecutively.

```sh
scripts/verify-window.sh loop-a -windowRide
scripts/verify-window.sh loop-b -windowRide
python3 scripts/compare-drives.py loop-a loop-b
```

## East Pleasant to Sand Hill

[Drive north](Amherst-Views.html#north-harlow) to compare matched Mac captures. [North Cemetery](Amherst-Roads.html#north) has a separate comparison with the 2025 MassGIS aerial. The [source notes](CREDITS.md#east-pleasant-street-north-cemetery-and-pine-street) distinguish surveyed geometry, older local reports and artistic decisions.

### Street section and landmark

The street remains 31 feet wide on the way north past the cemetery. The shoulder has gravel, fallen leaves and an exposed pavement edge. Pine uses the town’s sidewalk records 87, 396 and 397. The [street compiler](scripts/streetscape.mjs) fits another 735 m of concrete to those records. The pavement profiles for the four internal drives follow the mapped centerlines and estimate widths from the aerial. The cross drive is 2.45 m wide and the others are 3.35 m wide. The grading envelope includes the verges. The [Pine controls](scripts/roads.mjs) use distinct negative source IDs. The East Pleasant approach uses −3 and the inferred Sand Hill stop uses −4. In both cases sign placement, stop line and traffic use the same approach. No new signal phases were assumed.

The [survey extractor](scripts/north-survey.py) calculates relative heights from nearby ground returns, groups low raised objects and estimates tree crowns separately. The [site compiler](scripts/north.mjs) excludes access lanes, railings and large trees before filling in anonymous rows. Of 2,072 markers, 647 are anchored to candidate clusters in the cloud. Those returns can include other objects. The locations, shapes, species, obelisks and family enclosures are interpretations. The count comes from the 2018 inventory. It does not certify any individual position.

[North.cs](Unity/Assets/Amherst/North.cs) instances twelve types of carved stone. The fence sections and the root flare of the large oak use separate geometry. A four-metre spatial grid bounds collision tests for the fence, stones, trees and utility poles. A ground mask adds contact shade and keeps the inferred land cover from paving the lawn. Utility lines follow 31 estimated pole locations along East Pleasant. Their ground clearance is approximate.

### Houses along the drive

Of 62 matched outlines in this survey, 36 near the route have main roof fits with a median fitting residual below 35 cm. The other buildings retain their previous representation. The [house source file](src/north-roofs.json) contains 99 fitted or inferred sections across the selected sites and 31 approximate driveway sketches. Two long front eaves were raised just enough for the door while retaining the ridge height. The same roof geometry supplies close and distant models.

The [validation](output/north-study/fit.json) compares the triangle mesh with a held-out fifth of the laser returns. Median absolute height error over 4,433 paired samples went from 2.333 m to 0.094 m, and the 90th percentile from 4.770 m to 1.437 m. Median overlap between the collision plan and its input outline went from 82.55% to 99.81%. The numbers measure fit to those datasets. They cannot validate the age of the imagery, building use, visible siding, actual entrances, house colors or window layout.

### Car, sky and shadows

The native car imports the central steering position, dashboard, seats and trim from the credited car model. [Cabin.cs](Unity/Assets/Amherst/Cabin.cs) seats the existing traveler at the wheel and removes that pose on exit. The hands use a static driving pose. Glass uses the selected sky, up to 24 approximate local crowns, heater elements and rain beads. The positions are cached over 1.2 m, with reflection rays still evaluated from the moving camera. This approximates canopy reflections and does not reflect buildings or traffic accurately. A contact shadow uses the same material as the traffic fleet.

[Lighting.cs](Unity/Assets/Amherst/Lighting.cs) uses fixed exposure with separate control over diffuse bounce and reflections. ACES remains enabled. Directional shadows now reach 108 m. Bloom, ambient occlusion, contrast and saturation have been reduced. The game has photographed skies and four selectable weather modes, with a daylight or evening setting. It does not yet simulate a continuous weather cycle.

### Reproduction

The baked records are included. The optional survey refresh requires the cached USGS orchard and woodland samples, NumPy and Shapely. The artwork importer expects the credited source GLB in the local art cache. The native world can be rebuilt from the included records and assets without a new survey.

```sh
python3 scripts/north-survey.py
python3 scripts/neighborhood-survey.py --north
node scripts/north-houses.mjs
node scripts/models.mjs --car-only
node scripts/traveler.mjs
node scripts/north.mjs
node scripts/architecture.mjs
node scripts/roads.mjs
python3 scripts/compare-neighborhood.py --north
npm run check:map
scripts/unity.sh build
```

Pass `-northTour` or `-cabinTour` to `scripts/unity.sh quiet` for the 28 route views or 11 cabin and weather views. Use `scripts/verify-window.sh` with a new output name for a separate HUD-on native drive. The isolated lighting check uses `scripts/unity.sh light` with a new output name and `-manualDrive`. It samples a smaller render surface and cannot establish 1080p performance.

### Validation on the M1 Pro

The [signed 502 MiB player](Amherst.app) completed [all 16 stops and chapter checks](output/north-release/run.txt). The [native HUD-on run](output/north-ride/run.txt) drove 2,691 m in 234.9 seconds of wall time. [8,943 frame intervals](output/north-ride/timings.txt) averaged 38.3 fps, with 2,457 over the 33.33 ms budget. Median frame time was 24.93 ms, the 95th percentile was 50.05 ms and the worst frame took 149.96 ms. The slowest 30 consecutive updates took 1.208 seconds approaching Pine. Those measurements miss the 1080p frame pacing goal.

The [older comparison](output/north-study/release-comparison.txt) is historical. A [subsequent attempt](output/north-baseline/run.txt) with the saved earlier player timed out. Its intervals did not add up to the elapsed wall time. [Measurement notes](output/north-study/measurement.txt) explain the exclusion. The current and earlier runs cannot isolate the effect of individual features. The next performance investigation should sample frame submission, GPU availability, memory and main-thread work together near Owen and Pine. The render settings should stay at 1920 × 1080.

[Lighting samples](output/north-glass/pulses.txt) cover the first 400 m of a separate drive with steering and throttle input. Across 3,946 analyzed frames, the largest single-frame change relative to both neighbors was 0.34 levels for the overall mean, 0.92 for car and road, and 0.81 for sky on a 255-level scale. This test cannot rule out local flicker or later flashes. [Twenty-eight route captures](output/north-homes/run.txt) and [eleven cabin and weather captures](output/cabin-release/run.txt) were taken separately from the timed drive. The cameras in the route comparison are fixed at matching coordinates and some are centered on the road to show the markings.

## Woodland drive from Cherry Lane to South Beach

[Compare twelve matched camera views](Amherst-Views.html#wood-mill-state). These show the game at 1920 × 1080 on Metal with the dashboard hidden. **Earlier** selects the preceding Cherry Lane or North Amherst player. **Updated** selects the new build. The comparison covers scenery and lighting. It cannot establish that a property matches a particular date.

### Road geometry and materials

The hard strips on East Pleasant, Sand Hill Road and the approach to South Beach were previously drawn as flat ribbons. Tiny upright triangles in those ribbons looked like spikes. [The mesh generator](scripts/north-utilities.mjs) now adds only loose leaves and stones at the shoulder. The [road-edge generator](scripts/shoulder-field.mjs) computes signed offsets from the same width profile used for each road, with falloff near other approaches. It covers 2.054 km across seven road segments. A municipal width is used where the profile has one. Profiles still include estimates. The field is visual only. It adds no raised curbs or collision surfaces and leaves the entrance to South Beach clear.

Each 144 m tile uses 288 × 288 samples plus a one-texel border on every side. The red channel stores offset from −1.75 to +3 m and the green channel controls blending at junctions and the gate. [The independent check](scripts/check-woodland.mjs) compares both rows of the overlap to one byte of tolerance, along with forest occupancy and garden extents. It found [1,933 matched sample pairs over 20 crossings](output/frame-study/ground-check.txt). [GroundMix](Unity/Assets/Resources/GroundMix.shader) bakes soil, leaf litter and the crumbled edge into the existing terrain textures at load time.

### Plant placement and rendering

[The survey](scripts/forest-survey.py) uses the woodland point extract from the same USGS project as the trees. It estimates local ground from classified ground points within 3 m. Returns 0.65 to 3.9 m above local ground contribute one vote per occupied square metre. Only 4 m cells with at least eight square metres of mapped forest can qualify. [12,842 cells](output/frame-study/survey.txt) had at least two votes. They describe possible understory patches. Some returns come from trunks, rocks and fallen wood.

[Woodland.cs](Unity/Assets/Amherst/Woodland.cs) uses that field to group ferns and brambles near roads. The emitter checks for clearance from roads, buildings, shore, beach and authored paths. It also stamps soft contact shading at tree and shrub roots. The planted forms are original bent meshes and eight hand-coded leaf sprays in [Fronds.png](Unity/Assets/Resources/Fronds.png). Foundation plants replace the solid shrub geometry in the native house kit and fitted homes. The Cherry Lane loop has 94 garden plants in addition to the previously measured crowns. Colors, species, placement within a density cell and gardening are artistic choices.

Roadside grass now uses a sliding 11 × 11 cache of seeded 6 m patches. Crossing one patch boundary in one axis retains 110 patches. Each cached patch has an enclosing bound for camera culling. Nearby trees behind the camera remain eligible for shadows. The renderer caches the original staggered tree detail distances and tile bounds and expands the six frustum planes once per frame. The draw distances, native resolution and shadow settings remain unchanged.

### Regeneration and checks

With the shared terrain and woodland extract present, the additional source steps are below. A clean geographic source build still needs the original inputs documented above. Generation of the shoulder and frond assets is also in the Unity bake script.

```sh
uv run --no-project --with numpy python scripts/forest-survey.py
python3 scripts/forest-art.py
node scripts/understory.mjs
node scripts/shoulder-field.mjs
node scripts/cherry.mjs
node scripts/architecture.mjs
node scripts/roads.mjs
npm run check:map
scripts/unity.sh build
```

The signed Mac player passed [all 16 stops, the walk, postcard, car return and chapter tests](output/grove-check/run.txt), [28 north route views](output/grove-north/run.txt) and [20 Mill Street and pond views](output/grove-pond/run.txt). The [gallery check](output/frame-study/views.txt) covers all 109 comparison pairs. The [map checks](output/frame-study/final-map.txt) include the existing elevation, grade, lane paint, school and route tests.

The [map-pack comparison](output/frame-study/geometry.txt) covers the prior and updated directory keys and all changed tile payloads. All former instance poses were retained. In the 37 changed tiles, 628 extra low-plant placements serve the fitted lots. The generic house meshes retain each original non-hedge triangle. The [terrain, road paint, routes, sign artwork and control files](output/frame-study/data-comparison.txt) matched byte for byte. A canopy over a maintained lawn now shades the turf without replacing the grass with forest soil.

### How timing was measured

The test driver records intervals between the start of consecutive Unity updates with a monotonic clock. [PlayCheck.cs](Unity/Assets/Amherst/PlayCheck.cs) collects numbers into a preallocated buffer, then converts to CSV after the timed section. The timestamps include time spent waiting for presentation. The render counter, focus state, Unity delta, collection count and CPU markers are separate columns. Update throughput cannot establish when each frame reached the display. Zeros in the GPU column mean that the measurement was unavailable. No GPU utilization estimate is inferred from sparse timing samples.

Use `/usr/bin/caffeinate -di scripts/verify-window.sh NAME -windowRide` with a new output name while the display is awake. The assertion ends with the test. It makes no persistent energy setting change. The driver follows the normal guided route with the ordinary camera and HUD, vertical sync on, no player inputs or saves, and no screenshot readbacks until arrival. The [report](scripts/drive-report.py) uses elapsed intervals for new traces. [Paired reports](scripts/compare-drives.py) check both endpoints and route lengths. For older CSV files lacking the elapsed column, the comparison uses the Unity delta for both files.

The [instrumented control](output/frame-base/timings.txt) used battery power and returned 63.5 fps. This is substantially faster than the earlier [38.3 fps observation](output/north-ride/timings.txt) even before altering plants, so the speed difference cannot be attributed to the rendering changes alone. The [two runs before the final grass correction](output/frame-study/repeat-comparison.txt) used AC power and returned 62.9 and 68.1 fps. The slowest moving spans of 30 updates averaged 36.7 and 40.0 fps respectively. A single 83.37 ms interval about 40 m from South Beach did not repeat at that point. The [control comparison](output/frame-study/drives.txt) also found that the earlier 144.74 ms pause leaving Cherry Lane did not repeat at that point. The cause of these isolated pauses remains uncertain.

The [final Apple Silicon build](output/grove-ride/build.sha256) after lawn correction completed the [normal guided trip](output/grove-ride/run.txt) on the M1 Pro, using a 1920 × 1080 native Metal window, HDRP, the visible HUD and vertical sync. The [25 power samples](output/grove-ride/power.txt) recorded AC power. Of 15,731 elapsed intervals over 233.09 s, 99.91% met the 33.33 ms budget. Focus held throughout. The render counter advanced 15,730 times. [Results](output/grove-ride/timings.txt) averaged 67.5 fps with a 27.21 ms 99th percentile. All 14 late intervals were isolated. The worst lasted 34.56 ms. The slowest rolling span of 30 updates averaged 38.6 fps near the arrival. Draw submission in the town renderer had a 1.74 ms median, compared with 2.70 ms for the control. CPU times and throughput are observations under different system conditions. [Matched route distances](output/frame-study/final-comparison.txt) and [the previous pond pause](output/frame-study/shore-comparison.txt) are reported separately. This test does not guarantee a frame floor elsewhere.

The [separate offscreen lighting diagnostic](output/grove-light/pulses.txt) used throttle and steering input at 960 × 540. Among 1,432 frames in the first 400 m, no one-frame excursion exceeded 2.5 on a 255-point luminance scale in the average frame, sky, car or road samples. Small local flashes, other weather and later parts of the drive remain outside that measurement.

## UMass Amherst, from the plaza to the footbridges

The library's OSM polygon covers the plaza as well as the tower. The former game placed the tower at its center and filled the entire podium with a building and collision. The model now has a separate stepped tower, entrance, open court and terrace. The [survey](src/college-survey.json) puts the tower about 21.1 m from the original placement and the courtyard about 3.96 m below the surrounding paving. The new [clock tower](output/college-release/college-chimes.png) occupies the southeast corner of Old Chapel. The [local gallery](Amherst-Views.html#college-west) uses matched 1080p captures. The three footbridge comparisons use the intermediate build that first exposed the false wall.

[College.cs](Unity/Assets/Amherst/College.cs) holds four meshes. The library remains visible out to 5.25 km, the chapel and Bromery Center to 2.35 km, subject to occlusion, fog and camera framing. The small details enter within 540 m and leave beyond 590 m. The former box models are excluded from both near and distant batches. The library's red brick fins, recessed windows and upper deck are separated in depth. Old Chapel has two fitted roof ridges, a belfry, four static clock faces and a modern glass pavilion. These are exterior interpretations.

The [Bromery Center](scripts/bromery.mjs) was an oversized solid rectangle that enveloped the island even where the collision polygon left it open. The new folded outline and 22 support piers preserve a central passage beneath the sloping studio wing. Glazing, joints and piers are approximate. The surrounding campus, including many building facades, retaining walls, paving transitions and the old car drop-off, needs more work. No indoor rooms are modeled.

The [pond survey grid](scripts/college-site.mjs) shares one height field between the render mesh and ground queries. A 3 m signed-distance grid controls the separate water and the bank. Lake surface height is 65.92 m in the survey datum. Puffer's Pond and Campus Pond share the sky, local reflections and rain response. The south embankment overrides four water samples next to the existing road grade. [The pedestrian bake](scripts/college-paths.py) unions the overlapping walkways. [The mesh builder](scripts/college.mjs) cuts the resulting paths on the game terrain diagonals. The courtyard, steps, island and two pedestrian decks have explicit walk heights. The player cannot drive onto the decks. The game has no general purpose pedestrian routing over bridges.

### Measurements and limits

The source comprised 3,123,739 points clipped from 60 public USGS blocks. The [roof comparison](output/college-study/fit.json) projects vertical rays onto both packed models at the original 2015 roof returns. This is an in-sample fit. It uses interior roof rectangles and includes returns at different elevations around equipment and steep roof edges. It cannot establish wall position, modern condition, or exact construction details. The [aerial overlay](output/college-study/overlay.png) is a separate visual comparison. Tall objects can lean away from their bases in aerial imagery.

| Roof | Paired returns | Earlier median absolute error | New median | New 90th percentile | Within 1 m |
|---|---:|---:|---:|---:|---:|
| Library | 3,807 | 80.442 m | 0.040 m | 3.243 m | 82.1% |
| Old Chapel | 2,057 | 5.318 m | 0.336 m | 1.690 m | 78.2% |

The large earlier library error reflects rays hitting a low podium because the tower was in the wrong place. The old chapel geometry missed 52 returns altogether. Both new meshes cover all selected points. The [first pass](output/college-study/initial-fit.json) was refined to account for the recessed north deck, offset gable ridges and flared base of the spire. Roof equipment, ornament and foliage still account for uncertainty.

The [native walkthrough](output/college-release/run.txt) uses the player's walking and collision code on a fixed path. In 1,690 input steps from the UMass stop to the west bank, it traveled 240.8 m with a largest sampled height change of 0.021 m. The 49.4 m island crossing passed in both directions with a largest change of 0.032 m. The player passed under the studios, the footbridge rail blocked a lateral test, and the vehicle margin blocked the deck. The campus checks include 29 camera positions, a visible result check, and separate manual review of selected frames. The [offline checks](scripts/check-college.mjs) verify the model payloads, six grid cells, grade continuity with adjacent tiles, two deck routes and 2,465 nearby road samples. The largest road height change attributable to this site patch is below 0.001 m.

### Rebuilding the campus

The checked-in measurements and path polygons feed the standard Unity bake. To update them from scratch, run the following from this folder with the base map, elevation data, and existing regional point caches available. The regional woodland pass needs the other survey districts described above. The aerial diagnostic is optional.

```sh
uv run --no-project --with 'laspy[lazrs]' --with pyproj --with numpy python scripts/roof-points.py college
uv run --no-project --with numpy python scripts/college-survey.py
uv run --no-project --with 'shapely>=2.1' python scripts/college-paths.py
uv run --no-project --with numpy python scripts/woodland.py
node scripts/architecture.mjs
node scripts/roads.mjs
node scripts/college.mjs
uv run --no-project --with numpy python scripts/college-fit.py
node scripts/college-reference.mjs
npm run check:map
scripts/unity.sh build
```

### Native UMass trip and road profile

The [recorded route](output/college-trip/route.png) follows the [player positions](output/college-trip/trip.csv) from Cherry Lane to the west side of the plaza. The planner reported 4,122 m. The recorded path measured 4,124.4 m. Reproduce the test with a fresh output name, leaving the Mac on AC power and the game visible.

```sh
key="campus-$(date -u +%Y%m%d%H%M%S)"
caffeinate -di scripts/verify-window.sh "$key" -collegeDrive
node scripts/college-drive.mjs "$key"
```

The [native run](output/college-trip/run.txt) used the [verified player](output/college-trip/build.sha256) on an Apple M1 Pro with Metal, HDRP, VSync and the HUD at 1920 × 1080. A monotonic clock measured elapsed time between Unity updates from departure through arrival. The game captured images before and after the timed section. The [timing report](output/college-trip/timings.txt) covers 32,964 updates over 373.4 seconds, averaging 88.3 per second. Seven intervals exceeded the 30 fps budget of 33.33 ms. The longest was 33.87 ms. No two late updates were consecutive. The slowest 30 updates ran at 46.4 per second. GPU timings were available on 10,542 frames. These results measure game pacing on one route. Display refresh, other routes and other weather can give different results.

The [road profile](output/college-trip/grade.json) samples both surfaces at the same positions every 2.73 m. The 95th percentile of the absolute change in grade between adjacent segments was 1.689 percentage points on the survey terrain and 0.497 on the game surface. The largest in-game change was 3.031 points at 4,046 m, where the route turns. Direction changes on a hillside affect this statistic. The separate local-plane estimate is sensitive to cross-slope and edges, especially 46 m from departure. This measures surface shape independently of vehicle suspension.

The [campus geometry checks](output/college-study/geometry.txt) and [regional map checks](output/college-study/map.txt) passed. The [gameplay run](output/college-regression/run.txt) visited all 16 destinations and exercised the pond walk, postcard, vehicle return and chapters. A separate [405 m driving test](output/college-flash/run.txt) sampled 1,464 frames at 960 × 540. No [single-frame pulse](output/college-flash/pulses.txt) in the frame, car, road or sky averages exceeded 2.5 brightness levels out of 255. Small local flickers can escape a regional average.

## Cherry Lane to Wildwood via East Pleasant

[Strong Street](Amherst-Roads.html#strong) and [Eastman Lane](Amherst-Roads.html#eastman) let you compare the final game paint and walk meshes with the spring 2025 aerial. The overlay is projected from the shipped triangles. The photos stay in the local viewer.

### Road, sidewalks and lighting

- [The corner plans](scripts/avenue-corners.mjs) join the surrounding [sidewalk sections](scripts/walkways.mjs) on the same 3 m terrain triangles that support the car. The work preserves the mapped street centerlines and existing road grades. The Strong junction uses town sidewalk records 166, 174, 176, 177 and 178, OSM paths and the aerial. The western walk bends toward the crossing. The east walk ends and the south side of Strong continues toward Wildwood. The earlier continuous sidewalks across both lawns were inferred incorrectly.
- [The road packet](scripts/roads.mjs) places ladder rails and rungs between the reconstructed ramps at OSM nodes 6304679589, 8284466341 and 6765025817. [Signal supports](Unity/Assets/Amherst/RoadFurniture.cs) use four poles at node 66764005 with suspended hardware. The mast sockets, heights, cable shapes, signal phases, widths of individual stripes and curb cuts are estimates. The overlays still show offsets. These are game assets and have no traffic engineering certification.
- [Curb stone](scripts/curbstone.mjs) wraps a textured joint over the top and down the side, using slot 19. [The margin baker](scripts/curb-margins.mjs) stores contact, grass coverage and sidewalk occupancy in a sparse two-channel field at 0.5 m spacing. Each tile has two shared samples at each edge. Occupancy expands by 0.74 m around the actual walking triangles and filters generated trunks after placement. [Woodland](Unity/Assets/Amherst/Woodland.cs) reuses one 290 × 290 texture during tile loading. The [ground shader](Unity/Assets/Resources/GroundMix.shader) interpolates forest membership and blends the diagonal lawn edges at Eastman. The renderer retains fixed sky reflections.
- [The new check](scripts/check-avenues.mjs) verifies all 143 field tiles and their borders, sidewalk samples, curb texture coordinates, all 25 transverse stripes with gaps and five control post positions. [The native test](output/avenues-fit/run.txt) uses the actual walking routine on two prescribed paths. Across Strong and East Pleasant it covered 48.9 m in 686 increments, with a maximum height change of 33 mm. At Eastman it covered 56.2 m in 789 increments with a maximum of 29 mm. Each increment is a 25 ms simulation step. Other paths can differ.

### Canopy and landmark fit

[The point extracts](output/avenues-study/crowns.txt) add 15,419,322 survey points across two study areas. [The crown estimator](scripts/woodland.py) preserves the earlier 33,579 locations and adds 15,542 candidates for a total of 49,121. These are canopy patches, not individually identified trees. The generator uses elevation above the underlying ground, return patterns and NOAA land cover. Local clearance and view distance affect what appears. [The tree meshes](Unity/Assets/Amherst/Canopy.cs) reuse a seeded skeleton across three detail levels. Sixteen original [leaf clusters](scripts/leaf-sprays.mjs) share one atlas.

[Earlier roof comparison](output/avenues-study/before/landmarks.json) and [updated roof comparison](output/avenues-study/landmarks.json) sample the highest packed surface at the center of accepted 1 m survey squares. Absolute vertical errors are in metres. The historical data was also used to fit the roof shapes. These results measure agreement with the source and cannot establish present-day appearance.

| Building | Squares | Earlier median | Current median | Earlier 90th percentile | Current 90th percentile |
| --- | ---: | ---: | ---: | ---: | ---: |
| North Fire Station | 526 | 1.16 | 0.02 | 3.84 | 0.30 |
| UMass police | 690 | 1.14 | 0.06 | 1.32 | 0.23 |

The fire station has a low north wing, a roof that slopes toward the bay frontage and a separate small bay. At the police building the two glazed volumes rise above the flat roofs. The outside wall details, parking, landscaping and flags are interpretations. The separate Town Hall comparison still shows substantial error.

### Reproduction

Starting from the earlier woodland, landmark, downtown and campus extracts and the existing native data pack, run the following in the project root. The final test needs a fresh output name.

```sh
for area in avenues schoolstreets
do
  uv run --no-project --with 'laspy[lazrs]' --with pyproj --with numpy python scripts/roof-points.py "$area"
done
uv run --no-project --with numpy python scripts/woodland.py
node scripts/foliage.mjs
node scripts/walk-finish.mjs
node scripts/architecture.mjs
node scripts/cherry.mjs
node scripts/roads.mjs
node scripts/road-reference.mjs strong
node scripts/road-reference.mjs eastman
uv run --no-project --with numpy --with 'shapely>=2.1' python scripts/landmark-heights.py avenues-repeat
npm run check:map
scripts/unity.sh build
scripts/unity.sh quiet -avenueTour
scripts/verify-window.sh wildwood-repeat -wildwoodDrive
node scripts/college-drive.mjs wildwood-repeat
```

### Guided turn geometry

The [first recording](output/avenues-trip/trip.csv) exposed an instantaneous change of direction at the exit from the loop. The car advanced toward a node and took the next segment's heading in one update. A change of direction on sloping ground changes pitch even if there is no step in the pavement. At 46.4 m of travel, the raw grade difference was 1.21 percentage points but subtracting the local plane's turn term gave a much larger 5.38 point residual. That residual combines the turn with variation in the surrounding surface. It cannot be read as a vertical step.

[GuidedPath](Unity/Assets/Amherst/GuidedPath.cs) fits circular arcs tangent to the incoming and outgoing lane offsets. Adjacent turns share a short block in proportion to their trim distances. The upper bound on lateral movement relative to the nearer segment is 1.08 m in a right turn and 2.25 m in a left turn. Extremely tight reversals retain their node. A backward pass propagates curve speed limits back along the street. Yaw interpolates between tangent angles, and the remaining distance uses precomputed segment lengths. The guided path can be slightly shorter than the map preview. The road graph, grade grid and manual suspension and tire settings did not change.

[The comparison tool](scripts/check-guided-turns.mjs) uses the two runs' centimetre-resolution locations, resampling every 25 cm. It measures direction changes between consecutive 1 m chords within 12 m of each junction. The final trace also stores heading, speed and estimated edge distance. The collision box check projects its four corners onto the two-pixel-per-metre ground classification, ignoring roll and pitch. This is a pavement screening test, with half-metre source resolution and no inference about lane legality.

[The measured turns](output/avenues-smooth/corners.png) improved on all three corners. The largest change between adjacent one-metre chords was 79.66° before and 11.13° after at Cherry Lane, 81.05° and 9.35° at Emily and Sheerman, and 84.68° and 9.00° at Strong. All 68,388 projected box corners overlapped pixels classified as pavement. The maximum recorded heading change was 6.03° in one update. Rounding turns shortened the recorded trip by 14.04 m. Slower cornering and variable signal timing are part of the run. The revised ride took 253.7 s compared with 213.4 s on the earlier trace.

The [new route](output/avenues-smooth/route.png) followed 2,854 m of recorded travel. The [surface report](output/avenues-smooth/grade.json) shows a 95th percentile grade change of 0.47 percentage points over adjacent 2.73 m spans, versus 1.43 on ungraded terrain at those same points. This is a surface comparison. It does not measure the car's suspension response. To repeat the report with an earlier and a new drive, run `node scripts/check-guided-turns.mjs avenues-trip wildwood-repeat`.

### Player checks on the M1 Pro

The [second Wildwood run](output/avenues-smooth/run.txt) used [the verified build](output/avenues-smooth/verification.txt), Metal HDRP, a 1920 × 1080 window, v-sync and the HUD. The [frame log](output/avenues-smooth/timings.txt) includes 17,098 focused updates at 67.4 updates/s. Median time between updates was 13.57 ms, p95 25.41 ms, p99 26.61 ms and maximum 52.13 ms. 39 exceeded 33.33 ms, all isolated. The render counter advanced 17,097 times. Only 407 GPU timing samples were populated. This measures game update cadence on this drive. Displayed frames and minimum rates across other routes and weather conditions remain unverified.

The [lighting check](output/avenues-flash/pulses.txt) used the same scenery and renderer before changing the guide. With manual steering inputs, the first 400 m had no one-frame reversals above 2.5 levels out of 255 in the full-frame, road, sky or car averages. Localized edge shimmer and slower variations can escape that test. See [the camera sequence](output/avenues-flash/drive-sheet.png), [walks](output/avenues-fit/run.txt), [map checks](output/avenues-study/map.txt) and [readback of the ten shipped geography files](output/avenues-study/player-readback.txt).

The [post-change game test](output/avenues-final/run.txt) checked all 16 destinations, the walk to the water, postcard, return to the car, chapters and the red and green phases at Eastman. The run produced 25 nonblank 1920 × 1080 images. The local comparison gallery uses the matched cameras from the scenery build immediately before the guided path change. The [final Cherry Lane](output/avenues-final/cherry.png), [Eastman](output/avenues-final/eastman-green.png) and [Strong](output/avenues-final/strong.png) images come from the signed player after that change.

## Town Hall and North Common

[Visit the block](Amherst-Views.html#civic-west) or [check it against the aerial](output/civic-study/overlay.png). The native map finder recognizes Town Hall, Clock Tower and North Common. All three use the same approach point, so a guided car arrives heading south on Boltwood with the entrance on the left. The existing Town Common stop remains in the journal.

### Buildings and ground

[The Hall](scripts/town-hall.mjs) uses the OpenStreetMap footprint, referenced photographs and a fit to two principal roof planes, six gables and the clock tower. The closer mesh includes curved masonry, grouped windows, a recessed entrance, stair treads, ironwork and four clock faces. The farther mesh shares its roof geometry, including the east gables, under the same tile key. The hands do not move. Windows on the secondary elevations, hidden faces and finer trim are interpretive. Only the exterior is modeled.

[The survey check](scripts/landmark-heights.py) compares the packed world to gridded 2015 USGS returns. On the 398 one-metre squares present in both builds, the median absolute height difference fell from 2.82 m to 0.14 m. The 90th percentile fell from 4.31 m to 0.44 m. [The results](output/civic-study/landmarks.json) also show the three missing samples in the new version. The fit and evaluation use the same survey. The figures describe agreement with the historical roof samples only.

[The park](scripts/common.mjs) uses the [town project](https://www.amherstma.gov/3395/North-Common-Project), mapped walking paths and the 2025 MassGIS aerial. The interior walks are 2.4384 m wide. Paths and sidewalks are split at the same diagonal terrain boundaries used by the player. Projections onto the grass and estimated heights of walls, steps and curb ramps use the pre-project terrain. The furniture, racks, shelter and individual tree positions are estimates. Tree heights for 16 selected locations use nearby historical returns and the measured bounds of the runtime crown variant. Some smaller park details, including the commemorative fountain, are still missing.

The 2025 imagery shows continuous paving across the event apron. The road bake omits inferred ladder paint at three nearby uncontrolled crossing nodes where the data carries no marking style. The route preserves OSM direction, geometry and lane metadata. Both the guide and traffic stay near the center of Boltwood here to clear parking on both sides. The bay layout and occupancy are visual estimates. No claim is made about current parking restrictions or exact legal markings.

### Checking the player

[The binary check](scripts/check-common.mjs) reads the streamed block, distant mesh, coverage raster and road paint. It checks seven matching roof tips, eleven levels on the stairs, the 16 mature tree positions, six parked vehicles, path clearances, four test lawn samples, the event opening and the travel corridor. Run `node scripts/check-common.mjs --overlay` to draw the comparison directly from the player data.

The [native camera tour](Unity/Assets/Amherst/CommonCheck.cs) accepts `-commonTour` on the offscreen player. [The test](output/civic-grove/run.txt) verified the three search names, facing direction and a 52.7 m walk to the landing. The largest change in elevation during a 0.025 s walking step was 0.188 m. [The gallery](Amherst-Views.html#civic-steps) includes pairs from the original and updated game with fixed cameras. The 2025 orthophoto and the 2019 reference photographs stay out of the player.

### Cherry Lane to Boltwood test drive

The [recorded drive](output/civic-drive/run.txt) finished on Boltwood facing south after [4,010.4 m of travel](output/civic-drive/profile.png). The [timing report](output/civic-drive/timings.txt) covers 24,802 focused updates in a 1920 × 1080 Metal window with v-sync, chase camera and HUD. Across 352.4 seconds the mean was 70.4 updates per second. The render counter advanced 24,801 times. Wall-clock intervals at p95 and p99 were 25.37 ms and 26.33 ms. Of the sampled intervals, 62 exceeded 33.33 ms, the longest was 37.20 ms and the slowest 30-update window averaged 41.0 updates per second. This is one guided route on this M1 Pro. The display's physical refreshes were not independently measured.

[The pavement check](output/civic-drive/corners.json) tested the four corners of the car's projected collision box on each update after the initial sample. All 99,204 fell on the pavement mask. The final turn from Main onto Boltwood was tight at 24.4° between adjoining one-metre chords. The largest heading change in any one update was 2.04°. This checks guided placement and does not assess the feel of manual steering. [The grade report](output/civic-drive/grade.json) samples the driven line every 2.73 m. The 95th percentile absolute grade change between adjacent chords was 0.516 percentage points on the existing smoothed surface, compared with 1.58 on the unmodified terrain. [The scope check](output/civic-study/scope.txt) identified one changed world tile and two paint tiles including the Main Street boundary. Heights, grade adjustments, road graph and traffic rule groups were unchanged.

[The map checks](output/civic-study/map.txt), [151 comparison pairs](output/civic-study/gallery.txt), [player exercise](output/civic-regression/run.txt) and [123-file hash check](output/civic-drive/verification.txt) passed. A separate [offscreen lighting run](output/civic-light/pulses.txt) covered the first 400 m from home with scripted steering and throttle inputs. Across 1,462 analysed frames, there were no one-frame pulses larger than 2.5 levels out of 255 in the mean brightness of the full frame, road, car or sky samples. Local glints, slow changes, other routes and weather transitions can still behave differently.

To reproduce the driving checks with a fresh output name, run the commands from the project root.

```sh
scripts/verify-window.sh boltwood-repeat -hallDrive
node scripts/college-drive.mjs boltwood-repeat
node scripts/check-guided-turns.mjs --hall boltwood-repeat
```

## Main Street, North Pleasant and South Pleasant

[Visit the corner](Amherst-Valley.html#downtown) or [compare 22 paired game views](Amherst-Views.html#district-phoenix). The Mac build adds individual fronts on 35 previously generic downtown buildings. The game still uses the same geographic projection and mapped outlines. The old shop names intentionally mix eras. The few metres behind the display windows simulate rooms as the eye moves. They contain no traversable interiors.

### Geometry

The [placement ledger](scripts/district-plan.mjs) specifies street-facing edges of each source polygon. The [mesh builder](scripts/district.mjs) preserves vertex order when identifying the face and then orients its local horizontal axis toward the viewer’s right. This matters on opposite sides of the street. Narrow storefronts get separate heights from the graded ground. Roof divisions cover rear additions on nine buildings, including the fire station and the Hunt Building. The distant skyline shares the main roof height. Its simpler shapes do not include individual cornices, smaller wings, turrets or all roof ridges.

The [height report](output/district-study/district-heights.json) compares each packed mesh with a 2015 USGS survey, using only one-metre squares common to both versions. The median absolute difference fell from 1.702 m to 0.240 m and the 90th percentile from 6.842 m to 1.640 m across 9,128 squares at 33 sites. The survey also informed the modeling, so this measures fit. Two sites lacked enough reliable samples for the comparison. These numbers do not measure plan position, facade similarity, subsurface geometry or current conditions.

The [sign atlas](scripts/district-atlas.mjs) and the [window shader](Unity/Assets/Resources/MarketGlass.shader) separate named displays from generic interiors. The shader projects the view ray to shelves, pendants and the back of the room. Reflection uses the sky preset and approximate shapes across the street. This avoids introducing live reflection probes. Its repeated shelving, simplified reflections and flat rooms are most visible at walking distance. The awnings, window details, stairs and street furniture are largely visual. Parked cars and building outlines have collision.

### Checking the street

Compare [Main Street](output/district-study/main.png), [South Pleasant](output/district-study/merchants.png), [the station](output/district-study/station.png) and [North Pleasant](output/district-study/shops.png) against Spring 2025 MassGIS photography. The right panel shows game footprints in pink, sign positions and pavers in gold and sidewalk triangles in white. The outlines come from the streamed game database. The [street pass](scripts/district-walk.mjs) adds a separate parking strip at seven town inventory coordinates along Main. Five have parked cars. Tree wells use an explicit marker to keep the general sidewalk clearance filter from dropping the trees. The block still needs a closer survey of the return at Main and North Pleasant, access ramps and several sidewalk connections. Parking paint, meters, awnings and individual plantings are estimates.

The [packed world test](scripts/check-district.mjs) reads the actual street cells. It checks all 35 polygons, the named shop signs and UVs, window treatment, tree placements and car coordinates. Use the optional overlay flag to regenerate the four diagnostic sheets. It requires access to the referenced MassGIS imagery if the local study cache is absent.

The [map finder](Unity/Assets/Amherst/Downtown.cs) has twelve downtown destinations. Stops use road coordinates independent of the facade target. This lets the car sit in the driving lane and the camera look toward the shop. The [native tests](output/district-final/run.txt) check names from Cherry Lane, try a second lookup per site, jump to each destination, check collision clearance and verify camera direction. The windowed drive below exercises full routing for Amherst Books only.

From the project root, use fresh output names for repeat runs.

```sh
node scripts/check-district.mjs --overlay
scripts/verify-window.sh books-repeat -booksDrive
python3 scripts/drive-report.py books-repeat
node scripts/college-drive.mjs books-repeat
node scripts/check-guided-turns.mjs --books books-repeat
node scripts/check-district.mjs --ride books-repeat
```

### Native drive and visual review

The first [approach check](output/district-drive/run.txt) correctly flagged a problem even though the car reached Main Street. The test expected westbound travel. The shorter connected route ran south along North Pleasant and turned east. Its last segment ended on the centerline. The final build keeps the map pin on its street and uses the direction of the actual last edge to place the stop in its right-hand lane. The [corrected run](output/district-ride/run.txt) stopped 1.770 m right of center with the camera looking toward the storefront. The separate GO THERE shortcut may face the opposite way.

[Trace and elevation](output/district-ride/profile.png) · [Recorded frames](output/district-ride/trip.csv) · [Timings](output/district-ride/timings.txt) · [Asphalt](output/district-ride/corners.json) · [Sidewalks and parked vehicles](output/district-ride/storefronts.txt)

On the M1 Pro at 1920 × 1080 with the HUD visible, the 3.961 km guided drive ran for 345.7 timed seconds. All 23,890 updates were focused. The render counter advanced 23,889 times. Average update rate was 69.1 per second. Eighteen intervals exceeded 33.33 ms, all isolated. The slowest was 48.05 ms. The slowest 30-update interval averaged 40.6 per second. The final 300 m averaged 80.0 updates per second, with the slowest 30 updates averaging 73.4. These are player timing and render counters. The display’s presented frames were not independently measured. This is one route in one weather setting.

The [recorded path](output/district-ride/corners.json) stayed on asphalt in 95,556 sampled corner checks. Across North Pleasant and Main, 12,084 sampled corners avoided raised walks. The smallest measured separating-axis gap to a parked vehicle was 1.846 m. The [95th percentile of absolute grade change](output/district-ride/grade.json) on adjacent 2.73 m chords was 0.515 percentage points in the game, versus 1.594 on the underlying survey. These checks use the measured guide path and static geometry. They do not establish accurate suspension, wheel loads, all road markings or traffic behavior at every junction.

The [native gameplay run](output/district-regression/run.txt), [map checks](output/district-study/map.txt), [gallery checks](output/district-study/gallery.txt) and [Mac file checks](output/district-ride/verification.txt) passed. The [arrival](output/district-ride/arrival.png) is a real gameplay frame. The [comparison viewer](Amherst-Views.html#district-phoenix) uses HUD-free survey views.

For visual calibration I compared the [downtown overview](output/district-final/skyline.png), [the bookshop](output/district-final/books.png) and [South Pleasant at dusk](output/district-final/dusk.png) with the five PS3-labeled images in the [2013 console comparison](https://www.gtaboom.com/direct-screenshot-comparison-ps3-versus-xbox-360-b3f2). These are presentation references, outside the game. The skyline and the corner now have distinctive silhouettes at street height. Above the cornices, the game still shows uniform roofing and bare parapets. The parking strip and grates add scale. At eye height, repeated shelves, sparse shadows, limited variation in shop glazing and the absence of active pedestrians still stand out. The game has not reached the reference standard.

## Amity and Main at Pleasant

[Walk down Main](output/market-town/canopy.png) · [Compare the corner](Amherst-Views.html#market-phoenix) · [Check the curb lines](output/market-study/overlay.png) · [Replay the turn](Amherst-Roads.html#market)

### The street

The two Pleasant Street junction nodes are about 20 m apart. The through link remains driveable. Its previous pair of facing stop lines could hold cars in the middle of the junction. The [control compiler](scripts/roads.mjs) now keeps the four inbound controls, their existing shared clock and the original road centerlines. [SideSignal](Unity/Assets/Amherst/RoadFurniture.cs) places two heads per approach on six separate lamp posts. Each pair uses one live traffic phase. The curved brackets, collars and shafts are in the [streamed street geometry](scripts/market.mjs). Keeping the lamps in the same geometry as the sidewalks avoids a second pass to place the poles when a cell loads.

The [comparison](Amherst-Roads.html#market) uses a 2025 aerial. A time slider moves a scale outline using positions, headings and speeds from the Mac window test. It interpolates between recorded samples about 40 ms apart. The stills are separate views from the game. The viewer works from disk without a map service. The road bands, raised walks and stops follow the triangular grade grid. Stone bands use a separate material so a pedestrian ramp cannot lift a vehicle on the through lane.

The curb estimates fit the parking spaces and mapped walls. At the narrowest corner of Cook’s Block the photographed roof edge and the OSM outline disagree. The landing leaves clearance for the lamp and a pedestrian. The town inventory has a single nominal width per segment. The flare adds underlying asphalt on five of the road-width check sections across North Pleasant, Main and Amity. These local measurements include pavement beneath the curb edge. [Map checks](output/market-study/map.txt) report the differences. Signs, ramp gradients, vehicle priorities and signal phases still require field verification. This is a game reconstruction.

### The roof surfaces

The [offline sampler](scripts/roof-samples.mjs) uses the median brightness inside each roof in the MassGIS spring 2025 aerial. [The estimator](scripts/survey-roofs.py) compares last returns with the modeled principal and rear roof heights. At least 50 usable returns and a majority within 51 cm of the plane are required before fitting equipment. A retained cluster needs at least four returns, a bounded extent and clearance from the edge. The resulting [observations](src/market-roofs.json) contain 99 building records, 111 planes and 107 clusters. The geometry of a vent, flue or fan is an interpretation of each cluster. Separate [roof sections](scripts/roof-wings.mjs) describe Lincoln Block, Central Fire Station and Amherst Cinema. The cinema and restaurant block also have pitched masses. The solar arrays reflect the newer imagery.

The [paired comparison](output/market-study/district-heights.json) casts vertical rays through the old and new packed game meshes. Across 9,128 shared one-metre squares on 33 of the 35 detailed buildings, the median absolute height discrepancy changed from 0.240 to 0.225 m. The 90th percentile changed from 1.640 to 1.174 m. For Lincoln Block the 90th percentile fell from 7.40 to 0.61 m. The same survey informed the model. These are in-sample errors. Two buildings lack sufficient coverage for this comparison and the other 64 received the material treatment without an individual height audit in this pass. The far skyline still uses simplified instances.

### Reproduce the checks

The normal bake consumes the small observation ledger directly. To repeat the estimation run the first command with the existing downtown USGS point extract, NumPy, Shapely 2 and access to the MassGIS tiles. Keep a copy of the previous world.bin and index.bin outside Unity for the paired comparison.

```sh
.cache/env/bin/python scripts/survey-roofs.py
node scripts/civic-materials.mjs
node scripts/architecture.mjs
node scripts/roads.mjs
node scripts/check-market.mjs --overlay
npm run check:map
.cache/env/bin/python scripts/landmark-heights.py market-study .cache/market/base/StreamingAssets/Amherst --district
scripts/unity.sh build
scripts/verify-window.sh center-repeat -booksDrive
node scripts/college-drive.mjs center-repeat
node scripts/check-guided-turns.mjs --books center-repeat
node scripts/check-district.mjs --ride center-repeat
node scripts/market-trace.mjs center-repeat
```

The [gallery](Amherst-Views.html#market-skyline) includes nine matched camera pairs. The [center tour](output/market-town/run.txt) ran 12 searches and produced 54 Metal captures. The [gameplay run](output/market-check/run.txt) passed the 16 destinations, pond walk, postcard and car return, chapters, stop dwell, turns through the Eastman lights and speed tests. The new [packet checks](scripts/check-market.mjs) verify both heads per approach, stop bars, sidewalk supports, parked vehicle clearance samples, crossing heights and roof areas. The binary area check caught a folded fire station panel. A polygon check now rejects overlapping partitions in the survey step as well.

### Visual reference

I compared the [current roofscape](output/market-town/skyline.png), [east end of Main](output/market-town/roofs.png) and [eye-level corner](output/market-town/canopy.png) against the PS3-labeled third, fourth and fifth views in [the original console comparison](https://www.gtaboom.com/direct-screenshot-comparison-ps3-versus-xbox-360-b3f2). These are qualitative benchmarks. The hillside and beach are different settings. The useful tests here are whether the roof planes remain legible, whether sunlight describes the shape of the buildings, and whether the scene still has texture at the far end of the street. The larger gaps in Amherst are repeated window bays, sparse rear lots, distant shadow detail and empty sidewalks. The native screenshots show the current result with no image retouching.

### Native 1080p measurement

[Launch and arrival](output/market-ride/run.txt) · [Car on Main](output/market-ride/arrival.png) · [Recorded route](output/market-ride/profile.png) · [Frame report](output/market-ride/timings.txt) · [Checksums](output/market-ride/build.sha256)

The [signed app](output/market-ride/verification.txt) ran in a 1920 × 1080 window on Apple M1 Pro, Metal HDRP and vertical sync, with the HUD visible. The 3,961.26 m ride from Cherry Lane to Amherst Books took 345.7 measured seconds. There were 24,146 focused updates and the render counter advanced 24,145 times. Average throughput was 69.8 fps. The 99th percentile update interval was 26.09 ms. There were 26 isolated intervals above 33.33 ms, with a maximum of 41.63 ms. The slowest rolling 30 updates averaged 42.6 updates per second. The last 300 m averaged 79.9 fps with all 2,448 intervals within budget. Elapsed update intervals come from a monotonic clock. The GPU counter only reported positive values during 5,179 updates. This is one guided ride and does not guarantee a minimum across every route and weather preset.

[All 96,580 sampled box corners remained on asphalt](output/market-ride/corners.json). Across North Pleasant and Main, [all 12,064 sampled corners cleared the raised walks](output/market-ride/storefronts.txt). The minimum projected separation from a parked car was 1.848 m. Across adjacent 2.73 m chords, the [95th percentile grade change](output/market-ride/grade.json) was 0.514 percentage points on the graded road, compared with 1.585 on the original survey. The [recorded turn](output/market-ride/junction.json) covers the final 84.52 m. The car cleared the box between Amity and Main without stopping. Its minimum speed between the inner crossing edges was 5.27 m/s. The destination check found the car in the eastbound lane, 1.770 m right of center.

## Back at the house on Cherry Lane

[Walk around the house](Amherst-Valley.html#home) · [Compare the Mac builds](Amherst-Views.html#porch-home) · [Check the nine lots](Amherst-Roads.html#green) · [See the roof sections](output/porch-study/section.svg)

### Building and yard

The source outline includes several roof levels. Extruding the whole frontage through both stories made the building too wide and the old front railing obstructed the driveway. The [local plan](scripts/home-plan.mjs) keeps the original street position, rotation and the 5.73 m setback between the porch edge and the garage door. In that frame the main walls are now 13.61 m apart, previously 18.14 m. Those breaks are estimates. The higher roof stops just past the two wall bands in the survey. The garage meets the house via a low connector. A second narrow vertical band on the opposite wall is interpreted as an exterior brick chimney.

[The exterior](scripts/return-home.mjs) uses the retained offset ridge, peak and pitch for the main gable and the garage. The five upper window openings, bargeboards, front and rear gutters and transom fit the revised eaves. The range of the stair lift and collision boundaries follow the porch and deck. The rear rail has an opening for the steps. The house is an exterior model. There is no interior behind the doors.

[The yard](scripts/door-yard.mjs) clips the walk, landing and mulch patches to the terrain triangles. The basketball rim sits 3.05 m above the sloping ground directly below it. Drive aprons remain independent of the road surface. The curb height changes continuously at their edges. A contact texture is baked into the adjacent ground tiles when they load. All nine drives retain the existing horizontal alignment. The vehicle route, elevation field, road markings and road grades are unchanged. Comparing compressed world tiles with the prior downtown player found one changed tile, cell `4,-8`, out of 30,224. This count excludes the separate shared scenery resources.

[Tree processing](scripts/yard-trees.py) considers unclassified airborne returns more than 3.25 m above the 6 m USGS terrain. Each two-metre cell needs six returns. The four highest must agree within 3.9 m. A taller peak excludes competing estimates within 37 percent of its height or 4.1 m, whichever is larger. The final pass excludes buildings, the street, the nine driveway corridors and selected clearings visible in later imagery. It retains 185 of 213 candidates in addition to the existing 39 island crowns. Each receives a deterministic tree variant and a height based on the peak. The [check](scripts/check-loop.mjs) found at least 2.04 m between the estimated outer stems and the modeled road edge. Laser returns describe canopy peaks. Actual trunk coordinates, the species mix and the individual shrubs have not been surveyed.

### How to interpret the measurements

The [surface check](output/porch-study/landmarks.json) takes medians of last returns in consistent one-metre squares, inset one metre from the original outline. It uses the same 104 squares for both builds. The [individual point check](output/porch-study/fit.json) uses the original one-in-five sample set aside from the numerical plane fits, down to 36 cm from the outline. It includes mixed returns from the sides of the house. The individual points and full cloud informed the choice of wall breaks during this pass. Both tests measure fit to the historical data.

| Starting house | Paired samples | Earlier median | Revised median | Earlier 90th percentile | Revised 90th percentile |
| --- | ---: | ---: | ---: | ---: | ---: |
| Consistent roof squares | 104 of 104 | 0.25 m | 0.07 m | 0.65 m | 0.17 m |
| Individual points | 216 of 218 | 0.376 m | 0.119 m | 3.307 m | 2.767 m |

The two missing points in the second test lie beyond the revised roof. The larger residuals include returns at several heights on the same vertical wall, where the comparison ray hits the roof above them. Several metres of discrepancy remain at some points. Neither test dates the paint, confirms the entrance configuration in a particular year or establishes accuracy outside this property.

### Reproducing this pass

The [sources and art notes](CREDITS.md#return-to-cherry-lane) distinguish the historical data from the invented details. The existing neighborhood extraction provides orchard.npy and the held-out point sets. The standard full build is `npm run bake:unity` with the project inputs present. For a change confined to the house geometry, garden and garage in an already baked workspace, run the following in order. Wait for the native tile writer to finish before reading the files. Use a new output folder for each recording.

```sh
python3 scripts/yard-trees.py
node scripts/native-data.mjs
node scripts/architecture.mjs
node scripts/cherry.mjs
node scripts/loop-reference.mjs
npm run check:map
scripts/unity.sh build
scripts/unity.sh quiet -greenTour
scripts/verify-window.sh new-ride -wildwoodDrive
node scripts/college-drive.mjs new-ride
node scripts/check-guided-turns.mjs avenues-trip new-ride
```

Use the previous `Resources/Cherry.bytes` as the first argument and a new report name as the second argument to `scripts/porch-section.py` and `scripts/compare-loop.py`. For the square comparison, run `scripts/landmark-heights.py` with the report name first and the previous `StreamingAssets/Amherst` folder second, retaining the matching `Resources` directory next to `StreamingAssets`.

The [loop run](output/porch-detail/run.txt) captured 28 views. The [player regression](output/porch-regression/run.txt) checked the garage opening at 84 locations, the porch and deck boundaries, front steps, the 16 destinations, the pond walk, photo, car re-entry, traffic lights and existing chapters. The 25 regression captures and 28 neighborhood captures passed the 1920 × 1080 image checks.

### Performance and lighting at home

The [signed Mac build](output/porch-ride/verification.txt) ran on Apple M1 Pro using HDRP and Metal, with vertical sync and the regular HUD. It stayed focused through all 17,023 recorded updates. The [2,854 m guided drive](output/porch-ride/route.png) to Wildwood took 253.9 measured seconds and averaged 67.0 fps. The [first 400 m](output/porch-ride/comparison.txt) averaged 57.8 fps. The [slowest 30 consecutive updates](output/porch-ride/timings.txt) averaged 41.7 fps. The 99th percentile interval was 26.18 ms, the maximum was 34.10 ms and 35 intervals exceeded 33.33 ms. None were consecutive. GPU timing samples were zero. The report uses elapsed time between updates.

The [four-corner check](output/porch-ride/corners.json) found no points off the modeled asphalt in 68,088 samples of the moving car's rectangular envelope. The [ground profile](output/porch-ride/grade.json) has a 95th percentile grade change of 0.474 percentage points between adjacent 2.73 m segments, compared with 1.403 on the underlying terrain. These checks cover the guided route.

The [independent lighting run](output/porch-light/pulses.txt) renders the game offscreen at 960 × 540 with automated steering and throttle input. The first 400 m include 1,436 samples. The largest one-frame mean rise or dip was 0.31 out of 255 across the frame, 1.64 in the car region, 0.83 in the road region and 0.92 in the sky. No region exceeded 2.5. Local flicker on a smaller part of a frame can escape this check. The [contact sheet](output/porch-light/drive-sheet.png) samples the drive every two metres.

## Regional school grounds before the track rebuild

The school area recalls spring 2025 and earlier. The [town inventory](https://www.amherstma.gov/DocumentCenter/View/47942/Amherst-Master-Plan-Report-06-17-2019-Final#page=12) distinguishes the middle school property from Community Field on Triangle Street. The [later project](https://www.amherstma.gov/DocumentCenter/View/79301/ARHS-Track-and-Field-Renovation-June-2025) turned the track. The game keeps the older axis for this visit. Other districts can represent different years.

The [generator](scripts/fields.mjs) uses east and south coordinates in metres. The surveyed red band gave an approximate center of (−50.95, 1047.02), angle −0.2134 radians, 93.48 m straights, 33.68 m inside radius and 6.75 m band. A line 0.20 m from the modeled inside edge is about 399.83 m long. This is a reconstruction from a color boundary. Paint, grass, lane widths, equipment dimensions, activity markings, court gate locations and several fences are estimates. The old track turns end at the longer sprint straights. Clipping to one layer of terrain avoids overlapping paint and the dark parking texture that the coarse land-cover raster used to give both sites.

The [texture generator](scripts/field-surfaces.mjs) draws a 4096 × 2048 running surface, three instances of a paired court texture and two infield designs. The four maps use curved boundaries, graded chalk wear, mowing bands and grain. The new ground meshes clip against both triangles of every affected 3 m terrain square. Their vertices are 26 mm above the existing terrain to keep the material clear of the underlying lawn. All use mipmaps, anisotropic filtering and a detail layer. Smoothness and color follow the existing rain state. The floodlight housings stay unlit. [Wire](Unity/Assets/Resources/FieldWire.shader) integrates subpixel coverage for the netting and chain link. It still needs motion review at very shallow viewing angles.

[SchoolFields.cs](Unity/Assets/Amherst/SchoolFields.cs) controls groups of fixtures by distance with a 38 m margin before unloading them from view. The [bus model](scripts/school-bus.mjs) shares body, glass, sign and contact meshes across seven placements. These are stationary and have collision. Bounds are approximate and exclude projecting mirrors. The school district lettering is interpretive. [Search](Unity/Assets/Amherst/Downtown.cs) reuses the existing connected-road pin, approach lane and independent viewing direction without allocating new permanent stop numbers or changing saved progress. Searches include track, tennis, baseball, softball and ARMS baseball.

[Check the packaged geometry](scripts/check-fields.mjs) with `npm run check:map`. Rebuild the field layer with `node scripts/fields.mjs` after grading, then `scripts/unity.sh build`. Use `scripts/verify-fields.sh` for the five searches, continuous walks and 42 native captures. Pass a new folder prefix and `--drive` for the additional full native 1080p window run. [Reproject the model](scripts/field-reference.mjs) with `node scripts/field-reference.mjs` for the five separate aerial comparisons. The overhead layer reads the geometry and UVs from the Unity resource and the locally generated artwork before Unity texture compression.

The first 1080p ride from Cherry Lane found a missed section of [Regional High School Drive](Amherst-Views.html#fields-entrance). A lawn polygon extended from the school wall into the travel lane. The [old surface check](output/fields-ride/prior-corners.json) put 1,134 of 107,992 collision box corners off asphalt. The [same recorded path on the corrected ground](output/fields-ride/corners.json) had zero misses. A new [pavement boundary and crossing](scripts/high-drive.mjs) follows the 2025 aerial. It includes four sections of yellow hatching, a diagonal white crossing, a scored walk with lowered panels and three drainage grates. The game keeps the mapped horizontal path and grades. A vegetation exclusion along the inside of the bend clears roots from the sidewalk. Stripe spacing, drain covers, walk height and coloring are interpretations. The test checks the half-metre game pavement raster. It cannot establish actual legal or survey accuracy.

The [corner check](scripts/check-guided-turns.mjs) transforms the player collision box using each recorded pose. The [replay](Amherst-Roads.html#eastbend) uses the same dimensions, a local east/south grid and the recorded update intervals. It starts just north of the marked crossing and ends on the way west to the track. To refresh this comparison, run `node scripts/school-trace.mjs regional-ride` with the verified output folder after the corner check. The gallery works offline. Each animated position interpolates between adjacent samples with the shortest angle across the 180° wrap. The camera stills are separate from the recorded ride.

In the 533 MiB [verified Mac player](output/regional-ride/build.sha256), the [new trip](output/regional-ride/timings.txt) from Cherry Lane to the old track measured 4,292.36 m. The M1 Pro ran the game with Metal and HDRP, v-sync and HUD enabled at 1920 × 1080. Over 389.3 seconds the player logged 26,394 focused updates and a render counter advance of 26,393. Mean rate was 67.8 fps, p99 frame interval 26.10 ms, maximum 42.2 ms. Twenty-nine isolated updates exceeded 33.33 ms. The slowest rolling 30 updates took 721 ms. These are player intervals, not a monitor scan-out or GPU-only measurement. The [fresh trace](output/regional-ride/corners.json) passed all 105,572 corner tests. [Grade change](output/regional-ride/grade.json) between successive 2.73 m sections of this route was 0.859 percentage points at p99 in the game and 3.343 points for the input terrain. This is a road surface metric. It does not measure chassis acceleration or handling.

The [walk](output/regional-paths/run.txt) covered 399.85 m around the inside of the track, then tested the three tennis gates. The [school inset](output/fields-study/proof.json) combines pavement from Places and SchoolFields. The aerial and the game hatching differ around the curve. The old track's red-pixel overlap of 0.831 is intersection over union within the selected crop. Color picks up wear and patches of soil and cannot verify exact lane boundaries. The [game views](Amherst-Views.html#fields-track) keep the camera positions fixed for direct before and after comparisons.

The [road continuity test](scripts/check-road-continuity.mjs) samples each route in routes.bin every 0.5 m, including unnamed drives and intersections. Each station checks the central texel, a pair at one quarter of the local width capped at 1 m and a pair at half the width less half a texel diagonal, capped at 2.3 m. The same color tolerance as the driven corner check allows wheel wear. The script uses a separate bitset for each sampled tile. Individual outer samples can land on partially covered texels. The test reports these and fails on runs longer than two stations or when 0.005% of outer probes miss. It fails on any centerline or inner miss. This is an automated consistency check between the route network and the ground artwork. It does not check all visible markings or verify real-world road width.

| Ground test | [Before](output/fields-study/continuity-before.json) | [Packaged game](output/regional-ride/continuity.json) |
|---|---:|---:|
| Half-metre stations | 2,631,891 | 2,631,891 |
| Centerline misses | 56 | 0 |
| Inner misses | 115 | 0 |
| Outer misses | 312 | 193 |
| Longest run of flagged stations | 80 | 2 |

The previously failing stretch was on Regional High School Drive. All 159 remaining groups of edge flags matched the previous build, with 181 flagged stations on the four narrow drives in North Cemetery. Only cells (1,7) and (2,7) changed in world.bin. The route, grade, townwide paint and kit binaries matched the prior build byte for byte. The new markings are in SchoolFields. [Lighting](output/regional-light/pulses.txt) showed no single-frame rise or dip above 2.5/255 on the sampled 400 m from home in the offscreen manual-input test. [Town checks](output/regional-regression/run.txt) passed the 16 stops, Puffer’s Pond walk, speed and signal tests and the existing chapter sequence.

## Puffer’s Pond northern bank and inlet

The previous shoreline treatment left a lawn across the walking line at North Beach. The old opening appeared farther south. The [pond extract](src/pond-shore.json) fixes the location by connecting the parking access to Jackson Trail at the shared OpenStreetMap node. The Jackson and Robert Frost polylines share their eastern junction. Local east and south distances retain the scale of the native road network. See [sources and limits](CREDITS.md#north-beach-jackson-trail-and-the-inlet).

Run `node scripts/pond.mjs` after building the terrain and road grades. The checked-in extract is sufficient for an offline bake. A refresh with `python3 scripts/pond-records.py` uses the cached OSM response if one exists. After refreshing, check the junctions and hand-set elevations before baking again. The positions of the trail vertices determine the order of the height controls.

* The [bank solver](scripts/pond-bank.mjs) builds a sparse 151 by 94 array over the original 3 m mesh. It projects height and slope constraints onto the traversed triangles at 10 cm intervals, with separate settings for the sand, the shelf under the north trail and the fishing platform. Zero leaves the existing bank untouched. The Mill River patch retains priority.
* The [ground mask](scripts/pond-cover.mjs) stores paths, sand, parking and sediment cover at 50 cm per pixel. Ground shading and plant clearance read the same four channels. The [timber and sign atlas](scripts/pond-wood.mjs) includes the kiosk map. [Shore vegetation and stone](scripts/pond-plants.mjs) use separate colour textures, with alpha coverage preserved for the foliage. The [fixture package](scripts/pond.mjs) contains 36 barriers, three parked vehicles, a walkable deck and nine draw groups.
* The [bank test](scripts/check-pond.mjs) checks all 6,107 sampled positions along 609.07 m of mapped trail, the packed surfaces, deck and parked cars. It checks 25,299 positions across nearby road widths for any touched terrain triangle. No road triangle in that sample uses the 1,550 edited vertices. The original world, route, paint, road grade, index, vehicle kit and Mill River packs matched the prior school release byte for byte.
* The [walk test](output/millbank-path/run.txt) starts with the in-game searches, jumps to each road arrival and calls normal walk and vehicle entry logic. The north and east out-and-back walk covered 1,230.17 m including the lot. The separate southern walk took the combined distance to 1,449.86 m. The largest vertical changes at 50 ms test intervals were 2.9 cm on the northern walk and 8.4 cm at the platform approach. This measures the game surface. The gradients are estimates and do not certify accessibility.
* [22 paired viewpoints](Amherst-Views.html#banks-gate) compare the earlier and updated builds under matching light settings. The two overhead shots use inspection cameras. [Additional details](Amherst-Valley.html#beach) include the map, the tread and the platform. The [aerial generator](scripts/pond-reference.mjs) reads the actual four-channel mask and packed fixtures. The orthophotos remain outside Unity.

### North Beach drive and journal checks

At the Cherry Lane exit, the northbound offset of two closely spaced road vertices made a kink in the guided route. In the [first recorded run](output/northshore-ride/corners.json), the change in heading between adjacent 1 m chords reached 99.83° there. The guided path now uses one control point where the westbound and northbound lane offsets meet. The adjustment applies only to that approach. Road positions, route costs, lane widths, stop control, manual handling and the position of every destination stay intact. The [recording selector](Amherst-Roads.html#cherry) uses the stopwatch, locations, headings and speeds from each native pass. The line and the car are projected at the scale of the aerial. The large street picture is a separate still.

The dashboard first checks the mapped sand, lot, platform and trail segments before falling back to the nearest journal district. A North Beach postcard now sets the same visited and photo flags as a South Beach postcard. The [automated walk](Unity/Assets/Amherst/PondCheck.cs) checks that the lot alone does not qualify. It exercises the normal postcard coroutine from the sand and verifies the new chapter in memory. Test mode writes captures to the test output directory and leaves the player's save and personal photo collection untouched.

To validate a new Mac player, use a fresh name for the drive. Measure it with no other game or build running. The two replay generators write the local comparison data under `output/pond-study`. Pass the baseline run first to the turn comparison.

```sh
node scripts/check-pond.mjs
scripts/verify-window.sh beach-repeat -bankDrive
node scripts/college-drive.mjs beach-repeat
node scripts/check-guided-turns.mjs --beach beach-repeat
node scripts/pond-reference.mjs
node scripts/pond-trace.mjs beach-repeat
node scripts/pond-turn.mjs northshore-ride beach-repeat
node scripts/check-neighborhood-views.mjs
```

### Recorded results on the M1 Pro

The [corrected player](output/millbank-ride/build.sha256) completed the [guided trip](output/millbank-ride/run.txt) in a 1920 × 1080 Metal window with the HUD visible. The timed segment covered 2,785.04 m and 15,504 updates in 247.8 seconds. All focused samples advanced the render counter, apart from the first sample establishing the baseline. The [frame report](output/millbank-ride/timings.txt) shows 62.6 fps overall and 56.2 fps in the final 300 m. The 99th percentile wall interval was 30.04 ms. There were 107 isolated intervals above 33.33 ms, reaching 50.0 ms at most. The slowest 30 consecutive updates averaged 42.9 updates per second. GPU time was present for only two frames, so the full-run comparison uses elapsed wall time.

[Recordings for the exit](output/pond-study/turn.json) show a 1.38 second stop before and 1.37 seconds after. Within 12 m of the intersection, peak change in direction between adjacent 1 m chords fell from 99.83° to 16.08°. Peak body rotation per update there fell from 11.60° to 1.53°. All [62,012 samples at the four corners](output/millbank-ride/corners.json) stayed within the classified road surface. This test checks the raster at recorded moments and does not establish clearance from other vehicles or correct real-world signage.

The [grade analysis](output/millbank-ride/grade.json) uses 2.73 m chords along the recorded route. The 95th percentile difference between consecutive grades was 3.229 percentage points on the USGS surface and 0.611 in the game. The largest remaining change, 5.87 points, coincided with the turn off Mill Street. The [plan and profile](output/millbank-ride/profile.png) show the driven trajectory. The apparent grade through the bend also includes the change of travel direction on a slope. Manual handling was outside this pass.

The [final offscreen tour](output/millbank-regression/run.txt) passed all 16 stops, the southern pond walk and photo, return to the car, traffic controls and all five chapters. The [separate brightness test](output/millbank-light/pulses.txt) used automated input through the manual driving controls for 400 m. It found no single-frame changes above 2.5 out of 255 in the sampled mean, road, car or sky brightness. That is a limited check of the departure and cannot rule out local flashes elsewhere. The [North Beach postcard](output/millbank-path/2026-12-14_03-07-05-206.png) came from the new player in a test directory. The paired gallery and extra detail shots came from the immediately preceding build with the same shore art, before the HUD, journal and guided path changes.

## Crossing East Pleasant

[Compare the approach](Amherst-Views.html#beacon-eastman) · [Look up at the signal housings](Amherst-Views.html#beacon-northwire) · [Inspect the corner at Amity](Amherst-Views.html#beacon-hastings) · [Check the button prompt](output/beacon3-desk/button.png)

The [town vote on page 2](https://www.amherstma.gov/Archive.aspx?ADID=4878#page=2) included a pedestrian cycle at East Pleasant and Eastman. A [later town memo](https://www.amherstma.gov/DocumentCenter/View/76001/8a-Memo-to-Town-Council---University-Drive-and-Amity-Street-Roundabout#page=1) refers to the completed traffic signal. The OSM extract describes crossing 6765025817 as uncontrolled. The game uses the town’s decision at that crossing. The vote does not establish the present push button position, manufacturer or timing. These are reconstructions.

The [placement script](scripts/walk-signals.mjs) starts with 127 crossing nodes tagged for signals and the Eastman override. [Eleven points](output/signal-study/placements.json) more than 35 m from the nearest vehicle control remain outside this system. For example, two are by the [Amity and University roundabout](https://www.amherstpd.org/CivicAlerts.aspx?AID=3925&ARC=7665). [MassDOT describes raised crossings on College Street](https://www.mass.gov/doc/amherst-raised-crossing-on-college-street-sr-9/download#page=1). Individual controls there need separate evidence. Nine pairs of one-way carriageways use the outer ends of the crossing. The 108 resulting crossings span 40 signal groups, including routes outside town. This layer adds hardware to existing crossings. It leaves the street graph, stop bars, grades and stripes unchanged.

[The shared kit](scripts/signal-workshop.mjs) contains two signal housings, hardware for mast arms and hangers, a pole and base, a push button, a pedestrian case and the symbols for the display. The [renderer](Unity/Assets/Amherst/SignalHardware.cs) uses instanced geometry, a domed lens and a mipmapped diode pattern. Downtown the 8 pedestrian displays include 6 faces attached to existing ornamental lamp standards. The [placement test](scripts/check-walk-signals.mjs) measures a minimum 0.69 m between the new post centers and any of the 108 crossing axes. The closest two distinct post centers are 0.96 m apart. At Main and Amity the ground paint extends under the sidewalk. The [downtown check](scripts/check-market.mjs) reads the raised triangles directly to confirm support for both new bases and all shared mounting points.

[Crosswalks.cs](Unity/Assets/Amherst/Crosswalks.cs) stores one clock per junction outside the streamed tiles. When the player walks within 2.85 m and presses X, the controller finishes the current vehicle phase. It adds two seconds of red before showing the white figure for seven seconds. The orange hand then flashes locally above the push button. The game uses the longest crossing at the junction to set the countdown, rounding up the distance divided by 1.0668 m/s with a seven-second minimum. The hand stays steady for three seconds before the next full green. [FHWA Figure 4I-4](https://mutcd.fhwa.dot.gov/pdfs/11th_Editionr1/part4r1.pdf#page=82) informed the sequence. This game model can differ from street operation. Players retain control of a manually driven car. Both guided and ambient traffic use the same approach state as the lights.

[Native tests](Unity/Assets/Amherst/SignalCheck.cs) run with the Mac app’s normal test isolation. The [timing test](output/beacon3-check/run.txt) checks 480 calls on copies of the loaded timing parameters, covers 138 linked vehicle approaches and resolves the 216 crossing endpoints. At Eastman the test exercises the live request, checks the driver speed limit on all four approaches and walks across the street. The [window test](output/beacon3-desk/run.txt) uses the search, arrival and car door routines, walks to the east ramp and uses the same action handler as X. It records the [wait](output/beacon3-desk/pending.png), [walk](output/beacon3-desk/cross.png) and [finish](output/beacon3-desk/finish.png) prompts. The test steps the simulation clock between views. It does not inject physical keyboard events.

Use npm run bake:unity to regenerate the world or rebuild just this layer after the streets with node scripts/walk-signals.mjs and node scripts/signal-workshop.mjs. Use npm run check:map, then scripts/unity.sh build. The Mac test flags are -signalTour for the 22 camera views, -walkCheck for timing and the five close views, and -walkDesk in a 1920 × 1080 window for the HUD.

### Wildwood drive with the new signals

The [signed player](output/beacon-ride/verification.txt) ran the [Cherry Lane to Wildwood route](output/beacon-ride/route.png) at 1920 × 1080 on an M1 Pro with Metal HDRP, vertical sync and the HUD. Across [253.8 timed seconds](output/beacon-ride/timings.txt) the app stayed focused for 16,832 updates. The render counter advanced 16,831 times. Average throughput was 66.3 updates per second. The 99th percentile was 26.82 ms and the longest update was 57.85 ms. There were 33 isolated intervals longer than 33.33 ms. Results include streaming but exclude map selection, loading and the arrival screenshot.

The [crossing report](output/beacon-ride/crossings.json) projects each new post onto the car’s oriented rectangle at every update. Minimum horizontal clearance to the post base was 3.063 m at Eastman. The 2,626 updates within 85 m of either display all finished within 26.51 ms. The [road trace](output/beacon-ride/corners.json) passed all 67,324 corner samples on the asphalt mask. [Grade change](output/beacon-ride/grade.json) between consecutive 2.73 m sections was 0.467 percentage points at the 95th percentile, peaking at 2.053 near the loop. Run scripts/verify-window.sh with an unused output name and -wildwoodDrive, then pass the same name to node scripts/check-crossing-drive.mjs.

The [separate 960 × 540 diagnostic](output/beacon-light/pulses.txt) sampled 400 m of normal driving controls across 1,483 frames. No measured mean brightness impulse exceeded 2.5 levels out of 255 in the full image, vehicle, road or sky. This short check does not cover every junction, weather or camera direction. The pedestrian hand intentionally blinks locally during the countdown. The [regression run](output/beacon-regression/run.txt) completed all 16 destinations and the pond, photo, traffic and chapter checks.

I compared the [late afternoon approach](output/beacon3-tour/gold.png) and [downtown corner](output/beacon3-tour/bybooks.png) with the third through fifth PS3 images in the [console comparison](https://www.gtaboom.com/direct-screenshot-comparison-ps3-versus-xbox-360-b3f2). They show a different landscape and camera height. The strongest remaining differences are fine detail in the road surface, the variety of objects beside buildings, activity along the sidewalks and the separation between near and far trees. The PS3 captures are visual references only and are excluded from the app.

## Cherry Lane pavement and corners

[See the three corners](Amherst-Corners.html#weaver) · [Compare the previous build](Amherst-Views.html#asphalt-emily) · [Inspect the matching report](output/pavement-study/condition.json) · [Source credits](CREDITS.md#cherry-lane-pavement-and-corners)

### Road condition

The town published [Amherst PCI 2022](https://services.arcgis.com/fvEtUQQPvELjRlqy/ArcGIS/rest/services/Amherst_PCI_2022/FeatureServer/0). Its observations date from July 2021. The width matcher checks the local name, distance and direction at intervals up to five metres. The [road surface layer](scripts/asphalt.mjs) reuses these matches. In the game, 701 of the 736 town records contribute 157.78 km of supported centreline samples. Some mapped ways have gaps. Outside these samples the road shader uses a default condition where a profile exists. A missing match provides no evidence about recent resurfacing.

| Cherry Lane section | Town record | July 2021 PCI | Illustrative details |
| --- | ---: | ---: | ---: |
| East Pleasant to Weaver Circle | 9 | 76 | 12 |
| Weaver Circle to Emily Lane | 160 | 48 | 35 |
| Emily Lane toward the loop | 174 | 47 | 6 |

Town line 174 goes straight into the island. Its last accepted sample on the mapped road is at 1,013.22 m, just short of the loop entrance at 1,015.70 m. The wear on the circle is inferred. Two circular marks and three joints are estimates from the [2025 aerial](output/road-reference/green.png). The hardware and finish are original. The other 6,333 details are illustrative, including 12 in the unsurveyed loop. See the [placement list](output/pavement-study/details.json) for the source tag on every feature.

The [texture atlas](scripts/asphalt-atlas.mjs) contains 16 original patches, fissures, sealed seams, fracture patterns and covers. Each rectangular stamp must pass road-class tests on a grid at most 21 cm apart. The baker slices it at the 3 m terrain boundaries and along the active diagonal. It writes 66,373 triangles. The [runtime](Unity/Assets/Amherst/Pavement.cs) places their vertices 5.5 mm above the same surface as the wheels and below the road paint. The marks have no colliders. Rain changes their albedo and smoothness. Small mesh details and all grass masks load with the existing tile jobs.

The 7,182,988-byte pack starts with PCI2. Each little-endian packet contains signed 16-bit tile coordinates, 32-bit compressed length, triangle byte count and yard byte count, followed by raw DEFLATE. The 146-square RGBA field stores wear, presence, distance from the edge and wheel path influence. The optional 290-square RGBA field stores frontage coverage, dryness, mowing and contact. Each has an extra texel on each side. Each triangle uses three pairs of unsigned 16-bit local coordinates at 450 increments per metre and three pairs of unsigned normalized 16-bit texture coordinates. A shared pair of temporary textures feeds the ground bake. The near view uses full material textures.

### The six corners

The opening at Weaver Circle has a longer sweep to the west. Emily at Cherry is oblique. The two returns on Sheerman are shorter. [Measured widths and estimated tangencies](scripts/cherry-corners.mjs) shape six quadratic curves on the existing road axes. The aerial comparison exposes discrepancies in the map alignment. At Weaver the game approach sits east of part of the visible road. Under trees, pavement boundaries are uncertain. These are playable reconstructions with no claim of exact post locations, construction dimensions or legal traffic-control compliance.

The [change report](output/pavement-study/changes.json) compares the previous signed build’s source pack with this build. All 30,224 tile records retain their address, collision, vegetation and road metadata. Three tiles receive 81 m² of solid asphalt, including formerly blended pixels, and 133.5 m² of protected lawn. The elevation, grading, paint and routing files are unchanged. The two street-name posts move 1.91 m at Weaver and 1.39 m at Sheerman. The game adds no new traffic rules there.

The [frontage mask](scripts/front-lawns.mjs) follows 105 modeled drives, 111 house plots and the four local streets. The underlying land-cover survey is preserved. [Cast grates](scripts/storm-inlet.mjs) take a separate ground sample at each corner. Their arrangement is artwork. The shoulder extends to the entrance to the loop and leaves the garage drives open.

The [independent pack checks](output/pavement-study/validation.json) test 139,544 interior positions, 348 curb samples, 3,465 driveway centre positions, 934,108 road border samples and 60,320 frontage border samples. The [full map suite](output/pavement-study/map.txt) checks more than the new surfaces. Among 377 Cherry Lane cross-sections the median raster width was 7.425 m against the 7.3152 m nominal width. The town line to OSM distance on 58 vertices has a median of 0.58 m and a maximum of 16.792 m. This comparison measures source agreement and does not establish absolute accuracy.

### Reproduction

Use `npm run bake:unity` to regenerate the map, then `scripts/unity.sh build`. The pack depends on the finished world, road rules and grades. Run `npm run check:map` after any rebake. `-asphaltTour` produces [30 fixed views](output/surface-four/run.txt) and `-greenTour` produces [28 loop views](output/surface-four-lane/run.txt). The [comparison page](Amherst-Views.html#asphalt-home) pairs 20 fixed cameras with the earlier build. The new overhead views use perspective, while the state imagery is orthographic.

For the three reference panels, run `node scripts/road-reference.mjs cherry` to cache the public service details if needed, then `node scripts/branch-reference.mjs`. This is an optional reference step outside the app. The mint overlay decodes the baked solid pavement class. Gold lines use the curb model coordinates and white dots use the packed sign records. Use `scripts/verify-window.sh <new-folder> -wildwoodDrive` to record a new trace and `node scripts/branch-drive.mjs <new-folder>` to regenerate the two turn replays. The trace records centre position, yaw, speed and elapsed time. The clearance check samples 161 positions on each adjacent curved curb against the car’s oriented collision box. It measures this drive only.

### Wildwood drive with pavement details

On Apple M1 Pro with Metal, HDRP, vertical sync and a 1920 × 1080 window with the HUD visible, the [signed build](output/bitumen-ride/build.sha256) completed the [2.854 km route](output/bitumen-ride/route.png). The [253.9 s timing window](output/bitumen-ride/timings.txt) averaged 66.9 updates per second. It had 16,984 focused updates, with the render counter advancing 16,983 times. Wall time between updates was 13.85 ms at the median, 25.39 ms at the 95th percentile, 26.33 ms at the 99th and 34.14 ms at the maximum. There were 28 intervals above 33.33 ms, none consecutive. The slowest 30-update stretch averaged 42.7 per second. This measures the application loop on this drive and does not capture each physical display presentation. The 1080p release target remains 30 fps or better across the entire map.

[Car placement](output/bitumen-ride/corners.json) passed 67,932 corner samples against the road raster. The closest sampled [curved curb](output/bitumen-ride/branch-clearance.json) was 1.605 m away at Emily and Cherry, and 1.350 m at Emily and Sheerman. The car stayed at least 3.067 m from [the pedestrian signal posts](output/bitumen-ride/crossings.json) on the route. The drive does not enter Weaver Circle. The two replay panels use 350 and 414 consecutive poses from the timed run. During ordinary control inputs the [separate 960 × 540 check](output/bitumen-light/pulses.txt) analyzed 1,385 frames in the first 400 m. Average brightness over the frame, road, car and sky stayed below the 2.5/255 single-frame impulse threshold. This test can miss small highlights and does not exercise every lighting or camera combination.

The [separate player run](output/bitumen-regression/run.txt) covered all 16 stops, the pond walk, a postcard, getting back into the car and all five existing chapters. [278 before and after pairs](output/pavement-study/gallery.txt) passed file, dimension and difference checks. Chrome checks covered the [desktop comparison](output/playwright/bitumen-emily.png), [corner overlay](output/playwright/bitumen-turn.png), [phone replay](output/playwright/bitumen-mobile.png) and [Weaver street sign](output/playwright/bitumen-weaver.png).

I compared the [current street](output/surface-four/straight.png) and [departure](output/bitumen-ride/departure.png) with the PS3 images in the [console comparison](https://www.gtaboom.com/direct-screenshot-comparison-ps3-versus-xbox-360-b3f2). The surface detail now reads at driving height. House and tree repetition, sparsely furnished lots, simplified material transitions, few pedestrians and the distant skyline still limit the resemblance to a densely authored open world. Exact geometry also remains open. The town inventory and the game nodes differ by 1.41 m at Weaver and Cherry, 3.08 m at Emily and Cherry and 1.07 m at Emily and Sheerman. These are differences between sources, not errors established by surveying. Moving only the visible street would detach it from the route, grade and driveway mouths. Any realignment needs to be checked across those layers together.

## Cherry Lane sidewalks and street alignment

[Walk from the house](Amherst-Valley.html#walk) · [Continue toward Weaver](Amherst-Valley.html#weaver) · [Compare the game builds](Amherst-Views.html#edges-home) · [Inspect the roads over an aerial](Amherst-Corners.html#emily)

The [2009 town basemap](https://amherstma.maps.arcgis.com/home/item.html?id=8ac63f8b93674729b2c7c0a3bb53ac39) includes both edges of the pavement. It also describes individual sidewalks and the positions of some street fixtures. The previous version used the town pavement inventory and estimated the curb shape. The spring 2025 MassGIS aerial remains a separate visual check. Trees and shadows hide parts of the street. The historic survey and the aerial represent different years. The data do not establish today's exact curb, paint, fixtures, rules or property lines.

### Fitting the streets

[register-valley.py](scripts/register-valley.py) converts the road, sidewalk and infrastructure layers from EPSG 2249 to the game’s east and south coordinates. Every meter, it cuts a perpendicular line through the road polygon. It excludes intersections, ambiguous cuts and widths outside each street’s range. A weighted least squares fit targets the midpoint and limits abrupt changes in the correction between adjacent vertices. Shared nodes receive one displacement. The western divided section, loop and the connection to East Pleasant retain their original tie points. The game uses the town pavement inventory for most widths and a local width profile for the taper on Emily and head of Weaver. The six curb curves follow the mapped edges, blending into the game shoulders over 3.4 m at each end.

[map-native.mjs](scripts/map-native.mjs) applies the [97 offsets](src/cherry-registration.json) to the native road graph before geometry, navigation, grading, signs and markings are generated. The input [OpenStreetMap extract](src/map.json) and standalone HTML prototype keep their original coordinates. The translated data are credited in [CREDITS.md](CREDITS.md#sidewalks-and-pavement-edges-in-north-amherst).

Every fourth station was left out of the center fit. The [independent decoder](scripts/check-registration.mjs) checks the remaining valid test points against the serialized road coordinates. The numbers below are absolute offsets perpendicular to the previous road direction. They describe agreement with the same historical source, which can include systematic errors. The test points are geographically close to points used in the fit. Width estimates can use all qualifying cross sections.

| Street | Test points | Previous median | New median | New 95th percentile |
| --- | ---: | ---: | ---: | ---: |
| Cherry Lane, central stretch | 139 | 35.3 cm | 8.6 cm | 28.8 cm |
| Sheerman Lane | 90 | 22.8 cm | 11.8 cm | 32.6 cm |
| Weaver Circle | 51 | 68.3 cm | 2.4 cm | 9.4 cm |
| Emily Lane | 97 | 36.1 cm | 4.8 cm | 17.1 cm |
| **All four** | **377** | **37.3 cm** | **6.6 cm** | **26.5 cm** |

### Walking surface

The old sidewalk outlines stop at old driveways. Simply adding them left strips of grass in the [first pass](output/landbase-walk/welcome.png). The importer joins opposing ends up to 7.3 m apart on the same side, rejects any link crossing the road, then cuts out the actual game aprons. [The same camera after reconnection](output/railbend-walk/welcome.png) shows the sidewalk reaching the driveway at the mailbox. The join geometry is inferred.

The [frontage builder](scripts/lane-walks.mjs) splits every path at the edges of the 3 m terrain triangles. The walk sits 31 mm above the ground and the drives sit 26 mm above it. The sidewalk uses a rain-responsive asphalt material. A shared occupancy mask excludes generated trunks. Thirteen ordinary mailbox sites moved away from the paths. The bespoke post beside the home driveway retained its position. The nine poles, six streetlights and twelve cabinets have solid bases. Three other inventory points conflicted with pavement or driveways and were omitted. Wires, housings and attachments are interpretations. The fixtures do not add new traffic controls.

The [pack test](output/alignment-study/registration.json) measures 1,745.35 m² of walking surface. It checks all 22 joins at 916 positions against actual triangles in the tile and home meshes. The [player test](output/railbend-walk/run.txt) samples a clear spot on each of 22 finished parts and checks collision at 27 fixture centers. These are spot checks, separate from driving and free exploration.

### East of Weaver Circle

[View the approach](output/railbend-walk/toward-weaver.png) · [Walk between the rails](output/railbend-walk/rail.png) · [Check against the spring aerial](Amherst-Corners.html#rails)

The [recorded lines](src/cherry-rails.json) describe 127.6 m of guardrails and 32.5 m of retaining wall. Two runs follow the street and the third curves along the outside of the walk. The [models](scripts/cherry-rails.mjs) use profiled metal on timber posts, a two-rail fence, reflectors and capped stone. The survey supplies positions. The game estimates material, height and cross section. The simulation uses 43 oriented collision boxes. Sampling the boxes at intervals of at most 10 cm puts the nearest edge 37 cm from the modeled road. The [native test](output/railbend-walk/run.txt) checked footing and obstructions every 25 cm along the middle of the path near the rails.

The first window capture showed a decorative street-name sign on the sidewalk at the start. The native compiler now omits the old browser placard. The HUD retains the street name. A regression check tests the stored positions of the remaining label signs, street-name blades, speed plates and one-way markers against the paths.

The [bundle comparison](output/alignment-study/bundles.json) checks the road graph against the preceding pavement build. All 56,170 node neighbor lists and all 16 destinations match. Only 97 positions changed. The grade test compares consecutive 2.73 m segments measured along each side of the four streets. The largest change fell from 2.623 to 2.609 percentage points on Cherry and rose from 1.820 to 2.019 on Sheerman. No sample on these four ways exceeded three percentage points. This measures the ground surface separately from the car’s suspension and controls.

### Reproduction

The derived JSON files are included. For a source refresh, use Python with pyogrio, pyproj, NumPy and Shapely 2. Run `python3 scripts/register-valley.py` from the project root. It verifies the archive digest before reading the geodatabase, then calls `node scripts/valley-limits.mjs`. Review the embedded player probes in `RegistrationCheck.cs` if the paths change.

Use `npm run bake:unity`, `npm run check:map` and `scripts/unity.sh build`. The native test camera switches are `-laneWalk`, `-asphaltTour` and `-greenTour`. Give each capture run its own output directory. To compare bundles run `node scripts/compare-alignment.mjs <earlier.app> Amherst.app` with the previous pavement build. Run `node scripts/branch-reference.mjs` and `node scripts/branch-drive.mjs railbend-ride` after a fresh Wildwood drive to regenerate the aerial layers and turn playback. The earlier pavement study and its recordings remain available in their original folders.

### Mac performance with sidewalks and rails

[Signed build manifest](output/railbend-ride/build.sha256) · [Native window](output/railbend-ride/run.txt) · [Frame intervals](output/railbend-ride/timings.txt) · [Road checks](output/alignment-study/map.txt)

The Apple M1 Pro completed the 2,854 m guided trip from Cherry Lane to Wildwood in 253.9 timed seconds. The Unity HDRP player used Metal, vertical sync, the HUD and a 1920 × 1080 window. The average was 66.7 fps. All 16,932 updates were focused and the render counter advanced 16,931 times. The 99th percentile wall interval was 26.61 ms and the maximum was 41.93 ms. There were 46 intervals above 33.33 ms, all isolated. The slowest stretch of 30 updates averaged 41.4 updates per second. The GPU timing channel reported zeros on this run. These measurements use wall time and cannot isolate a GPU bottleneck or certify performance elsewhere.

[The route check](output/railbend-ride/corners.json) put all 67,724 sampled corners of the car on asphalt. The closest curved curbs were [1.386 m and 1.768 m](output/railbend-ride/branch-clearance.json) from the car at Emily and Sheerman respectively. [The crossing check](output/railbend-ride/crossings.json) found no post overlaps. [Grade changes](output/railbend-ride/grade.json) at the 95th percentile were 0.507 percentage points in the player and 1.47 on the unadjusted survey. These data apply to the guided path.

The [separate game run](output/railbend-regression/run.txt) checked driving, all 16 stops, the pond walk, a postcard, getting back in and all five chapters. The [brightness test](output/railbend-light/pulses.txt) sampled a separate 400 m drive. It found no isolated excursion above 2.5 levels out of 255 in the frame, road, car or sky averages. Small local flicker can escape these checks. The [gallery check](output/alignment-study/gallery.txt) covers 296 pairs of 1080p captures and 86 gallery scenes including 17 walking views.

### School and pond route review

[Screening report](output/alignment-study/road-baseline.json) · [Six aerial comparisons](output/alignment-study/aerial-review.jpg) · All 22 flagged stretches in [sheet 1](output/alignment-study/aerial-review-1.jpg), [sheet 2](output/alignment-study/aerial-review-2.jpg), [sheet 3](output/alignment-study/aerial-review-3.jpg) and [sheet 4](output/alignment-study/aerial-review-4.jpg).

The broader check sampled every three meters on 14 named streets inside the study area. It excluded junctions, sharp bends, disconnected cuts, ambiguous spans and positions outside the historic pavement. It kept 4,289 samples. Twenty-two continuous runs at least 30 m long differed from the historic pavement midpoint by more than a meter on the same side. This screening uses different limits from the 377 test positions in the four-street fit. It includes the eastern portion of the Cherry loop outside the fit.

Each image pair shows a 70 m square centered on one flagged station. The 171 m run on Chestnut near the schools warrants a closer look. At the pictured station the game line is south of the painted center and the historical median difference on the run is 2.07 m. The Pine Street image in the second row of sheet 1 shows why the old records alone cannot decide the corrections. The game line is close to the present markings there. Trees obscure some of Sand Hill and State. These are visual observations from [MassGIS spring 2025 aerials](https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery). The next work is to review the full lengths against independent references before changing the affected lanes, sidewalks, crossings or signs.

Run `python3 scripts/road-baseline.py` after building, then `node scripts/review-roads.mjs` for the overview and the same command with an argument of 1 through 4 for the individual sheets. The comparison script checks the signed player's route file digest against the screening report. These commands write review artifacts only.

## Chestnut Street

[Before and after](Amherst-Views.html#chestnut-bend) · [Crossing replay](Amherst-Roads.html#high) · [Readback](output/edge2-street/street.json) · [Map checks](output/chestnut-study/map-final.txt) · [Credits](CREDITS.md#chestnut-street)

The native street runs 842.805 m from East Pleasant through the school entrance to the High Street way. Its 24 source positions include 15 lateral edits. The road compiler carries the edits into Cottage Street, Eames Place and the two connected driveway records. It inserts 34 degree-two vertices on a cubic Hermite curve through the bend. They introduce no junctions. The largest direction change between adjacent chords through the bend fell from 13.67° to 4.10°. The original OpenStreetMap extract and browser edition remain intact.

The [survey](scripts/chestnut-survey.mjs) samples the 2025 MassGIS image through a 36 m strip along the original centerline. The [fit](scripts/register-chestnut.py) looks for a narrow, bright, yellow peak in a limited window near the center of the 2009 pavement. A robust least-squares fit uses 457 one-meter stations. Every fifth station stays out of the fit, including its one-meter image window. There were 114 usable withheld stations. The [packet check](scripts/check-chestnut.mjs) projects those observations onto the old and new polylines. Median separation fell from 0.800 to 0.077 m and the 95th percentile fell from 3.127 to 0.249 m. The largest remaining gap was 0.951 m. These numbers describe image agreement. They do not establish ground accuracy beyond the imagery, describe occluded locations or validate the rest of the map.

Pavement section 59 ends near the curve. Section 683 begins there under High Street, while the OSM way changes name farther south. Using both town records on this way removes an 8.6 m fallback. The measured width transitions from 22 to 23 ft. Both lanes use the same grade field as the rendered surfaces. At 615 samples spaced one 2.73 m wheelbase apart, absolute changes in longitudinal grade at the 95th percentile were 1.798 percentage points on raw terrain and 0.363 on the baked surface. This measures the road, independently of manual handling or suspension.

### Street scene

The [street compiler](scripts/chestnut-fronts.mjs) uses plow records 157 and 161 through 164 for the walk and the 2009 driveway inventory for curb cuts. The walk runs along the south side and switches to the north at the crossing. The game estimates a width of 1.46 m and adjusts the verge for clearance. All 352 sampled stations outside the junction buffers found walk geometry on the expected side. These probes check surface presence, with separate tests for school landing geometry. All 38 driveway aprons were present. Twenty pole colliders cleared the walking strip and driveways. The wire spans and adjusted post offsets are illustrative. Eleven parked cars use the new driveway surfaces. The [residential details](scripts/chestnut-homes.mjs) add sash lights, blinds, door hardware, downspouts and porch stairs to suitable houses. The structures still use the modular kit.

The [paint compiler](scripts/roads.mjs) uses the transverse bars visible at East Pleasant and both Cottage approaches to infer three game stops. It preserves the four existing school stops and the ladder crossings. The northern bar spans the entrance flare. The seven bars are checked in paint.bin. The game does not certify sign locations, current traffic rules, or the completeness of paint.

### Repeat the measurements

The two JSON inputs needed by the bake are included. To reproduce them, first run `node scripts/chestnut-survey.mjs` then `python3 scripts/register-chestnut.py` with NumPy, Shapely 2, pyproj and pyogrio. Run the commands from the project root. The scripts cache the source tiles and check the historic package digest. A repeat on the same cached inputs produced identical JSON files. Follow the standard `npm run bake:unity` and `scripts/unity.sh build` sequence for a clean rebuild.

Use `scripts/verify-window.sh street-test -chestnutDrive` and `scripts/verify-window.sh middle-test -middleDrive` with fresh output names. For each folder, run `node scripts/check-chestnut.mjs street-test --player`, substituting the actual name. Run `node scripts/road-reference.mjs --schoolway`, `node scripts/cherry-overlay.mjs --schoolway` and `node scripts/chestnut-replay.mjs street-test` to regenerate the six local reference overlays and the eastbound replay. Time on each excerpt starts as the car enters the image. Camera stills were captured separately, including [showers](output/edge2-yards/rain.png) and [fog](output/edge2-yards/fog.png). The 20 comparison pairs omit the hill camera that moved to avoid a new pole.

### Road margin and geometry review

The game camera revealed a green strip at the curb near the middle school. The original car checks stayed on asphalt even though an older lawn mask covered up to 64 cm of the realigned road. The [verge code](scripts/chestnut-corners.mjs) now follows the registered line and interpolated road widths. In the [same driving view](output/edge2-regression/chestnut.png) the strip is gone. The earlier player failed at 18 positions. All 22,609 distinct half-meter texture centers at least 4 cm inside Chestnut passed after rebuilding.

The additional [map-wide check](scripts/check-pavement-edges.mjs) uses a half-diagonal inset of 35.4 cm. The [player readback](output/chestnut-study/pavement-edges.json) covers 41,012,780 segment samples on 5,506 ways. Segments can overlap. Twelve samples had mixed shoulder colors, and three more were outside the packaged tiles. The two [school lawns](output/chestnut-study/school-edges.png) extend into generic road widths. Their closest flagged samples were 3.64 m and 2.30 m from the route center. Both exceptions require the point to fall inside the respective planted area and outside the central corridor. The script caught eight unexpected grass samples in the earlier Chestnut build and zero in the new one. The two checks have different insets.

Run `node scripts/check-pavement-edges.mjs Amherst.app/Contents/Resources/Data/StreamingAssets/Amherst > output/chestnut-study/pavement-edges.json` from the root, then `node scripts/school-edges.mjs` for the marked school aerials. The script reads the matching Unity road profiles. The [full set of checks](output/chestnut-study/map-final.txt) also inspects schools, crossings, grades, houses, the pond, traffic signals and map continuity.

The [new historical screen](output/chestnut-study/road-baseline.json) kept 4,291 samples on 14 streets. There are 21 runs that warrant review, including six on Pine and three on State. See [sheet one](output/chestnut-study/aerial-review-1.jpg), [two](output/chestnut-study/aerial-review-2.jpg), [three](output/chestnut-study/aerial-review-3.jpg) and [four](output/chestnut-study/aerial-review-4.jpg). The 171 m discrepancy near the school cleared. Among the 25 withheld observations in that original interval, median separation from the 2025 paint went from 2.886 m to 0.061 m. Two shorter sections on Chestnut still differ from the 2009 midpoint. The 2025 stripe observations around those sections agree more closely with the new road, with median gaps of 0.037 m and 0.107 m. The [largest remaining stripe discrepancy](output/chestnut-study/street.json) is 0.951 m at original station 180 near Cottage. Positions at turns, junctions and occluded stretches remain uncertain.

For a repeat, use `python3 scripts/road-baseline.py --schoolway` and run `node scripts/review-roads.mjs --schoolway 1` with page numbers 1 through 4. The earlier comparison files remain under output/alignment-study.

### Mac player verification

The [982 m eastbound ride](output/edge2-street/timings.txt) recorded 6,477 update intervals, all focused, averaging 66.8 fps. Four took over 33.33 ms and the slowest took 34.17 ms. The [vehicle trace](output/edge2-street/street-drive.json) covered all eight checkpoints, reached zero speed at the school stop and cleared poles by at least 1.42 m. Every one of the 21,532 car-corner samples on this street was on the paved ground layer. The player ran in a 1920 × 1080 window on Apple M1 Pro with Metal, HDRP, HUD and vertical sync. These are measured update intervals. The GPU counter reported no usable times.

The [separate regression](output/edge2-regression/run.txt) covered 16 stops, signal phases, driving, the pond walk, a postcard, car re-entry and five chapters. The [manual lighting check](output/edge2-light/pulses.txt) sampled 400 m of driving. It found no isolated brightness changes above 2.5 levels on the 0–255 scale in the monitored averages. Local shimmer, weather transitions and other parts of town can still differ.

The [school ride](output/edge2-middle/profile.png) started on Cherry Lane and stopped at the Regional Middle School canopy. The [3,684 m test](output/edge2-middle/timings.txt) averaged 66.6 fps across 22,191 focused updates. Twenty-seven exceeded 33.33 ms, the slowest taking 68.28 ms. The slowest 30 consecutive updates ran at 42.6 updates per second. This measurement included concurrent map tests and local browser checks. The timings do not establish the cause of the two long frames. Across the entire route, [95th percentile grade changes](output/edge2-middle/grade.json) over one wheelbase measured 1.799 points on the raw elevation field and 0.540 points in the game. All [7,344 car-corner samples on Chestnut](output/edge2-middle/street-drive.json) stayed on asphalt. The [manifest](output/edge2-middle/build.sha256) covers all 125 files in the signed application.

## Pine Street and the roads to South Beach

[Follow three recorded drives](Amherst-Pond.html) or [compare Pine Hollow](Amherst-Views.html#pine-road-hollow). On the pond trip, the first frame lets you look back at the house or stand on the porch. The last lets you walk to the water. The images come from the Mac player. The graph below them shows graded road height with the terrain importer’s 95 m origin restored. The street comparison starts with the first curve correction already present.

### Road alignment and grade

Eight sections total 3,614.26 m. [The native graph](scripts/map-native.mjs) keeps the source intersections, moves attached roads and crossing tags with each edited vertex, and adds 460 intermediate points. There are 5,506 driveable ways and 56,664 connected nodes in the player check. The original OSM data and browser prototype remain separate. The town is still a reconstruction. In particular, topological consistency with the supplied graph cannot identify streets omitted by that graph.

[The registration script](scripts/register-pine.py) uses 1,906 observations in its fit, with normal offsets, a curvature penalty and anchored intersections. Where two streets meet on a bend, local cubic curves set the approach direction. [The measurements](output/pine-study/pine.json) include 484 further station samples excluded from the fit but examined during calibration. Aerial resolution, image registration, faded paint, canopy, vehicles and the age of the pavement inventory limit what they prove.

| Reference | Samples | Median gap before and after | 95th percentile before and after | Largest remaining gap |
| --- | ---: | ---: | ---: | ---: |
| 2025 center paint or paired edge lines | 280 | 0.538 to 0.039 m | 1.885 to 0.303 m | 1.465 m |
| 2009 pavement midpoints | 204 | 0.620 to 0.040 m | 2.348 to 0.530 m | 1.145 m |

The 2009 result includes five comparisons on northern State where the more recent painted return was preferred. The older midline differs by up to about 1 m on that return. The largest aerial residual on Pine is near a vehicle. [The wider historical screen](output/pine-study/road-baseline.json) kept 4,298 samples across 14 street names and flagged 19 runs for review. The centerline follows visible paint in several Pine Street panels. Other flags, including North Pleasant and the wooded part of State, remain open. See [sheet 1](output/pine-study/aerial-review-1.jpg), [sheet 2](output/pine-study/aerial-review-2.jpg), [sheet 3](output/pine-study/aerial-review-3.jpg) and [sheet 4](output/pine-study/aerial-review-4.jpg).

On Sand Hill the largest change in direction at a single vertex fell from 28.58° to 4.94°. On State between Pine and Mill it fell from 28.47° to 8.18°. Vertex spacing affects this measure. [The grade test](scripts/road-samples.mjs) samples both lanes every 2.73 m, one wheelbase apart. The 95th percentile change in slope on Sand Hill fell from 5.30 percentage points on ungraded terrain to 0.55 on the baked surface. On the State approach it fell from 9.32 to 0.33. This evaluates the road surface separately from suspension and steering.

### What the driver sees

[Corner surfaces](scripts/pine-corners.mjs) round eight junctions into the half-meter ground raster. [Road paint](scripts/roads.mjs) includes the ladder crossings by Pine Hollow, State and Bridge, the hatched center taper, the painted northern State bend and additional street-name blades. Paint observations guide placement. The signs, three new game stop controls and exact setbacks include interpretation. A visible bar alone does not establish the applicable traffic regulations.

[The frontage generator](scripts/pine-fronts.mjs) places 83 driveway entrances, 73 utility poles, 62 wire spans, 43 wall sections, 36 mailboxes and 14 parked vehicles. The walls and entrances use historic alignments. House detailing, individual stones, parked vehicles and the harvest season are artistic choices. The [terrain shader](Unity/Assets/Resources/GroundMix.shader) shades mapped farm land with soil and cut rows. Pine has additional three-dimensional grasses and stubble. The walk switches sides using town plow records. [The packed mesh checks](scripts/check-pine.mjs) found all 83 driveway starts and no overlap at the tested pole footprints or points on the crossing rails and stop bars. These samples cannot establish continuous accessibility or clearance everywhere.

### Checks on the installed player

The first [map run](output/pine-study/map.txt) caught a 2 mm discrepancy at the new driveway surfaces. The generator now uses the same 26 mm terrain offset as the hillside driveways. The [complete rerun](output/pine-study/verified-map.txt), [packaged geometry readback](output/pine-study/measurements.txt), [file manifest](output/pine-mac/build.sha256) and deep code signature verification passed. [The pavement check](output/pine-study/pavement-edges.json) reports 41,012,887 segment samples using a 35.4 cm inset, three beyond the southern raster boundary, mixed shoulder pixels and the known school exceptions. No unexpected gaps were detected by this test.

| Route | Recorded path | Positions | Intermediate camera checks |
| --- | ---: | ---: | ---: |
| [Cherry Lane to South Beach](output/pine-mac-pond/run.txt) | 2,681.66 m | 14,957 | 17 |
| [West along Pine Street](output/pine-mac-west/run.txt) | 1,664.58 m | 7,301 | 9 |
| [Pine to Mill via State](output/pine-mac-state/run.txt) | 785.93 m | 4,572 | 5 |

[The track check](output/pine-study/trips.json) read the recorded car center and two points 78 cm either side at each update, against the actual compressed asphalt raster. All 80,490 samples landed on pavement and all three cars came to rest. The samples do not represent four individual tire contacts. The distances include overlapping segments. [The broader regression](output/pine-mac-regression/run.txt) passed 16 destinations, controls, the pond walk, postcard, car re-entry and all five current chapters. It accelerates the long middle portion of its drive. The three camera trips use ordinary guided movement.

[The separate lighting test](output/pine-mac-light/pulses.txt) used simulated throttle and steering with an offscreen 960 × 540 target. Across 400 m, the largest one-frame rise or dip in the four sampled brightness averages was 0.91 out of 255. None exceeded 2.5. This does not rule out local shimmer or problems elsewhere.

This build ran on M1 Pro Metal with HDRP. The three camera trips used 1920 × 1080 render targets. The Mac was screen locked during the tests. The normal window could not advance its display link, so only explicitly flagged offscreen test runs disabled display synchronization. The shipped game’s synchronization is unchanged. Diagnostic PNG readbacks and unsynchronized timing make these runs unsuitable for a sustained frame rate claim. The acceptance target remains native 1920 × 1080 at 30 fps or better in the visible game window.

### Reproduction

Use Node 22 and the existing Python GIS environment with numpy, shapely, pyproj and pyogrio. To re-extract the observations, run `node scripts/pine-survey.mjs` followed by `python3 scripts/register-pine.py`. The generated JSON is present, so normal builds can skip those steps. Run `npm run bake:unity`, then `scripts/unity.sh build` for a fresh Mac build. For the installed build use `npm run check:map`, `node scripts/check-pine.mjs --player`, and `scripts/verify-pine.sh` for fresh captures in a timestamped folder. The current gallery data come from `node scripts/pine-drive.mjs`. Use `python3 scripts/road-baseline.py --pine` and `node scripts/review-roads.mjs --pine 1` through page 4 to repeat the historical comparison.

For a visible-window benchmark on an awake Mac, use `scripts/verify-window.sh` for the original ride, or pass an unused result name and `-pineDrive` or `-stateDrive`. Check focus and the distribution of frame times as well as average fps. Earlier timings elsewhere in this document reflect the builds identified in those reports.

## Houses and rail crossings

The [comparison viewer](Amherst-Views.html#gables-school-98) adds 13 pairs around the schools, 15 in North Amherst and 12 along the railroad. Both images in each pair use the same inspection camera. The new photos are captures from the Mac player. Street height, width and topology stayed fixed for this work.

### What the records tell us

The [MassGIS outlines](https://www.mass.gov/info-details/massgis-data-building-structures-2-d) set the plan of each house. The 134 selected footprints refer to 2011 imagery. [USGS lidar](https://registry.opendata.aws/usgs-lidar/) provides a separate 2015 observation of the roof. The [Chestnut Street sheet](output/gable-study/house98.png) and [Henry Street sheet](output/gable-study/house130.png) compare those reconstructions to newer [MassGIS aerials](https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery). No overhead photos are used as textures. Door locations, siding, windows, gardens and the 12 garage openings are art decisions. A historical roof outline alone cannot recover an individual facade.

The [match report](output/gable-study/matches.json) leaves 104 candidate sites with their previous models. Of those, 83 had too little support for a main roof plane, 11 failed a check on reserved points, eight lacked an outline match and two had irregular footprints. Among the 83, 12 sites on Henry or Bridge were outside the selected lidar windows. The pipeline excludes the earlier custom houses before fitting. It divides the remaining 134 accepted houses into 325 rectangular sections. For 41 secondary sections the generator estimates the roof from its neighbors. The same house plans drive the close and distant meshes, map, collision and front approach.

The [installed mesh check](output/gable-study/player.json) found the following.

* Median intersection over union with the selected state outlines changed from 85.09% to 99.87%. This measures how well the simplified plans retain the source polygons. They were fit to those same polygons. One outline on Pine, 115298_907153, lost some overlap when a wing was simplified.
* Each site reserved roughly one in five eligible lidar returns before fitting. At the 12,740 retained main-roof points, comparing the actual triangles with each site's returns gave a median of site median absolute errors of 12.6 cm. The 95th percentile of site medians was 32.1 cm. Those points were also used for acceptance, so the result describes the selected main roofs. It excludes wings, dormers, facade detail and current conditions.
* The [2009 Amherst basemap](https://amherstma.maps.arcgis.com/home/item.html?id=8ac63f8b93674729b2c7c0a3bb53ac39) contributed 364 clipped driveway, walk and pad shapes. The renderer connects them to the street and steps with 67 estimated pieces. The detailed lots have about 1.61 km of fences, walls and hedges. The yard pass keeps tree trunks off the paths. See [source credits](CREDITS.md#houses-and-rail-crossings-from-pulpit-hill-to-college-street).

### Railroad and the street surface

The town's rail and bridge layers supply a 6.50 km main line and two sidings. The [FRA crossing inventory](https://railroads.dot.gov/rail-network-development/maps-and-data/maps-geographic-information-system/maps-geographic) informs the equipment types. The [nine-site contact sheet](output/gable-study/crossings.png) shows the road alignments relative to spring 2025 aerials. Seven street crossings have 14 signal posts. Pulpit Hill has raised arms. All are static. There are no active rail signals or moving trains. The 11 RXR warnings and 33 bars are visual estimates. Markings, equipment positions and clearances have no real-world regulatory or navigation use.

The rails meet the surface visually without adding raised wheel colliders. [The installed rail check](output/gable-study/rail-player.json) verifies the packed vertices, colors, collision shapes and paint. It checks 147 spots across the crossing panels. A second test samples the two lane envelopes at intervals up to 12.5 cm within 20 m of each crossing, clipped to that road segment and up to 3.65 m on each side of the center. Across 158,988 probes, the closest rail collision box was 1.075 m away. Upward rays hit the overhead meshes at 5,871 locations. The minimum game clearances were 6.171 m on State and 4.781 m on College, which has two spans. The report's separate center estimates use the nominal deck depth. The envelope result uses the first triangle above the graded ground. Along the two lane centers the biggest change between adjacent wheelbase-length grades was 0.974 percentage points on North Whitney. These are samples, not a continuous collision or suspension test.

### Driving the signed build

The [general run](output/gable-regression/run.txt) checked the 16 stops, garage, wheel contact, traffic lights, speed controls, beach walk, postcard, return to the car and all five chapters. The [400 m brightness check](output/gable-light/pulses.txt) found no single-frame peak over 2.5 on a scale of 255 in the sampled car, sky, road or whole-frame means. This test uses 960 × 540 and could miss a local glint or a problem elsewhere.

| Route | Travel | Gates | Updates | Mean fps | Wall p95 | Wall p99 | Over 33.33 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Cherry Lane to South Beach](output/gable-beach/departure-timing.txt) | 2,681.63 m | 17 | 14,756 | 61.5 | 21.48 ms | 28.24 ms | 1 |
| [West on Pine Street](output/gable-final/departure-timing.txt) | 1,664.59 m | 9 | 7,342 | 66.8 | 18.22 ms | 20.01 ms | 2 |

The measurements used the M1 Pro, Unity HDRP and Metal, with a 1920 × 1080 offscreen camera, HUD off and v-sync off. Both totals include the first update spanning the departure screenshot and navigation setup. Those intervals were 209.68 and 172.87 ms respectively. Pine had one further 40.61 ms update. Both drives ended at zero speed. The [route check](output/gable-beach/corridor.json) projects the center and all four rim positions from the recorded pose into the installed half-metre pavement mask. All 110,490 samples were on asphalt. This is a guided path check. Manual handling has not changed.

The Mac display was locked during this earlier test. The later [Henry Street runs](#henry-street-and-the-residential-districts) used a native window, HUD and display sync. The [launch console reference](https://www.gtaboom.com/direct-screenshot-comparison-ps3-versus-xbox-360-b3f2) is the original PS3 edition. The comparison of the streets and house fronts against the PS3 images is qualitative. The visible gaps include repeated window treatments, sparse roadside furniture, limited pedestrian activity and less variety in the middle distance. The game still uses generic buildings beyond the measured streets.

### Reproducing the measurements

The checked-in source JSON is enough for a map bake. To regenerate the surveys, start from the existing native map data, the town archive from register-pine.py and the GIS environment with NumPy, Shapely 2.1, laspy, lazrs, pyproj and pyogrio. The EPT blocks for both additional areas are listed in [pineyards](src/pineyards-tiles.json) and [schoolyards](src/schoolyards-tiles.json). The raw point arrays can be regenerated from those blocks. Rebuild older arrays first if absent.

```sh
python3 scripts/gable-records.py
for area in avenues schoolstreets orchard woodland pineyards schoolyards
do
  python3 scripts/roof-points.py "$area"
done
python3 scripts/gable-survey.py
node scripts/gable-context.mjs
python3 scripts/gable-yards.py
python3 scripts/rail-source.py
npm run bake:unity
npm run check:map
scripts/unity.sh build
node scripts/check-gables.mjs --player --lidar
node scripts/check-rail.mjs --player
```

Use unused output names for each capture. The two continuous runs skip intermediate image readbacks. The normal window test needs an unlocked Mac.

```sh
scripts/verify-corridor.sh survey-west pine
scripts/verify-corridor.sh survey-beach pond
node scripts/check-corridor.mjs survey-west survey-beach
scripts/verify-corridor.sh survey-houses gable
scripts/verify-corridor.sh survey-rail rail
scripts/verify-window.sh survey-window -pineDrive
```

### Henry Street and the residential districts

The [Mac comparison](Amherst-Views.html#cushman-henry-roadbend) opens at a bend on Henry Street. A deep porch on a scaled rectangular house projected 1.95 m over the modeled street edge. For MassGIS record 117115_907593, the [2025 aerial](output/cushman-study/roadbend.png) shows a smaller frontage. Two ridges and the lower wings fit the survey. The replacement keeps the building anchor and the street in place. The first two comparisons at this bend use the intermediate player with the old house. The other 30 use the player before this district was added.

The [district import](scripts/gable-survey.py) considered 1,103 candidate sites. It kept the existing model where the match, roof returns, building type or geometry failed review. The [first review](output/cushman-study/matches.json) excluded 365 candidates. A second [check on the generated mesh](output/cushman-study/grade-review.json) rejected 23 more. The 715 additions span 96 named streets, with 1,941 roof and wall sections. Of these houses, 99 have two separately checked primary panels. On 14 Henry Street sites, 13 on Bridge, 12 on Wildwood Lane, 27 on Harlow Drive and 13 on Strong Street, the same test applies as on the rest of the district. The input names come from the nearest matched street. They are not a parcel address lookup.

The [lidar import](scripts/lot-scan.py) processed 405 blocks and retained 8,607,645 unclassified last returns near candidate buildings. The fitter reserves about one return in five. Each primary panel needs at least 12 reserved returns with a median absolute error no higher than 0.4 m. The [installed mesh report](output/cushman-study/player.json) covers these houses and the previous 134. Across the 715 new houses, 70,722 retained comparison points give a median of the site medians of 0.1149 m. The median footprint intersection over union against the source outline moved from 0.8332 to 0.9986. These figures measure consistency with the selected sources. The same outlines and residuals informed acceptance. They cannot establish the accuracy of a painted facade or a present-day address. See [source dates and licenses](CREDITS.md).

The two batches now share 1,962 historical surface patches and 408 inferred connectors. The [street fixture readback](output/cushman-study/fixtures-player.json) checks 304 fixed objects and their collision shapes across 140 cells. The build preserves 46 light standards, 161 poles and 97 poles with lamps at their historical positions. The 122 short wire spans follow neighboring points on the same side of a street. They are inferred. The minimum pole-center distance from the modeled road edge is 1.125 m.

For the remaining standard houses, the renderer can use slots 50 through 63, which share the materials of slots 24 through 37. The [entrance test](scripts/check-porches.mjs) checks the front landing and cover against road widths, using the installed mesh extents. In the 21 by 32 tile review area it examined 939 generic houses. The 22 short entries clear the non-service lanes. The [12 flags in that build](output/cushman-study/porches-player.json) are within 30 cm of service-lane boundaries, including overlaps. This test excludes roof eaves, side walls and named landmarks. The subsequent Pine Street pass below addresses these service-lane flags.

#### Repeating the district work

For a normal build use the checked-in JSON files and the existing bake and Mac build commands. To refit the neighborhood, start with the original survey and street data, the earlier 134 sites, and local copies of the credited source layers. The roof environment uses NumPy, Shapely, pyproj, laspy and lazrs. The yard environment uses the town land base reader in `scripts/amherst_2009.py`. Refreshes can change source data. Compare the block hashes, counts and excluded sites before replacing any approved geometry.

```sh
.cache/roof-scan/venv/bin/python scripts/gable-survey.py --sites
.cache/roof-scan/venv/bin/python scripts/lot-scan.py
.cache/roof-scan/venv/bin/python scripts/gable-survey.py --district
node scripts/admit-houses.mjs
node scripts/gable-context.mjs
.cache/alignment/tools/bin/python scripts/gable-yards.py
.cache/alignment/tools/bin/python scripts/cushman-infra.py
npm run bake:unity
scripts/unity.sh build
codesign --verify --deep --strict Amherst.app
node scripts/check-gables.mjs --player --lidar
node scripts/check-cushman.mjs --player
node scripts/check-porches.mjs --player
node scripts/check-rail.mjs --player
```

Use a new directory name for each capture. The two timing modes collect every update without intermediate screenshots. Film capture uses a separate run with a fixed simulation step of 1/30 second. It uses a FIFO to feed the actual player camera to a local FFmpeg encoder. The movie is silent and has no HUD. It does not measure game speed.

```sh
node scripts/cushman-views.mjs
node scripts/gable-plates.mjs --district
scripts/verify-corridor.sh next-houses cushman
scripts/verify-corridor.sh next-offscreen henry
node scripts/check-corridor.mjs --henry next-offscreen
scripts/verify-window.sh next-window -henryDrive
node scripts/check-corridor.mjs --henry next-window
python3 scripts/film-drive.py next-film henry
.cache/roof-scan/venv/bin/python scripts/check-exposure.py output/next-film/henry.mp4
```

#### Signed Mac player tests

[Coverage map](output/cushman-study/coverage.html) · [Signed file manifest](output/cushman-study/build.sha256) · [Map tests](output/cushman-study/map-complete.txt) · [Drive recording](output/cushman-film/henry.mp4)

Two clear-day drives used the native 1920 × 1080 Metal window on the M1 Pro, with the chase camera, HUD, display sync and focus maintained. Both passed all ten gates from Henry Street to Bridge Street. The 30 fps target gives each frame 33.33 ms. The observed wall clock includes a departure screenshot and route setup in the first sample. The entire game has not been profiled under these conditions.

| Run | Frames | Average fps | 99th percentile interval | Over 33.33 ms | Departure | Largest later interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [First](output/cushman-window/timings.txt) | 6,824 | 68.8 | 25.86 ms | 5 | 305.19 ms | 126.49 ms |
| [Repeat](output/cushman-repeat/timings.txt) | 6,772 | 68.3 | 25.76 ms | 1 | 302.44 ms | 33.3 ms |

The 126.49 ms interval occurred at 227 m in the [first run](output/cushman-window/corridor.json). A large present interval appears in a nearby sample. The timing data does not isolate a cause. The [repeat](output/cushman-repeat/corridor.json) had no interval above the target after setup. Neither run had a center or wheel-position sample outside the 50 cm asphalt mask, out of 67,980 total checks. The probes follow a guided pose and do not test grip or manual steering.

[Movie exposure](output/cushman-film/henry.exposure.json) covers 2,996 frames. No adjacent pair had at least 96 of 144 regions brightening or dimming together by eight or more luminance codes. The maximum share reversing within four frames was 7.6%. The [separate Cherry Lane throttle test](output/cushman-light/test.txt) used a 960 × 540 render target with 160 × 90 samples. The first 400 m included 1,936 frames. No single-frame pulse in the full image, car, road or sky averages exceeded 2.5 codes out of 255. These checks can miss small local flicker and display-specific problems.

The [automated playthrough](output/cushman-play/run.txt) checked garage and porch access, the pond walk, the postcard, the return to the car, traffic controls, journal progress and all 16 stops. It accelerates part of the trip and jumps between destinations. It supplies functional evidence only. The existing lighting presets were checked in the [Pine tour](output/cushman-skies/run.txt). Open [sunset](output/cushman-skies/sunset.png), [rain](output/cushman-skies/rain.png) or [fog](output/cushman-skies/fog.png) to see the actual renders.

Run `node scripts/cushman-map.mjs` to reproduce the coverage map from the installed route data, generated houses, comparison keys and first saved trip log. The highlighted houses show the new floor plans only. The numbered links and street names open the same 12 comparisons.

### Pine Street market and service lanes

The [previous build](output/entries-study/initial.json) flagged 12 out of 939 generic houses in a 21 by 32 tile area. Eleven entered the modeled service lanes. The other had 11 cm clearance. The updated player has [927 generic entries](output/entries-study/porches-player.json) there, with [a separate test of the 12 replacements](output/entries-study/player.json). Use the [comparison viewer](Amherst-Views.html#village-store) to examine both builds and the source sheets.

The [site plan](scripts/village-plan.py) pairs 11 town structures with OSM anchors. Each fitted axis follows the town polygon. The model breaks each into rectangular roof sections with independent ridge heights and pitches. The 2015 laser returns used in fitting also supply the residuals. These are in-sample vertical differences. They do not measure horizontal registration or present-day accuracy. The market has 507 returns on the front and 681 at the rear, with median absolute vertical differences of 0.040 m and 0.093 m. The upper dormer and trim are interpretive. One building at the northern loop has no matching 2009 structure or usable roof returns. Its outline and height are estimates. The service widths use visual evidence and available setbacks at the original nodes. The road graph and centerlines are unchanged.

[Village geometry](scripts/village.mjs) uses distinct market and maintenance buildings, plus ten houses using the residential detail kit. The market includes the front gable, cross wing, raised roof, west staircase, east terrace and forecourt. The timber stair and terrace are exterior scenery with collision bounds. The cellar, café interior and upstairs are inaccessible. The [storefront art](scripts/village-art.mjs) occupies reserved rows of the existing sign atlas. The far mesh preserves the wall and roof vertices. Props and applied trim appear in the streamed model only.

[The new check](scripts/check-village.mjs) locates the exact vertex and material bytes in the compressed world, verifies the replacement collision boxes, and probes the perimeter of those boxes, the parked sedan and lower mesh edges at 10 cm intervals or less. It samples edges with either endpoint within 2.4 m above the site datum, including buried parts. It compares to the nearest swept access or roadway width. At 637,659 samples the smallest modeled gap is 37 cm. It cannot establish real-world survey clearance, upper eave clearance, or whether every vehicle can negotiate each turn. [Pavement finishing](scripts/pavement-finish.mjs) classifies each 50 cm texel center inside the nine service profiles before adding the tire bands. The [whole-network test](output/entries-study/continuity.json) still reports isolated shoulder blends.

For a rebuild use the checked-in plan and the normal bake. To repeat the roof fit with the local GIS sources and the project Python environments, use the following commands. The verification commands use fresh output directories for each run.

```sh
.cache/roof-scan/venv/bin/python scripts/lot-scan.py --village
.cache/alignment/tools/bin/python scripts/village-plan.py
npm run bake:unity
scripts/unity.sh build
node scripts/check-village.mjs --player
node scripts/check-porches.mjs --player
node scripts/village-plates.mjs
scripts/verify-corridor.sh pine-shop village
scripts/verify-window.sh pine-arrival -marketDrive
node scripts/check-corridor.mjs --market pine-arrival
```

The [live Mac run](output/entries-window/run.txt) used the signed standalone player on the M1 Pro with Metal and display sync. It drove 1,411 m eastbound along Pine Street through 11 ordered gates with the HUD visible. [Frame timing](output/entries-window/timings.txt) includes every update from departure to stop. The mean was 71.9 fps, with a 25.58 ms 99th percentile. Five frames exceeded the 33.33 ms budget, the first at 289.73 ms. That sample immediately follows the test capture of the departure image. The test does not isolate the cause of the delay. [The center and wheel check](output/entries-window/corridor.json) projects wheel positions from the guided pose, without measuring tire forces.

The [movie](output/entries-film/market.mp4) is a separate fixed-step recording, 3,069 game frames at 30 fps without HUD or audio. The [brightness test](scripts/film-brightness.py) decodes and averages each frame into a 160 × 90 grid and measures single-frame changes of either sign relative to both neighbors. [No frame-wide pulse](output/entries-film/brightness.json) exceeded 2.5 levels out of 255. Both flags within the car rectangle coincide with passing white road paint at frames 1,513 and 2,891. This test cannot rule out localized flicker or changes at a different camera angle or time of day.

```sh
python3 scripts/film-drive.py pine-movie market
.cache/alignment/tools/bin/python scripts/film-brightness.py output/pine-movie/market.mp4
```

## East Pleasant Street and Triangle Street, December 14

The [alignment comparison](output/stripe-study/reference.jpg) shows an estimated plan against spring 2025 MassGIS imagery. See [sources and permissions](CREDITS.md#east-pleasant-street-at-triangle-street). The design drawing predates the current island. The [plan](scripts/triangle-plan.mjs) registers the aerial to OSM crossings on an 11 samples/m working grid and leaves the graph in metres. The same outline drives the asphalt mask, sidewalk returns, splitters, apron, and the raised center exclusion. The [paint](scripts/triangle-paint.mjs) and [street furniture](scripts/triangle-scene.mjs) use the local grid. Four entries and the bypass receive yield controls. The [two buildings](scripts/kendrick.mjs) are original exterior models based on published references. No Street View imagery or textures from the reference photographs are packaged in the models.

Run the following on a freshly baked Mac player with unused output directory names. Give the HUD test the foreground and keep other tests idle while it runs.

```sh
npm run check:map
scripts/verify-corridor.sh rotary-views triangle
node scripts/check-triangle.mjs rotary-views
node scripts/triangle-lines.mjs rotary-views
node scripts/triangle-reference.mjs
scripts/verify-window.sh rotary-hud -rotaryDrive
node scripts/check-corridor.mjs --rotary rotary-hud
node scripts/triangle-ride.mjs rotary-hud
python3 scripts/film-drive.py rotary-drive rotary
.cache/alignment/tools/bin/python scripts/film-brightness.py output/rotary-drive/rotary.mp4
```

The [signed application manifest](output/stripe-study/road.sha256) covers 125 files. All staged Amherst binary files compared byte for byte with the player. All 16 combinations of four entrances and four exits, including returns, produced 27,783 [guided poses](output/rotary-views/turns.csv). The car center and four wheel centers stayed on the pavement in 138,915 samples. The smallest sampled wheel center clearance to a modeled edge was 0.393 m. All 50 yellow segments passed the [0.12 m wheel center test](output/rotary-views/lines.json). These tests do not establish full body clearance, tire contact with physical curbs, right of way under arbitrary traffic, survey accuracy or legal certification of the markings.

The normal speed [southbound run](output/rotary-hud/trip.csv) covered 389.15 m. Its 3,111 frames yielded 15,555 pavement samples with zero misses, 0.722 m minimum wheel center clearance, 3.28% maximum sampled grade and 0.53% maximum sampled cross slope rounded up. The [finder](output/rotary-map/run.txt) routed 3,230 m from Cherry Lane to the north approach and 3,313 m to 57 East Pleasant.

### Frame pacing with the HUD at 1920 × 1080

The target is 33.33 ms per frame on the M1 Pro. Intervals use the monotonic clock across consecutive player updates. The first two tests included a synchronous PNG capture in the departure interval. The revised test captures while stopped and settles three frames before departure. Add `-captureAtStart` to reproduce the earlier measurement. The final capture took 267.61 ms at zero speed. The first driving interval was 16.83 ms. All measured driving intervals count, including hitches.

| Run | Average fps | Within budget | Wall p99 ms | Longest ms |
| --- | ---: | ---: | ---: | ---: |
| [Original measurement](output/stripe-window/timings.txt) | 78.7 | 99.94% | 25.28 | 275.63 |
| [Repeat](output/stripe-live/timings.txt) | 78.0 | 99.97% | 25.15 | 274.98 |
| [Separate capture](output/stripe-separated/timings.txt) | 77.9 | 99.91% | 25.43 | 128.12 |
| [Final paint](output/rotary-hud/timings.txt) | 73.9 | 99.77% | 26.66 | 176.85 |

Seven final intervals exceeded budget, including two above 66.67 ms. Streaming accounted for 21.93 ms in a 53.96 ms frame, but only 0.07 ms and 0.02 ms in the longest two. Their cause remains unresolved. This section measures one route, not townwide performance.

The [separate silent replay](output/rotary-drive/rotary.mp4) is 1,287 fixed-step simulation frames at 30 fps. The [brightness check](output/rotary-drive/brightness.json) detected no one-frame impulses above 2.5 gray levels averaged over the frame, upper band, car or road windows. Small localized flicker and other routes require separate checks.

## Route 116 and the Hadley bridges, December 14

[Watch from the chase camera](output/overpass-film/hadley.mp4) · [Compare the crossings](Amherst-Views.html#bridge-oblique) · [Inspect the height profiles](output/gradecurve/crossings.jpg) · [Inventory and attribution](CREDITS.md)

The old surface followed the terrain at highway crossings. At North Hadley Road that put the middle of the road 5.7 m below the new deck. Raising the terrain alone would have raised Route 116 too. The native player now treats the approaches, upper deck and road beneath it separately. The horizontal map coordinates and network connections stay in place.

### From the bridge inventory to the game

1. The [inventory lookup](scripts/bridge-inventory.py) pairs 27 OSM ways with 2025 federal records. A [local subset](src/road-bridges.json) keeps the ordinary build offline. Length, deck width, roadway width and number of spans constrain the model. Pier shapes, girder layout, rails, cross sections and elevations are reconstructions. Neither the USGS terrain nor an aerial photograph gives the true road profile on top of a bridge.
2. The [bridge layout](scripts/bridge-plan.mjs) resolves each crossing against all roads beneath it, including separate directions of a divided highway. It uses approach heights and the lower roads to estimate a deck plane. Curves tie it back to the terrain. The [bake](scripts/bake-bridges.mjs) writes 22,321 terrain vertex overrides and the deck metadata to overpasses.bin. The original survey stays intact. The [mesh generator](scripts/bridge-model.mjs) writes 164,860 triangles to independently compressed sections in girders.bin, 1,238,274 bytes in total.
3. [Route 116](scripts/hadley-merge.mjs) has two entrance tapers, with three and four white chevrons respectively. The striped islands and skip lines follow the 2025 aerial. Approximate paint dimensions and weathering still need a street-level check. The two ramp shapes are specific to this interchange.
4. [Overpasses.cs](Unity/Assets/Amherst/Overpasses.cs) prepares the mesh with the owning tile, masks the duplicate asphalt on the ground and keeps the lower carriageway. A separate collider carries the car. The game tracks which surface the player, traffic, camera and guided path are following. Crossing the bridge on foot and leaving the car use the same surface selection. Free map pins project to the closest street segment. Picking only the nearest junction could send an arrival along the wrong ramp.

### What changed on the road

| Crossing | Inventory deck length × width | Prior maximum grade in the test | Current maximum grade |
| --- | --- | --- | --- |
| North Hadley Road | 65.3 × 14.9 m | 26.48% | 1.70% |
| Rocky Hill Road | 65.2 × 12.4 m | 26.65% | 4.05% |

The [27 profile checks](output/gradecurve/profiles.json) test the packaged roadway meshes and terrain together. The grades above describe the sampled game approaches and decks. They are estimates for driving in the game. They do not establish actual highway grades or clearances.

The [previous](output/gradecurve/before.txt) and [current](output/gradecurve/installed.txt) surface checks use the same 944,162 comparisons, sampled every 2.73 m along the centerline at offsets of ±1.36 m. The number of pitch changes above three percentage points fell from 551 to 268 across the network, and from 357 to 66 on through roads and residential streets. The eight named home, school and pond roads stayed at zero over 11,092 comparisons. The [remaining locations](output/gradecurve/installed.geojson) include a 17.46-point change on Military Road. These are sample counts. A single bend can trigger several samples. Inspect the chord-based measure too, especially on tight curves.

### Native release checks

The [first bridge build](output/gradecurve/signed.sha256) supplied the gallery, movie and initial timing tests. The [updated Mac player](output/gradecurve/clocked.sha256) adds a live simulation clock check with the same map and art. Its packaged binary map files matched the staged files byte for byte. All 37 map checks passed. The [physics check](output/overpass-contact/run.txt) cast 14,990 rays against the upper surfaces and 2,386 against the lower roads. Maximum disagreement with the model was 0.877 mm. Four drives over the two featured bridges kept all wheels in contact in 1,792 physics steps. Three guided paths exercised both layers. Testing each remaining crossing from behind the wheel is still outstanding.

The [street finder](output/overpass-map/run.txt) routed from Cherry Lane to North Hadley bridge, Rocky Hill bridge and Route 116 underpass. The [general run](output/overpass-play/run.txt) covered the 16 stops, traffic lights, walking by the pond, collecting a postcard, returning to the car and chapter progression.

The 1,286-frame, 1920 × 1080 silent film joins two fixed-step runs. The [upper road](output/overpass-film/brightness.json) and [lower road](output/underpass-film/brightness.json) clips were tested separately. Neither showed a whole-frame one-frame brightness reversal greater than 2.5 levels out of 255. The upper part of the lower-road recording did cross the threshold ten times during frames 321–338. The camera passes successive beams in those frames. This test cannot rule out flicker elsewhere.

### Repeating the checks

Run these commands from the project root with the existing project dependencies and generated source map. The bake and build replace generated game data and the app. Use fresh output folder names for new runs. To refresh the optional source inventory, run the inventory script against the saved 2025 GeoJSON response. A later federal vintage will need review.

```sh
npm run bake:unity
npm run check:map
scripts/unity.sh build
codesign --verify --deep --strict Amherst.app
world=Amherst.app/Contents/Resources/Data/StreamingAssets/Amherst
mkdir -p output/gradecurve
node scripts/check-overpasses.mjs "$world" output/gradecurve/profiles.json output/gradecurve/heights.json
AMHERST_GRADE_REPORT=output/gradecurve/installed.geojson node scripts/check-ride.mjs "$world/grading.bin"
node scripts/bridge-reference.mjs
mkdir output/bridge-recheck
AMHERST_OUTPUT="$PWD/output/bridge-recheck" Amherst.app/Contents/MacOS/Amherst -amherstTest -offscreenTour -timingProbe -checkBridges -screen-width 320 -screen-height 180 -force-metal -screen-fullscreen 0 -logFile "$PWD/output/bridge-recheck/game.log"
scripts/verify-corridor.sh bridge-angles bridgeviews
scripts/verify-window.sh bridge-drive -bridgeDrive
python3 scripts/film-drive.py bridge-top bridge
python3 scripts/film-drive.py bridge-bottom tunnel
```

### Live movement on the Mac

The first two 320 m bridge runs with the HUD on in a 1920 × 1080 window averaged [81.6 fps](output/overpass-hud/timings.txt) and [80.6 fps](output/overpass-repeat/timings.txt). Their longest update intervals were 146 ms and 259 ms, at different points along the road. Neither coincided with a garbage collection. The simulation and tile streaming counters alone do not account for them.

On the [first full-length attempt](output/overpass-pond/partial.txt), the car covered 2,414 m of the indicated 2,681 m to Puffer’s Pond. The run failed the 360 s arrival check. All 18,494 updates were focused. Unity’s reported frame deltas added up to 245.3 seconds and capping those deltas at 66 ms left about 208.5 seconds of movement. The final speed was still 11.18 m/s. This run exposed a clock discrepancy distinct from a low frame rate. The underlying cause of the discrepancy is unknown.

[Homecoming.cs](Unity/Assets/Amherst/Homecoming.cs) now measures successive updates using the monotonic clock, including when a menu is open. Motion only advances in play. The existing maximum step of 66 ms still limits travel after a stall. Fixed-rate movie capture and offscreen tests keep their original simulation clock. [PlayCheck.cs](Unity/Assets/Amherst/PlayCheck.cs) records both clocks and the step actually sent to movement. The [report](scripts/drive-report.py) checks every normal, unpaused driving sample against the capped interval. A failed arrival remains a failure even when a partial report is available.

```sh
scripts/verify-window.sh pond-live -windowRide
scripts/verify-window.sh hadley-live -bridgeDrive
node scripts/check-neighborhood-views.mjs
```

The [updated pond run](output/clock-pond/timings.txt) reached State Street after 2,681.5 m in 244.2 s with the HUD on at 1920 × 1080. The 12,857 recorded updates averaged 52.7 fps. A total of 455 intervals exceeded 33.33 ms, including 34 above 66.67 ms. All movement steps matched the capped clock within 0.0001 ms. Movement accounted for 239.6 s. The 66 ms limit absorbed 4.6 s of accumulated stalls. The worst 1,137 ms interval was followed by a delayed frame timing sample showing 1,125 ms waiting to present. Two other long intervals had similar waits. This correlation alone does not establish the cause. The [bridge repeat](output/clock-hadley/timings.txt) averaged 81.6 fps over 320.6 m in 22.5 s. Two intervals exceeded 33.33 ms, with a maximum of 60.52 ms. Both stopped at the destination. Neither run establishes a sustained 30 fps minimum across the map.
