# Screens

The patch targets Amherst-Studio/game `feature/urp-native` at `eb62545f350a2dc847edefa857cb51c139b2effc`, Unity 6000.7.0f1 and URP 17.7.0. Apply it from the game root with `git apply /path/to/fix-screens.patch`.

## What changed

- The dashboard, loading screen, maps, journal, pause menu, search, phone apps, call banners and ride overlay use UI Toolkit. Runtime UI documents share a theme and USS. The screen panel uses the original 1280 × 720 minimum layout and scales to the smaller dimension. Text uses the existing Barlow 600 and 800 and Yellowtail 400 fonts. Reusable elements keep the original paint order. HUD hooks, pond prompts and timing no longer wait for an IMGUI repaint.
- Menu clicks, map panning, wheel zoom and right-click pins use Toolkit events. The existing phone input still receives display-pixel hit rectangles. The keyboard, search text input, ride state machine, routing, seat controls and camera logic are unchanged.
- The second panel draws the 236 × 516 phone display at a minimum of two pixels per layout unit, increasing with display scale. The overlay and the model use the same render texture. The model keeps the existing URP Lit material from `Resources/Fx/LitEmissive`, its `_EmissionMap` and day/night brightness. The phone document is disabled when hidden. No package, shader or editor-generated asset is required.

## What should look different

The arrow rotates with heading instead of stepping five degrees. The small and full maps draw a continuous stroke with rounded joins. The phone route follows the actual ride track points, including partial end segments. The existing map images and phone icon textures still have their original resolution limits.

The hand model previously showed wallpaper. Its glass now shows the current app. The walker is hidden in the passenger cabin, so the patch places the handset relative to the selected seat, using the same model. It also places it beside the steering wheel in the player's car and in front of the camera in first-person walking view. These positions are estimates. The panel still slides up on the right. Font metrics, line breaks, truncated names, corner edges and tint may differ slightly.

Use `-noScreens` for a visual comparison with the stepped arrow, overlapping route dots and hand-only wallpaper model. Both modes use UI Toolkit. For a full IMGUI comparison use the base revision.

## Checks and limits

- Ran `git diff --check` and exported `git diff --binary origin/feature/urp-native`. In a second clean depth-one clone with LFS smudging disabled at the same commit, ran `git apply --check --whitespace=error`, then applied with `--index --whitespace=error`. The staged diff passed its whitespace check and all 16 files matched the working copy byte for byte.
- Checked the changed scripts for balanced delimiters and remaining IMGUI calls. Compared display strings in source order, allowing for the USS ellipsis and internal resource names. Checked new GUIDs for collisions. Exercised the phone placement and texture sizing formulas at nine display sizes from 640 × 360 to 7680 × 4320, including portrait and ultrawide, at five lift positions. Checked cursor-centered zoom algebra.
- Unity is unavailable in this environment. I could not compile or import the project, run the phone probe, inspect rendered frames, test live controls or verify 60 fps, the 0.5 ms phone budget or allocations on M1 Pro. Check the model for clipping, orientation and brightness in hand and both passenger seats, especially while looking around. Check long messages, search, drag and pin, ride changes, clean postcards and window resizing in Play mode.

## Version references

- [Unity 6000.7 panel settings](https://docs.unity3d.com/6000.7/Documentation/Manual/UIE-Runtime-Panel-Settings.html) and [theme style sheets](https://docs.unity3d.com/6000.7/Documentation/Manual/UIE-tss.html)
- [6000.7.0f1 panel and document source](https://github.com/Unity-Technologies/UnityCsReference/tree/6000.7.0f1/Modules/UIElements/Core/GameObjects), [text measurement](https://github.com/Unity-Technologies/UnityCsReference/blob/6000.7.0f1/Modules/UIElements/Core/TextElement.cs) and [Painter2D](https://github.com/Unity-Technologies/UnityCsReference/blob/6000.7.0f1/Modules/UIElements/Core/Renderer/UIRPainter2D.cs)
- [URP 17.7.0 source](https://github.com/Unity-Technologies/Graphics/tree/6000.7/staging/Packages/com.unity.render-pipelines.universal) including Lit.shader, LitInput.hlsl and UniversalRenderer.cs
