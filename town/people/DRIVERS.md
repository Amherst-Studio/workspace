# The drivers

Answers [`TRAFFIC.md`](TRAFFIC.md). Drivers with somewhere to go, who know the law, in one world with the people. The rules are the default. A small network for the soft part exists as an option; it did not beat the rules.
Before and after, five minutes of the main downtown junction: `review/main-junction.gif`. All numbers: `review/cars.txt`, `review/law.txt`.

## Result

Unseen scenes of 10 minutes, 96 people, about 50 cars, the same people for both; downtown / central campus. "Today" is the copy of the game's drivers.

| | today | new |
|---|---|---|
| touches of a person and a moving car, 240 scenes each | 15 / 8 | 4 / 0 |
| the same per 1,000 crossings | 0.13 / 0.12 | 0.03 / 0 |
| wait at a kerb, worst, s | 504 / 383 | 44 / 54 |
| wait at a kerb, median, s | 2.3 / 5.2 | 1.7 / 3.3 |
| standing at the kerb for cars, s per person-hour | 89 / 79 | 23 / 28 |
| cars that stood on a crossing for 2 s | 47,474 / 9,945 | 1,200 / 265 |
| cars into each other | 508 / 1,309 | 31 / 66 |
| cars taken away because they were stuck | 4,355 / 5,160 | none |
| standing over 20 s without a red light, times | 12,409 / 15,104 | **32,536 / 16,129** |
| the longest of these, s | 600 / 574 | 245 / 191 |
| average speed, km/h | 19.3 / 24.6 | 13.3 / 15.9 |
| red lights run, per car-hour (24 scenes) | 0.14 / 0 | 0 / 0 |
| stop signs run or rolled, per car-hour | 10.7 / 0.01 | 0 / 0 |
| people on a crossing not let pass, per car-hour | 3.8 / 2.0 | 0.05 / 0.04 |
| over 5 mph too fast, per car-hour | 3.2 / 18 | 0 / 0 |
| hard braking per km | 10.7 / 8.9 | 0.28 / 0.17 |
| wait at the line of a side street, worst, s | 15 / 29 | **182** / 75 |
| cars an hour through the main downtown junction (24 scenes) | 969 | **927** |
| time per tick, people and cars, ms (with the once-a-second work) | 0.16 / 0.11 (0.30) | 0.19 / 0.13 (0.34) |

**Not reached** (bold above): standstills over 20 s are not gone, there are more of them downtown; the main junction passes 4 % fewer cars; one side street waited three minutes; and touches fell to a sixth, not a tenth.
The reason is mostly the law itself: these cars stop at signs, let people cross and wait outside a full junction; today's do not, and those that get stuck are taken away.
In the 720 scenes run with the final settings (the 480 above, 120 from 9000, 120 from 3000) there were 9 touches. In one of them the driver had the last chance, beside the street; none was a driver's fault on a crossing.

**Two cars that hold each other for good**: none. The longest ring of cars waiting for each other was 16 s, also in 16 simulated hours without a break (before the last change of the lamp times).
**A car that never moves** in the lane, at a line or in a junction, 105 scenes: half of those behind it are past it after 4 to 21 s, nine of ten within 46 s, the longest wait was 116 s. 15 cars were still standing over 90 s at the end of a scene, for whatever reason.

**The network** (`Soft13.cs`, 426 weights, one for walkers and drivers): it only scales comfort, within narrow limits: distance kept, pulling away, braking, the gap beyond the least one, a walker's pace and swerving. Trained for 17 minutes, a quarter of what was planned; its gain in training went up and down around zero.
On unseen scenes people walk faster (1.24 against 1.10 m/s) and cars hardly (13.3 against 13.1 km/h), but four to seven times as many people were not let pass and they stood longer at the kerb. So it stays an option: read it with `Soft13.Read` and set `people.soft` and `drivers.soft`.

## Files

