# Town rendering repairs

The patch targets feature/urp-native at eb62545f350a2dc847edefa857cb51c139b2effc. It changes scripts only.

## What changes on screen

No intended visual change. Materials, shaders, geometry, pose order, shadows and motion vectors stay the same. Camera GPU occlusion can skip eligible hidden renderers using current and previous depth. Compare a drive around corners with and without `-noocclusion` to check for missing geometry. Performance can regress where little is hidden.

- Rooflines, Skyline, Flora13, Grass9, YardCover, TreeShadows, Fleet and Roadside now pass lists directly to ten draws, removing nine copies. Unity takes count then start. Both tree passes share a range. Fleet retains 511 matrices or 200 dual poses per batch. Roadside retains 511 and the other loops retain the 1023 buffer length. YardCover still fills arrays directly for shrubs and beds. Explicit instanced submissions do not automatically become Resident Drawer objects.
- Neighborhood.OnDestroy calls NightRelease alongside NightTownRelease when tearing down all squares. Window kits and the night arm mesh are shared across squares. NightBlockRetired still drops only the retiring square's lamps.
- BuildAmherst.Ready already calls UrpSetup.Apply. Run Amherst/URP settings for an existing editor project before comparing. The checked-in asset starts with camera occlusion off and setup saves it on. Before scene load Valley.Off("occlusion") disables it for the run, leaving instanced drawing enabled. Classic mode and tests that default to classic also opt out.

## Eligibility audit

- Graphics and quality settings select TownURP or inherit the default. Its sole renderer GUID matches TownRenderer. Setup selects Universal Forward+, SRP Batcher, Instanced Drawing and Keep All BRG variants. It disables macOS static batching and sets raw mesh buffers. The new check asks URP to validate every renderer (non-null Universal with Forward+ or Deferred+), checks active quality, batcher, occlusion and tile-only off, and logs failures. Amherst.unity disables Enlighten realtime GI.
- TownRenderer has tile-only off. The chase camera is a Game camera. URP also permits Scene View and Preview, rejects Qualcomm vendor 0x5143 and requests depth automatically. TownURP already requests depth and uses 1x MSAA.
- The intended M1 Pro macOS Metal player is outside the GLES, VisionOS and Qualcomm exclusions. Unity also requires compute support, raw BRG buffer support and the OccluderDepthDownscale kernel. Raw mesh settings alone cannot prove these. Unity checks the active pipeline, drawer instance and mode, editor play or edit permission and import-worker state. A headless setup log cannot verify the player GPU.
- Searched Amherst scripts for probe anchors, proxy volumes, custom sorting, visibility/render callbacks, TextMesh, Animator, drawer opt-outs, dynamic occlusion overrides, animated LOD fades and shadow matrix overrides. No active overrides found in that search. GroundLayers, Fabric glass and Neighborhood pond use SetPropertyBlock and may fall back. Check actual MeshRenderers in the Rendering Debugger for supported property values, DOTS_INSTANCING_ON variants, valid mesh/material/shader assignments, at most 128 slots, default sorting, probe settings, animation-controlled visibility, parent exclusions and dynamic occlusion. Skinned renderers are outside this path. Imported assets and runtime assignments remain unverified.

## Deletion evidence

Ran whole-word searches across tracked text including serialized files, scripts and strings. Reproduce each row with `git grep -nIw NAME eb62545f350a2dc847edefa857cb51c139b2effc` for each listed name. Lines refer to the base in Assets/Amherst.

| File | Name and line | Result |
| --- | --- | --- |
| Hooks.cs | GameCamera 183, SunLight 184, GroundHeight 186, GroundPoint 188, StandingPoint 191, OpenPage 272 | One declaration each |
| NeighborhoodHooks.cs | ResidentCells 89, LampPoses 115, PolePoses 117, SignalPoses 128, Elements 139, WindowGlass 143, LampLens 144, NewLit 147, Scratch 150, Passing 152 | One declaration each |
| NeighborhoodHooks.cs | Roadside 118 | Only callers were LampPoses and PolePoses. Wayside.cs 194 is an error string |
| Lighting.cs | LineWord 62 | Declaration only. Reads arguments if called, with no caller or switch dispatch |

Repeated the search after applying. Only the Wayside string remains. Reviewed reflection sites and preserved Unity callbacks including Solid8Driver.Boot. No test or probe files changed. The discarded Fleet matrices and poses arrays and Roadside Scatter.batch were used only for the replaced copies and draw ranges in their respective scopes.

## Verification and sources

Generated with `git diff --binary origin/feature/urp-native`. A fresh depth-one file-transport clone of the clean game commit passed git apply --check, actual application, git diff --check and byte comparison of the regenerated diff. Checked range arithmetic for empty, boundary, multiple and partial batches at all three sizes. Unity was unavailable and LFS smudging was skipped. Compilation, player switches, visual parity, drawer participation, mesh lifetime and M1 Pro frame times remain untested.

- [Unity 6000.7.0f1 Graphics.cs](https://github.com/Unity-Technologies/UnityCsReference/blob/6000.7.0f1/Runtime/Export/Graphics/Graphics.cs)
- [URP 17.7 runtime](https://github.com/Unity-Technologies/Graphics/tree/6000.7/staging/Packages/com.unity.render-pipelines.universal/Runtime) including Data/UniversalRenderPipelineAsset, UniversalRenderPipeline, UniversalRendererData, UniversalRenderer and UniversalRendererRenderGraph
- [Core drawer and validator](https://github.com/Unity-Technologies/Graphics/tree/6000.7/staging/Packages/com.unity.render-pipelines.core/Runtime/GPUDriven)
- [Camera occlusion](https://docs.unity.com/en-us/engine/6000.7/manual/analysis/graphics-performance-profiling/in-urp/gpu-culling), [drawer requirements](https://docs.unity.com/en-us/engine/6000.7/manual/analysis/graphics-performance-profiling/in-urp/reduce-draw-calls-urp/reduce-rendering-work-on-cpu/gpu-resident-drawer) and [renderer exclusions](https://docs.unity.com/en-us/engine/6000.7/manual/analysis/graphics-performance-profiling/in-urp/reduce-draw-calls-urp/reduce-rendering-work-on-cpu/gpu-resident-drawer-exclusion-reasons-reference)
