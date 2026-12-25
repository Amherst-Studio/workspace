# How the aluminium boat moves

The model is `town/phone/boat`; this folder makes it float, drive, row, lean, fill, turn over, run up a beach and lie at a rope. Python first, then a C# twin without Unity types, as in `town/vehicles/physics`.

| File | What it is |
|---|---|
| `table.py` | the numbers: hull points, gunwale, masses, seats, propeller and oars out of the model; coefficients. Writes `table.json` and `csharp/SkiffTable.cs` |
| `skiff.py` | the core: `Skiff`, `Input`, `Waves`, `Line` (rope), `Dock` |
| `trials.py`, `test_boat.py` | test rides; 65 tests, the table below (`--md` writes it anew) |
| `test_lake.py` | the boat on the real lake of `../out`: tied up in wind from eight sides, once round the lake, up the ramp |
| `rides.py` | 14 rides as `csharp/test/expected.csv` |
| `poses.py` | poses out of the simulation for a picture |
| `csharp/Skiff.cs`, `SkiffTable.cs` | the C# twin: C# 9, .NET Standard 2.1, floats, no memory per step |
| `csharp/test` | C# against Python, time and memory |

```
cd town/geo && ./run.sh py ../lake/boat/table.py && ./run.sh py ../lake/boat/test_lake.py
cd ../lake/boat && python3 test_boat.py && python3 rides.py
cd csharp/test && dotnet run -c Release
```

## What acts on the boat
- **Water at rest**: the 50 hull points of `boat.json`. Each is a patch that goes under bit by bit; its push is upward only and follows the slope of the waves.
- **Water in motion**: pressure on the skin (little below 1.6 m/s, full above 4.2 m/s: the boat gets up and slides), friction on the wet skin, the bow wave in between, a keel strip against slipping sideways.
- **Outboard**: engine torque by speed, gear 2.08 : 1, propeller 7.7 x 8 inches with thrust and torque by advance. It turns with the tiller, tilts, sucks air when it comes out, and the leg steers a little without power.
- **Oars and paddle**: blades that push only while they are faster than the water; one stroke after the other (`Stroke` 0 to 1 drives the animation: pull until 0.42, then back).
- **People**: weights at their seats who walk at 0.8 m/s to where `To` says. The boat leans and trims by itself.
- **Water inside**: comes in over the gunwale where the lake is higher, stands level inside, weighs, runs to the low side. Foam under the seats keeps the full boat afloat. Past 78 degrees it is over: everyone is in the lake (`Aboard` false), it floats bottom up. `Right()` sets it upright, full; `Bail` empties it.
- **Shore, docks, ropes, wind, waves**: contact with the ground of the lake with friction, the gunwale against dock edges, ropes that only pull, wind on hull and people, four trains of waves from wind and open water.

## Into the game
```csharp
var boat = new Skiff(x, -mapY, heading);           // y grows NORTH here, the map's y grows south
boat.Board(80, SkiffTable.SeatsMotor[0], SkiffTable.SeatsMotor[1], SkiffTable.SeatsMotor[2]);
boat.Waves.Set(wind, windTowardDegrees, 700);      // only when the wind changes
boat.Bottom = nearShore ? ground : null;           // ground height less 158.54
boat.Step(Time.fixedDeltaTime, controls);          // cuts itself into steps of at most 5 ms
```
- z = 0 is the lake at rest: add 158.54 for the game's height. Boat axes: x right, y forward, z up, zero at the keel half way along, as the model.
- If Unity's x is east and its z is north: position `(X, Z + 158.54, Y)`, turn `new Quaternion(-Qx, -Qz, -Qy, Qw)`. Move it as a **kinematic** body, so that Unity's own water or gravity does not act twice.
- Give the water's shader the same waves: height = sum of `Amp sin(Kx x + Ky y - Omega t + Phase)`, with y north and t = `boat.Time`. Then the boat sits in the waves one sees.
- `Docks`: up to 8 near ones out of `docks` in `../out/lake.json` (y with the sign turned). Ropes: from `SkiffTable.BowEye` or `Cleats` to the two `tied` points of the boat in `lake.json`.
- For sounds and effects: `Rpm`, `Thrust`, `BladeLeft/Right`, `Aground`, `PropHit`, `Water`, `Speed`, `Trim`.
- A person who swims, climbs in, or pulls the boat ashore is the game's; `PushX/Y/Z` takes the force.

