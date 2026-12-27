# Surface review for [#438](https://github.com/Amherst-Studio/workspace/issues/438)

**Blender 4.3 Cycles only.** No Unity import, C# or graph compilation, player build, gameplay, captures or profiling. Aditya's in-game review is pending. This covers the four requested slots in the existing pack. The remaining finishes and other work in #438 stay open.

## Install in a clean game checkout

Checked against [game main 9705bb7](https://github.com/Amherst-Studio/game/commit/9705bb7b42832ad8948bdf40de6aaced50543028). Run from workspace with the editor closed. The patch contains C#, the graph, its material and all metadata. **Copy the 14 adjacent PNGs before opening Unity.** No repack or submodule change is required.

```sh
set -e
review="$PWD/town/review/surfaces"
game="$PWD/../game"
git -C "$game" apply --check "$review/game.patch"
git -C "$game" apply "$review/game.patch"
cp "$review"/trial_*_*.png "$review"/clapboard_mask.png "$game/Assets/Resources/Fabric/"
python3 "$review/check.py" "$game"
```

The last command needs NumPy and Pillow. To include the census, pass the path to `fabric.bin` as a second argument with `fabrickit.bin` beside it. Static checks covered 16 distinct asset GUIDs, texture bytes and import fields, the URP Lit target, 84 serialized objects and 16 graph connections. The applied tree passed the game's `scripts/check-rules.py`.

## What to check in Unity

- Import with the project's pinned editor and URP. Check the Console, compile the graph and build a player. Verify the Fx/FabricBrick template survives stripping and every resource resolves. Check linear gains and masks, base alpha, tangent normal import, trilinear repeat, mipmaps and platform compression.
- Start with toa-64 and ma-114259_902069. Capture the same places, hours and weather before and after. Inspect the warm gray joints at 1 m, the chipped faces, gray columns and the wall above the canopy under cloud. Check normal direction, relief, smoothness and indirect occlusion at 3 m and 15 m.
- Inspect the three additional examples and hand-made brick and asphalt landmarks. Compare palette colors, roof gray, board and tile repetition, silhouettes, trim profiles and door panels. Check seasonal roofs, existing transparent sill strips, glass, signs, shadows, day/night changes, streaming and LOD transitions for glitches.
- Drive the same downtown route on the same hardware. Compare frame times and FPS, draw calls, material count and texture residency against main. Confirm no slowdown and obtain Aditya's in-game acceptance before shipping.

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

The original eight baselines are unchanged. The additional low-sun pairs use wider framing, with the camera 26 m along the front normal from the record origin. The gray-roof view is elevated.

| Additional record | Before | After |
|---|---|---|
| Brick block, toa-7 | ![Before](block-15m-sun-before.png) | ![After](block-15m-sun-after.png) |
| Clapboard house, toa-17 | ![Before](siding-15m-sun-before.png) | ![After](siding-15m-sun-after.png) |
| Gray roof, toa-13 | ![Before](gray-15m-sun-before.png) | ![After](gray-15m-sun-after.png) |

### Shop return at 1 m in low sun

![Gray mortar and red-brown faces](shop-1m-sun-after.png)

## Color checks

[measure.py](measure.py) compares all five recorded brick colors. Each entry gives CIE L* / sRGB hue angle. The calculation averages linear RGB over the whole 1024² tile before converting to L* (D65) and hue. The before column uses the original gray gain and paint. The after column includes neutral mortar. The face column samples only pixels with more than 95% clay coverage. These are material values before lighting, compression and wear.

| Area and recorded sRGB | Record | Before | After | After, faces |
|---|---:|---:|---:|---:|
| House foundation `#80584a` | 41.3 / 15.6° | 43.8 / 15.6° | 43.8 / 18.7° | 41.3 / 15.6° |
| Chimney `#94503f` | 41.8 / 12.0° | 44.3 / 12.0° | 44.5 / 14.0° | 41.8 / 12.0° |
| Shop red walls `#8a5344` | 41.2 / 12.9° | 43.7 / 12.9° | 43.7 / 15.4° | 41.2 / 12.9° |
| Gray columns `#918b7f` | 58.1 / 40.0° | 61.2 / 40.0° | 61.2 / 41.4° | 58.1 / 40.0° |
| Shop front `#96705a` | 50.5 / 22.0° | 53.3 / 22.0° | 53.3 / 23.7° | 50.5 / 22.0° |

The following checks use the same rectangular crops in the before and after PNGs, including relief, light and wear. Crop coordinates are in the script. Hue wraps at 360° and is unstable near gray, especially on the overcast columns.

| Render crop | Low sun before → after | Overcast before → after |
|---|---|---|
| Chimney, 15 m | 40.3 / 11.2° → 39.4 / 12.3° | 30.7 / 9.2° → 30.2 / 9.2° |
| Foundation, 3 m | 36.4 / 16.2° → 37.0 / 19.9° | 30.2 / 14.0° → 30.1 / 18.1° |
| Red wall, 3 m | 47.3 / 11.9° → 43.7 / 13.3° | 31.7 / 8.0° → 32.4 / 5.4° |
| Gray pier, 3 m | 63.4 / 42.2° → 60.9 / 43.1° | 43.0 / 115.3° → 41.9 / 125.7° |
| Shop front, 15 m | 44.4 / 21.0° → 44.1 / 21.8° | 36.9 / 19.5° → 36.4 / 19.6° |

The front moved slightly away from purple in both lighting setups. The overcast side return still reads cooler than its baseline. Blender approximates the original wash, glass and indirect occlusion on level ground. It omits Unity's sill overlays. Terrain, clearance, texture compression and in-game lighting can change the result.

## Packed map coverage

[check.py](check.py) read the SHA-256 verified `fabric.bin` from this branch's asset-lock (assets-sprint-29) and game 9705bb7's kit. Across 2,912 cells, **12,036 of 12,120 buildings** have at least one matching slot, 12,034 through shells alone. Counts overlap. The other 84 have none of these slots.

| Packed slot | Buildings with shell slot | Buildings with placed kit slot | Shell palette entries |
|---|---:|---:|---:|
| brick | 6,778 | 279 | 1,066 |
| clapboard | 10,042 | 0 | 699 |
| roof_asphalt | 10,769 | 0 | 812 |
| paint | 11,676 | 9,696 | 2,114 |

Near shells and kits share the existing material cache keyed by slot and paint. The packer folds some kit finishes into paint. Trim shares that slot with other painted details, so they all use the same reduced gloss (.32) and skip the old wash. Palette colors and scheme roles stay intact. Far solids retain the pack's palette rendering. The [source landmark inventory](landmarks.csv) lists 978 hand-made models referencing brick or asphalt independently of deployment filters.

One URP Lit Shader Graph serves brick, boards and asphalt. The closest of three brick scans is selected by squared sRGB distance. A whole-wall tint would color the joints. Instead, base alpha blends warm mortar (linear luminance times 1.08, 1, 0.78) and the recorded clay paint. Long joint support excludes isolated dark chips. Course and head-joint locations in the brown scan also constrain stains touching a joint. Roof gains are normalized per channel so recorded gray stays gray. All three textures use the same scale per scan. Finish R supplies metallic, G occlusion and A smoothness. No color grading, sky or exposure changes.

The trial bevels, added contact strips and sample tags are gone. The existing sill overlay and wash on unrelated slots remain. The five near triangle counts including placed kits are unchanged at 2,204 (house), 4,470 (shop), 3,506 (block), 3,766 (siding) and 3,743 (gray roof).

## Texture budget

Fourteen new 1024² maps (nine brick, three roof, two clapboard) add **18.67 MiB** at 8 bits per pixel with full mip chains, or 74.67 MiB at RGBA32. The existing clapboard normal is reused. Counting all six original maps retained on disk gives 8 → 26.67 MiB at 8 bpp. This renderer requests 15 maps instead of six, an estimated 8 → 20 MiB (+12 MiB) if all are resident and the five unused originals are unloaded. Actual GPU formats and residency need profiling.

## Materials and credits

All external material inputs are [Poly Haven CC0](https://polyhaven.com/license). Each set uses the matching 1K diffuse, OpenGL normal, roughness and AO files. The builder checks each source against its API digest. Only derived linear textures and packed masks are included. The original procedural contributions here are CC0.

| Set | Scan | Credit |
|---|---|---|
| Red | [Brick Wall 006](https://polyhaven.com/a/brick_wall_006) | Jan Burghardt |
| Red-brown | [Red Brick 03](https://polyhaven.com/a/red_brick_03) | Rob Tuytel |
| Buff | [Brick Wall 003](https://polyhaven.com/a/brick_wall_003) | Dimitrios Savva and Rob Tuytel |
| Asphalt | [Clean Asphalt](https://polyhaven.com/a/clean_asphalt) | Dimitrios Savva |

I found no finished asphalt-shingle scan in the Poly Haven catalog. The roof uses the four aligned Clean Asphalt channels with the [town's shingle profile](../../geo/tex/make.py) for cuts and overlaps, plus per-tab mineral variation. The clapboard uses the project's original gain, normal and procedural lap pattern.

## Reproduce the previews

Keep a sibling game checkout for the original maps. From `town/geo`, use the following commands with Blender 4.3 and the geo Python dependencies. Regenerating textures also needs SciPy, curl and network access. The committed PNGs can be used directly.

```sh
review=../review/surfaces
uv run --no-project --with numpy --with scipy --with pillow python "$review/masks.py"
./run.sh py "$review/build.py"
./run.sh blender "$review/render.py"
./run.sh py "$review/measure.py"
```

The builder compiles five unprotected records in temporary storage. The preview changes only material assignment in memory. It preserves the eight original before files and regenerates the three extra pairs, eight after frames and the 1 m close-up.
