# Roadmap

Updated 2026-12-25, 1:50 PM. Kept current at every release and whenever something moves in or out of a build.
Times are only given where past work gives a basis for them (see the end).

## Sprint 14: aimed at about 4:00 PM today

| Piece | State | Must be true to ship |
|---|---|---|
| New town map: Home Depot, Mountain Farms, Lowe's, Big Y, Stop & Shop, Fieldstone, new house styles, Hadley heights | Houses compiling, 8,092 of about 12,000 | No hand-made building replaced; no roof worse than before |
| Lighting: sky, exposure, contact and far shadows, cloud shadows | Shaded streets good; noon downtown and golden hour still weak | Visible at a glance; 1 ms per frame or less; no stutter |
| New trees and shrubs | Built; three checks open | Crash, solid and movement checks pass by 2:30 |

Steps: 2:15 map packed · 2:45 cutoff · 3:00 combined build · 3:10 to 3:45 full test and comparison with GTA V · 4:00 in Applications.
If lighting or trees miss the cutoff, the map ships without them.

## Next: Sprint 15

| Order | Piece | State | What is missing |
|---|---|---|---|
| 1 | Phone and the maroon Highlander ride | Ride works at all six places | 12 failed checks; about 5 ms per frame unexplained; car sticks behind the player's own car |
| 2 | Downtown ground: alleys, parking, sidewalks | Built | Frame cost not proven (0.5 to 2 ms); dark alleys |
| 3 | Sports fields | Built | One build, three pictures, frame cost |
| 4 | Triumph at Cherry Lane, rideable | Model and riding physics done | Not started in the game: rider, crashes, walls |

## After that (order can change)

| Piece | State | Waits for |
|---|---|---|
| UMass campus ground | Code ready, never run in the game | Downtown ground |
| Locked downtown models: roofs, backs, glass | Measured, not started | Owner's go-ahead |
| Drivers and pedestrians in one mind, traffic law | Core works outside the game; cloud work goes on | Putting the core into the game |
| Town sound | 166 sounds and mixer done | Owner's ear on five clips; putting it into the game |
| Things to do: 16 activities | Rules done outside the game | People, drivers and phone in the game |
| Walk-in shops | Cafe and pizza counter built, bookshop begun | Review after the first four rooms |
| Curbs, sidewalks, driveways, lawns | 16 streets drawn, cloud work goes on | Review |
| Mall lots | Begun | Review of pull request 33 |
| Lake Wyola and the boat | Ground, roads, trees done; houses half done | Map extension |
| 19 other vehicles, the white Acura | Models or sizes done | Vehicle core in the game |
| University Village townhouses, larger Hadley shops | Next cloud jobs | Allowance reset, 4:10 PM |
| New people (MetaHuman) | Plan written | Test without downloads first, then owner's approval of any download |

## Waiting for the owner

- Go-ahead for the locked downtown models.
- Which of the five sound clips sound fake.
- Anything in the house pictures that looks wrong for Amherst.

## What limits the pace

1. **One game test at a time on the Mac.** This is the tightest limit. Cloud sessions do not help with it.
2. **The shared allowance**, which resets every five hours.
3. Checking and merging finished work.

## How long things have taken

| Work | Measured |
|---|---|
| Playable build to playable build | 3.5 to 6.5 hours (Sprints 10 to 13) |
| One game build | 3 to 5 minutes, plus waiting |
| Full release test round | about 27 minutes |
| Waiting for the test slot when five jobs share it | 15 to 20 minutes each time |
| Compiling all ordinary houses | about 25 minutes (expected, first full run on this Mac) |
| Packing the town map | about 1 minute |
| Checking and merging a cloud result | mostly 1 to 15 minutes, up to 90 when several wait |