## Python against C#
14 rides of 20 s (rest, full throttle, bend, two in 7 m/s wind and waves, oars, paddle, walking, four go over, beach, dock, ropes in wind, full of water, astern), at the real place on the map: **1.4 cm** apart at most, 0.14 degrees, 0.006 m/s. A step of 20 ms takes **0.045 ms** at most here (limit 0.15) and no memory.

## On the real lake
Tied up at its place, in 7 m/s wind from eight sides for a minute each: moves 1.0 m at most, never touches the ground. Once round the lake 45 m from the shore, two aboard, 2.4 km: 7 min 46 s, never aground, least depth 0.75 m. Up the boat ramp under oars: it sits still on the concrete. This test also found that the ramp was too steep (53 %); it is 13 % now.

## Against public figures
Goals in brackets with ~ are my estimates, because I found no measurement.

| Test | Goal | Result | Reached | Source |
|---|---|---|---|---|
| 0 aboard: water over the keel, m | 0.07 | 0.07 | yes | BOAT.md |
| 0 aboard: bow up, degrees | 0.17 | 0.16 | yes | BOAT.md |
| 0 aboard: leans right, degrees | 0.1 | 0.1 | yes | BOAT.md |
| 0 aboard: creeps when left alone, m/s | 0 | 0 | yes | must rest |
| 1 aboard: water over the keel, m | 0.07 | 0.07 | yes | BOAT.md |
| 1 aboard: bow up, degrees | 2.03 | 2.16 | yes | BOAT.md |
| 1 aboard: leans right, degrees | 7.1 | 6.45 | yes | BOAT.md |
| 1 aboard: creeps when left alone, m/s | 0 | 0.05 | yes | must rest |
| 3 aboard: water over the keel, m | 0.153 | 0.15 | yes | BOAT.md |
| 3 aboard: bow up, degrees | -1.51 | -1.53 | yes | BOAT.md |
| 3 aboard: leans right, degrees | 6.93 | 5.73 | yes | BOAT.md |
| 3 aboard: creeps when left alone, m/s | 0 | 0.06 | yes | must rest |
| pull at a post, propeller of 8 inch pitch, N | 551 (124 lb) | 557.31 | yes | 1 |
| engine speed at the post, a minute | 3700 to 3800 | 3782.28 | yes | 1 |
| light 14 foot hull (48 kg), 6 hp, 1 aboard, mph | 17.4 by GPS | 17.33 | yes | 2 |
| light 14 foot hull (48 kg), 6 hp, 2 aboard, mph | 16.0 by GPS | 16.08 | yes | 2 |
| light 14 foot hull (48 kg), 6 hp, 3 aboard, mph | 15.0 by GPS | 13.26 | yes | 2 |
| our boat, one of 80 kg, mph | 12 to 17 (owners) | 16.45 | yes | 2, 3 |
| our boat, two, mph | 9 to 16 (owners) | 14.7 | yes | 2, 3 |
| our boat, three of 80 kg, mph | 5 to 16 (owners) | 12.3 | yes | 2, 3 |
| bow rises while it starts, degrees | (~5 to 11) | 9.08 | yes | estimate |
| bow up at full speed, degrees | (~1 to 5) | 1.51 | yes | estimate |
| strays at full speed, tiller almost straight, degrees a second | (under 3) | 0.39 | yes | estimate |
| tiller 15 degrees left: turns right (degrees in 2 s) | more than 20 | 50.05 | yes | BOAT.md |
| circle, tiller 15 degrees, m across | (~15 to 40) | 24.68 | yes | estimate |
| leans into the bend, degrees | (~3 to 18) | 9.58 | yes | estimate |
| ships no water in it, l | 0 | 0 | yes | plain sense |
| runs on after throttle off, m | (~8 to 40) | 37.56 | yes | estimate |
| astern, mph | (~2 to 5) | 4.76 | yes | estimate |
| motor tilted up: no push, N | 0 | 0 | yes | plain sense |
| rowing at ease, knots | (~2 to 3) | 2.02 | yes | estimate |
| rowing hard, knots | 3 to 4 | 3.12 | yes | 4 |
| one oar ahead, one astern: turns on the spot, degrees in 10 s | (~90 to 270) | 206.02 | yes | estimate |
| and stays there, m | (under 2) | 1.12 | yes | estimate |
| towed with 40 N, knots | (~2.6 to 3.4; a narrower boat needs 22 N for 3) | 3.09 | yes | 5 |
| paddle on the right only: turns left | left | 1 | yes | plain sense |
| paddle, changing sides, knots | (~1.2 to 2.5) | 1.83 | yes | estimate |
| one stands 0.15 m to the right: leans, degrees | (2 to 8) | 3.52 | yes | estimate |
| one stands 0.3 m to the right: leans, degrees | (5 to 14) | 7.55 | yes | estimate |
| one stands 0.55 m to the right: leans, degrees | (12 to 35) | 20.03 | yes | estimate |
| walks from the motor to the bow: bow goes down, degrees | (3 to 7) | 4.84 | yes | estimate |
| four rush to one side: goes over | over | 1 | yes | plain sense |
| all in the water | 4 | 4 | yes | plain sense |
| floats bottom up, keel over the water, m | (.1 to .5) | 0.28 | yes | estimate |
| lies still, m/s | 0 | 0.01 | yes | plain sense |
| turned back: upright | 1 | 1 | yes | plain sense |
| and still full, l | (over 300) | 750 | yes | plain sense |
| bailed out with a bucket, 5 l a second, 5 minutes: left, l | (under 60) | 0 | yes | plain sense |
| full of water with two aboard: does not sink (foam under the seats), keel, m | (over -0.6) | -0.32 | yes | 6 |
| and stays upright, degrees | (under 25) | 18.67 | yes | 6 |
| waves at 5 m/s wind over 900 m: height, m | 0.08 (JONSWAP) | 0.08 | yes | 7 |
| their time, s | 1.1 | 1.03 | yes | 7 |
| the four trains add up to that height | 0.077 | 0.08 | yes | own |
| drifts in 5 m/s wind, m/s | (~0.15 to 0.45) | 0.36 | yes | estimate |
| no water comes in, l | 0 | 0 | yes | plain sense |
| against 9 m/s wind, half throttle: pitches, degrees up and down | (2 to 14) | 6.8 | yes | estimate |
| stays dry enough, l | (under 40) | 0 | yes | plain sense |
| runs up a beach: keel on the sand | 1 | 1 | yes | plain sense |
| sticks there, m/s | 0 | 0 | yes | plain sense |
| light wind does not take it off, m | 0 | 0.09 | yes | plain sense |
| one pushes it off, m | (over 1) | 6.83 | yes | plain sense |
| pushed against the dock: side stays at its edge, m | (0 to 0.06 in) | 0.01 | yes | plain sense |
| tied with two ropes, 8 m/s wind off the dock for 2 minutes: farthest, m | (under 1.6) | 0.47 | yes | plain sense |
| hardest pull on a rope, N | (under 600) | 245.04 | yes | plain sense |
| same ride with frames of 1/60 and 1/50 s: apart, m | 0 | 0 | yes | own |

