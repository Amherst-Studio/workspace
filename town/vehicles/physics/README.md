# How vehicles move (job B)

One driving core that takes a table of numbers per vehicle. It keeps today's tyres, gearbox, steering rack, traction control and anti-lock brakes. The coupe and the roadster are two rows of the table and drive as now.

| File | What it is |
|---|---|
| `../specs.json` | the numbers: `vehicles.<name>.physics` is written here, `shape` belongs to the models |
| `core.py` | the core, and a rigid body on springs to test it with |
| `vehicles.py` | today's two cars, and `make()`: a row from figures one can look up |
| `tune.py` | finds torque, power, grip and steering lock so that a vehicle reaches its figures; writes `specs.json` |
| `trials.py`, `test_four.py` | the track tests, and the table below (`python3 test_four.py --md`) |
| `test_shape.py` | wheelbase, track and wheel radius against the models: fails above 3 cm |
| `today/` | today's unchanged C# files from `../reference`, compiled against a small stand-in for Unity: the yardstick |
| `tuneall.sh` | `tune.py` for all at once, and `tune2.py` |
| `test_today.py` | `core.py` against that yardstick |
| `csharp/Vehicle.cs`, `VehicleTables.cs` | the C# core without Unity types, and the table as C# (written by `to_csharp.py`) |
| `bike.py`, `csharp/Bike.cs` | bicycle, scooter, motorcycle: [TWO_WHEELS.md](TWO_WHEELS.md) |
| `csharp/test` | C# against Python and against today's code, time and memory per step |

```
(cd today && dotnet run -c Release -- ../out/today runs.txt) && python3 test_today.py
python3 tune.py [names] && python3 test_four.py && python3 to_csharp.py
cd csharp/test && dotnet run -c Release
```

## Are the coupe and the roadster the same as now?

13 runs each (full throttle to top speed, braking on asphalt, wet, gravel and grass, a bend, lifting off, handbrake turn, power slide, trail braking, reverse, grass, standing), 10 ms steps, against the unchanged C# files. Worst difference anywhere in a run:

| | place | speed |
|---|---|---|
| Python core | 0.4 cm (after 32 s flat out) | 0.0015 m/s |
| C# core | 1.7 cm (trail braking, roadster); 0.14 cm in all other runs | 0.010 m/s; 0.003 m/s |

**What this does not prove.** Unity itself does not run here. Its wheel colliders and body integration are not in the reference, so the stand-in infers them: spring force = spring x (target position x travel - extension) + damper x speed, then semi-implicit Euler. Two things support that: the resting height of both cars comes out at 0 mm, and the unchanged code lands inside the limits of the game's own `Drive10Probe` (0-100 km/h 6.45 s, 100-0 in 39.0 m dry and 57.2 m wet). In the game the core uses Unity's own springs and body, so only `Drive` replaces code there; `VehicleSim` is for tests and distant traffic. **A recording from Unity would settle it:** the DRIVEPROBE lines of both cars (`-amherstTest -detail -driveProbe -drivePart line,turn,still`), before and after.

**Missing from the reference:** `Handling.cs` (body, steering, torque) was not there; it is copied unchanged from the `game` repository. Two lines of `Crash8.cs` (how the spin damping moves) are repeated in `today/GameStandIn.cs`. The rest of `Crash8.cs` and `Hooks.cs` is not used.

## The thirteen others

Numbers in brackets with ~ are my estimates from vehicles of the same class, because I found no public test. Magazine times start after one foot of rolling, as magazines measure; police and bus times start at rest. "Reached" means within 5 % (times 8 %, side grip 7 %).

