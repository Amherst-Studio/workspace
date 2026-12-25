# The red motorcycle

A Triumph Bonneville T100, the 865 cc air-cooled one, belonging to the owner of the game. The lettering on the tank and the side covers settles the type. The paint, dark red and white with a gold line, is the scheme sold as Cranberry Red and New England White in 2012 (possibly still 2013), so the year is inferred from the colour, not proven.

## What the pictures show
Dark red below and white above on the tank, gold line between, black knee pads; red mudguards and side covers; round chrome headlamp with a horn below it, not a second lamp; two clocks with black faces side by side; high wide bars, round chrome mirrors on long stalks, amber turn signals; black rubber gaiters on the fork; chrome crash bar (fitted in every picture, so it is on by default); wire wheels with chrome rims; bright engine covers, black cylinders; low chrome exhausts, blued at the head; two rear shock absorbers with open springs; long black seat with light piping and a padded backrest on a chrome frame.

## Size
| | model | published |
|---|---|---|
| wheelbase | 1.493 m | 1.493 to 1.500 |
| length | 2.228 m | 2.230 to 2.250 |
| width | 0.776 m | 0.740 to 0.860, the sources disagree |
| height without mirrors | 1.130 m | 1.100 to 1.105 |
| seat | 0.776 m | 0.775 |
| fork | 28.0 degrees, trail 110 mm | 28 degrees, 110 mm |

Sources: [motorcyclespecs, 2012](https://www.motorcyclespecs.co.za/model/triu/triumph_bonneville_t100%2012.htm), [Total Motorcycle, 2006](https://www.totalmotorcycle.com/photos/2006models/2006models-Triumph-BonnevilleT100), [Wikipedia](https://en.wikipedia.org/wiki/Triumph_Bonneville_T100), [Haynes](https://us.haynes.com/blogs/tips-tutorials/triumph-new-bonneville-history-2001-2015), [colours for 2013](https://www.dueruote.it/news/moto-scooter/2012/10/02/triumph-le-classic-2013/).

## Files
`meshlib.py` small mesh kit, `shell.py` tank, seat, mudguards, wheels, `machine.py` engine, frame, fork, bars, `textures.py` the atlas, `build.py` puts it together, `check.py` tests it, `render.py` pictures in Blender. Results in `out/`: `motorcycle.bin` with `motorcycle.json` (same layout as the Highlander: `ACAR`, 48 bytes a vertex, positions relative to the pivot of the part), `motorcycle.npz`, `motorcycle_color.png`, `motorcycle_normal.png`. `out/.pieces.pkl` is only for `check.py` and can be made again.

    _worktrees/geo/run.sh py town/phone/motorcycle/build.py
    _worktrees/geo/run.sh py town/phone/motorcycle/check.py
    _worktrees/geo/run.sh blender town/phone/motorcycle/render.py OUTDIR 0 right,threeq

Axes: x right, y forward, z up, metres; the origin is on the ground half way between the axles. Three levels: 33,305, 4,560 and 480 triangles.

## Made up
The plate (QX 00Z), the name on the tyres, the left side and the back where no picture shows them, the rear hub and brake, the faces of the clocks, how the cables run, the wear.