| File | What |
|---|---|
| `lanes.py` -> `out/roads.bin` | the lane graph of the whole map, with limits, lamps, signs, ranks, bays, bus stops, kinds of vehicle |
| `csharp/Roads13.cs` | reads it; crossings and signposts of one area |
| `csharp/Drivers13Core.cs` | way, lamps, right of way, junctions, people, following, the step |
| `csharp/Drivers13Life.cs` | kinds of driver, bays, getting in and out, buses, passing bicycles, sirens |
| `csharp/Drivers13Others.cs` | cars the game moves itself; going round one that never moves |
| `csharp/Soft13.cs`, `out/soft.bin` | the optional network |
| `csharp/People13Core.cs` | the people, see `INTEGRATE.md` |
| `csharp/Test/` | the tests, a copy of today's drivers, an independent judge of the law (`Law.cs`) |

## Use

```csharp
// on a background thread, once for the map (Read) and once per area (Crossings, then Signposts: about a second)
Roads13 roads = Roads13.Read(streamOf("roads.bin"));
roads.Crossings(area);  roads.Signposts(area);            // area: the Area13 of the people

var drivers = new Drivers13Core(roads, people.world, area, seed) { people = people, focusX = playerX, focusY = playerY };
drivers.Start();                                          // puts up to `most` (52) cars around the player

// ten times a second, in this order
people.world.Car(slot, x, y, heading, speed);             // only the game's own cars: the player's, a broken-down one
people.Step(townClockMinutes);
drivers.focusX = playerX;  drivers.focusY = playerY;  drivers.hourNow = hour;
drivers.Step();                                           // writes the car half of people.world

// every frame: draw cars between world.before[96 + i] and world.now[96 + i], as the people
```

- **Slots** 0..63 are records 96..159 of the shared world. `kindOf[i]` is an index into `roads.vehicle` (name as in `town/vehicles/specs.json`), `world.now[96 + i].id` stays with the car.
- **The game's own cars**: `drivers.Own(slot, true)` keeps a slot for one, `Own(slot, false)` gives it back. Take slots from the top (63, 62 ..). Drivers see it on every lane it covers, stand behind it, go round it when it has not moved for 6 s and the other lane is free, or turn off before a street that is blocked.
- **`intent`**: `Yield` (I let you cross), `MyTurn` (I have waited long, please let me), `TurnLeft`, `TurnRight` (the signal lamps), `Stop`, `Park`, `Go`. `why[i]` says what a car stands for (names in `Drivers13Core.Why`).
- **Lamps**: `Light(street, left)` gives 0 green, 1 yellow, 2 red. The game's lamps must show these; `roads.lampX, lampY` are the places. Signs: `roads.rule[street]`.
- **Bays**: `bayTaken[b]` is 0 for a free bay, else the number of the car in it or on its way to it, and `bayKind[b]` its kind: draw a parked car there. Set `bayTaken[b] = -1` before `Start` where the game has a parked car of its own.
- Limits: 64 cars, one player. No memory is asked for after `Start`, nothing is static but constants, the same seed gives the same traffic.

## How it works

**Junctions.** A car goes in only with a *claim* on its whole way through, up to a place behind the junction and its crossings that has room for all of it. Claims are numbered; where two ways touch, the later number waits. The room behind is counted truthfully: cars that stand, cars still rolling, cars that have a claim but are not there yet.

**Why no two cars can hold each other for good.** The oldest claim waits for nobody but people, so it leaves, and then the next one is the oldest. Before the claim, the law decides who goes first; it speaks of pairs, and three pairs can make a ring (A is right of B, B of C, C turns left before A). So once two cars have stood for 6 s one strict order holds: longer standing first, then the lower number. An order has no rings. Cars and people take turns in the same way: after 9 s one side goes. No car is ever taken away.

**People.** At each crossing: whoever is on my half or within 10 feet of it goes first; also who steps out; and, as a courtesy, who waits at the kerb. When cars have stood for 9 s for a stream of people they get a turn of 7 s, and people who are still at the kerb let them. Nobody stops on a crossing: a car waits before it until there is room behind.

