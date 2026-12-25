# The aluminium boat

From one picture of the owner's (front right, from above, low evening sun; it stays out of git because a person is in it). Another friend's boat, on Lake Wyola in Shutesbury, at the friend's lake house.

In the game: rowing, paddling, outboard. It belongs to wave 3 (`town/vehicles/VEHICLES.md`) and comes first there; it needs water one can enter.

## What the picture shows
Open riveted aluminium skiff, bare dull metal, scratched, lighter streaks below; pointed bow with a dull cast corner cap that has a hand hole; two staggered rows of rivets along the stem, a double row along the seam that climbs to the gunwale near the bow; a ring at the bow; a round bright gunwale; a wide pressed spray rail, cut off square just before the stem; three grey seats: stern bench, middle bench with a worn plank on it, small three-cornered bow seat; brown wooden board inside the transom, a rope hanging over it; small black outboard, tilted up, tiller folded, red stop cord; red petrol can on the floor before the middle bench, cap toward the right side of the boat; a folded bracket and a small black clip on the left gunwale; green rope end at the bow; a small fish drawn on the stern quarter; black paddle; a dry leaf inside.

Length: the picture fits a boat of about 14 feet better than one of 12 (beam to length about 1 to 3). That fit is rough, so 14 feet is inferred, not proven. Maker unknown.

The dock beside it is **not** made of cubes: long moulded sections of cream plastic, strips across the deck, upright grooves in the sides with black couplers in every second one, black cleats, an L-shaped end with a moulded bench on dark metal legs, a white mooring post. Also there and not built: a low aluminium dock, green wire garden edging.

Not seen: left side, underside, the back of the outboard, any oars. Registration number and letters are made up (MS 0000 ZZ), never those in the picture.

## Size
| | model | published for 14 feet |
|---|---|---|
| length | 4.28 m | 4.29 to 4.37 |
| beam | 1.45 m | 1.45 to 1.47 |
| transom at the motor | 0.386 m | 0.381 |
| hull | 67 kg (given, not weighed from the mesh) | 67 to 68 |
| largest load, motor | 333 kg, 10 hp | 333 to 340 kg, 10 to 15 hp |
| outboard | 26 kg, 15 inch shaft | 26 kg (6 hp) |

Sources: [Lowe V1457](https://boats.iboats.com/2017-lowe-boats-v1457/1768296.html), [Lowe V1458](https://boats.iboats.com/2019-lowe-boats-v1458/2034305.html), 12 feet to compare: [Mirrocraft 4602](https://boats.iboats.com/2019-mirrocraft-boats-4602-utility-v/2011726.html); motor: [Mercury 6 hp](https://www.campingworld.com/mercury-6hp-tiller-fourstroke-outboard-motor---15-shaft-manual-tilttrim-manual-start-366558.html); dock: [EZ Dock](https://www.ez-dock.com/?p=2159).

## How it floats
Worked out from the hull itself in fresh water, 80 kg a person. "Water at" is the height above the lowest point of the keel, half way along.

| | mass | water at | bow up | leans | side left |
|---|---|---|---|---|---|
| empty | 107 kg | 0.070 m | 0.2 deg | 0.1 deg | 0.45 m |
| one, at the motor, sitting to the right | 187 kg | 0.070 m | 2.0 deg | 7.1 deg | 0.30 m |
| three, one of them there | 347 kg | 0.153 m | -1.5 deg | 6.9 deg | 0.34 m |

`hull_points` in `boat.json`: 50 places with area and outward direction. Force on each: density x 9.81 x depth x area, against the direction. They give the same answers within 7 mm and 0.6 degrees.

## Files
`hull.py` hull, seats, fittings; `gear.py` outboard, oars, paddle, can; `dock.py` the dock set; `textures.py` the atlas for both; `build.py`, `check.py`, `render.py`. It borrows `meshlib.py` from `../motorcycle`. Results in `out/`: `boat.bin` + `boat.json` and `dock.bin` + `dock.json` (layout of the Highlander), the same as `.npz`, `boat_color.png`, `boat_normal.png`. `out/.boat.pkl` and `out/.dock.pkl` are only for `check.py`.

    _worktrees/geo/run.sh py town/phone/boat/build.py
    _worktrees/geo/run.sh py town/phone/boat/check.py
    _worktrees/geo/run.sh blender town/phone/boat/render.py OUTDIR 0 picture,threeq water

Axes: x right, y forward, z up, metres; origin on the centre line, half way along, at the lowest point of the keel. The motor is drawn down and straight; -62 to -68 degrees on `motor_tilt` and 85 on `tiller` give the pose of the picture. Triangles: 13,435, 2,560, 342. Dock pieces lie about their own middle with z = 0 at the water; `joins` in `dock.json` says where they meet.

## Made up
Oars and oarlocks, the registration, the name on the motor (Lakewood), the left side, underside and back, size of propeller and can, ribs, how the petrol hose runs, the weight of the dock pieces. The sheet is 2.5 mm thick in the mesh; the real one is about 1.3 mm.
