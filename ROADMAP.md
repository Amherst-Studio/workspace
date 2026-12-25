# Roadmap

Updated 2026-12-25, 3:40 PM. Kept current at every release and whenever something moves in or out of a build.
Times are only given where past work gives a basis for them (see the end).

## Sprint 14: preview in Applications since 2:46 PM

New town map, new trees and new lighting. One full playthrough passed. Open before the final version:

| Fault | Found by |
|---|---|
| Car stays on its roof after scraping three walls (passed in Sprint 11) | Crash test |
| A freeze of 1.4 seconds in one crash | Log of the owner's own play |
| Movement test: some checks fail | Movement test |
| Most new houses look white | Pictures |

Owner's verdict: no noticeable jump in lighting, still looks like previs.

## Next: Sprint 15

| Order | Piece | State | What is missing |
|---|---|---|---|
| 1 | Phone and the maroon Highlander ride (owner's choice, Dec 25) | Preview in Applications since 3:38 PM; 105 of 111 checks pass; no measurable slowdown | Cars look flat next to their renders: add clear coat and reflections of the surroundings (owner, Dec 25). Rides from Hampshire Mall and the car park stop in the lane before the pin and the car does not leave; one jump when let out early; one overlap with a person at UMass |
| 2 | One downtown block finished to GTA V level: the Subway and Bank of America corner. Road, brick, dirt, haze, reflections, lit windows, clutter, traffic | Not started | The owner approves the block before anything spreads to the rest of town |
| 3 | Triumph at Cherry Lane, rideable | Model and riding physics done | Not started in the game: rider, crashes, walls |
| 4 | Sports fields | Built | One build, three pictures, frame cost |

The downtown ground (alleys, parking, sidewalks) is built and joins the block in row 2.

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