| Vehicle | Test | Target | Result | Reached | Source |
|---|---|---|---|---|---|
| hatchback | 0-60 mph, s | 10.6 | 10.59 | yes | 1 |
| hatchback | 0-77 mph, s | 18.0 | 17.93 | yes | 1 |
| hatchback | top speed, mph | 121 | 121.1 | yes | 2 |
| hatchback | 70-0 mph, ft | (~192) | 193 | yes | estimate |
| hatchback | turning circle, ft | 35.1 | 35.1 | yes | 3 |
| hatchback | skidpad, g | (~0.76) | 0.76 | yes | estimate |
| sedan | 0-60 mph, s | 7.9 | 7.9 | yes | 4 |
| sedan | 0-100 mph, s | 20.5 | 20.53 | yes | 4 |
| sedan | top speed, mph | 133 | 132.6 | yes | 4 |
| sedan | 70-0 mph, ft | 175 | 175 | yes | 4 |
| sedan | turning circle, ft | 37.4 | 37.4 | yes | 5 |
| sedan | skidpad, g | 0.88 | 0.88 | yes | 4 |
| suv | 0-60 mph, s | 8.0 | 8.0 | yes | 6 |
| suv | 0-88 mph, s | 16.3 | 16.31 | yes | 6 |
| suv | top speed, mph | (~120) | 119.7 | yes | estimate |
| suv | 70-0 mph, ft | (~175) | 175 | yes | estimate |
| suv | turning circle, ft | 37.4 | 37.4 | yes | 7 |
| suv | skidpad, g | (~0.82) | 0.82 | yes | estimate |
| pickup | 0-60 mph, s | 5.9 | 6.19 | yes | 8 |
| pickup | 0-100 mph, s | 14.8 | 14.83 | yes | 8 |
| pickup | top speed, mph | 103 | 103.1 | yes | 8 |
| pickup | 70-0 mph, ft | 167 | 167 | yes | 8 |
| pickup | turning circle, ft | 47.8 | 47.8 | yes | 9 |
| pickup | skidpad, g | 0.79 | 0.79 | yes | 8 |
| van | 0-60 mph, s | 6.8 | 6.8 | yes | 10 |
| van | 0-90 mph, s | 15.3 | 15.29 | yes | 10 |
| van | top speed, mph | (~100) | 100.0 | yes | estimate |
| van | 70-0 mph, ft | 171 | 171 | yes | 10 |
| van | turning circle, ft | 47.8 | 47.9 | yes | 11 |
| van | skidpad, g | 0.6 | 0.6 | yes | 10 |
| taxi | 0-60 mph, s | 10.5 | 10.51 | yes | 12 |
| taxi | 0-100 mph, s | 30.6 | 31.24 | yes | 12 |
| taxi | top speed, mph | 114 | 114.1 | yes | 12 |
| taxi | 70-0 mph, ft | 180 | 178 | yes | 12 |
| taxi | turning circle, ft | 40 | 40.0 | yes | 13 |
| taxi | skidpad, g | 0.82 | 0.82 | yes | 12 |
| police | 0-60 mph, s | 7.46 | 7.46 | yes | 14 |
| police | 0-100 mph, s | 18.72 | 18.69 | yes | 14 |
| police | top speed, mph | 149 | 148.4 | yes | 14 |
| police | 60-0 mph, ft | 132.7 | 133 | yes | 14 |
| police | turning circle, ft | 38 | 38.0 | yes | 14 |
| police | skidpad, g | (~0.85) | 0.85 | yes | estimate |
| ambulance | 0-55 mph, s | (~9) | 9.0 | yes | estimate |
| ambulance | 0-65 mph, s | (~12.5) | 12.44 | yes | estimate |
| ambulance | top speed, mph | (~90) | 90.0 | yes | estimate |
| ambulance | 60-0 mph, ft | (~150) | 150 | yes | estimate |
| ambulance | turning circle, ft | 47.8 | 47.8 | yes | 11 |
| ambulance | 0-55 mph, s (KKK-A-1822F) | at most 25 | 9.0 | yes | 16 |
| ambulance | top speed, mph (KKK-A-1822F) | at least 70 | 90.0 | yes | 16 |
| fireengine | 0-35 mph, s | (~13) | 13.0 | yes | estimate |
| fireengine | 0-55 mph, s | (~32) | 31.98 | yes | estimate |
| fireengine | top speed, mph | 68 | 67.8 | yes | 18 |
| fireengine | 60-0 mph, ft | (~205) | 205 | yes | estimate |
| fireengine | turning circle, ft | 52.7 | 52.7 | yes | 19 |
| fireengine | 0-35 mph, s (NFPA 1901) | at most 25 | 13.0 | yes | 18 |
| fireengine | 20-0 mph, ft (NFPA 1911) | at most 35 | 22.9 | yes | 20 |
| fireengine | top speed, mph (NFPA 1901) | at most 68.5 | 67.8 | yes | 18 |
| fireengine | 60-0 mph, ft (FMVSS 121) | at most 310 | 205.1 | yes | 21 |
| townbus | 0-30 mph, s | 16.23 | 16.23 | yes | 22 |
| townbus | 0-50 mph, s | 37.96 | 38.0 | yes | 22 |
| townbus | top speed, mph | (~65) | 64.7 | yes | estimate |
| townbus | 60-0 mph, ft | (~225) | 225 | yes | estimate |
| townbus | turning circle, ft | 88 | 87.9 | yes | 23 |
| townbus | 60-0 mph, ft (FMVSS 121) | at most 280 | 225.0 | yes | 21 |
| schoolbus | 0-27 mph, s | 14.4 | 14.4 | yes | 17 |
| schoolbus | 0-38 mph, s | 27.3 | 27.41 | yes | 17 |
| schoolbus | top speed, mph | (~65) | 62.4 | yes | estimate |
| schoolbus | 60-0 mph, ft | (~225) | 225 | yes | estimate |
| schoolbus | turning circle, ft | 77.7 | 77.6 | yes | 24 |
| schoolbus | 60-0 mph, ft (FMVSS 121) | at most 280 | 225.0 | yes | 21 |
| wagon | 0-60 mph, s | 7.5 | 7.5 | yes | 15 |
| wagon | 0-90 mph, s | 15.5 | 15.47 | yes | 15 |
| wagon | top speed, mph | 133 | 132.6 | yes | 15 |
| wagon | 70-0 mph, ft | 178 | 178 | yes | 15 |
| wagon | turning circle, ft | 36.7 | 36.7 | yes | 15 |
| wagon | skidpad, g | 0.83 | 0.83 | yes | 15 |
| muscle | 0-60 mph, s | 5.4 | 5.4 | yes | 25 |
| muscle | 0-104 mph, s | 13.8 | 13.77 | yes | 25 |
| muscle | top speed, mph | 133 | 133.1 | yes | 26 |
| muscle | 80-0 mph, ft | 272 | 267 | yes | 28 |
| muscle | turning circle, ft | 42.0 | 42.0 | yes | 27 |
| muscle | skidpad, g | (~0.74) | 0.74 | yes | estimate |
| sedan3 | 0-60 mph, s | 7.5 | 7.49 | yes | 29 |
| sedan3 | 0-100 mph, s | (~19.5) | 19.5 | yes | estimate |
| sedan3 | top speed, mph | (~140) | 140.1 | yes | estimate |
| sedan3 | 70-0 mph, ft | (~185) | 184 | yes | estimate |
| sedan3 | turning circle, ft | 36.8 | 36.8 | yes | 30 |
| sedan3 | skidpad, g | (~0.8) | 0.8 | yes | estimate |

