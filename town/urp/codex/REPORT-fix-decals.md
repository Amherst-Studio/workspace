# Worn streets

The patch targets Amherst-Studio/game feature/urp-native at `eb62545f350a2dc847edefa857cb51c139b2effc`. Apply it at the game root. With restored assets in Unity 6000.7.0f1, run **Amherst → URP settings** before Editor play. The Apple Silicon build runs the same setup through BuildAmherst.Ready. Compare the same route with **-nodecals**. Classic mode and -noroadwear also skip the projectors.

## Expected appearance

Near the player, paved roads, alleys and parking areas pick up muted brown stains, dark oil drops, thin branching cracks, heavier tar seams and rectangular repairs. Seams and patches tend to follow street headings. The original pavement, road paint, parking details and skid marks are unchanged. These are expected changes from the code. I could not render the result here.

## Implementation

* Editor setup bakes five 128 × 128 mipmapped RGBA textures in C# as subassets of instanced Resources materials. They use URP 17.7's shipped Decal Shader Graph via Runtime/Materials/Decal.mat, with Base_Map assigned and Normal_Blend zero. No shader lookup, new package or external art is needed.
* Each 144 m tile worker uses a fixed coordinate seed and a jittered grid. It checks the enclosing footprint against surveyed asphalt or legacy raster and apron data, walk and kerb masks, road widths, overpasses, building footprints, available wall segments, paint triangles and the lot renderer's records. Ambiguous edges are skipped. Projectors follow the local terrain triangle and extend 2 cm to either side.
* The Roadwear hooks reuse up to 96 projectors, selecting nearby marks after 4 m of movement or tile changes. Unity fades them from 28 to 40 m. The pool searches out to 46 m and returns projectors on retirement. The switch skips planning and projection. The renderer feature remains installed for both runs.
* TownRenderer uses Forward+ with **Screen Space**, Low normal reconstruction and decal rendering layers off. On Apple tile-based GPUs this avoids requiring DBuffer targets and a depth-normal prepass just for decals. Low uses one depth sample for reconstruction. Other renderer features may still request a prepass. This is the expected lowest-cost configuration for this path, pending a Metal profile.

## Checks and limits

A second depth-one, LFS-smudge-disabled clone at the same commit passed git apply --check --index, actual indexed application and git diff --cached --check. Its staged binary diff matched the patch byte for byte. Both new meta GUIDs were unique. Independent numerical checks matched the road paint height interpolation at 10,000 test points. Reading all 39,891 lots10.bin records confirmed the lookup margin for the measured lot geometry and the oriented bounds for 1,171 islands.

Unity, the complete streamed ground and paint data, and an M1 Pro were unavailable. I could not compile or run the game, verify asset generation and build stripping, inspect screenshots, or measure frame time. Screen Space can affect any opaque surface inside the projection volume. Exclusion relies on mapped geometry and conservative margins. Check hand-built areas, crossings, tight kerbs, steep triangle boundaries and transitions between streamed tiles for leakage or clipping. Revisit the same route after unloading it to compare placement, and check a dense lot for fading under the pool cap.

## Version references

* [Unity 6000.7 Decal Renderer Feature manual](https://docs.unity3d.com/6000.7/Documentation/Manual/urp/renderer-feature-decal-reference.html)
* [URP 17.7.0 package](https://github.com/Unity-Technologies/Graphics/blob/6000.7/staging/Packages/com.unity.render-pipelines.universal/package.json), [renderer settings](https://github.com/Unity-Technologies/Graphics/blob/6000.7/staging/Packages/com.unity.render-pipelines.universal/Runtime/RendererFeatures/DecalRendererFeature.cs) and [projector](https://github.com/Unity-Technologies/Graphics/blob/6000.7/staging/Packages/com.unity.render-pipelines.universal/Runtime/Decal/DecalProjector.cs)
* [Default material](https://github.com/Unity-Technologies/Graphics/blob/6000.7/staging/Packages/com.unity.render-pipelines.universal/Runtime/Materials/Decal.mat) and [Decal graph](https://github.com/Unity-Technologies/Graphics/blob/6000.7/staging/Packages/com.unity.render-pipelines.universal/Shaders/Decal.shadergraph)
