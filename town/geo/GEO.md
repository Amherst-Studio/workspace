# Amherst geometry: the shared rules
Goal: replace stretched stock houses, blank large buildings and lobed ground patches with geometry built from public records. Bar: a big-budget open-world game of the PS3 era seen from a car at 40 km/h and on foot at 2 m. The game is original: no brand logos or real shop names on new geometry.
`G` = this folder, /Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees/geo. Work ONLY on the files your job names. Never touch git, other people's files, or anything under the repository's scripts/, Unity/ or .source-versions/ (reading is fine).

## Tools (the Mac is shared: always go through run.sh, never start Blender or a heavy script directly)
- `./run.sh py file.py args` Python 3.12 with numpy scipy shapely pyproj pyogrio pillow. Keep each run under a minute.
- `./run.sh blender lib/preview.py out/shots/<yours>.png --view front|three|back|street|top|close [--lod 1] [--scheme 0-11] [--size 900x600] a.npz [b.npz]` about 8 s. Then LOOK at the picture with Read. Back faces are culled exactly as in the game, so a hole or a missing side means inverted corners.
- `./run.sh py lib/check.py file.npz` automatic checks. Your work is not finished until it says ok. Exit 75 from run.sh means busy: run it again.
- Scratch files: G/out/tmp/<your name>/

## Space
X east, Y north, Z up, metres. Counter-clockwise corners seen from outside. The game's map uses y SOUTH; only records and pack code convert (north = -south).
Latitude/longitude to game map: x=(lon+72.515)*82350, south=(42.39-lat)*111090.

## lib/mesh.py
`Mesh.poly/box/extrude/tube/lathe/add`, `.save` through `mesh.save(path,[lod0,lod1],meta)`. Read the file, it is short. UVs (metres on the face), normals and triangulation are automatic. Every face has a material SLOT (list SLOTS) and a COLOUR: `#rrggbb`, or a role `trim accent door sash` that each building recolours through its scheme (lib/schemes.json).
Rules: no two faces closer than 4 mm in the same plane (they flicker). Leave out faces nobody can see (`skip=`). Real sizes: storey 2.6-2.9 m house, 3.6-4.2 m institutional; door 0.91x2.03; clapboard is a texture, never geometry. Bevels only where a silhouette shows them.

## Kit pieces: kit/<name>.py -> out/kit/<name>.npz
Reference: kit/win_dh_6x6.py. A file defines NAME, SIZE=(w,h), KIND, lod0(m), lod1(m). Build with `./run.sh py lib/kit.py kit/<name>.py`.
Wall pieces: wall surface is y=0, outside is -Y, centred on x=0, z=0 at the bottom of the opening. The wall behind is NOT cut, so glass and frames sit in front of it (y between -0.01 and -0.12); suggest depth with casings, sills and sash steps. Roof pieces: z=0 is where they meet the roof at their centre; extend 0.6 m below so they never float. Free-standing pieces: z=0 is the ground.
Triangle limits (lod0, lod1): window 520/40, door 700/60, column 400/40, rail 500/40, roof 700/60, dormer 900/120, porch 1500/160, trim 300/30, unit 900/60, bay 2600/120, stair 500/40. lod1 must keep the outline and overall colour of lod0. These pieces are drawn thousands of times: spend triangles on what reads from 2 to 20 m.

## Records: records/buildings.json (list)
{id, town:'amherst'|'hadley', origin:[map x, map south], ring:[[x,y north],..] outer ring local to origin, counter-clockwise, holes:[ring..], area (m2), height (m, ground to roof top, or null), stories (number or null), style (assessor STYLE or null), year (or null), use (assessor description or null), name (public building name or null), kind:'house'|'large'|'outbuilding', front: index of the ring edge that faces its street, street: distance to it (m), decks:[ring..], porches:[ring..], stairs:[ring..], game:[[map x, map south]..] anchors of the existing game buildings it replaces, protected: null or the reason it must stay as it is}
Never store owner names, sale data or house numbers.

## Engine: engine/*.py and shells
`engine/compile.py <id|--sample N|--cell i,j|--all>` turns records into out/shells/<id>.npz: lod0 near shell, lod1 far shell (walls, roof, glass rectangles only; at most 40% of lod0's triangles), meta {name,kind:'shell'|'landmark',ground:0,id,origin,scheme,pieces:[[kit name,x,y,z,yaw,sx,sz],..],ring}. Yaw is counter-clockwise from above; yaw 0 leaves a piece facing south (-Y).
The shell already carries flat painted windows and doors (frame rectangle 8 mm proud, glass 14 mm proud). Kit pieces cover them when the player is near.
- `engine/roofs.py`: `roof(m, ring, kind, eave_z, pitch_deg, overhang, slot, color, wall_slot, wall_color, axis=None, **k)` adds roof planes, fascia, soffit and gable walls to Mesh m and returns {'ridge_z','planes':[..]}. kinds: gable hip gambrel saltbox mansard shed flat(parapet).
- `engine/walls.py`: `facade(m, pieces, p0, p1, z0, floors, rules, rng, front=False)` fills one wall with bays by split rules (base, floors, cornice; edge margins; rhythm; symmetric about the door when asked).
- `styles/<style>.py`: `design(b, rng) -> dict` chooses masses, roof, wall finish, colours, window pieces, porch, chimney, garage for a record.

## Ground pages: out/ground.bin
'GWK1' u32 0x314b5747, i32 count, then count x (i16 cell x, i16 cell south, i32 position, i32 bytes), then raw-deflate pages in the same order, exactly like walks.bin (see WalkFields.cs). Cell = floor(map/144). Page = 290x290x4 bytes, row = south, 0.5 m lattice, sample k at (k-0.5)*0.5 m from the cell origin (first and last overlap the neighbours). R asphalt, G concrete or brick walk, B gravel or dirt: signed distance, byte = clamp(128+60*metres), positive inside. A = authority: 255 where these pages decide the surface, falling to 0 where the old ground must stay (hero areas, water, sports).

## Reporting
Report only what you ran and saw. Say plainly what is unfinished or looks wrong. A failed check reported honestly is worth more than a claim.

## Hand-made buildings are never replaced
On Dec 24 the owner found that the schools, Hampshire Mall, campus landmarks and downtown fronts had been covered by generated or one-off models that matched reality worse. Cause: they were judged from world.bin alone, while the detailed originals live in Places.bytes, College.bytes and the roof files.
- A record with `protected` set keeps its original. Do not write a new model for it, do not add it to a replace list, do not hide its original in the game code.
- The only exception is `BETTER` in engine/pack.py: a scan comparison (tools/bespoke_lidar.py) where the new model wins, both looked at, and a written reason.
- tools/bespoke_guard.py checks the packed file; tools/release.sh refuses a build that fails it.
- Before calling any existing thing "plain", look at it in the running game.
