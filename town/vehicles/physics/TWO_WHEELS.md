# Two wheels: motorcycle, dirt bike, scooter, three bicycles (job B)

Nothing holds the vehicle up. It is one body with a heading, a lean and a pitch over two wheels on springs, and only the sideways force of the tyres can catch the lean. Tyres, grounds and gearbox are those of the cars (`core.py`).

| File | What it is |
|---|---|
| `bike.py` | the core |
| `bikes.py` | the figures of the six and `make2()`, which turns them into a row of numbers |
| `tune2.py` | finds engine, drag and brake for the public figures; writes `physics` of the six into `../specs.json` |
| `trials2.py`, `test_two.py` | the tests and the table below (`python3 test_two.py --md`) |
| `csharp/Bike.cs` | the same in C# without Unity types |

```
python3 tune2.py && python3 test_two.py && python3 to_csharp.py
cd csharp/test && dotnet run -c Release
```

## How it rides

- **A and D ask for a bend.** The rider turns that into a lean, steers for a moment the other way so that the vehicle tips in, then steers into the bend. The size of the lean follows from speed and bend, up to a limit that depends on the ground: motorcycle and dirt bike 35 degrees dry, 25 in the wet and on gravel.
- **The help is limited.** The rider's body can hold what 17 degrees of missing balance pull (`help`), with Shift 7. Brake and throttle are eased to what the bend leaves of the grip, and the front wheel is kept on the ground. Below walking pace the feet hold it.
- **How to fall**, always one of these: lean past `fall_lean` (motorcycle and dirt bike 60, scooter 56, bicycles 48 to 50 degrees), slide more sideways than forwards, hit a kerb so hard that a wheel goes past its spring by `hard`, or tip over backwards or forwards. With an engine `Scraping` comes on well before the fall (motorcycle 42, dirt bike 47, scooter 38 degrees): sparks and sound belong there, and whoever lets go of Shift then stays up.
- **Kerbs:** 5 cm at any speed tested (to 18 mph), 12 cm at 9 mph, 20 cm at 18 mph throws the rider off. The dirt bike rides over 30 cm at 18 mph; 40 cm throws it.
- **Bicycle legs**, the same on all three: 120 W for ever on the flat, more from rest and uphill, 650 W with Shift. `Stamina` is what is left above 150 W: a sprint empties it in about half a minute, easy riding fills it again in two to three minutes.

In a test of 10 minutes of random keys on each ground, none of the six ever fell on asphalt, wet asphalt, gravel or grass without Space or Shift. With them the motorcycle did fall: 19 times where Space was pressed now and then, 71 times where Shift was.

## Against public figures

