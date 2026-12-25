# The reason to be in town

You know nobody here, you have a car, and people keep needing something carried. That is the game. Every person you help is somebody you meet again: they write, they pay a little, they leave you something silly to wear or honk, and at the end they all sit down at one table on the common, with only the ones you helped.

The shape is the one GTA V made familiar (a town full of strangers with small stories, races and jobs you can repeat, a few long missions, stars for doing it well), with nobody hurt, nothing stolen and no guns. What can go wrong is always the thing itself: the pies get cold, the goose gets upset, the professor notices you.

## The loop

| | what the player does |
|---|---|
| **first 5 minutes** | Starts at Cherry Lane. After 40 seconds the phone buzzes: Hattie Crumhorn, 81, at the next bend. She has a library book that is 41 years overdue, and wants a gentle driver. Within a minute she is in the car. The ride teaches driving, stopping, getting out, the round markers and that bumps cost something, without a word of tutorial. |
| **30 minutes** | Two or three stories done. Two kinds of invitation are clear by now: **messages** (one at a time, a new one two and a half minutes after the last) and **people standing in town** (the pie truck at Kendrick Park in the evening, the Commodore on the rail trail, the assistant at Old Chapel). First money, first odd object, first story somebody else mentions. |
| **120 minutes** | Eight or so done. The long ones have begun: the night bus with a goose on it, a missing 900-pound pumpkin. Jobs repeat with other doors and other passengers. Two stars are easy, the third is a reason to come back. After twelve stories Hattie calls again, with an idea she has already told everyone is yours. |

The simulated careful player, who does nothing else, sees all sixteen in 5.0 hours. Real players look at the leaves.

Rules for all of them:
- **Nothing is locked for good.** Quitting costs nothing, failing goes back to the last checkpoint, and cargo comes back at least half whole, so no checkpoint is a trap.
- **Three stars**: one for finishing, two for things written down in the activity (time, care, first try). Time counts from the end of the first step, so it does not matter where you were when the phone rang.
- **The hour is never in the way.** If it is the wrong time of day, saying yes moves the clock, with a fade. While a story runs the day goes at a quarter of its speed or slower; otherwise the night bus would come home at noon.
- **Every line is text.** No voices are needed.

## The sixteen

Length: careful to hurried simulated player, after the way there. Every figure and the way there: [review/results.md](review/results.md). All lines: `data/activities/<id>.json`.

### Small favours

| | place | how it starts | what you do | what goes wrong | you get | min |
|---|---|---|---|---|---|--:|
| **Forty-One Years Overdue** `overdue` | Cherry Lane, common, Jones Library | first message | Fetch Hattie · drive gently while she confesses · give her a moment at the common · around the corner · take the book to the steps · tell her | her nerve goes with bumps and hard corners; you leave her behind; you walk off with the book | $25 + 25 by her nerve, yellow raincoat | 7–5 |
| **The Lease Ends at Noon** `couch` | Hobart Lane, Lincoln Avenue, Fearing Street | Marnie writes, after Hattie | Lift a couch into a borrowed pickup · beat noon · the door is 31 inches, the couch 34 · find a porch instead · name the couch | noon; couch in pieces; pickup lost or wrecked | $40 + 40 by the couch, the couch (it turns up at the end) | 6–5 |
| **Slow Is a Speed** `shine` | high school drive, Triangle and Main Street, common, Boltwood Walk | Nell writes, after 2, dry weather | A kazoo band washes your car · show it to the town below 25 mph · it starts to rain: garage, now | too fast to admire; scratches; rain in 100 s | $20 + 40 by the shine, a kazoo horn | 4–3 |
| **A Short Cut, Briefly** `stuck` | Russellville Road, Mill District, Hobart Lane | Gil writes in the evening, after 2 | Find Gil in a field · fetch boards · lay them · push · lead him home through fog, his lights are out | rain is faster; he loses your lights; his car | $45, rubber boots | 11–8 |
| **The History of Getting Lost** `professor` | Old Chapel to the library, on foot | her assistant stands at Old Chapel by day | Pick up her notes · follow, neither close nor far, while she lectures to trees · answer her one question | you lose her; she notices you | $30, a tweed scarf | 4 |

### Jobs

