# People who have somewhere to go

You are on a Linux machine with this repository only. The game (Unity, C#) is not here. You build and train the people's minds in Python; another machine puts them into the game.

## Today
Up to 96 people near the player walk at random on a half-metre map of sidewalks, stand, sit and cross. The owner's words: "dumb walk loops". They want people who choose their own way, and asked for a neural network that can use the laptop's Neural Engine (M1 Pro).

## Make three layers
1. **Places and ways.** From `town/map/*.npz` and `town/geo/records/buildings.json`, for both areas: destinations (shop and cafe doors, class buildings, dorms, homes, bus stops, benches, parked cars) with their opening hours and pull by hour, and a walking graph with crossings at real junctions. Walking on sidewalks is cheap, cutting over grass or a parking lot costs more, a street is only entered to cross. No link may pass through a building.
2. **A day.** Kinds of people (student, shopper, worker, jogger, dog walker, older person, friends together) with their own needs, pace and habits. They pick a trip, may stop on the way, change their mind, meet, wait, go in and come out. Nobody repeats a loop. Same seed, same day.
3. **A small neural network for the next step.** One forward pass moves everyone at once. Input per person: way to the next graph point, own speed, distances to obstacles in a ring of directions, the nearest six people (place and speed), the nearest car. Output: change of speed and direction, plus a yield signal. Train it in your own fast simulator. Good people walk on the right, pass smoothly, slow behind others, let groups stay together, wait for cars and never jitter or freeze.

## Limits set by the target
- The network is a shared stack of 1x1 convolutions with ReLU over a fixed input of shape `(1, channels, 1, 96)` and a mask channel. That shape suits the Neural Engine and also runs fast as plain matrix code, so the build Mac can measure both and choose. At most 60,000 weights. It must hold up in 16-bit floats: test that.
- It runs 10 times a second; the game smooths between. The simulator step must allow for this.
- All runtime data for both areas together under 3 MB.
- Use what is installed plus numpy. If something else is needed, write it yourself. Do not download models, motion data or datasets.

## Done means
`town/people/check.py` runs from a clean checkout in about a minute and prints, for 96 people over 10 simulated minutes in each area, with fixed seeds not used in training: person-person contacts and wall contacts per km walked, seconds standing still without a reason, trips finished, share of walking on sidewalks, street entered away from a crossing, sharpest turns, and how many people repeat a route. Compare three: today's random walk (write a fair copy), the graph with simple avoidance rules, and the network. **The network must beat the simple rules.** If it does not, say so plainly and deliver the rules as the default.

Also deliver:
- `out/places-<area>.json`, `out/ways-<area>.json`, and `out/mind.npz` with weights, input order, units and scaling, plus 20 input/output test pairs so the game's version can be checked number for number.
- `INTEGRATE.md`: exact file layouts and, in short pseudocode, what the game does each tick.
- `review/`: a short looping picture or frame strip per area seen from above, with trails, for the random walk and the new people.

No names of real people. Invented opening hours are fine; list them as invented. Work only in `town/people`. Commit and push to your own branch as you go. Open one pull request against `main` at the end and do not merge it.
