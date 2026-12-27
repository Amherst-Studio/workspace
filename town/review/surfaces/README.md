# Surface review for [#438](https://github.com/Amherst-Studio/workspace/issues/438)

First delivery only. **Blender 4.3 Cycles previews. No Unity run or frame-rate measurement.** The two records are generated, unprotected shells. No hand-made model, production pack, scene, lighting setting or base texture changed.

## Matched views

Standard view transform, None look, zero exposure compensation, 32 samples. Each row fixes the camera and light. Distances are perpendicular to the wall plane. The house overview is elevated to show asphalt shingles. The shop close view looks along the brick return.

| View | Before | After |
|---|---|---|
| House, 3 m, low sun | ![Before](house-3m-sun-before.png) | ![After](house-3m-sun-after.png) |
| House, 3 m, overcast | ![Before](house-3m-overcast-before.png) | ![After](house-3m-overcast-after.png) |
| House, 15 m, low sun | ![Before](house-15m-sun-before.png) | ![After](house-15m-sun-after.png) |
| House, 15 m, overcast | ![Before](house-15m-overcast-before.png) | ![After](house-15m-overcast-after.png) |
| Shop, 3 m, low sun | ![Before](shop-3m-sun-before.png) | ![After](shop-3m-sun-after.png) |
| Shop, 3 m, overcast | ![Before](shop-3m-overcast-before.png) | ![After](shop-3m-overcast-after.png) |
| Shop, 15 m, low sun | ![Before](shop-15m-sun-before.png) | ![After](shop-15m-sun-after.png) |
| Shop, 15 m, overcast | ![Before](shop-15m-overcast-before.png) | ![After](shop-15m-overcast-after.png) |

I moved the first shop close-up off the glazing, raised the house overview, varied the tile offsets at course joints, removed degenerate bevel corners and softened a rectangular wear mark at the door pull. The brick still looks regular from down the block. At 15 m the asphalt change is hard to see. Overcast trim highlights are faint, the glass is flat and the isolated ground plane lacks street context. Inspect the narrow white casing at 3 m and the mortar along the return.

The comparison uses the game's linear base and tangent normal maps. Blender approximates the old noise wash, the indirect occlusion contribution and glass. It does not reproduce Unity's sill overlay or lighting. The cloud checkout lacks terrain and pavement data, so both passes use identical level ground and assumed clear frontage. Placement and clearance remain unverified.

## Cost

| Record | Near before | Near after | Change |
|---|---:|---:|---:|
| Cape Cod house, toa-64 | 2,204 | 4,732 | +2,528 |
| Brick shop, ma-114259_902069 | 4,470 | 5,082 | +612 |

Counts sum near shell triangles and every placed near kit instance, including the new wear strips. They exclude extra rendering passes and runtime-generated geometry such as the old sill overlays. Both far shells are unchanged. The bevel targets 8 mm with one segment, overlap clamping and area-weighted normals on close trim below 4 m.

Estimated texture payload for these three finishes with full mip chains, counting shared maps once. At 8 bits per pixel for each compressed base, normal and mask, **8.00 MiB before → 12.00 MiB after**. The three 1024² masks add about 4.00 MiB. At RGBA32 throughout the same comparison is 32.00 → 48.00 MiB. The shared contact ramp adds 8 bytes before GPU allocation padding. Existing town-wide wear textures remain allocated for untouched surfaces. Platform compression and residency are unmeasured. Trim keeps palette paint and adds no map.

## Source and scope

The new mask artwork is released under [CC0](https://creativecommons.org/publicdomain/zero/1.0/). It uses Amherst Studio's original [procedural courses and height fields](../../geo/tex/make.py). The game gains correlate with the matching workspace tiles at 0.95 brick, 0.95 clapboard and 0.86 asphalt. No matching Poly Haven source was identified. No outside photographs or downloads were used for the masks. R and B are zero, G stores cavity occlusion and A stores smoothness. The same linear texture supplies both URP Lit map slots.

The review builder derives finish age and tile phase from each record ID. It creates local variants of the existing kit meshes and adds tapered strips at ground contact, high wall edges, sills, drains and the entry. Wear follows inferred geometry. Only the tagged trial surfaces and windows skip their old overlay. Untagged buildings still need their existing material constants and wear. The new serialized material keeps the URP Lit mask keywords available. Check import, transparency sorting, shop dressing, normal orientation and shader variants in Unity before adoption.

## Reproduce in an isolated checkout

Use game revision [9aec4dc](https://github.com/Amherst-Studio/game/commit/9aec4dcc54dbbad55f35fd1b7103bb4ec40870a6) beside workspace. From workspace root apply the patch to a clean game checkout and copy the three PNGs beside their patched import metadata.

```sh
git -C ../game apply --check "$PWD/town/review/surfaces/game.patch"
git -C ../game apply "$PWD/town/review/surfaces/game.patch"
cp town/review/surfaces/*_mask.png ../game/Assets/Resources/Fabric/
cd town/geo
review=../review/surfaces
./run.sh py "$review/masks.py"
./run.sh py "$review/build.py"
./run.sh blender "$review/build.py"
./run.sh blender "$review/render.py"
```

The scratch meshes live in `/tmp/surface438-review`. To pack them, use a separate review project with its routes.bin under Assets/StreamingAssets/Amherst. Set AMHERST_GAME to its absolute project path before running the following command. **The packer writes a two-record sample. Never point it at the production Assets directory.**

```sh
./run.sh py "$review/build.py" pack "$AMHERST_GAME/Assets"
```

The format check used an empty roads fixture in scratch storage. It produced two cells, two buildings and eleven kit entries with no missing pieces. The patch passed git apply --check. No Unity compilation or gameplay checks were possible here. Keep this out of Sprint 33.
