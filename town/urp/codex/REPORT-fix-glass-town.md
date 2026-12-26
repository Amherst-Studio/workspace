# Town glass, part 1

Base is game feature/urp-native at eb62545f350a2dc847edefa857cb51c139b2effc. Apply fix-glass-town.patch from the game root with git apply. The report stays in workspace.

## What changed

All six requested surfaces use Unity URP Lit. Existing material names and GUIDs stay in Resources. The shader variants are serialized there. No new package, Shader Graph or handwritten shader is required.

- FabricGlass uses smooth opaque Lit with a generated map of painted panes, curtains, blinds and bars. Shell UV0 selects the pane and its lighting rank. The associated HomeGlass night overlay also moved to Lit so the normal night path can emit. A point-filtered emission mask follows the existing house and window thresholds. Kit instances are grouped by lit state for the glass draw. Standing pieces change materials when the schedule changes.
- MarketGlass uses opaque Lit with different tints for shops, classrooms and homes. Residential panes have a curtain map. Window keys select emission, including shop closing times. LitGlow uses realtime direct and indirect emission flags for Surface Cache.
- AutoGlass uses transparent Lit with preserved specular highlights. Fleet windows use 0.71 alpha and the driver glass uses 0.36. Rain softens driver reflections. Cabin no longer searches the trees to simulate reflections.
- ShelterPane uses two-sided transparent Lit with a mipmapped safety dot band. Phone14Glass uses the same transparent template with two-sided rendering and the original car colour and alpha table for the inside view.
- FabricWear is a wall, roof and sill overlay. It uses low-smoothness transparent Lit with generated stain maps and no SSR contribution. It leaves glass, signs and shopfronts clear.
- Lighting.cs opts the gameplay volume into opaque and transparent SSR. This adds a transparent prepass and can affect other transparent materials. The existing sky and probe lighting supply the fallback. Removed two obsolete shader records from the Metal warm-up collection. A fresh player trace is needed to capture the new variants.

## Expected differences and comparison

Reflections now follow the camera, sky and visible scene. Off-screen tree silhouettes, simulated shop and classroom parallax, individual windscreen beads and the front/rear driver opacity gradient are gone. Curtain and sash patterns repeat, window light is more uniform within each pane, and the coverage of lit rooms may differ. Weathering uses tiled UVs and simpler stains, losing ground-height and orientation detail. No building geometry was changed.

Use -notownglass for rougher plain Lit glass and opaque-only SSR, -nomirrors to disable SSR, -nobounce to compare GI, -noglassday for plain Fabric panes, and -noweathering to remove wear. These comparisons do not restore deleted shaders.

## Checks and limits

A second depth-one, LFS-smudge-disabled clone at the same commit passed git apply --check, actual application, git diff --check and a byte-for-byte comparison of the resulting binary diff. Checked all four material YAML records, Lit GUIDs, instancing, glass smoothness and reflections, transparent blend and depth state, emission flags, all 256 atlas indices and remaining references to the seven deleted shader GUIDs. The graphics collection still parses and only the two affected entries changed.

Unity was unavailable. No import, C# compilation, player build, screenshots, Metal warm-up or M1 Pro performance test ran. Check day and dusk at near/far transitions, window light on nearby walls with bounce enabled, and transparent sorting and SSR from both sides of the shelter and inside each car. Surface Cache capture and refresh, particularly on streamed and instanced meshes, remain unverified.

## Version references

- [Unity 6000.7 Lit manual](https://docs.unity3d.com/6000.7/Documentation/Manual/urp/lit-shader.html) and [RenderMeshInstanced](https://docs.unity3d.com/6000.7/Documentation/ScriptReference/Graphics.RenderMeshInstanced.html)
- [URP 17.7.0 source](https://github.com/Unity-Technologies/Graphics/tree/6000.7/staging/Packages/com.unity.render-pipelines.universal) including Lit.shader, LitInput.hlsl, BaseShaderGUI.cs, GlobalIllumination.hlsl and ScreenSpaceReflectionVolumeSettings.cs
- [Unity 6000.7 emission flags](https://github.com/Unity-Technologies/UnityCsReference/blob/6000.7/Runtime/Export/Graphics/GraphicsEnums.cs)