Also tested for each: 40-0 mph in the wet, 30-0 on grass, full steering one way and the other at 30, 50 and 70 mph (no more than two wheels off the ground, straight again within half a second of letting go), a 12 cm kerb at 18 mph, full throttle in a tight bend (slide under 20 degrees, the pickup under 35), a handbrake turn, and standing on a 12 % hill (no creep). All pass. As with today's cars, a vehicle let go while already rolling downhill faster than 0.5 m/s keeps rolling.

The widest miss is the pickup from 0 to 60: 6.2 s instead of 5.9. Its rear tyres are at their limit.

## Time and memory

0.003 ms per step in C# on this cloud machine (.NET 8), 50 times below the limit of 0.15 ms, and nothing allocated per step. Unity's own runtime was not measured.

The C# and Python cores agree within 5 cm, or within three times what rounding to single precision alone does to the Python run (`csharp/test/drift.csv`), over 25 s of launch, bends, brakes, handbrake, a kerb, a hill and grass.

## Controls

Keyboard and gamepad are the same for all: W / right trigger drives, S / left trigger brakes and then reverses, A D / left stick steers, Space / A is the handbrake. With a gamepad the pedals are gradual; today's two cars still brake fully at any pressure, as now.

| Vehicle | What it feels like on the keys |
|---|---|
| Hatchback | Slow to gather speed: hold W early; light and easy to place, the front slides wide first. |
| Sedan | Does what you ask; S stops it hard and straight, W out of a bend is safe. |
| SUV | As the sedan with more lean and all wheels pulling, so W works on grass and gravel. |
| Pickup | Strong on W; the rear steps out at full throttle in a tight bend, so ease W in the bend. |
| Van | Tall and with little side grip: brake with S before the bend, not in it. |
| Taxi | One gear, no shifts: smooth on W, long and soft, driven by the rear wheels. |
| Wagon | The quicker sister of the sedan: W pulls hard through the middle, S from high speed takes a little longer. |
| Muscle car | W is a shove, S is a wish: old brakes need a good deal more road than the sedan. Ease W in a wet bend, the rear steps out. |
| Police car | The highest top speed of the thirteen but no rocket away from the light; flat in bends, pushed by the rear wheels, with stability control; Space for a quick turn-around at 35 mph. |
| Ambulance | A loaded high-roof van: W takes its time, S early, steer in small taps. |
| Fire engine | 20 tons: W builds speed slowly, S needs twice the room of a car; full A or D turns tighter than its length suggests. |
| Town bus | Slowest away; swing wide with A or D, the rear wheels cut the corner. |
| School bus | As the town bus, but shorter in the turn and out of breath at 60 mph. |