| Vehicle | Test | Target | Result | Reached | Source |
|---|---|---|---|---|---|
| motorcycle | 0-60 mph, s | 4.34 | 4.33 | yes | 2 |
| motorcycle | quarter mile, s | 13.4 | 13.34 | yes | 1 |
| motorcycle | speed there, mph | 98 | 97.0 | yes | 2 |
| motorcycle | top speed, mph | 112 | 112.1 | yes | 1 |
| motorcycle | 60-0 mph, ft | 129 | 130.0 | yes | 3 |
| motorcycle | steady lean on the key, deg | 34 to 40 | 35.4 | yes | 4 |
| motorcycle | full-lock turn, ft | at most 24 | 17.5 | yes | 5 |
| scooter | 0-60 km/h, s | 9.36 | 9.37 | yes | 6 |
| scooter | top speed, mph | 65 to 68 | 66.5 | yes | 7 |
| scooter | 60-0 km/h, ft | 70.3 | 70.0 | yes | 6 |
| scooter | steady lean on the key, deg | 25 to 40 | 32.9 | yes | 4 |
| scooter | full-lock turn, ft | at most 20 | 13.1 | yes | 5 |
| dirtbike | 0-60 mph, s | 6.7 | 6.7 | yes | 13 |
| dirtbike | quarter mile, s | 15.49 | 15.67 | yes | 13 |
| dirtbike | speed there, mph | 80.3 | 83.9 | yes | 13 |
| dirtbike | top speed, mph | 87 | 87.1 | yes | 13 |
| dirtbike | 60-0 mph, ft | (~145) | 143 | yes | estimate |
| dirtbike | steady lean on the key, deg | 34 to 40 | 34.7 | yes | 4 |
| dirtbike | full-lock turn, ft | at most 20 | 14.4 | yes | 5 |
| bike_town | riding on the flat, mph | 7 to 15 | 13.5 | yes | 8 |
| bike_town | both brakes from 15 mph, g | 0.4 to 0.71 | 0.44 | yes | 9 |
| bike_town | rear brake alone, g | 0.25 to 0.37 | 0.28 | yes | 9 |
| bike_town | steady lean on the key, deg | 15 to 25 | 24.1 | yes | 8, 10 |
| bike_town | full-lock turn, ft | at most 12 | 9.5 | yes | estimate |
| bike_road | riding on the flat, mph | 14 to 18 | 16.1 | yes | estimate |
| bike_road | both brakes from 15 mph, g | 0.4 to 0.71 | 0.4 | yes | 9 |
| bike_road | rear brake alone, g | 0.25 to 0.37 | 0.25 | yes | 9 |
| bike_road | steady lean on the key, deg | 15 to 25 | 24.1 | yes | 8, 10 |
| bike_road | full-lock turn, ft | at most 12 | 9.3 | yes | estimate |
| bike_mountain | riding on the flat, mph | 7 to 15 | 12.7 | yes | 8 |
| bike_mountain | both brakes from 15 mph, g | 0.4 to 0.71 | 0.46 | yes | 9 |
| bike_mountain | rear brake alone, g | 0.25 to 0.37 | 0.29 | yes | 9 |
| bike_mountain | steady lean on the key, deg | 15 to 25 | 24.1 | yes | 8, 10 |
| bike_mountain | full-lock turn, ft | at most 12 | 10.1 | yes | estimate |

"Reached" means within 5 % (times 8 %) or inside the range. Times start after one foot of rolling. The scooter's time and braking are the mean of six 125 cc scooters tested together. The quarter mile and top speed of the motorcycle are of an older 865 cc version, the braking distance is of the bigger 1200 cc sister in the same frame size, and 0-60 and the speed at the quarter mile are of another make's 500 cc twin with the same quarter-mile time: I found no single full test of the 900 cc model. The dirt bike is measured against one road test of a 250 with lights; it reaches the time over the quarter mile a little faster at the end (84 instead of 80 mph).

## Controls

| | Keyboard | Gamepad |
|---|---|---|
| Go / brake, then paddle back | W / S | right / left trigger |
| Lean and steer | A D | left stick |
| Rear brake alone | Space | A |
| Shift | hold | left stick pressed (a proposal: the bikes take a yes or no) |

| Vehicle | What it feels like |
|---|---|
| Town bicycle | W pedals at an easy 13 mph, Shift stands up and sprints to 25 until the legs are empty; let go of everything to coast, W on hills costs stamina. Never falls on ordinary keys, but a high kerb at speed throws it. |
| Road bicycle | The same legs give 16 mph, 28 in a sprint, and it rolls on for ever; keep it off kerbs. |
| Mountain bicycle | Slower on the road (13 mph) and soft in front, so it shrugs off low kerbs. |
| Dirt bike | Light, tall and soft: W and Shift lift the wheel at once, kerbs and banks are there to be ridden over; A and D tip it quicker than the motorcycle. |
| Scooter | One gear and no fuss: W to go, quick between cars and round full lock; leans less than the motorcycle and lifts no wheel. |
| Motorcycle | W is quick enough to lift the wheel, and with Shift below 30 mph it does; A and D take a moment because it tips in first. Shift with A or D leans to the edge: let go when it scrapes. Space in a bend slides the rear and can throw you. |

## In the game

One `Bike` per vehicle, `Step(gas, way, rear, push)` in FixedUpdate, then place the model at `Place`, turned by `Heading`, tipped by `Pitch` and `Lean`, bars by `Steer`. The core moves the bike itself, so the Rigidbody should follow it (kinematic). It asks the ground twice a step, once per wheel. Walls and cars are not in the core: on a hit change `U` and `V` or call `Drop`. `Reset()` stands it up after a fall.

