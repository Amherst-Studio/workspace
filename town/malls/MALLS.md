# Clean edges downtown, then the malls on Route 9

You are on a Linux machine with this repository only. The game (Unity) is not here. You make models and a placement file; another machine puts them into the game. This builds on `town/downtown`, which is merged: same formats, helpers, models and checks. The quality bar is a big PS3-era open-world game. Where no reference exists, **think the details up yourself**; missing detail is not excused by missing references.

## Part 1: clean edges downtown
The alleys and yards look like real places. What gives the pictures away is the edge of things: walks and lawns follow the 0.5 m cells of the map, so they wobble (`town/downtown/review/town_lane.jpg`, `plaza.jpg`, `west_walk.jpg`), and slivers of grass lie between walk and wall or walk and curb where a town has paving.

Add to `out/downtown.json`:
- `walks`: polygons `[surface, edge type, height of the edge, [x, y, ...]]` for every walk, plaza, lot, alley and drive in the box. Straight runs are straight, corners have a real radius (curb corners 3 to 6 m, walk corners 0.5 to 1.5 m), widths are steady, and paving meets the wall or the curb. The same format is asked for in `town/campus/CAMPUS.md`.
- `lawn`: old paved slivers that become grass or a bed, and `fill`: grass slivers that become paving.
- Edges lie within 1 m of the surveyed ones unless you say why. Streets themselves do not move: only what lies behind their curb line.

Test it: no edge with a kink over 15 degrees that is not a corner, no sliver narrower than 0.6 m, no gap between a walk and what it leads to, and every door still reached.

`check.py` stops on a Mac because its workers do not get `BY`: ask for the `fork` start method, or pass what the workers need.

## Part 2: the malls
`town/map/malls.npz` (x -3500 to -2400, y 3200 to 4350; read `town/map/MAP.md`). It holds the Hampshire Mall (`ma-113698_901191`, hand-made), the Mountain Farms centre (`ma-113143_900839`), the stores and hotels between them and Route 9. Write to `town/malls/`, output `town/malls/out/malls.json`.

1. **Lots:** bays, aisles that a car can really drive, end islands with curb and trees, light poles, cart corrals, crossings from the lot to the doors, stop bars, arrows, accessible bays close to the entrances, a bus stop, fire lanes along the fronts, a far corner with a parked camper or a few trailers, snow-pile corners, broken asphalt at the edges. A big lot is not evenly full: dense near the doors, thin far out.
2. **Fronts:** the walk along the stores with columns' feet clear, bollards, bins, benches, planters, ash bins, cart rows, seasonal goods under the canopy, outside tables at the places that sell food.
3. **Service sides:** loading docks with levellers, bumpers and roll-up doors, trailers at the dock, compactors, pallet stacks, bale stacks of cardboard, gas and electric gear behind bollards, chain-link enclosures, break benches, roof ladders, drainage swales, retention basin with fence and reeds.
4. **Edges to the road:** drives with proper mouths, turn lanes painted on the drives, a plain pylon sign base, hedges and mown verge, utility poles, the bike path side where the map shows it near.
5. Hotels, bank, restaurants and gas or repair places in the box get their own small lots, drive-through lanes, bins and enclosures.

New props go in `town/malls/models/`, made the way of `town/downtown/models/`. Use the downtown ones by name wherever they fit.

## Done means
The downtown checks, run on both files, plus the edge tests of part 1. In the malls at most 150,000 near triangles in any 100 m square, counting only what you place; parked cars are the game's own. No bare paved area and no bare back, by your own measure from downtown. Look at eye-height pictures of at least ten places at the malls and the same views downtown before and after part 1.

## Rules
- **Hand-made buildings are never replaced, covered or hidden.** For records whose `protected` field is set, attach nothing to the walls and stand nothing solid within 1 m of them. The Hampshire Mall is one: keep its entrances and signs in open view.
- No building models. No logos and no brand names on props. No downloads. No owner names, sale data or house numbers.
- The game already paints bays and places parked cars, islands, poles and corrals in these lots from a rougher layout. Yours replaces that inside the two boxes, so make it complete.
- Say what is surveyed, inferred and invented.
- Commit and push after part 1 and after each part of the malls. Open one pull request against `main` for part 1 as soon as it passes, so the game can use it early, and a second one for the malls. Do not merge them.
