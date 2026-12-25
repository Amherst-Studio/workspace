# Round 3 trees: what the loader must know

Eight trees, three levels each (`lod0..2.glb` + `tree.json`). Same axes and vertex channels as `../README.md`. What differs:

- **Leaf sheets**: `broadleaf3` (2048 x 2048) and `conifer3` (2048 x 1024). The leaf material is `leaf_broadleaf3` or `leaf_conifer3`; `tree.json` also names it in `leaf_atlas`.
- **Alpha test .5**, two sided, stored normal kept on back faces. Build mips that keep alpha coverage.
- **Bark uses the channels too**: UV3.x is ambient occlusion and COLOR a grey tint on the wood as well. Apply both to bark, or limbs inside the crown look too bright.
- **Colour** = atlas x COLOR (linear) x lerp(.28, 1, UV3.x) x your instance tint. The broadleaf sheet is pale and pinkish on purpose: the autumn colour is in COLOR.
- **Backlight** in the review pictures: .35 x translucency x max(-N.L, 0). Leaf normal map strength .45. No gloss is drawn there.
- **Textures**: albedo sRGB; normal (OpenGL, +Y) and translucency linear.
- **Levels**: the pictures use near up to 25 m, middle 25 to 50 m, far beyond. Leaf card area is the same at every level for broadleaf, 28% less at the far level for conifers, so a switch saves triangles, not overdraw.
- **No impostors** were made (`no_impostor` in `tree.json`). `caps` holds the triangle limits `check.py` tests.

Rebuild from `town/geo`:
`./run.sh py ../flora/src/leaves3.py ../flora/out3/textures; ./run.sh py ../flora/src/grow3.py ../flora/out3; ./run.sh py ../flora/src/check.py ../flora/out3 --selftest`
