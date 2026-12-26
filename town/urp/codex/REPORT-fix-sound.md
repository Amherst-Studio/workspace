# Sound

The patch targets Amherst-Studio/game at `eb62545f350a2dc847edefa857cb51c139b2effc` on `feature/urp-native`, Unity 6000.7.0f1 and URP 17.7.0.

## What changed

`BuildAmherst.Ready()` calls `AmherstSoundSetup.Apply()` to create `Assets/Resources/AmherstSound.mixer` in Unity. For Play Mode before the first build, run **Amherst → Create sound mixer**. Later runs validate existing group and snapshot names and preserve edits. The patch contains the generator and no prebuilt mixer. The generator uses reflection for Unity's internal editor authoring APIs. The player uses public audio APIs.

| Group | Sounds |
| --- | --- |
| Engine | Player motor, passenger ride hum and door |
| Traffic | Road, tyres, impacts, roof rain and distant vehicles |
| Nature | Wind, leaves, water, rain, insects and birds |
| People | District crowd voices |
| Phone | Calls, keypad clicks, alerts and the interface chime |
| Horn | Traffic and player horns |

The procedural voices still run in code. Each output has independent buffers and gain smoothing. Three pooled 3D sources share a single blast clip and a double tap clip generated once at startup from the original 420/520 Hz horn, harmonics and envelopes. Unity handles direction and distance at the honk position. Pitch variation now changes duration slightly. A fourth simultaneous honk replaces a playing one.

## What looks and sounds different

No visual changes. Traffic, Nature, People and Horn share an Exterior group. The mixer fades between these settings over 250 ms of unscaled time. Engine and Phone stay clear of the exterior filter.

| Snapshot | Exterior gain | Low-pass cutoff | Master gain |
| --- | ---: | ---: | ---: |
| Outside on foot | 0 dB | 22 kHz | 0 dB |
| OpenCar | −2.5 dB | 8 kHz | 0 dB |
| Coupe in chase view | −5.2 dB | 3.2 kHz | 0 dB |
| Cabin in the coupe's hood view or as a passenger | −7.5 dB | 1.7 kHz | 0 dB |
| Menu | −6 dB | 1.7 kHz | −16 dB |

The menu lowers the mix while explicit mute still silences it. The menu levels are initial tuning choices. The separate procedural outputs now limit peaks individually, so overlapping sounds may differ in level. Use `-noSoundMixer` to compare without the mixer and with the old menu mute. Spatial horns remain active. If the mixer is missing, the game logs a warning and uses the combined procedural output. The silent `-audioProbe` still captures combined procedural samples before Unity mixing, so it cannot verify the snapshots.

## Verification

Read the [tagged Unity editor mixer source](https://github.com/Unity-Technologies/UnityCsReference/tree/6000.7.0f1/Editor/Mono/Audio/Mixer/Bindings), [editor bindings](https://github.com/Unity-Technologies/UnityCsReference/tree/6000.7.0f1/Modules/AudioEditor/ScriptBindings), [runtime bindings](https://github.com/Unity-Technologies/UnityCsReference/tree/6000.7.0f1/Modules/Audio/Public/ScriptBindings) and Unity 6000.7 documentation for [routing](https://docs.unity3d.com/6000.7/Documentation/ScriptReference/AudioSource-outputAudioMixerGroup.html), [spatial blend](https://docs.unity3d.com/6000.7/Documentation/ScriptReference/AudioSource-spatialBlend.html) and [snapshot transitions](https://docs.unity3d.com/6000.7/Documentation/ScriptReference/Audio.AudioMixerSnapshot.TransitionTo.html).

A second clean depth-one clone with LFS smudging disabled passed `git apply --check`, `git apply --index` and `git diff --cached --check`. All 19 patched files matched the working clone byte for byte. Static checks matched all six runtime group names and five snapshot names to the generator and checked C# delimiter balance.

Unity and a C# compiler were unavailable. I could not compile, generate or reload the mixer, run the game probes, listen to transitions or measure performance on an M1 Pro. In Unity, run the generator twice, inspect all six group meters, and compare walking, both cars, passenger rides, menu and mute. Check overlapping horns on both sides of the listener and listen for clipping during simultaneous rain, braking and impacts.
