# Rooms one can walk into: the first ten

The stories already send the player to doors that stay shut. These rooms open the ones that matter most, and give an evening in town somewhere to go when it rains. **Every room is my own plausible design.** Outlines and positions come from the public records; what is inside is invented and shows nobody's real shop.

| | room | building | why this one | in the game's stories | way in |
|--:|---|---|---|---|---|
| 1 | **The Lookout**, café (name invented) | `toa-10028`, the yellow house with the porch at Kendrick Park | the first warm room; stands across from Dob's pie truck | `slice`, `overdue`, `nightbus` | door fade |
| 2 | **Antonio's Pizza**, counter | `toa-9591`, North Pleasant Street | a slice after midnight; the narrow room every college town has | late hours after `nightbus`, `slice` | door fade |
| 3 | **Amherst Books** | `toa-9583`, Main Street | quiet, sells maps and books; reading passes time | `professor`, `hunt` | door fade |
| 4 | **Jones Library**, reading room | `toa-9631`, Amity Street | Hattie's book finally goes back | `overdue` ends on its steps | door fade |
| 5 | **The Long Night**, shop (name invented) | `toa-10088`, Triangle Street | open at all hours: cocoa, batteries, goose food | `nightbus`, `stuck` | door fade |
| 6 | **A Little Off**, barber (name invented) | `toa-9689`, behind North Pleasant Street | where the player changes their looks | rewards: hats, scarf | door fade |
| 7 | **The Second Egg**, diner (name invented) | `toa-16782`, Northampton Road | booths, breakfast at any hour | after `rides`, `gameday` | door fade |
| 8 | **Franklin Dining Commons**, hall | `toa-10721`, UMass | the big loud room, to compare with the small ones | `gameday`, `hunt` | door fade |
| 9 | **W.E.B. Du Bois Library**, one study floor | `toa-15029`, UMass | the tower everybody sees; a view over the valley | `professor`, `hunt` | door fade, by lift |
| 10 | **The Patient Wrench**, garage (name invented) | `toa-9264`, South Whitney Street | paint and repair for the player's car | `couch`, `stuck`, `shine` | door fade |

They differ on purpose: a house, a slot 4 m wide, a deep shop, a public hall, a bright night shop, a small warm barber, a long diner, a big loud hall, a quiet floor 61 m above the street, a cold workshop.

## Why every one is a door fade

I sent rays through the ground floor of all 196 building models in this repository, at knee, waist and head height. The openings found are porches, arcades and stadium ramps; **none is a doorway into a building.** Hand-made models are never changed, so no door is cut. The room stands at its true place inside the building, so a later opening would need no other change. Rooms 2, 3 and 4 belong to hand-made originals that are not in this repository, and room 5 has no model here: their doors lie on the surveyed outline. Rooms 6 and 9 are measured on the models of this repository, but the game has hand-made parts there. The build machine has to compare all six.

## Characters

- **The Lookout.** The ground floor of an old house, run by somebody who paints the lighthouse she has never seen. Three things: a stool with a brass plate for a regular who only ever orders hot water; a printed notice barring one goose until spring; a shelf of 41 lost single gloves, pinned up in pairs that do not match.
- **Antonio's.** Four metres wide, tiled, hot. A ladder stands where a table should be, for the bulb that has been "tomorrow" since August; a wall of paper plates drawn by customers; one slice in the glass case with a "reserved" flag.
- **Amherst Books.** Too many books for the floor. A chess game left in the middle with "do not touch, his move" and a date; a shelf headed "Books people pretend to have read"; a bucket under a drip with a novel set open beside it to dry.
- **Jones Library.** Oak, green lamps, a fire. An empty gap of exactly one book with a card saying how long it has been waiting; a jigsaw of the town with one piece missing, and the piece under another table; a sign for silence that somebody has corrected in pencil.
- **The Long Night.** A shop that hums. Goose food has its own place and a rule, one bag per goose; a wall of trust with notes from people who will pay later; a sign that says the floor has been wet since nine, and a bucket still waiting.
- **A Little Off.** Three chairs, three mirrors, and the third chair kept for Walt, who has had no hair since 1989 and comes for the talk; ten portraits of haircuts "before", the afters lost; a chess game that only goes on when somebody needs a cut.
- **The Second Egg.** Two orders at the hatch, one egg and the other one, from the same man for 31 years; a stool that squeaks and is part of the music; a jukebox that plays B7 whatever one presses; days since the last broken plate: 0.
- **Franklin Dining Commons.** Thirty-one bowls stacked since Monday; a birthday table with paper hats, a whole cake and nobody; a table leg standing on Statistics, Volume 2.
- **Du Bois Library, high up.** Carrel 12 is lived in; Chapter 3 has become a paper chain; a note on the glass points at a light in the valley; a thesis has been at 97 percent since May.
- **The Patient Wrench.** On the car lift stands a canoe with four bicycle wheels; nineteen lost hub caps, no two alike; the hammer's painted outline is empty; the dog runs the place and is at lunch. The bay beside the lift is free for the player's car (`bay` in the JSON).

Limits, checks and the way to put a room into the game: `INTEGRATE.md`.