**A car that never moves.** After 6 s behind it the first in the row goes round when the other lane is free for long enough; after 25 s those who come towards it let it. After 25 s in a street that does not empty, a driver takes another way out of the next junction. Who goes round one at a junction keeps the whole junction for that time.

**Going somewhere.** Ways by travel time to one of the exits of the map, a far street in town, or a free bay (30 % of the trips, where there is one). Who parks gets out and walks on into town as one of the people; who wants to drive off comes out of a house and walks to the car. Buses serve the mapped stops, bicycles keep right and are passed with 4 feet of room.

**Kinds of driver**: usual, hurried, careful, new licence, lost, at work: `Manners` in `Drivers13Life.cs`. The lapses are numbers there: a hurried one rolls a stop sign at up to 1.3 m/s (3 mph), some signal late. The law layer never reads the kind.

## The law, and where it is in the code

Read on the state's own pages: [General Laws, chapter 89](https://malegislature.gov/Laws/GeneralLaws/PartI/TitleXIV/Chapter89), [chapter 90](https://malegislature.gov/Laws/GeneralLaws/PartI/TitleXIV/Chapter90), and the RMV [Driver's Manual](https://www.mass.gov/doc/english-drivers-manual/download). This is a game's reading of them, not legal advice.

| Rule | Section | Code |
|---|---|---|
| red and yellow light | c. 89 s. 9; manual | `Light`, `MayEnter` |
| right on red after a full stop, giving way (a quarter of drivers never do) | c. 89 s. 8 | `MayEnter` |
| stop sign: full stop at the line, then give way | c. 89 s. 9 | `Decide` (`stopped`, `signDone`) |
| four-way stop: in the order of stopping, then from the right | manual | `Outranks` |
| yield sign | c. 89 s. 9 | `MayEnter` |
| no sign: who comes from the right goes first | c. 89 s. 8 | `Outranks` |
| a left turn waits for who comes towards it | c. 89 s. 8 | `Outranks` |
| those in a rotary go first | c. 89 s. 8 | `Outranks` (`level`) |
| driveways and lots give way to the street, after a stop | manual | `lanes.py`, `Outranks` |
| do not enter a junction without room behind it, even on green | c. 89 s. 9 | `MayEnter` |
| people on a crossing: my half, or within 10 feet of it | c. 89 s. 11 | `People` |
| no passing a car that stands at a crossing | c. 89 s. 11 | `Decide`, `GoRound` |
| do not drive onto a crossing without room beyond it, even on green | c. 89 s. 11 | `Decide` |
| people in the street elsewhere | c. 90 s. 14; manual | `Someone` |
| keep right; stay in the lane; change only when it is safe | c. 89 s. 1, 4, 4A, 4B | lane graph, `Change` |
| passing on the left, only with room, and back again | c. 89 s. 2 | `Passed`, `GoRound` |
| at least 4 feet from a bicycle | c. 90 s. 14 | `Beside`, `Passed` |
| emergency vehicle: to the right-hand edge and stand | c. 89 s. 7, 7A | `Sirens` |
| signal before turning (manual: 100 feet) | c. 90 s. 14B | `Decide` |
| speed: posted, else 30 mph where houses stand close, 40 elsewhere; 20 at schools | c. 90 s. 17 | `lanes.py`, `Free` |
| one-way streets, turn lanes | as mapped | `lanes.py` |

Not done: school buses with flashing lights (there are none), left on red between one-way streets (drivers just wait), U-turns except at a dead end.

## Out of the data, and invented

9,388 streets with 17,812 directions, 52,109 tracks, 7,450 places where ways meet, 58 sets of lamps, 41 ways out of the map.

- **Speed limits**: 2,128 streets from the survey, 165 from the town's zones, 3,141 by the statute, 50 on motorways inferred, and 3,904 service roads at 15 mph *invented*.
- **Signs**: 166 stop and yield signs are mapped. *Inferred*: 657 stops of a lesser street at a greater one, 1,922 at driveways, 30 yields on ramps, 41 at rotaries. `roads.inferred` marks them.
- **Lamps**: the places are mapped, the times are *invented*: green 7 to 40 s by demand, yellow 3.5 s, all red 1.2 s, an own green for left turns of 5 to 10 s.
- **Bays**: 1,988 of the 12,470 mapped bays lie beside a mapped lane and can be used, 42 of them downtown and 48 on the central campus. The others need the lanes inside the lots, which nobody has mapped.
- **Vehicles**: mass, power, wheelbase, steering and governor from `town/vehicles/specs.json`; length, width, braking, share of the traffic *invented*, and the bicycle altogether.
- **All** kinds of driver and their shares, the 30 % who park, the 25 % of emergency vehicles with a siren, all waiting times above. No plate, name or house number is used.

## `roads.bin` (2.6 MB, the whole map)

Little-endian, `'R13L'`, int32 version (1), int32 size unpacked, int32 size packed, then raw deflate of the following. cm = int32 centimetres; u8, u16 unsigned.

```
int nodes     each: cm x, y   u8 arms   u8 1 = a way out of the map
int streets   each (one per direction): int from, to, first lane   u8 lanes, mph, rank, rule, inferred, axis of the lamps   u8 bits: 1 rotary 2 school 4 service 8 one-way
              u16 number of the name   u16 lamps + 1 (0 none)   u16 half width in cm          rule: 0 none 1 signal 2 stop 3 all-way 4 yield 5 driveway
int tracks    each: u8 kind (0 lane, 1 ahead, 2 left, 3 right, 4 round)   lane: int street, number from the middle; else: int lane before, lane after
              u16 points   cm x, y of the first, then differences
int pairs     ways through a junction that touch: int way, way   u16 from, to on the one, from, to on the other (cm)   u8 same end + 2 x only for a long vehicle
int lamps     each: cm x, y
int bays      each: cm x, y   int heading x 10,000   int lane   cm along it   cm to its right
int stops     each: int lane   cm along it
int vehicles  each: u8 length, name   11 float: length width wheelbase acceleration brakes hardest-brakes sideways power/kg top-speed turning-radius share
```
`python3 lanes.py` makes it from `src/map.json`, `src/road-survey.json`, `src/town-speeds.json`, `src/transit.json`, `src/parking.json` and `town/vehicles/specs.json`.
Roads: map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0; `out/roads.bin` is a derived database under the same licence.

## Where this differs from the brief

- **The network is far smaller and does less** than the brief allows (60,000 weights). What is left once the law is code is comfort; how near two hesitating cars come to each other is decided by the strict order, because only that can be proved free of rings.
- **Homes, shops and campus as goals** are streets and bays, not buildings: only few bays can be reached from a mapped lane.
- **The people's own network** (`mind.npz`) was not trained again with these drivers.
- Measured on a cloud machine with .NET 8, not on an M1 and not in Unity.

## Tests

```
dotnet run -c Release --project town/people/csharp/Test                      everything that must hold, about 2 minutes
  ... -- cars 3000 60 rules now [-new] [-soft town/people/out/soft.bin]      touches, waits, standstills; -new: these drivers, else today's
  ... -- law 3000 24 [-new] [-hour]                                          broken laws by kind, braking, side streets, rings
  ... -- blocked 24 4000                                                     a car that never moves: mid-lane, at a line, in a junction
  ... -- junction 24                                                         cars an hour through the main downtown junction
  ... -- learn <file> <minutes>                                              trains the network
python3 town/people/film.py                                                  the moving picture
dotnet build town/people/csharp/Core                                         C# 9, .NET Standard 2.1, warnings as errors
```
The judge in `Law.cs` looks only at where cars and people are, not at what the drivers think.
