# The Acura's files

Build: `../../../_worktrees/geo/run.sh py acura.py` (about 60 s). Check: `… py ../highlander/check.py "$PWD" acura`. Pictures: `… blender view.py renders front_right,driver,…`.

| File | What |
|---|---|
| `acura.bin`, `acura.json`, `acura.npz` | the car with the 17 inch wheels and the roof bars, three levels |
| `acura_wheels16.bin`, `.json`, `.npz` | the other wheels: the four `wheel_xx` parts only, three levels |

Scripts: `tlshape.py` the body surface, `tl_outside.py` panels and glass, `tl_trim.py` lamps, grille, trim, bars, wheels, `tl_cabin.py` inside, `acura.py` builds and writes, `view.py` pictures. The mesh tools, small parts, writer and check are the Highlander's (`../highlander/carkit.py`, `parts.py`, `slim.py`, `check.py`, `view.py`): both folders must stay side by side.

**Byte layout, space and slots are exactly those of `../highlander/README.md`**: header `ACAR`, version 1; 12 float32 per point; uint32 indices; points relative to the pivot of their part; for Unity take (x, z, y) and turn every angle the other way.

## What differs from the Highlander

- `tailgate` is a boot lid. It hangs at its front edge and opens upwards (`openAngle` is negative). There are no struts, no cargo box and no opening sun roof.
- `roof_bars` and `aerial` are parts of their own. Leave `roof_bars` out for the car of the first picture. The published height counts neither (`heightWithout`).
- Other wheels: draw `wheel_xx` of `acura_wheels16` instead of those of `acura`; keep `wheel_xx_hub` (disc and calliper). Take radius and width from `otherWheels` in `acura.json`. The tyre is 2.8 mm larger in radius, so lift the car by that much.
- `gear` tilts backwards from P by `travelAngle`.
- `paint` is a warm white pearl, not a metal: hardly metallic, strong clear coat.
- `inferred` in the .json names what no picture of the owner shows.
