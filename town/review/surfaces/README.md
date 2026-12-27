# Surface review for [#438](https://github.com/Amherst-Studio/workspace/issues/438)

Third review of the same two buildings. **Blender 4.3 Cycles previews. No Unity run or frame-rate measurement.** The two records are generated, unprotected shells. No hand-made model, production pack, scene, lighting setting or shared texture changed.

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

### Shop return at 1 m in low sun

![Gray mortar and red-brown faces](shop-1m-sun-after.png)

## Color checks

[measure.py](measure.py) compares all five recorded brick colors. Each entry gives CIE L* / sRGB hue angle. The calculation averages linear RGB over the whole 1024² tile before converting to L* (D65) and hue. The before column uses the original gray gain and paint. The after column includes neutral mortar. The face column samples only pixels with more than 95% clay coverage. These are material values before lighting, compression and wear.

| Area and recorded sRGB | Record | Before | After | After, faces |
|---|---:|---:|---:|---:|
| House foundation `#80584a` | 41.3 / 15.6° | 43.8 / 15.6° | 43.8 / 14.2° | 41.3 / 15.5° |
| Chimney `#94503f` | 41.8 / 12.0° | 44.3 / 12.0° | 44.4 / 9.9° | 41.8 / 12.0° |
| Shop red walls `#8a5344` | 41.2 / 12.9° | 43.7 / 12.9° | 43.7 / 11.2° | 41.2 / 12.8° |
| Gray columns `#918b7f` | 58.1 / 40.0° | 61.2 / 40.0° | 61.3 / 39.5° | 58.1 / 40.0° |
| Shop front `#96705a` | 50.5 / 22.0° | 53.3 / 22.0° | 53.4 / 20.8° | 50.5 / 22.0° |

The following checks use the same rectangular crops in the before and after PNGs, including relief, light and wear. Crop coordinates are in the script. Hue wraps at 360° and is unstable near gray, especially on the overcast columns.

| Render crop | Low sun before → after | Overcast before → after |
|---|---|---|
| Chimney, 15 m | 40.3 / 11.2° → 39.2 / 9.0° | 30.7 / 9.2° → 30.0 / 4.9° |
| Foundation, 3 m | 36.4 / 16.2° → 35.3 / 15.1° | 30.2 / 14.0° → 28.7 / 10.5° |
| Red wall, 3 m | 47.3 / 11.9° → 43.8 / 9.3° | 31.7 / 8.0° → 32.2 / 358.1° |
| Gray pier, 3 m | 63.4 / 42.2° → 61.5 / 41.8° | 43.0 / 115.3° → 42.2 / 192.5° |
| Shop front, 15 m | 44.4 / 21.0° → 44.0 / 19.0° | 36.9 / 19.5° → 36.3 / 15.2° |

## Visual checks

I checked the eight pairs and 1 m brick view. All eight before files and the camera setups are unchanged.

- The shop return reads red again, with varied faces, neutral joints and warm gray piers. The house chimney and foundation retain distinct recorded colors. I removed overlapping damp strips where the siding meets the foundation.
- The clapboard gain varies by at most 5.3% per board. Removing the neighboring average prevents broad bands. Shingle brightness variation is down from ±31% to ±15.5%, with channel variation down from ±7% to ±3.5%.
- The two sill runs use separate patterns, widths and lengths (57 and 39 cm). The ends fade nonlinearly. The door panels, sill profile, front step and gable fixes remain.
- A 512² alpha texture holds both sill runs and the splash pattern. The shop uses six quads for splash instead of individual flecks. The fade reaches about 60 cm above grade.
- The side wall still shifts cooler under overcast light. Chipped faces repeat along the return, the lower damp edge is straight at the foundation and the storefront glass looks flat. The 15 m shop frame mainly shows the front.

Blender approximates the old noise wash, indirect occlusion and glass. It does not reproduce Unity's sill overlay or lighting. Both passes use level ground and assumed clear frontage because the cloud checkout lacks terrain and pavement data. Placement and clearance remain unverified.

## Cost

| Record | Original near | Round 1 | Round 2 | Round 3 |
|---|---:|---:|---:|---:|
| Cape Cod house, toa-64 | 2,204 | 4,732 | 3,048 | 3,048 |
| Brick shop, ma-114259_902069 | 4,470 | 5,082 | 8,472 | 4,980 |

