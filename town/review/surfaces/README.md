# Surface review for [#438](https://github.com/Amherst-Studio/workspace/issues/438)

Second review of the same two buildings. **Blender 4.3 Cycles previews. No Unity run or frame-rate measurement.** The two records are generated, unprotected shells. No hand-made model, production pack, scene, lighting setting or shared texture changed.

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

## Visual checks

I inspected every pair, the 1 m view and an enlargement of the sunlit step. The before files are unchanged from round one. The after views use their original cameras.

- At 3 m, the house door has sharp panel reveals again. Only the outer casing receives the new bevel. The original sill profile stays intact and the thin overlapping dust strip is gone. I see no black end specks. The two runs are longer and stronger. Board paint gain varies by up to 10.6% along the existing laps.
- At 15 m, a runoff strip at the top of the rectangular wall had crossed the gable. It now stops on the eave sides. The dark step stripes came from using XY texture coordinates on a vertical riser during beveling. The step retains its original mesh and UVs. The tabs now have distinct mineral colors.
- At 3 m, damp and splash break up the lowest 0.4–0.6 m of the shop wall. I strengthened the first faint pass and checked it again. At 15 m, the buff courses above the canopy are visible. The 1 m view shows gray mortar independent of the reddish brick.
- Remaining issues include a repeated chipped face along the long brick return, a fairly straight lower damp edge, flat storefront glass and a roof that looks patchier in sun than under cloud. The fixed 15 m camera sees mainly the shop front.

Blender approximates the old noise wash, indirect occlusion and glass. It does not reproduce Unity's sill overlay or lighting. Both passes use level ground and assumed clear frontage because the cloud checkout lacks terrain and pavement data. Placement and clearance remain unverified.

## Cost

| Record | Original near | First review | Second review |
|---|---:|---:|---:|
| Cape Cod house, toa-64 | 2,204 | 4,732 | 3,048 |
| Brick shop, ma-114259_902069 | 4,470 | 5,082 | 8,472 |

Counts sum near shells and every placed near kit instance including the new strips and splash flecks. They exclude extra rendering passes and runtime-generated geometry such as old sill overlays. Both far shells are unchanged. Eligible trim below 4 m uses an 8 mm target bevel, one segment, overlap clamping and area-weighted normals.

Estimated **8.00 → 26.67 MiB** for the original six brick, roof and siding maps plus 14 new 1024² maps, assuming 8 bits per pixel with full mip chains. That is +18.67 MiB, plus the 8-byte contact ramp. The new files are twelve scan derivatives, a clapboard gain and its mask. A trial-only working set of 15 maps including the reused clapboard normal would be 20 MiB. The larger estimate counts all six originals because other buildings still use them. At RGBA32 throughout the same conservative comparison is 32 → 106.67 MiB. Existing shared wear remains allocated. GPU formats and residency are unmeasured.

## Materials and credits

All external material inputs are [Poly Haven CC0](https://polyhaven.com/license). Each set uses the matching 1K diffuse, OpenGL normal, roughness and AO files. The builder checks each source against its API digest. Only derived linear textures and packed masks are included. The original procedural contributions here are CC0.

| Trial set | Scan | Credit |
|---|---|---|
| Red | [Brick Wall 006](https://polyhaven.com/a/brick_wall_006) | Jan Burghardt |
| Red-brown | [Red Brick 03](https://polyhaven.com/a/red_brick_03) | Rob Tuytel |
| Buff | [Brick Wall 003](https://polyhaven.com/a/brick_wall_003) | Dimitrios Savva and Rob Tuytel |
| Asphalt | [Clean Asphalt](https://polyhaven.com/a/clean_asphalt) | Dimitrios Savva |

I found no finished asphalt-shingle scan in the Poly Haven catalog. The roof uses the four aligned Clean Asphalt channels with the [town's shingle profile](../../geo/tex/make.py) for cuts and overlaps, plus per-tab mineral variation. The clapboard uses the project's original gain, normal and procedural lap pattern.

The sample builder selects the closest representative fired-face RGB swatch per brick paint. It keeps the scan untinted, including the joints. URP Lit suffices without Shader Graph. The linear mask supplies metallic in red (zero), occlusion in green and smoothness in alpha. The same texture binds to both map slots. Only tagged trial surfaces and windows skip their old overlay. Keep the trial tags out of a full rollout.

## Hand-made model check

[Inventory by public model ID](landmarks.csv) covers all 1,306 checked-in landmark meshes. Of these, 978 reference either finish, including 572 with brick and 735 with asphalt (329 overlap). Columns distinguish shell slots from placed brick kits. The packer folds kit asphalt into paint. This is a conservative source inventory, independent of deployment filters. No shared game texture was overwritten.

The game patch avoids the replacement, building directory and collision changes in [game PR #130](https://github.com/Amherst-Studio/game/pull/130). Sprint 33 integration remains separate.

## Reproduce in an isolated checkout

Use game revision [9aec4dc](https://github.com/Amherst-Studio/game/commit/9aec4dcc54dbbad55f35fd1b7103bb4ec40870a6) beside workspace. From workspace root apply the patch to a clean game checkout and copy the 14 texture PNGs beside their patched import metadata.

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
```

The scratch meshes live in `/tmp/surface438-review`. To pack them, use a separate review project with its routes.bin under Assets/StreamingAssets/Amherst. Set AMHERST_GAME to its absolute project path before running the following command. **The packer writes a two-record sample. Never point it at the production Assets directory.**

```sh
./run.sh py "$review/build.py" pack "$AMHERST_GAME/Assets"
```

The format check used an empty roads fixture in scratch storage. It produced two cells, two buildings and eleven kit entries with no missing pieces. The patch passed git apply --check. No Unity compilation or gameplay checks were possible here. Keep this out of Sprint 33.
