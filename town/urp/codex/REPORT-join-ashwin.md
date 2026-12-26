# Game merge on native URP

The local game branch `join` merges these commits in order.

1. `feature/urp-native` at `d97f9e1ea545bce57ae8105b9381c0be486e24fa`
2. `integration/gta` at `6e35e5227ce802a975d99ca5d4de8ed1e45fecc5`

Local merge commit `720dc30c519dfd5681527a9b896bf7e5972ec4c5` has tree `83abb1fc4da91a7d0fa51c794bc097d93c48a356`. Only the handoff is published in workspace.

## Applying the handoff

Start the same merge with Git's default strategy and stop before committing. From [LIST.md](join/LIST.md), copy each resolved or ported file from `join/` to its relative path in the game. Remove each path marked deleted, including its listed metadata. Keep Git's automatic results everywhere else. Stage the resolutions and compare `git write-tree` with the tree above before opening Unity. The list contains six conflict resolutions, 29 ports and 17 deletions. The seventh conflict is the deletion of `Assets/ValleyHDRP.asset`.

## What changed

- Crash reporting keeps the native closing-speed cap and tracing, with a softer impact when landing upright. Traffic can pass the parked player car or wait for a clear lane around a ramp. Co-op obstacles and server exclusions remain. Headless drawing exits before the glow update.
- Mac, Windows and Linux server builds share `BuildAmherst.Ready()` and the native renderer setup. Windows keeps DX12/DX11. The server keeps its dedicated subtarget and container files. Project settings now point directly to TownURP and the Universal global settings. Both package files match the native parent byte for byte.
- Signs, mission props, race gates, rival cars and police lamps use URP Lit. `LitGlow.Set` converts requested nits to `_EmissionColor` using the day cycle. Rival paint uses the metallic/smoothness, occlusion and emission maps used by the native fleet. Street lights retain the native candela conversion through `LampLight`. Sun and fill adjustments scale the day cycle's normalized values.
- Motorcycle paint and glass use Lit and transparent Lit with `_BaseMap`, `_BaseColor`, `_BumpMap`, `_BumpScale` and the normal keyword. The normal atlas imports as a normal map. Shop and mission markers use additive Unlit. The radar uses the transparent Unlit resource for its offscreen draws. All 17 new runtime mesh constructors set both raw buffer targets before geometry upload. No building geometry or placement was changed.
- The fourth traveler's body and head retain their material and texture GUIDs. The importer packs smoothness into alpha with zero metallic. The optional travel baker uses existing Lit and cutout templates. Fabric normals import as normal maps. The old Canopy resource now uses the existing foliage Shader Graph with the same atlas and cutoff. Its unused TownLit shader and private includes were removed.
- Removed obsolete pipeline settings and the incompatible Metal graphics-state recording. Until a new recording is made the optional warmup is skipped. For a new trace use a Mac preview development build with `AMHERST_PREVIEW=bridges`, `AMHERST_TRACE=1` and run with `-amherstTest -traceAmherst`. Verify the new capture before storing it in Resources.

## Graphics options and limits

Checked Unity Graphics [URP 17.7.0 source](https://github.com/Unity-Technologies/Graphics/tree/6000.7/staging/Packages/com.unity.render-pipelines.universal) including Lit, Unlit, the pipeline, pipeline asset and camera data, plus [Core](https://github.com/Unity-Technologies/Graphics/tree/6000.7/staging/Packages/com.unity.render-pipelines.core/Runtime) upscaling, STP and FSR utilities.

The menu uses the existing UniversalAdditionalCameraData for off, FXAA, SMAA or TAA. It selects registered upscalers with SetUpscaler and changes the asset render scale. Auto, bilinear, nearest, FSR 1 and STP are filtered by availability and device support. STP uses temporal AA. Sharpness is specific to FSR 1. The benchmark uses the same controls.

Frame generation has no native counterpart here. Its stub and menu entry are gone. No DLSS or vendor frame generation modules were added. Surface Cache GI and screen-space reflections replace the old lighting options. Exponential fog and Gaussian far blur in postcards approximate the older look. Volumetric controls, contact shadows and the old ambient occlusion benchmark switch were omitted. Use `-nogfx15` for comparison.

## Verification and remaining work

- Replayed the list against a separate Git merge-tree result and reproduced the exact tree above. The resolution diff passed whitespace checks. Scans found no remaining HDRP references in game code, assets, packages or project settings. Checked package JSON, material and texture references, resource template names, mesh targets and Python syntax.
- Checked delimiters and preprocessor nesting in 350 C# files with a lexer. Compared method names against both parents for stale calls. These checks do not establish compilation, overload resolution or Unity serialization.
- **Metadata check failed** on the merged tree and on the native parent for the same four folder files. Recover the original Unity-generated metadata or generate it once in the authoritative Unity checkout before landing. The missing paths are `Assets/Resources/TownLight.meta`, `Assets/Town.meta`, `Assets/Town/Light.meta` and `Assets/Town/Settings.meta`. No GUIDs were invented. Several source rigs, motion clips and poses for the earlier travelers have metadata only in this checkout. Use the populated asset store for builds and any re-bake.
- Unity and a C# compiler were unavailable. No import, player build, runtime, screenshot or performance result is proven.

## Running checks for Unity 6000.7.0f1

1. Import with the full asset store. Run the metadata check again. Build with `BuildAmherst.Mac`, `BuildWindows.Player` and `BuildServer.Linux`. Start the server without graphics, connect two clients and verify traffic, missions and saves.
2. Compare noon, dusk, rain and night with and without `-nogfx15`. Inspect glass, motorcycle normals, the fourth traveler, shop lights, mission fades, radar arrows, police flashes, race cars and canopy transmission. Check player builds for stripped variants, pink surfaces and raw-buffer errors.
3. Cycle graphics presets, AA and upscalers, save and reopen. Test camera cuts and moving traffic for temporal trails. Try `-gfxSet upscaler=unity.stp,mode=2` on supported hardware. Run `-amherstTest -detail -gfxDrive 60` and the shot benchmark with `-gfxBench -gfxMenu`. Measure the 60 fps target on a 16 GB M1 Pro.
4. Test wheel landings, high-speed impacts, passing a parked car and blocked ramps. Compare building silhouettes and positions with the native parent.
