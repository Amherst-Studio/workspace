# Town sound

Everything one hears in Amherst and Hadley on an autumn day, made by the code in this folder. No recordings.

| Read | For |
|---|---|
| `SOUND.md` | the plan on one page: layers, levels, voices |
| `INTEGRATE.md` | how to put it into the game |
| `STUDY.md` | how other open-world games do it, with sources |

| File | What it is |
|---|---|
| `bank/` | 166 sounds in 48 kHz, 16 bit, mono FLAC (28 MB, lossless), and `bank.json` with loops, variants and loudness |
| `scenes/` | ten minutes to listen to, one per scene, OGG stereo (5.1 MB) |
| `mix.json`, `map.json`, `reverb.json` | levels and rules; 247 areas, 197 places, 112 lines; eight spaces |
| `csharp/` | the core for the game: C# 9, no Unity types. Mixer, director, engine, tyres, reverb |
| `tool/` | runs that core outside Unity: engine loops, scenes, cost |
| `src/` | makes the bank and the map, checks, draws |
| `review/` | spectrum pictures and `checks.json` |

## Run it

Python 3 with numpy, .NET SDK 8; matplotlib and Pillow for the pictures, ffmpeg for the OGG copies. From this folder:

| Command | Does | Time |
|---|---|---|
| `python3 src/build.py` | the bank; `src/build.py step/wood` only what starts so | ½ min |
| `python3 src/make_map.py` | `map.json` | seconds |
| `python3 src/check.py` | renders the ten scenes to `wav/` and runs all 38 checks | ½ min |
| `python3 src/listen.py` | `scenes/*.ogg` | seconds |
| `python3 src/pictures.py` | `review/*.png` | seconds |

The scenes come out of the same C# core the game would run, asked the way the game would ask. Engine speed, gears, load and slip of the cars come from `town/vehicles/physics`.

## The scenes

| Scene | LUFS | What happens |
|---|---|---|
| 01 home street, 8:00 | −32 | out of the door, over grass and leaves, a neighbour drives past, then standing still |
| 02 downtown, noon | −28 | walking, traffic, a bus, shop doors, noon from the towers |
| 03 alley, night | −34 | steps between walls, a kitchen fan, crickets far off |
| 04 campus between classes | −31 | crowded paths, a bicycle, the tower at noon |
| 05 drive, home to downtown | −27 | **three excerpts**, 22, 19 and 19 s, because the 3.9 km take longer than a minute; the window goes down in the last |
| 06 storm in the woods | −24 | rain, gusts, lightning at 340 m, running |
| 07 motorcycle, farm fields | −17 | through the gears, oncoming cars, a slower stretch |
| 08 cafe out of the rain (my choice) | −27 | the door shuts the street out |
| 09 pond at dusk (my choice) | −31 | geese, crickets, falls, a freight train far away |
| 10 hard drive, V8 (my choice) | −17 | full throttle, gravel, slides, horn, three bumps, engine off |

## What the checks prove, and what they cannot

Proved here: no clipping, no clicks (planted ones are all found), loops that close, loudness, 374 footsteps of which no two in a set are alike by more than .49, none repeated within two steps, engines in tune with their speed, reverbs that decay as written, 32 voices at most, 1.9 % of one core with all 32 voices and no memory taken while running. The cost was measured in this container, not on the Mac the game runs on.

**Nobody has listened to any of this.** Whether a sound is what it claims to be, whether it is pleasant for an hour, and whether the balance is right need an ear. Least sure, worst first:

1. **Voices** (`people/campus`, `cafe/room`; scenes 04, 08). Murmur made of pulses and formants can sound like water or like a machine.
2. **Animal calls** (`bird/crow`, `bird/goose`, `bird/jay`; scenes 01, 09). Pitch and rhythm are right on paper; the voice may be a toy.
3. **Engines pulling hard** (V8 in scene 10, twin in 07). Firing order and pitch are right; whether it is an engine or a buzz is a matter of tone.
4. **Steps on hard ground** (scenes 02, 03). They may be too clicky or too loud against the street.
5. **Tyre squeal and near thunder** (scenes 10, 06). Squeal may whistle; thunder may be a rumble without the crack.

By ear too: the level of the town at night, how long the lulls may last, how strong the alley may ring, and how all this sits with the game's own birds, which are not in the scenes.

## Where things come from

| | |
|---|---|
| Surveyed or in the map | roads, farm fields, pond shores, the railway and its crossings, the pond's channel, the falls (from the game), fans and transformers of the placed models |
| Inferred | 130 patches of woods: far from houses, roads and fields, on slopes of 4.5 % and more; four kitchen fans beside kitchen doors; that the campus tower strikes every hour |
| Invented | which 64 shop doors have a bell, that two churches strike every third hour, ten gardens with a leaf blower, the brook at the trailhead, one flock of geese, train times |

- All four bells hang in the buildings that carry their names in `src/map.json` and in the records.
- 25 placed fans and transformers stand more than 1.5 m inside the outline of a building in the records. They are left silent; `src/make_map.py` lists them.
- `specs.json` has no motorcycle and no scooter yet. Their engines, and the motorcycle's weight, power and gears in scene 07, are invented.
- There is no train in the game, so it is never started within 350 m of the player.
- The songbirds, owl and near crickets of the game are not repeated here.