C# against Python, 34 s each with launch, bends, brakes, wheelie or sprint, Space, kerb and a fall: at most 2.9 cm apart, falls at the same moments. The one exception is the dirt bike on dry asphalt, 26 cm after 328 m; rounding alone moves that run by 49 cm. 0.002 to 0.003 ms a step, no memory per step (.NET 8 on the build machine here, not measured in Unity).

## Looked up, estimated, invented

- **Looked up:** weight of motorcycle [1], scooter [11] and dirt bike [13]; what the table names.
- **From the models:** wheelbase and wheel radii (`test_shape.py` compares them, at most 3 cm apart).
- **Estimated:** rider 80 kg (bicycles 75, on 15, 9 and 14 kg), the 14 to 18 mph of the road bicycle, the braking distance of the dirt bike, centre height, weight share, springs, air drag, tyre grip, wheel inertia, steering lock; the bicycle's sprint, stamp and stamina store. An untrained rider holds about 2 W per kg [12], hence 150 W.
- **Invented for play:** all of the rider's help, the lean allowed on the keys and with Shift, the fall limits, gear speeds, the automatic gearbox of the motorcycle, how hard a kerb must be.
- **Left out:** passenger and luggage, crashes with cars and walls, the clutch, gyroscopic forces of the wheels.

No outside code was used. Balancing by steering towards the lean, and the bicycle's "critical power" stamina, are textbook ideas.

## Sources

1. [Bonneville T100 data sheet](https://www.triumphmotorcycles.co.uk/motorcycles/classic/bonneville-t100/specification); quarter mile and top speed of the 865 cc one from [MCN](https://motorcyclenews.com/bike-reviews/triumph/bonneville-900)
2. [Honda CB500F acceleration, MotoStatz](https://motostatz.com/honda-cb500f-acceleration-top-speed/)
3. [Cycle World test of the 2016 Bonneville T120](https://www.cycleworld.com/2016-triumph-bonneville-t120-standard-motorcycle-review-road-test)
4. [Lean angles of novice and experienced riders, TRB](https://trid.trb.org/View/1101753): 15 to 25 and 34 to 40 degrees
5. [Ohio rider skill test](https://dam.assets.ohio.gov/image/upload/motorcycle.ohio.gov/mo_rider_skill_test_instructions.pdf): U-turn in 20 ft under 600 cc, 24 ft from there on
6. [ZigWheels test of six 125 cc scooters](https://www.zigwheels.com/news-features/news/mega-125cc-scooter-comparison-part-1-real-world-acceleration-braking-numbers-lap-times-compared/40457/)
7. [Auto Express on the Honda PCX 125](https://www.autoexpress.co.uk/motorbikes/102081/honda-pcx-125-review)
8. [Wisconsin Bicycle Facility Design Handbook](https://wisconsindot.gov/Documents/projects/multimodal/bike/facility-1.pdf): 7 to 15 mph, and few riders like more than 5 to 10 degrees of lean
9. [Bicycle braking tests, SAE 2020-01-0876](https://saemobilus.sae.org/content/2020-01-0876)
10. [Federal study of trail users](https://www.corada.com/documents/characteristics-road-trail-users-safety/station-3-turning-radii): paths are designed for 15 degrees. The 24 degrees on the keys are my upper limit for play
11. [1000PS, PCX 125 and Primavera 125](https://www.1000ps.com/en-gb/comparison/497752/honda-pcx125-2025-vs-vespa-primavera-125-2025)
12. [TrainerRoad on average FTP](https://www.trainerroad.com/blog/?p=62649)
13. [Cycle World, 2013 comparison of 250 cc dual-sports](https://www.cycleworld.com/2013/02/27/dual-sport-motorcycle-comparison-test/?image=0), Yamaha WR250R; weight ready to ride from [Motorcyclist](https://www.motorcyclistonline.com/story/buyers-guide/2018-yamaha-wr250r)
