# Roadmap

Updated 2026-12-25, 5:25 PM. Kept current at every release and whenever something moves in or out of a build.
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

## Tasks

The tasks live in GitHub issues, one owner each: [all open issues](https://github.com/Amherst-Studio/workspace/issues). State and details are kept there. This file keeps the order.

### Our order

1. Phone, rides and cars: [rides that stop early](https://github.com/Amherst-Studio/workspace/issues/42), [car on its roof](https://github.com/Amherst-Studio/workspace/issues/43), [crash freeze](https://github.com/Amherst-Studio/workspace/issues/44), [flat cars](https://github.com/Amherst-Studio/workspace/issues/41)
2. Light: [plain light first](https://github.com/Amherst-Studio/workspace/issues/39), then [white houses](https://github.com/Amherst-Studio/workspace/issues/45)
3. [One downtown block to GTA V level](https://github.com/Amherst-Studio/workspace/issues/40), with the [downtown ground](https://github.com/Amherst-Studio/workspace/issues/47). The owner approves it before anything spreads
4. [Both teams' work in one game](https://github.com/Amherst-Studio/workspace/issues/61)
5. Finished work into the game: [ordinary streets](https://github.com/Amherst-Studio/workspace/issues/48), [Hadley shops](https://github.com/Amherst-Studio/workspace/issues/50), [walk-in shops](https://github.com/Amherst-Studio/workspace/issues/51), [downtown edges and mall lots](https://github.com/Amherst-Studio/workspace/issues/49), [sports fields](https://github.com/Amherst-Studio/workspace/issues/54), [campus ground](https://github.com/Amherst-Studio/workspace/issues/53), [University Village](https://github.com/Amherst-Studio/workspace/issues/55)
6. [Drivers and pedestrians in one mind](https://github.com/Amherst-Studio/workspace/issues/52)
7. Later: [Lake Wyola and the boat](https://github.com/Amherst-Studio/workspace/issues/56), [other vehicles](https://github.com/Amherst-Studio/workspace/issues/57), [new people](https://github.com/Amherst-Studio/workspace/issues/58), [hand-made downtown buildings](https://github.com/Amherst-Studio/workspace/issues/59), [movement test](https://github.com/Amherst-Studio/workspace/issues/46)
8. All the time: [faster game builds](https://github.com/Amherst-Studio/workspace/issues/60)

### Ashwin

- [Graphics and lighting](https://github.com/Amherst-Studio/workspace/issues/62)
- [Windows](https://github.com/Amherst-Studio/workspace/issues/63)
- [Triumph](https://github.com/Amherst-Studio/workspace/issues/64)
- [Police, car theft, health and money](https://github.com/Amherst-Studio/workspace/issues/65)
- [16 activities as missions](https://github.com/Amherst-Studio/workspace/issues/66)
- [Town sound](https://github.com/Amherst-Studio/workspace/issues/67)
- [Radio, minimap and shops](https://github.com/Amherst-Studio/workspace/issues/68)
- [Side jobs, races, stunts, hidden finds](https://github.com/Amherst-Studio/workspace/issues/69)
- [Fourth playable person](https://github.com/Amherst-Studio/workspace/issues/70)
- [Stock market](https://github.com/Amherst-Studio/workspace/issues/71)

Lighting is worked on by both on purpose (owner, Dec 25): [ours](https://github.com/Amherst-Studio/workspace/issues/39) and [Ashwin's](https://github.com/Amherst-Studio/workspace/issues/62) are compared later.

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
| Code change into the game | about 40 seconds |
| Full game build | 2 to 3 minutes, about 14 when a shared shader changed, plus waiting |
| Full release test round | about 27 minutes |
| Waiting for the test slot when five jobs share it | 15 to 20 minutes each time |
| Compiling all ordinary houses | about 25 minutes (expected, first full run on this Mac) |
| Packing the town map | about 1 minute |
| Checking and merging a cloud result | mostly 1 to 15 minutes, up to 90 when several wait |
