# Humanoid movement

The patch targets feature/urp-native at eb62545f350a2dc847edefa857cb51c139b2effc. It is ready for editor testing. Visual and performance parity remain unverified.

## Build and compare

BuildAmherst.Ready calls Homecoming.BakeMotion. The same function is available under Amherst → Bake humanoid motion. It writes avatars and humanoid clips to Assets/Resources/Motion, preserving existing asset IDs on rebake. The manifest enables Unity 6000.7's core Animation Rigging 6.7.0 package. Unity must resolve the lockfile on first open.

**Local input required.** The game ignores Assets/Resources/Afterhours/People/poses0.bytes, poses1.bytes and poses2.bytes. Only their metadata is tracked. The bake warns and skips each missing Traveler. The existing CastRig constructor still requires those local TravelBake files to start the game, including in legacy mode. Use the build checkout with those files present. No substitute recordings or generated Unity assets are in the patch.

Run the same route with default settings and with `-oldmotion`. The latter keeps the binary player and original reach solver. Classic mode and `-nomotion` also disable native playback. For the test harness include `-detail` so Valley does not force classic mode. Repeat with `-folk9Player` for the alternate gait.

## Changes and expected differences

- The bake samples the existing Traveler, Folk9 and Move10 decoders at their original normalized phases. It converts each skeleton pose to body and muscle curves through HumanPoseHandler. The seated driver retains the original gesture attenuation. A masked climb clip samples the existing torso bend over the reach, pull and stand phases.
- A manual Playables graph mixes clips on each active rig. The distance clock, gait weights, contact bytes, toe pins and stair targets remain in game code. The stair layer changes upper-body swing while the legs retain the distance phase. A walking phone user can keep the phone gesture. Humanoid retargeting can change wrist roll, stride shape, seat height and finger curl. I could not see these differences in a running build.
- A reusable TwoBoneIKConstraint solves one player or cabin limb at a time. This preserves the order of pelvis correction, hand placement, prop alignment and finger posing. A missing solver or tip error of 5 mm or more falls back to the old reach calculation. Terrain and ledge targets, landing corrections, transition limits and ragdoll recovery are still procedural.
- Crowd mesh sharing, update scheduling and the crowd foot solver remain in place. Graphs advance only on requested poses. The old data still loads for metadata, fallback, initialization and ragdoll poses. Native clips and graphs add memory and may change CPU cost.
- NativeMotion.Attach accepts a character with its own valid humanoid Animator avatar. Its Begin, Add, Upper and Apply methods use humanoid clips without Rocketbox paths. The game's CastRig, face, contact and ragdoll adapters still require the current named skeleton. A differently named character needs an adapter for those systems.

## Checks

I parsed all 54 Folk9 and six Move10 clips, checked both sets in both files for identical bone order and verified all 54 source names on the 15 prefabs. I ran git diff --check, applied the binary diff with git apply --check --index and git apply --index in a fresh shallow local clone at the same commit, then compared its staged binary diff byte for byte. The manifest parses. These checks do not compile C#.

Unity was unavailable. I could not run package resolution, avatar creation, clip import, retargeting, the movement probes or an Apple Silicon build. Before retiring the switch, compare planted toe drift, footfall timing on stairs, seat and wheel alignment, phone grip, high and low mantles, fall and car-impact recovery, and crowd frame time and allocations on the M1 Pro at fixed quality. The 60 fps target and no-regression requirements are unconfirmed.

## Version references

- [Unity 6000.7.0f1 AvatarBuilder source](https://github.com/Unity-Technologies/UnityCsReference/blob/6000.7.0f1/Modules/Animation/ScriptBindings/AvatarBuilder.bindings.cs) and [layer mixer source](https://github.com/Unity-Technologies/UnityCsReference/blob/6000.7.0f1/Modules/Animation/ScriptBindings/AnimationLayerMixerPlayable.bindings.cs)
- [6000.7 human pose coordinates](https://docs.unity3d.com/6000.7/Documentation/ScriptReference/HumanPoseHandler.GetHumanPose.html)
- [6000.7 core package](https://docs.unity3d.com/6000.7/Documentation/Manual/com.unity.animation.rigging.html) and [6.7 RigBuilder API](https://docs.unity3d.com/Packages/com.unity.animation.rigging@6.7/api/UnityEngine.Animations.Rigging.RigBuilder.html)
