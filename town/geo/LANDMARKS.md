# One-off buildings: brief for modellers (read GEO.md first, then lib/mesh.py, lib/landmark.py, one kit piece)
Every large building in the game came out of a style generator and looks it. You model yours ONE BY ONE so that somebody who lives in Amherst says its name on sight.

**Files.** You own only `landmarks/<name>.py` for your job, scratch in out/tmp/<name>/, renders in out/shots/. Read-only: everything else. New kit pieces: only if your job says so. No git, no downloads, no Unity.
**Loop.** Edit; `./run.sh py lib/landmark.py landmarks/<name>.py` until `ok`; `./run.sh blender lib/preview.py out/shots/<name>-three.png --view three out/landmarks/<id>.npz` (also street, back, close); LOOK at every render with Read; fix; repeat at least four times. While the owner is playing, py still runs (slowly) and blender exits 75: carry on modelling and checking numbers, then render when it frees. Never claim a view you have not looked at.
**Evidence order.** Footprint ring and height in the record are measured: keep them. b['roof'] is a laser scan where present. records/facts/<name>.json next. Then web pages by WebSearch and fetch (UMass Brut, campus planning, MACRIS, Wikipedia, news), text only. My notes in your job come from memory: check them. Write in the file's docstring what is known, what is inferred and what is invented. The NAMES in records are often wrong; trust positions.

**What makes it read at PS3 quality**
1. Silhouette first: real masses and setbacks, stair and lift towers, roof plant, parapets, overhangs. No single extruded box.
2. Depth you can see shadow in: windows set back 0.15-0.6 m into real reveals, projecting fins, spandrels, sills, piers. Walls between openings are real geometry, openings are real holes with glass behind.
3. A rhythm that is the building's own: count the bays from the ring length, vary at corners, ends, ground floor and top floor.
4. The ground floor a player stands next to: entrances with doors, frames, canopy, steps, rails, lights, vents, service doors, loading docks. Door 2.1 m, storey 3.6-4.2 m.
5. All four sides. The back gets service life: ducts, louvres, dock, downpipes, meters.
6. Roofscape seen from hills and towers: kerbs, units, vents, penthouse, hatches.
7. Colour: real materials are never pure white or black; two or three close tones of the same material by panel or bay; concrete stains under sills by slightly darker strips.
Slots give the texture (brick, stone, concrete, metal_panel, glass ...). Ribbon glass wants mullions. Use loops and functions, not a thousand literals.

**Limits.** lod0 24,000 triangles, lod1 2,500 keeping outline, window bands and overall colour. Kit pieces for repeated small windows are drawn only within 70 m; put anything seen from afar in the mesh. No coplanar faces closer than 4 mm. Stay inside the ring except canopies, steps, sills and eaves. Ground is z=0; the site can slope, so carry walls down to z=-1.2.
**No** brand logos. Real shop and building names may stand as plain letters where the job says so.
**Finish.** Report ids, triangles, check result, best three render paths, what is known versus invented, and what still looks wrong. Honest beats flattering.

## Slopes (added 18:10, compulsory for every downtown building and for critics)
The game's ground is not flat, and shopfronts were buried up to 2.9 m on the first run. Run `./run.sh py engine/seat.py <id>`: it prints the ground along each wall in metres, where 0 is your model's floor.
- The packer raises the whole building to its street front and stretches the lowest foundation vertices down the slope. To choose the raise yourself, add `SEAT = {'toa-9583': 1.5}` to your module and pass the same number: `engine/seat.py toa-9583 1.5`.
- Where the ground along a street wall changes by more than 0.4 m, step the ground floor: each shop or door gets its own threshold, within 0.15 m above the ground printed for that spot, with its window, sign and awning moved with it (awning edge at least 2.3 m above that ground). Upper floors stay level. A plain brick or stone base fills what is left under the windows.
- Uphill walls: no door or window whose foot is below the printed ground. Downhill walls: the base shows, so give it a base course, and steps or a ramp at each door.
