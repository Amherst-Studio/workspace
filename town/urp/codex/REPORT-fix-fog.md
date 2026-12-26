# Sun rays and ground mist trial

Base is feature/urp-native at eb62545f350a2dc847edefa857cb51c139b2effc.

## Setup and comparison

Run Amherst.Town.UrpSetup.Run with Standalone selected before building. The first invocation preserves existing symbols and adds VOLUMETRIC_FOG. Allow Unity to recompile (start a new invocation in batch mode). Run setup again or build with BuildAmherst.Mac, whose Ready step calls setup again. Check that the feature list includes VolumetricFogRendererFeature. A build made during the initial define change cannot be relied on to include rays.

UrpSetup registers the feature on the saved renderer alongside GI and reflections so Unity can include its resources. Lighting checks the town renderer, compute and 3D texture support and adds the global fog override only for -rays with the day rig ready. Classic mode and -norays take precedence. Without the override the existing exponential fog remains. DayCycle keeps publishing the original visibility and colour for other systems.

## Expected appearance

Compare the same views with and without -rays. Use T to cycle through the day and repeat in rain and valley fog.

- At dawn a denser layer collects below the town centre and thins quickly uphill.
- Noon has thin blue haze. Clear skies around 17:00 increase density and forward scattering for shafts through gaps in shadows.
- At night the sky haze darkens while nearby mist scatters light from existing point and spot lights. Emissive surfaces alone do not light the mist.
- Rain and valley fog raise the layer and increase extinction. The settings follow the existing smooth weather blend.

The trial uses 6.25% resolution per axis, 32 slices and 96 m of lit fog, with analytic height fog beyond. It skips very sparse voxels, light cookies and extra multiple scattering. Watch for stepping, trails around moving lights and a visible transition at 96 m.

## Verification

Checked all 20 override names against the [URP 17.7.0 source](https://github.com/Unity-Technologies/Graphics/tree/6000.7/staging/Packages/com.unity.render-pipelines.universal/Runtime/RendererFeatures/Fog) and checked the [Unity 6000.7 define API](https://docs.unity3d.com/6000.7/Documentation/ScriptReference/PlayerSettings.SetScriptingDefineSymbols.html). Used the matching staging branch, without confirming byte identity with 6000.7.0f1.

Git whitespace checks and git apply --check passed. Applied to a fresh depth-one clone with LFS smudging skipped and reproduced the binary diff byte for byte.

Unity was unavailable. Compilation, resource inclusion, actual appearance, and 60 fps on a 16 GB M1 Pro remain unverified. Check the Frame Debugger for fog passes only with -rays. URP can skip passes if its internal fog resources are missing, which the runtime feature check cannot detect.