| | place | how it starts | what you do | what goes wrong | you get | min |
|---|---|---|---|---|---|--:|
| **Last Slice Standing** `slice` | Kendrick Park, 3 of 8 streets | Dob at his pie truck, evenings | Three pies to three doors in any order · one was the wrong pie, swap it · bring Dob his supper | pies cool, bend and slide; the oven closes. Repeats with other doors | $20 + 45 by the pies | 9–6 |
| **October Is Mine** `leaves` | common, then 3 of: Town Hall, campus pond, Puffer's Pond, Memorial Hill | the Puddifoots write, by day in dry weather | Fetch grandfather's camera · take three of four views · settle which is October | the camera is older than you | $50 + 30 by the camera, an old camera | 18–12 |
| **Somewhere to Put It** `gameday` | five lots by the stadium | Pim writes, after 2 | One free space among five lots, another each time · run to the east stands · sit behind a tuba | kick-off | $35 | 7–5 |
| **Fourteen Crates of Trust** `squash` | farm stand on South East Street, Boltwood Walk | Posy writes, after Hattie | Load squash · 5 km to a kitchen door with a pie on the roof · never say gourd | bruises, bends, opening time | $45 + 45 by the squash, a straw hat | 8–5 |
| **You're Not My Ride** `rides` | 5 of 6 stops around town | an app message, after 1 | Three passengers in a row, the last one is testing you | bumps; driving off without them. Repeats with other stops | $30 + 45 by the ride | 13–9 |

### Races

| | place | how it starts | what you do | what goes wrong | you get | min |
|---|---|---|---|---|---|--:|
| **The Commodore's Egg Timer** `railtrail` | rail trail, Snell Street to Hadley, 2.4 km | the Commodore at the start, by day | Bicycle through six gates in two halves | the egg is done; you get off | $30, a brass bell | 7–5 |
| **Jasper's Best Way** `shortcut` | mall in Hadley to the common, 3.1 km | Jasper writes, after 3 | Beat somebody who obeys every sign, by any road you like | he is on a bench already; above 58 mph you are disqualified | $50, a place mat with a map | 5–3 |

### Missions

| | place | how it starts | what you do | what goes wrong | you get | min |
|---|---|---|---|---|---|--:|
| **The Last Bus Is a Feeling** `nightbus` | Commonwealth Avenue, Southwest, Town Hall, College Street, East Pleasant Street, garage; 7.0 km | dispatch writes at night, after 3 | 13 steps. Forty feet of bus in fog · a man in a pumpkin suit · a third of a choir · a goose with exact opinions · the goose gets off, find it · home | calm on board goes with every bump; goose takes over; you leave the bus | $120 + 80 by the calm, driver's cap, the bus | 15–13 |
| **The Duchess Is Missing** `gourd` | farm stand, South Amherst common, Russell Street in Hadley, common; 8.5 km | Posy writes, after `squash` | 13 steps. Read the scene · ask Agnes, who knits and sees · reach the soup before it boils · hear Bram out, he paid four dollars · a portrait · load 900 pounds · drive like it · the judge | boiling water; the judge's hour; the Duchess in several places | $150 + 100 by the Duchess, a pumpkin for the roof | 14–10 |
| **Three Campuses, One Spoon** `hunt` | Old Chapel, the Octagon, Hampshire College; 9 km | Cosmo writes in the afternoon, after 4 | 8 steps. Three riddles, a photo, a tin, a spoon that shines until sunset | sunset, twice. Wrong answers only cost dignity | $100, a golden spoon | 17–12 |
| **The Long Table** `longtable` | Cherry Lane, Kendrick Park, high school, common; 5.4 km | Hattie writes, after 12 | 13 steps. Fetch Hattie, eleven pies, twenty kazoos · three lanterns at dusk · **the people you helped come to the table, the others don't** · one picture · sit down | supper on the ceiling; everybody hungry | $200, the picture, lanterns | 11–8 |

`gourd` and `longtable` lie in the 8 to 15 minutes asked for with either player, `nightbus` is 12 seconds over for the careful one (13.3 to 15.2) and `hunt` two minutes (11.7 to 17.1). The way to the first step comes on top: from Cherry Lane 1 to 12 minutes.

## Characters

Twenty-nine, all invented, in `data/cast.json` with a look and a sentence each. Nobody is tied to a private house: they stand at kerbs, stops, lots, parks and public doors. Real shops and colleges appear only as places. The kitchen door on Boltwood Walk, the pie truck, the kazoo band, the calendar, the weigh-in and the night driver are made up. The friend with the maroon Highlander and the owner's other friends belong to the phone and are not used here.

## What is known and what is not

- **Tested**, by a program that sees only what is on the screen: all sixteen can be finished; every way to fail happens, says the right thing and can be retried; quitting and saving work at every step; every place can be reached by the roads and signs of the map; nobody stands in a wall or in water.
- **Inferred**: the lengths. The simulated player meets no traffic, knows the way and reads no signs, so a real first run will be longer. Speed limits are guessed by road class where the map has none.
- **Not proven**: that it is fun, that the jokes land, that the timers feel fair with real handling, traffic and damage. That needs people and Unity. The numbers to turn first are `timer`, `bump` and `lean`.

The structure of GTA V is from general knowledge and a [public checklist](https://www.powerpyx.com/gta-v-100-completion-checklist-guide/) that I saw only as a search result; no text, name or mission of it is used.
