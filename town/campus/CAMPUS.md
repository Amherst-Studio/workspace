# The ground of the UMass campus

You are on a Linux machine with this repository only. The game (Unity) is not here. You make models and a placement file; another machine puts them into the game.

More than forty campus buildings now match a laser scan. The ground between them does not: see `town/campus/now/*.jpg`, taken in the game. Walks are blobs of black asphalt with ragged edges, they merge into wide dark fields, lawns are large and empty, nothing has a curb, and buildings stand in the grass without beds, paving or steps up to them. Players now see that first. The quality bar is a big PS3-era open-world game. Where no reference exists, **think the details up yourself**; missing detail is not excused by missing references.

## Area
`town/map/umass-core.npz` (read `town/map/MAP.md`). Start with the core from the pond to the Isenberg School and its hub, then the residence halls of the Commonwealth Honors College, then outward. The map is older than two things: the Isenberg hub (`town/review/umass-south/extra-isenberg-hub-outline.json`) stands on ground the map still shows as paved, and records in `town/review/still-standing.json`, once it exists, may be gone.

## Make
1. **Clean walks.** Turn the walk and asphalt cells into real shapes: centre lines with widths (main walks 3 to 4.5 m, side walks 1.8 to 2.4 m, service drives 5 to 6 m), smooth curves, rounded junctions, straight clean edges. Choose a surface for each: scored concrete for main walks, asphalt for service drives and lots, brick or stone pavers for plazas and building entrances. Keep every connection people use, and lead a walk to every main door of the models in `town/geo/out/landmarks`. Say which old paved cells become lawn.
2. **Edges:** granite curbs on drives and lots, steel or concrete edging on beds, curb ramps with tactile plates at crossings, steps with handrails where the ground is steep, low walls that hold a slope, worn short cuts across lawn corners.
3. **Planting:** beds along foundations, hedges and shrubs at entrances, street trees in rows along main walks, groups of old trees on lawns, mulch rings, groundcover, young trees with stakes. Use the names of the trees and shrubs in `town/flora/out3/README.md` and give each a position, height and seed.
4. **Things people use:** lamp posts at a steady spacing along every walk, benches with a reason to be there, bins, bike racks near doors, blue-light emergency phones, bus shelters on the main road, notice boards, plain signs without logos, bollards at service drives, hydrants, drains and manholes, transformer boxes behind hedges, dumpster yards behind dining halls, picnic tables, a volleyball net or hammock where students would put one.

Give each part a character: the pond lawn, the science quad, the brick yards of the residence halls and the service side of the engineering buildings should not feel alike.

## Forms
- Use the same formats, model makers, helpers and checks as the downtown work, so that one loader serves both. It is on the branch `claude/dazzling-goodall-nzfp37` in `town/downtown` until it is merged into `main`: read `dt.py`, `build.py`, `check.py` and the models there first, import or copy what you need, and do not change it. Reuse its models by name; make new ones only for what is missing, in `town/campus/models/`.
- `town/campus/out/campus.json`: placements and flat shapes as in the downtown file, plus `walks` (clean polygons with surface, edge type and height), `lawn` (old paved polygons that become grass), `trees` and `shrubs` (`[name, x, y, heading, height, seed]`).
- Heights follow the terrain grid in the map. Shapes that cross a slope need enough points to follow it.

## Done means
A check that runs in about a minute and fails on: anything inside a building, a street lane or the pond; less than 1.8 m of clear walk; a main door without a walk; walks that end nowhere or have gaps; edges with kinks; solid items that overlap; items floating or buried against the terrain; trees closer than 3 m to a wall; more than 120,000 near triangles in any 100 m square without the trees. It lists every lawn over 1,500 m2 with nothing on it and every building side over 15 m with bare grass against it. A few open lawns are right, since students play on them: name those.

Look at Blender pictures from eye height at ten or more places, with the finished buildings around, by day. Ask of each whether it would pass for a photo of a campus or looks scattered by a program. Fix, then look again.

## Rules
- **Hand-made buildings are never replaced, covered or hidden.** For records whose `protected` field is set, attach nothing to the walls, stand nothing solid within 1 m of them, and keep the view of the front open.
- No building models and no changes outside `town/campus`. No downloads. No logos, owner names, sale data or house numbers.
- Say what is surveyed, inferred and invented.
- Commit and push to your own branch as you go, at least after each part of campus. Open one pull request against `main` at the end and do not merge it.
