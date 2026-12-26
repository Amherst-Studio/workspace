# The sound plan on one page

**Rule:** the town is quiet, and things happen in it. Beds lie low and never stop, single sounds stand out, and nothing sounds that is not in the game or plausibly out of sight. Whole mix −34 to −26 LUFS on foot, −24 in a storm, −27 in a closed car, −17 driving hard; true peak under −1 dB. Levels are at the ear, K-weighted stereo; they live in `mix.json` (beds: `Director.Bed`), not in the files.

| Layer | Where | When | Level (LUFS) |
|---|---|---|---|
| Wind: leafy, gust, bare, pine, open | by tree cover and district; woods and open fields most | always, by wind speed; leafy turns to bare as `Fallen` goes .1 → .9 | −38 at 2.5 m/s, −29 in gusts; −3 when wet |
| Far road | everywhere, from the nearest big roads | full 6–20 h, +rush at 16–18, −13 dB at night, +2.5 on wet roads | −37 at 100 m, 3 dB less per doubling |
| Campus murmur, voices | campus, downtown, college | lectures change: 14 min before to 13 min after the hour; else by people within 40 m | −40, and −45 up to −34 with a crowd |
| Crickets in the field | all but the centre, where they are faint | from 18:00, thinning after 22:00; not in rain | −38 |
| Rain on ground, leaves, car, roof | by cover and shell | with rain; drips afterwards | −29, −28, −25, −33 |
| Birds: crow, jay, nuthatch, wings, geese | trees, sky | 7–18 h; geese morning and before dusk | −24 to −33 at 10 m |
| Leaves along the curb | streets | gusts, dry | −36 at 3 m |
| Bells | four real towers; that the churches strike is invented | college every hour 7–22, campus 8–21, churches 9, 12, 15, 18 | −30 at 100 m, heard to 1.7 km |
| Leaf blower, freight train | up to 3 of 10 places; railway | 8:30–16:30; six trains a day, never within 350 m | −22 at 15 m; −25, horn −17 at 100 m |
| Water, machines, doors, shop bells | `map.json` | always, or when it happens | −26 to −46 |
| Lake: waves, docks; frogs, loons | shore and docks by wind; coves, open water | always; by month and hour | −43 to −34 at 5 m; −37 to −26 |
| Boat | own engine, hull, propeller | by revs, throttle, speed and waves | −34 idle, −20 flat out at 3 m; slap −21 |
| Ten rooms: bed, machines, work, guests | `rooms.json` | inside; more with guests | bed −46 to −40; whole room −44 to −29 |
| Drivers: horns, squeal, music, voice | that car | when something annoys or frightens them; no impatient horn at night | horn −20 to −13 at 7.5 m; music −29 at 3 m |
| Own steps | under the feet | each footfall | walk −35 to −29, run −30 to −24, land −26 to −21 |
| Own vehicle | driver | engine by speed and load, tyres 30·log v, wind | idle −34 to −25, flat out −21 to −15; tyres −27 at 50 km/h |
| Traffic: engine, tyres, horn | within 260 m | each car | −28 to −20 at 3 m; −25 at 7.5 m; horn −15 |

**Where the ear is** (level change, and the pitch above which it is dulled): closed car −14 dB, 1.1 kHz · window down or open car −4 dB, 6.5 kHz · on two wheels −6 dB, 4.2 kHz (own wind) · indoors −22 dB, 650 Hz. Ten rooms have their own wall (−14 to −27 dB) in `rooms.json`; other rooms use the value here.

**Place** (`reverb.json`): field .7 s · woods 1.3 · common and campus 1.6 · brick street 1.7 · alley 1.3 · parking deck 2.6 · room .45 · hall 2.1 · tiled room .76 · books .5 · diner .92 · carpet .43 · dining hall 1.25 · garage 2.1 · library 1.05 (these from size and materials, after Sabine). Near things are mostly themselves, far things mostly the place.

**Distance:** −6 dB per doubling, the air takes the top (11 kHz left at 100 m, 1.1 at 2 km), a building in between −11 dB and dull. **Ducking:** what is louder than −25 LUFS pushes the beds down by half the excess, 8 dB at most, in .06 s and back in 1.4 s; what lies 44 dB below the loudest is not played. **Silence:** outside downtown the town takes a breath of 7–14 s every one to two minutes: wind −4 dB, no birds. After two events close together the next one waits.

**Voices, 32 at most:** 29 files, the own engine, the own tyres with wind, and the reverb. Loops get at most 21, so 8 are always there for single sounds. Whoever is loudest at the ear plus its priority wins (+4 dB for already playing):

| Priority | dB added |
|---|---|
| 1. Hits, near thunder | +22 to +30 |
| 2. Cafe room; horns, scrape | +20; +18 |
| 3. Rain; wind and own steps | +16; +14 |
| 4. Far road, murmur, crickets, bells | +12 |
| 5. Doors, other people's engines and tyres, birds, water | +4 to +10 |
| 6. Cloth, wings, drips, hums | 0 to +4, first to go |