## Looked up, estimated, invented

- **Looked up:** weight, times, top speed, braking, turning circle, side grip where a source is given; the town bus's weight per axle, the wagon's front share.
- **From the models:** wheelbase, track and wheel radius, not those of the tested cars, because the player sees the wheels in their arches. `test_shape.py` compares. If a model changes: put the new size into `vehicles.py` or `bikes.py`, run `tuneall.sh`, `to_csharp.py` and the tests.
- **Estimated:** centre height, weight share of the others, ride frequency, damping, roll per g, drag area, wheel mass, and every number marked ~.
- **Which real vehicle stands behind the figures:** the police car has the times of a police sedan of the 2012 Michigan test, but the body and the rear wheel drive of the older full-size sedan (wheelbase 2.91 m); that older car was slower. The ambulance is a high-roof van laden to 8,500 lb, my estimate between the empty van (5,423 lb) and what such vans may weigh (9,000 to 9,500 lb); its times are estimates, the federal limits are met. The school bus weighs 27,800 lb, a common rating of the buses in the Arkansas study; its times are the means of buses pulling away from schools in that study, read between its measuring points, so they are ordinary driving and not a race. The muscle car has the times of the 1970 Car and Driver test and the top speed from Car Life; the braking distance I saw only in search results. The taxi has the same full-size body with the times of a hybrid sedan; its turning circle is an estimate for the longer body. The van's turning circle is that of a 2022 Transit 150. The bus's 44 ft radius may be to the body and not the kerb.
- **Steering lock:** to turn as tightly as the real ones, the fire engine turns its wheels to 45 degrees, where its model allows 42. If the tyres cut the arches there, draw them at the model's limit.
- **Invented for play:** gear speeds, how much steering the keys allow at speed, the counter-steer help and slide catching (both as today). Fire engine and buses have one wheel per side where the real rear axle has two.
- **Added to today's core, off for today's two cars:** a power limit, a speed limiter, gradual brakes, and stability control (less engine in a slide) for vehicles driven by the rear wheels.
- **Left out:** trailers (wave 2), damage, tyre wear, fuel.

No outside code was used. The tyre curve is the published "magic formula" shape that today's code already had.

## Sources

