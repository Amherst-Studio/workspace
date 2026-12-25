# Downtown behind the shop fronts

You are on a Linux machine with this repository only. The game (Unity) is not here. You make models and a placement file; another machine puts them into the game.

The owner wants downtown Amherst to approach realism: back alleys, parking, sidewalks. Where only a loose map exists, **think the details up yourself** from how a New England college town works. Missing detail is not excused by missing references. The quality bar is a big PS3-era open-world game.

## Area
`town/map/downtown.npz` (read `town/map/MAP.md`). Work first inside x -620 to -120, y 1280 to 1830, the shop blocks, their back lots and the common. Do every block there before going further out.

## Make
1. **Read the blocks.** Sort the paved cells into parking lots, alleys, drives, service yards and plazas; find building backs, side walls, likely service doors, junctions and dead corners.
2. **Back alleys and service yards:** dumpsters and enclosures, grease bins, pallets and crates, stacked chairs, meters and conduit, AC units on brackets, exhaust ducts, metal back doors with steps, lights and signs, fire escapes, downspouts, utility poles with transformers and wires, bollards, chain-link and board fences, weeds, patched asphalt, drains, puddle hollows, faded paint.
3. **Parking:** bays, aisles that a car can really drive, arrows, accessible bays with signs, wheel stops, islands with trees, light poles, pay stations, snow-pile corners, entrances with curb cuts, and slots for parked cars.
4. **Sidewalks:** curb line, paving pattern and joints, brick bands, tree pits with grates, curb ramps with tactile plates at every crossing, manholes, drains, utility covers, patched slabs, meters, racks, planters, cafe corners, posters and stickers.

Give every place a reason: a restaurant's back has grease and crates, a bank's back is tidy. No two alleys alike. Vary by seed, never by copying a stamp.

## Forms
- Models: Python makers in `town/downtown/models/`, written with `town/geo/lib/mesh.py` the way `town/geo/kit/*.py` is (read `town/geo/kit/INDEX.md` and `town/geo/GEO.md`; reuse kit pieces that fit). Two levels of detail; most props under 600 triangles near and 60 far, the largest under 2,500. Real-world sizes. No brand names or logos except real shop names already in the records.
- The game already has: hydrant, mailbox, collection box, wheeled bins, crate, bench, litter bin, meter, bike rack, bollard, planter, news boxes, cabinet, cafe set, A-frame. Place these by name instead of modelling them again. Along the main street fronts the game places some itself: mark your front-of-shop items `front: true` so duplicates can be dropped.
- `out/downtown.json`: placements `[model, x, y, heading, height above ground, scale, seed, flags]`, and flat shapes (paint, patches, joints, ramps, curbs) as polygons or strips with a material name and height.
- `place.py` writes it from the map with a fixed seed.

## Done means
`check.py` runs in about a minute and fails on: anything inside a building or in a street lane, less than 1.5 m of clear walk on a sidewalk, a blocked door or drive, a parking bay a 4.8 x 1.9 m car cannot reach (test the turn), overlapping solid items, floating or buried items against the terrain, and more than 150,000 near triangles in any 100 m square. It also lists every paved area over 60 m2 and every building back over 6 m long that is still empty: aim for none.

Look at Blender pictures from eye height of at least ten different places, with simple masses or the finished models from `town/geo/out/landmarks` for the buildings, by day. Ask of each: would this pass for a photo of a real back lot, or does it look scattered by a program? Fix, then look again.

## Rules
- **Hand-made buildings are never replaced, covered or hidden.** For records whose `protected` field is set, attach nothing to the walls and stand nothing solid within 1 m of the walls or in front of the street side. Free-standing things behind them are fine.
- Do not make building models or change files outside `town/downtown`; other sessions do buildings. No downloads. No owner names, sale data or house numbers.
- Say what is surveyed, inferred and invented.
- Commit and push to your own branch as you go. Open one pull request against `main` at the end and do not merge it.
