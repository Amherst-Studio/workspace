# Crash and tyre particles

Base `feature/urp-native` at `eb62545f350a2dc847edefa857cb51c139b2effc`. Apply `fix-particles.patch` at the game repository root. Run with `-noparticles` for the previous simulation and rendering. The comparison path keeps the old code and allocates its particle buffers only when selected.

## What changed

Seven reusable world-space Unity Particle Systems take individual emissions from the existing crash and wheel logic. The caps remain 96 per crash kind and 220 per tyre kind. Unity handles movement, drag, gravity, rotation, size and alpha. The game advances active systems with its existing time step so pause and warm-up use the same clock as before. Crash warm-up clears the systems afterward. Disposal removes their objects and runtime materials.

| Effect | Rendering and expected appearance |
| --- | --- |
| Tyre smoke, dust and spray | URP Particles/Lit with the original grain and falloff, depth softening and near-camera fade. Puffs turn and grow. Smoke and dust rise while spray falls. Sun and local lights replace the previous uniform night tint. |
| Impact dust and radiator steam | URP Particles/Lit with the existing irregular mask. Edges soften against opaque surfaces and widening clouds fade away instead of shrinking at the end. |
| Sparks | URP Particles/Unlit with velocity-stretched, soft orange streaks in place of tiny solid wedges. They bounce, shorten and fade. |
| Glass | URP Particles/Lit on the existing irregular chip mesh. Chips turn around the up axis with speed, settle on static road colliders and fade near the end of the original 1.8–3.6 second lifetime. They do not tumble or rebound as far as before. |

Collision uses the streamed physics surfaces instead of a fixed height sampled at birth. Drag, saturation at the particle cap, fog and lighting can differ from the old loops. Camera shake, hazard lights, wheel and impact conditions, burst counts, steam timing and skid strips retain their existing logic.

`BuildAmherst.Ready()` and entry into Play Mode prepare four material templates in `Assets/Resources/Fx`. The generator uses URP's material inspector functions for transparent blending, depth and camera fade keywords and build inclusion. Existing assets keep their names and GUIDs. The patch contains the generator, not editor-generated materials.

## Verification

- Checked the [6000.7.0f1 C# source](https://github.com/Unity-Technologies/UnityCsReference/tree/6000.7.0f1/Modules/ParticleSystem), [Emit](https://docs.unity.com/en-us/engine/6000.7/script-reference/unityengine/particlesystem/emit), [Simulate](https://docs.unity.com/en-us/engine/6000.7/script-reference/unityengine/particlesystem/simulate), [collision documentation](https://docs.unity.com/en-us/engine/6000.7/script-reference/unityengine/particlesystem/collisionmodule), [URP 17.7 shaders](https://github.com/Unity-Technologies/Graphics/tree/6000.7/staging/Packages/com.unity.render-pipelines.universal/Shaders/Particles) and [material editor source](https://github.com/Unity-Technologies/Graphics/tree/6000.7/staging/Packages/com.unity.render-pipelines.universal/Editor/ShaderGUI).
- Passed Git whitespace checks, delimiter and new GUID checks. Compared the source methods for crash triggers, shake, hazards, chip geometry, tyre sources and strip drawing against the base. Applied the patch with `git apply --check` and `git apply --index` in a second shallow clone. Its staged binary diff matched the patch byte for byte.
- Unity was unavailable. No C# compilation, material generation, player build, visual comparison or M1 Pro frame-time test ran. In Unity, compare a dry burnout under street lamps, wet rear spray, loose ground, a scrape and a hard frontal impact with and without the switch. Check glass on slopes and bridge decks, overlapping bursts at the cap, pause and resume, warm-up cleanup and depth fading in the built player.