1. [Car and Driver test of the 1999 Golf GLS, listed by 0-60specs](https://www.0-60specs.com/index.php/volkswagen/golf-0-60-times)
2. [Golf 2.0, Encycarpedia](https://www.encycarpedia.com/us/volkswagen/99-golf-2-0-hatch)
3. [1999 Golf, iSeeCars](https://www.iseecars.com/car/1999-volkswagen-golf-specs)
4. [Car and Driver, 2018 Camry SE](https://autos.yahoo.com/2018-toyota-camry-se-2-221500687.html)
5. [2018 Camry, Edmunds](https://www.edmunds.com/toyota/camry/2018/st-401720477/features-specs)
6. [Car and Driver test of the 2019 RAV4, listed by 0-60specs](https://www.0-60specs.com/toyota/rav4-0-60-times)
7. [RAV4 turning circle, AutoPadre](https://www.autopadre.com/turning-radius/toyota-rav4)
8. [Car and Driver, 2018 F-150 2.7 SuperCrew](https://autos.yahoo.com/2018-ford-f-150-2-220000697.html)
9. [F-150 turning circle, AutoPadre](https://www.autopadre.com/turning-radius/ford-f-150/2018-crew-cab-king-ranch-21038)
10. [Car and Driver, 2017 Transit 350](https://autos.yahoo.com/2017-ford-transit-350-cargo-215200578.html)
11. [Transit turning circle, AutoPadre](https://www.autopadre.com/turning-radius/ford-transit-150/2022-cargo-base-148-low-rf-8670-gvwr-2944)
12. [Car and Driver, 2017 Prius](https://autos.yahoo.com/2017-toyota-prius-three-touring-170700912.html)
13. [Prius turning circle, AutoPadre](https://www.autopadre.com/turning-radius/toyota-prius)
14. [Michigan State Police, 2012 vehicle tests](https://www.ojp.gov/pdffiles1/NLECTC/237636NCJRS.pdf), Impala 9C1 3.6L
15. [Car and Driver sheet of the 2008 Volvo V70 3.2](https://s3.amazonaws.com/images.matthewsvolvosite.com/pdf/2008-volvo-v70-32-1.pdf)
16. [Federal ambulance specification KKK-A-1822F](https://www.alabamapublichealth.gov/ems/assets/gsa.kkk.1822f061915.pdf)
17. [School Bus Acceleration Characteristics, Mack-Blackwell Center, 1998](https://rosap.ntl.bts.gov/view/dot/37736/dot_37736_DS1.pdf)
18. [Fire apparatus standards, after NFPA 1901](https://miweblink.metro-inet.us/LakeElmoPublic/0/edoc/340115/Fire%20apparatus%20standards.pdf)
19. [Pumper turning radius, Johns Creek](https://johnscreekga.gov/app/uploads/2024/02/pumper-turning-radius.pdf)
20. [Fire Apparatus Magazine on brake tests](https://fireapparatusmagazine.com/?p=54285)
21. [NHTSA on air brake stopping distances, FMVSS 121](https://www.nhtsa.gov/document/121stoppingdistancefrpdf)
22. [Altoona bus test of a 40 ft New Flyer, 2010](https://www.pa.gov/content/dam/copapwp-pagov/en/penndot/documents/programs-and-doing-business/transit/procurement/documents/new-flyer-of-america-model-xde-40.pdf)
23. [New Flyer XD40, CPTDB](https://cptdb.ca/wiki/index.php/New_Flyer_Industries_XD40)
24. [Large School Bus Design Vehicle Dimensions, Mack-Blackwell Center, 1998](https://rosap.ntl.bts.gov/view/dot/14445/dot_14445_DS1.pdf): 38.85 ft kerb radius of a 65-seat bus with a hood
25. [Car and Driver test of the 1970 Chevelle SS 454, listed by 0-60specs](https://www.0-60specs.com/chevrolet/chevelle-0-60-times)
26. [Car Life's top speed of 1970, after SlashGear](https://www.slashgear.com/1935736/top-speed-1970-chevrolet-chevelle-ss)
27. [1970 Chevelle SS 454, auto-data](https://www.auto-data.net/en/chevrolet-chevelle-ii-sport-coupe-facelift-1970-ss-454-7.4-turbo-jet-v8-365hp-57554): weight and turning circle
28. [FastestLaps on the same car](https://fastestlaps.com/models/chevrolet-chevelle-ss-454-1970) (80 to 0 mph; seen in search results only)
29. [Autoblog on the 2001 Acura TL](https://www.autoblog.com/es-us/buy/2001-Acura-TL/review/): under 7.5 s
30. [Honda's specifications of the 2001 3.2 TL](https://hondanews.com/en-US/releases/release-2ea5ea0680040267aa1e6d004c34c89f-2001-acura-3-2-tl-specifications): weight 3,483 lb, 62/38 front to rear, turning circle 36.8 ft