Counts sum near shells and all placed near kit instances including wear strips. They exclude extra rendering passes and runtime-generated geometry such as the original sill overlays. The far shells are unchanged. Eligible trim below 4 m uses an 8 mm target bevel, one segment, overlap clamping and area-weighted normals.

Estimated **8.00 → 27.00 MiB** for the original six 1024² maps plus fourteen new 1024² maps and one 512² atlas at 8 bits per pixel with full mips. The added 19 MiB includes 0.33 MiB for this round's atlas. The 8-byte contact ramp and existing shared wear remain. The trial alone uses about 20.33 MiB including the reused clapboard normal. This estimate counts the originals separately because untouched buildings still need them. At RGBA32 throughout the conservative comparison is 32 → 108 MiB. GPU formats and residency are unmeasured.

## Materials and credits

All external material inputs are [Poly Haven CC0](https://polyhaven.com/license). Each set uses the matching 1K diffuse, OpenGL normal, roughness and AO files. The builder checks each source against its API digest. Only derived linear textures and packed masks are included. The original procedural contributions here are CC0.

| Trial set | Scan | Credit |
|---|---|---|
| Red | [Brick Wall 006](https://polyhaven.com/a/brick_wall_006) | Jan Burghardt |
| Red-brown | [Red Brick 03](https://polyhaven.com/a/red_brick_03) | Rob Tuytel |
| Buff | [Brick Wall 003](https://polyhaven.com/a/brick_wall_003) | Dimitrios Savva and Rob Tuytel |
| Asphalt | [Clean Asphalt](https://polyhaven.com/a/clean_asphalt) | Dimitrios Savva |

I found no finished asphalt-shingle scan in the Poly Haven catalog. The roof uses the four aligned Clean Asphalt channels with the [town's shingle profile](../../geo/tex/make.py) for cuts and overlaps, plus per-tab mineral variation. The clapboard uses the project's original gain, normal and procedural lap pattern.

The sample builder selects the nearest scanned brick pattern. Scan chroma and cavities supply the clay coverage in base alpha. The RGB channels retain normalized face variation and neutral mortar. Multiplying the whole scan by the paint would tint the mortar. One URP Lit Shader Graph, `FabricBrick`, blends neutral luminance and recorded linear face color by coverage, then multiplies by the scan gain. The same graph handles the gray columns. The finish texture supplies metallic in red (zero), occlusion in green and smoothness in alpha. Only tagged trial surfaces and windows skip the former wash. Leave these tags out of a full rollout.

## Hand-made model check

[Inventory by public model ID](landmarks.csv) covers all 1,306 checked-in landmark meshes. Of these, 978 reference either finish, including 572 with brick and 735 with asphalt (329 overlap). Columns distinguish shell slots from placed brick kits. The packer folds kit asphalt into paint. This is a conservative source inventory, independent of deployment filters. No shared game texture was overwritten.

The game patch avoids the replacement, building directory and collision changes in [game PR #130](https://github.com/Amherst-Studio/game/pull/130). Sprint 33 integration remains separate.

## Reproduce in an isolated checkout

Use game revision [9aec4dc](https://github.com/Amherst-Studio/game/commit/9aec4dcc54dbbad55f35fd1b7103bb4ec40870a6) beside workspace. From workspace root apply the patch to a clean game checkout and copy the 15 texture PNGs beside their patched import metadata.

```sh
git -C ../game apply --check "$PWD/town/review/surfaces/game.patch"
git -C ../game apply "$PWD/town/review/surfaces/game.patch"
cp town/review/surfaces/trial_*.png town/review/surfaces/clapboard_mask.png ../game/Assets/Resources/Fabric/
cd town/geo
review=../review/surfaces
./run.sh py "$review/masks.py"
./run.sh py "$review/inventory.py"
./run.sh py "$review/build.py"
./run.sh blender "$review/build.py"
./run.sh blender "$review/render.py"
./run.sh py "$review/measure.py"
```

The scratch meshes live in `/tmp/surface438-review`. To pack them, use a separate review project with its routes.bin under Assets/StreamingAssets/Amherst. Set AMHERST_GAME to its absolute project path before running the following command. **The packer writes a two-record sample. Never point it at the production Assets directory.**

```sh
./run.sh py "$review/build.py" pack "$AMHERST_GAME/Assets"
```

The format check used an empty roads fixture in scratch storage. It produced two cells, two buildings and eleven kit entries with no missing pieces. The patch passed git apply --check. The graph references and edge slots were checked statically. No Unity compilation or gameplay checks were possible here. Keep this out of Sprint 33.
