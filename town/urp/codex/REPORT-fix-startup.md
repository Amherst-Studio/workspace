# Startup lighting

Apply `fix-startup.patch` at the game repository root. The base is `feature/urp-native` at `eb62545f350a2dc847edefa857cb51c139b2effc`, Unity 6000.7.0f1 and URP 17.7.0.

## Build and play

`BuildAmherst.Ready()` calls `BakeStartupLighting.Ensure()`. It reuses a valid asset or creates `Assets/Resources/TownLight/StartupLighting.asset`, saves its four subassets, reimports it and checks it. For direct Editor play before the first build, run **Amherst → Bake startup lighting** once. Run it again after changing the formulas. The generated asset is outside the patch.

The game loads the asset at the start of `Homecoming.Start()`, before the recoverable lighting hooks. A missing asset, either missing cookie, invalid peak or mean, or missing or incorrectly sized mesh disables the component and calls the game's `Require` helper. It logs the problem and bake command, requests exit code 3 and throws. There is no runtime generator. Teardown leaves the shared assets alone.

## Expected picture

No visual change intended. Both 256 × 256 linear RGBAHalf cookies retain the black border, bilinear filtering, clamp mode and no mipmaps. Each has its own peak candela and weighted mean for bounce. The default beam stays at 2.6 m with its facing cap. `-noSoftBeam` selects the original 0.68 m beam. Player and oncoming lights keep their intensity scaling.

The 2,600 star quads and moon quad retain their positions, colours, UVs, sizes, indices and bounds. The existing NightSky shader, camera-relative motion, rotation, weather and fades remain in place. The bake retains readable CPU data for serialization, which can increase resident memory compared with the previous upload-and-discard calls.

## Checks

A fresh depth-one clone at the same revision with LFS smudging disabled passed `git apply --check --index`, actual application and `git diff --cached --check`. Its staged binary diff matched the delivered patch byte for byte. Source comparisons matched the beam calculations and mesh construction after accounting for local variable declarations and texture naming. The frame and sky drawing code matched unchanged. Both new script GUIDs were unique.

Unity was unavailable here. Compilation, asset persistence after reopening Unity, player packaging, missing-asset failure, screenshot parity, memory and startup time remain unverified. On the build machine, bake and reopen, build twice to check reuse, then compare the same clear night with default beams and with `-noSoftBeam`. Test a missing subasset in a disposable Editor copy before entering Play directly because build preparation repairs missing data.

## Unity references

- [6000.7.0f1 AssetDatabase bindings](https://github.com/Unity-Technologies/UnityCsReference/blob/6000.7.0f1/Modules/AssetDatabase/Editor/ScriptBindings/AssetDatabase.bindings.cs) and [Resources bindings](https://github.com/Unity-Technologies/UnityCsReference/blob/6000.7.0f1/Runtime/Export/Resources/Resources.bindings.cs)
- [6000.7 AddObjectToAsset](https://docs.unity3d.com/6000.7/Documentation/ScriptReference/AssetDatabase.AddObjectToAsset.html), [Resources.Load](https://docs.unity3d.com/6000.7/Documentation/ScriptReference/Resources.Load.html) and [Texture2D.Apply](https://docs.unity3d.com/6000.7/Documentation/ScriptReference/Texture2D.Apply.html)
- [URP 17.7.0 LightCookieManager](https://github.com/Unity-Technologies/Graphics/blob/6000.7/staging/Packages/com.unity.render-pipelines.universal/Runtime/LightCookieManager.cs) and [URP asset cookie settings](https://docs.unity3d.com/Packages/com.unity.render-pipelines.universal@17.7/manual/universalrp-asset.html)
