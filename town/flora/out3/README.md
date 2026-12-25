# Round 3 and 4 trees and shrubs: what the loader must know

Eight trees and six shrubs (`shrub_*`), three levels each (`lod0..2.glb` + `tree.json`). Same axes and vertex channels as `../README.md`. What differs:

- **Leaf sheets**: `broadleaf3` (2048 x 2048), `conifer3` (2048 x 1024) and `shrub3` (1024 x 1024). The leaf material is `leaf_` + the sheet's name; `tree.json` also names it in `leaf_atlas`.
- **Alpha test .5**, two sided, stored normal kept on back faces. Build mips that keep alpha coverage.
- **Bark uses the channels too**: UV3.x is ambient occlusion and COLOR a grey tint on the wood as well. Apply both to bark, or limbs inside the crown look too bright.
- **Colour** = atlas x COLOR (linear) x lerp(.28, 1, UV3.x) x your instance tint. The broadleaf sheet is pale and pinkish on purpose: the autumn colour is in COLOR.
- **Backlight** in the review pictures: .35 x translucency x max(-N.L, 0). Leaf normal map strength .45. No gloss is drawn there.
- **Textures**: albedo sRGB; normal (OpenGL, +Y) and translucency linear.
- **Levels**: the tree pictures use near up to 25 m, middle 25 to 50 m, far beyond; the shrub pictures near at 2 m, middle at 10 m, far at 40 m (suggested switches: 6 m and 25 m). Broadleaf trees keep the same leaf card area at every level, so a switch saves triangles, not overdraw. Far conifers have 36% (pine) and 59% (hemlock) less.
- **Far conifers** are upright strips along and across each limb, drawn on their own tiles of `conifer3`. Do not turn them to the camera. Cross-fade the switch if you can: the far pine is a little darker and its boughs tidier than the middle level.
- **Solid cores**: hedge, evergreen and rhododendron have a dark opaque lump in the bark primitive (`solid_core` in `tree.json`). Draw bark before leaves, so that it hides the far side and saves overdraw.
- **Hedge**: one section is 2.0 m long along X (`repeat_along_x_m`), about 1.2 m high and 0.75 m deep. Place sections every 2.0 m; both ends are leafy, so a run needs no end piece (the leaves of an inner end are hidden in the next core; the end is a little thin at 2 m). Turning every second section by 180 degrees about Y hides the repeat. Do not scale a section along X alone. For a corner, let two runs overlap by half the depth.
- **Shrub wind**: UV1 is already small for the hedge. Use the same shader as the trees.
- **Bare shrub**: its twigs are thin, so it depends most on mips that keep alpha coverage.
- **Leaf area** of every level is in `tree.json` (`leaf_card_area_m2`) for shrubs.
- **No impostors** were made (`no_impostor` in `tree.json`). `caps` holds the triangle limits `check.py` tests.

Rebuild from `town/geo`:
`./run.sh py ../flora/src/leaves3.py ../flora/out3/textures; ./run.sh py ../flora/src/grow3.py ../flora/out3; ./run.sh py ../flora/src/shrub_leaves3.py ../flora/out3/textures; ./run.sh py ../flora/src/shrubs3.py ../flora/out3; ./run.sh py ../flora/src/check.py ../flora/out3 --selftest`