Sources: 1 [static pull of two 6 hp four-strokes at a dock, load cell](https://forums.iboats.com/threads/tohatsu-nissan-6hp-4-stroke-engines.219825); 2 [speeds of 14 foot aluminium boats by GPS](https://forums.iboats.com/goto/post?id=2272256); 3 [other owners' speeds](https://forums.iboats.com/threads/how-fast-does-your-small-ob-push.12517); 4 [rowing speed of a 14 foot boat, an unreviewed draft](https://wikipedia.com/wiki/User:NZMKZ/sandbox.rowing); 5 [drag of a slim 14 foot rowing boat, "slightly less than 5 pounds at 3 knots"](https://theoarcruising.blogspot.com/2017/01/piloting-part-6-rowing-in-wind.html); 6 the US rule that small boats float level when full (33 CFR 183), from memory; 7 the JONSWAP growth curves, from memory. BOAT.md is `town/phone/boat/BOAT.md`.

## Tested, inferred, not proven
- **Tested**: all rows above, the C# twin, the real lake.
- **Inferred**: coefficients of drag, damping, keel and bow wave, chosen so that the speeds fit. The speeds are owners' reports, not a towing test, and they scatter widely: other owners say 7 to 8 mph for the same power. With three aboard the light hull is 12 % slower than reported.
- **Simplified**: no wake and no spray, no waves from other boats, people are weights without arms and legs, the way over (past 45 degrees) is plausible but not measured, foam is a guess.
- **Not proven**: anything in Unity: feel of the controls, time on the M1, look of the boat in the game's water.
