# Town sound

Everything one hears in Amherst and Hadley on an autumn day, made by the code in this folder. No recordings.

| Read | For |
|---|---|
| `SOUND.md` | the plan on one page: layers, levels, voices |
| `INTEGRATE.md` | how to put it into the game |
| `STUDY.md` | how other open-world games do it, with sources |

| File | What it is |
|---|---|
| `bank/` | 273 sounds in 48 kHz, 16 bit, mono FLAC (48 MB, lossless), and `bank.json` with loops, variants and loudness |
| `scenes/` | fifteen minutes to listen to, one per scene, OGG stereo (7.6 MB) |
| `mix.json`, `map.json`, `reverb.json` | levels and rules; 247 areas, 197 places, 112 lines; 15 spaces |
| `rooms.json`, `lake.json` | what sounds where in ten rooms and at Lake Wyola |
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
| `python3 src/make_rooms.py FOLDER`, `python3 src/make_lake.py FOLDER` | `rooms.json`, `lake.json`. The folder holds the json files of `town/interiors/out` or `town/lake/out`; needed until those branches are on `main` | seconds |
| `python3 src/check.py` | renders the 15 scenes to `wav/` and runs all 53 checks | 2 min |
| `python3 src/listen.py` | `scenes/*.ogg` | seconds |
| `python3 src/pictures.py` | `review/*.png` | seconds |

The scenes come out of the same C# core the game would run, asked the way the game would ask. Engine speed, gears, load and slip of the cars come from `town/vehicles/physics`. The boat of scene 11 is a recording of the lake branch's own `Skiff` (`tool/ride.csv`).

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
| 11 boat trip | −21 | **four excerpts**: ramp and launch; start and full throttle over a windy lake; landing at a dock; dusk with a loon and one frog |
| 12 diner | −31 | in from the street; griddle, plates, the jukebox gets a coin, two more guests |
| 13 garage | −28 | impact wrench, ratchet, compressor, and out again |
| 14 library | −35 | fire, clock, pages, wind outside |
| 15 traffic jam | −29 | a driver sleeps at a green light: tap, annoyed, long; then a small collision |

## What the checks prove, and what they cannot

Proved here: no clipping, no clicks (planted ones are all found), loops that close, loudness, 408 footsteps of which no two in a set are alike by more than .49, none repeated within two steps, engines in tune with their speed, reverbs that decay as written, 32 voices at most, 2.5 % of one core with all 32 voices and no memory taken while running. The cost was measured in this container, not on the Mac the game runs on.

**Nobody has listened to any of this.** Whether a sound is what it claims to be, whether it is pleasant for an hour, and whether the balance is right need an ear. Least sure, worst first:

1. **Voices** (`people/campus`, `cafe/room`; scenes 04, 08). Murmur made of pulses and formants can sound like water or like a machine.
2. **Animal calls** (`bird/crow`, `bird/goose`, `bird/jay`; scenes 01, 09). Pitch and rhythm are right on paper; the voice may be a toy.
3. **Engines pulling hard** (V8 in scene 10, twin in 07). Firing order and pitch are right; whether it is an engine or a buzz is a matter of tone.
4. **Steps on hard ground** (scenes 02, 03). They may be too clicky or too loud against the street.
5. **Tyre squeal and near thunder** (scenes 10, 06). Squeal may whistle; thunder may be a rumble without the crack.

Of the newer sounds, worst first:

1. **The driver's voice** (`driver/oh`, `driver/sigh`; scene 15). Two vowels without a word; may sound like a toy.
2. **The outboard and its start** (`boat/start`; scene 11). May be a lawn mower.
3. **Frogs and loon** (`lake/frogs`, `lake/loon_wail`; scene 11).
4. **Guests talking** (`voices/few`; scene 12). It is the loudest thing in the diner.
5. **Tyre squeal** (`driver/squeal`; scene 15) and the **jukebox and car music** (scenes 12, 15): simple loops that may tire.

By ear too: the level of the town at night, how long the lulls may last, how strong the alley may ring, and how all this sits with the game's own birds, which are not in the scenes.

## Where things come from

| | |
|---|---|
| Surveyed or in the map | roads, farm fields, pond shores, the railway and its crossings, the pond's channel, the falls (from the game), fans and transformers of the placed models |
| Inferred | 130 patches of woods: far from houses, roads and fields, on slopes of 4.5 % and more; four kitchen fans beside kitchen doors; that the campus tower strikes every hour |
| From the branches `town/lake` and `town/interiors` | shores, docks, brooks and the dam; outlines, floors, furniture and doors of the ten rooms |
| Inferred | the frogs' coves, where brooks come in; the months of frogs and loons. That loons call on Lake Wyola itself was not confirmed |
| Invented | how loud and how often anything sounds in the rooms, the walls' damping, the music, the drivers' patience; which 64 shop doors have a bell, that two churches strike every third hour, ten gardens with a leaf blower, the brook at the trailhead, one flock of geese, train times |

- All four bells hang in the buildings that carry their names in `src/map.json` and in the records.
- 25 placed fans and transformers stand more than 1.5 m inside the outline of a building in the records. They are left silent; `src/make_map.py` lists them.
- `specs.json` has no motorcycle and no scooter yet. Their engines, and the motorcycle's weight, power and gears in scene 07, are invented.
- There is no train in the game, so it is never started within 350 m of the player.
- The job named a bar. None of the ten rooms is one, so there is no bar sound.
- The songbirds, owl and near crickets of the game are not repeated here.
