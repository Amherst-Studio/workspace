# Glass and shop windows

The patch targets game `feature/urp-native` at `eb62545f350a2dc847edefa857cb51c139b2effc`. I used Unity 6000.7.0f1 and URP 17.7.0 as the source and documentation targets. I could not run the editor here.

## What changed

- **Shops12Glass** uses an opaque URP Unlit Shader Graph. UV0 supplies shop kind, seed and width. UV1 supplies metres along and up the storefront. The graph retains the eight kinds of room, two depths of displays, lamps, posters, weather reflections, distance fog and the existing closing and reopening formulas.
- **ShopWindows** uses the MarketGlass URP Unlit Shader Graph. Its Resources material keeps queue 2975, alpha one and depth writes. The three Neighborhood materials and the residential clone retain their sky, weather, room modes, pane IDs and hour controls. Both shop graphs use file-based Custom Function nodes for the procedural ray intersections and furnishing patterns. Stock Lit has no inputs for these packed IDs or multiple virtual depths. Unity supplies the rendering passes.
- **HomeGlass** uses stock URP Lit with additive blending and realtime emission. Fabric still selects kit windows by rank and store hours. Painted shell glass has a separate light mesh, built when each cell streams in, with UVs into a point-filtered 16 by 16 rank map. Only a change in the active rows or columns rewrites the map. The daytime geometry and palette remain intact.
- **NightPane** uses stock URP Lit with realtime emission for older house sashes. The existing night probe's house hash, empty-house cutoff, floor shares, window numbers and TV timing drive the light batch. The town submesh is a special case. A triangle can span several rooms without individual window UVs. A URP Lit Shader Graph called TownPanes selects those rooms per pixel on the original world grid and feeds Emission and Alpha. This preserves the grid without cutting up the buildings.
- The original three material GUIDs remain unchanged. The new graphs have materials in Resources. The four replaced ShaderLab files and their metadata are removed. No packages, building assets or editor-generated assets are required.

## Expected differences and build checks

These are predictions from the code. I could not compare rendered frames.

- The shop layouts and hours should match. Check glass at grazing angles and in fog. Shop graphs and kit overlays bias depth toward the camera. Painted overlays sit 14 mm out along the face normal. World-grid and market glass undo the bias for room selection.
- The kit light maps use four tint and four brightness levels. Curtains, lamp gradients, blind height, TV flicker and the 256-pixel sash mask may look less detailed. If the usual Sashes texture is missing the mask defaults to white. Lit fog, exposure and distant brightness can differ. The CPU house hash can differ at the last bits from GPU arithmetic, potentially switching individual older windows.
- Compare with `-nopaneglow` to suppress the additive pane layers while keeping the room schedules and porch lights. Existing `-noshops12`, `-noshopfronts`, `-nohomewindows` and `-nonighthomes` controls remain. Check dusk, closing time, after midnight and 07:00. Check nearby and far shell switches and the old house street.
- The two kit families now assemble visible lit triangles into reusable CPU batches for stock Lit. Profile the mesh uploads, extra shell meshes and one-time sash readback on the target hardware. I could not verify 60 fps, shader import or variant retention, C# compilation, realtime GI, flicker or the player build. Run the existing `-amherstTest -detail -nightProbe` and `-shops12Probe` in the build environment.

## Checks run

I generated the patch with `git diff --binary origin/feature/urp-native`. A second clean depth-one clone at the same revision passed `git apply --check --whitespace=error` and an actual indexed apply. All 36 paths including deletions matched, and regenerating the binary diff produced identical bytes.

Static checks on both trees covered graph object references, port directions and function signatures, material shader GUIDs, Lit states, closing expressions, balanced C# and HLSL delimiters, 277,695 shell rank and threshold combinations, and 10,000 mathematical inversions of the world-grid depth shift. These checks do not compile Unity assets.

I consulted the [Unity 6000.7 Lit reference](https://docs.unity3d.com/Packages/com.unity.render-pipelines.universal@17.7/manual/lit-shader.html), [URP 17.7 source](https://github.com/Unity-Technologies/Graphics/tree/6000.7/staging/Packages/com.unity.render-pipelines.universal) including Lit.shader, BaseShaderGUI, LitGUI, UniversalTarget and the Lit and Unlit passes, and [Shader Graph Custom Function documentation](https://github.com/Unity-Technologies/Graphics/blob/6000.7/staging/Packages/com.unity.shadergraph/Documentation~/Custom-Function-Node.md).
