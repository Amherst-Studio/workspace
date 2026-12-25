# Drivers and pedestrians in one world

The idea, from the owner of the game: drivers and pedestrians should share one mind, so that they understand each other, and drivers should also know traffic law and find their way by it.

## How drivers work today

The code is in `reference/drivers-today-1.cs.txt` (routes, giving way) and `drivers-today-2.cs.txt` (one step of one car).

- They stop at signals and stop signs, mostly keep to the mapped speed limit (it is capped), follow the car ahead and slow for bends.
- **No destination.** At each junction the way out is drawn at random, weighted by road class and by staying on the street.
- **No right of way.** At a junction whoever asked first goes first, unless paths do not cross. A main road has no priority, a left turn does not wait for oncoming cars, a rotary is an ordinary junction, a yield sign (6 in the data) may not count.
- **People count only once they are on the road** and inside the car's path. Somebody waiting at the kerb is not seen, a driver does not slow down before a crosswalk, and a second car may pass one that stopped for a person.
- People know nothing about what a driver intends. At most 52 cars live around the player, out of the pool.

## What to build

**1. One world.** Cars and people live in the same simulator, at the same 10 Hz tick, and see each other through the same inputs: position, speed, heading, and what the other *intends* (turn signal, slowing, waiting, about to step out, waved through). A person who waits looks at the driver; a driver who yields slows early enough that it can be read as yielding. After about two seconds of "you first", one side goes: no standoffs.

**2. The law is code, not learned.** A network may never decide whether a red light counts. A rule layer gives each driver, at each tick, the highest legal speed and the lines not to cross; whatever steers below it cannot exceed that. Check each rule against the Massachusetts General Laws and the driver's manual on the state's own pages, and note the section in a table:
- lights, right on red after a full stop where no sign forbids it, stop signs (full stop, then in turn), all-way stops, yield signs
- right of way: main road over side street or driveway, left turn waits for oncoming traffic, car from the right when two arrive together, rotary traffic first
- people on a crosswalk: which half of the road counts, and no passing a car that stopped for one
- speed limits from the map and the default where none is mapped, slower by schools
- keep right, one-way streets, turn lanes, signal before turning, do not block a junction or a crosswalk, make way for emergency vehicles

**3. Drivers go somewhere.** The same kind of day as the people: homes, work, shops, lots, campus, through traffic on Route 9 and 116. A route by travel time over a lane graph with turn restrictions; choosing the lane early; parking at the goal in a real bay, or driving out of the map. Someone who parks gets out and becomes a pedestrian, and the other way round: this is where the two become one system.

**4. Character.** Hurried, careful, lost, a student who has just got a licence, a bus. Small lapses are fine and human (rolling a stop at 3 mph, a late signal). Hitting people, running a red light or driving on the wrong side is not. The share of lapses is a number in the data.

**5. The soft part is where a network may help:** gaps when merging, creeping forward, who goes first when both hesitate, smoothness. Train both roles together in the same world, one network with a role input and one output each for walkers and drivers, no more than 60,000 weights for both. The same bar as before: it becomes the default only if it is clearly better than well-tuned rules on scenes it has not seen; otherwise it is an option, and you say so.

## Data

`src/road-survey.json` (OpenStreetMap, ODbL): `tags` per way (speed limits on about 900 ways, one-way on 770, lanes on 2,400, turn lanes on 16, 54 rotary pieces) and `points` (97 signals, 158 stop signs of which 19 all-way, 6 yield signs, 1,367 crossings with their markings). `src/map.json` has the road lines. Where nothing is mapped, infer by road class and say so. Make the lane graph for the whole map, and run the simulator on downtown and central UMass.

## How it is judged

In ten or more unseen scenes per area, cars and people together, against a copy of today's drivers:
- touches of car and person per 1,000 crossings: at most a tenth of today's, and none with the driver at fault on a crosswalk
- broken laws per car and hour, by kind; no red lights, no wrong side
- wait of a person at the kerb of a crosswalk, median and worst; wait of a car in a side street, worst
- standstills longer than 20 s without a red light: none
- cars per hour through the main downtown junction not below today's
- trips finished, share that parked; hard braking per km; smoothness
- time per tick: people and cars together at most 1 ms on one core of an M1 in C#

A moving picture from above of the main downtown junction for five minutes, before and after, is worth more than the table: make one.
