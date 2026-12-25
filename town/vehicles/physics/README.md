# How vehicles move (job B)

One driving core that takes a table of numbers per vehicle. It keeps today's tyres, gearbox, steering rack, traction control and anti-lock brakes. The coupe and the roadster are two rows of the table and drive as now.

| File | What it is |
|---|---|
| `../specs.json` | the numbers: `vehicles.<name>.physics` is written here, `shape` belongs to the models |
| `core.py` | the core, and a rigid body on springs to test it with |
| `vehicles.py` | today's two cars, and `make()`: a row from figures one can look up |
| `tune.py` | finds torque, power, grip and steering lock so that a vehicle reaches its figures; writes `specs.json` |
| `trials.py`, `test_four.py` | the track tests, and the table below (`python3 test_four.py --md`) |
| `today/` | today's unchanged C# files from `../reference`, compiled against a small stand-in for Unity: the yardstick |
| `tuneall.sh` | `tune.py` for all ten at once |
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

## The ten vehicles

Numbers in brackets with ~ are my estimates from vehicles of the same class, because I found no public test. Magazine times start after one foot of rolling, as magazines measure; police and bus times start at rest. "Reached" means within 5 % (times 8 %, side grip 7 %).

| Vehicle | Test | Target | Result | Reached | Source |
|---|---|---|---|---|---|
| hatchback | 0-60 mph, s | 10.6 | 10.59 | yes | 1 |
| hatchback | 0-77 mph, s | 18.0 | 17.92 | yes | 1 |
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
| suv | 0-60 mph, s | 8.0 | 8.01 | yes | 6 |
| suv | 0-88 mph, s | 16.3 | 16.27 | yes | 6 |
| suv | top speed, mph | (~120) | 119.7 | yes | estimate |
| suv | 70-0 mph, ft | (~175) | 175 | yes | estimate |
| suv | turning circle, ft | 37.4 | 37.4 | yes | 7 |
| suv | skidpad, g | (~0.82) | 0.82 | yes | estimate |
| pickup | 0-60 mph, s | 5.9 | 6.16 | yes | 8 |
| pickup | 0-100 mph, s | 14.8 | 14.81 | yes | 8 |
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
| taxi | 0-100 mph, s | 30.6 | 31.32 | yes | 12 |
| taxi | top speed, mph | 114 | 113.9 | yes | 12 |
| taxi | 70-0 mph, ft | 180 | 178 | yes | 12 |
| taxi | turning circle, ft | 33.5 | 33.5 | yes | 13 |
| taxi | skidpad, g | 0.82 | 0.82 | yes | 12 |
| police | 0-60 mph, s | 6.26 | 6.26 | yes | 14 |
| police | 0-100 mph, s | 14.57 | 14.57 | yes | 14 |
| police | top speed, mph | 148 | 147.6 | yes | 14 |
| police | 60-0 mph, ft | 129.7 | 130 | yes | 14 |
| police | turning circle, ft | 38.9 | 38.9 | yes | 15 |
| police | skidpad, g | (~0.86) | 0.86 | yes | estimate |
| ambulance | 0-55 mph, s | (~13) | 13.55 | yes | estimate |
| ambulance | 0-65 mph, s | (~19.5) | 19.5 | yes | estimate |
| ambulance | top speed, mph | (~78) | 77.9 | yes | estimate |
| ambulance | 60-0 mph, ft | (~165) | 165 | yes | estimate |
| ambulance | turning circle, ft | 54.1 | 54.1 | yes | 17 |
| ambulance | 0-55 mph, s (KKK-A-1822F) | at most 25 | 13.6 | yes | 16 |
| ambulance | top speed, mph (KKK-A-1822F) | at least 70 | 77.9 | yes | 16 |
| fire_engine | 0-35 mph, s | (~13) | 12.99 | yes | estimate |
| fire_engine | 0-55 mph, s | (~32) | 31.98 | yes | estimate |
| fire_engine | top speed, mph | 68 | 67.8 | yes | 18 |
| fire_engine | 60-0 mph, ft | (~205) | 205 | yes | estimate |
| fire_engine | turning circle, ft | 52.7 | 52.7 | yes | 19 |
| fire_engine | 0-35 mph, s (NFPA 1901) | at most 25 | 13.0 | yes | 18 |
| fire_engine | 20-0 mph, ft (NFPA 1911) | at most 35 | 22.9 | yes | 20 |
| fire_engine | top speed, mph (NFPA 1901) | at most 68.5 | 67.8 | yes | 18 |
| fire_engine | 60-0 mph, ft (FMVSS 121) | at most 310 | 205.0 | yes | 21 |
| bus | 0-30 mph, s | 16.23 | 16.23 | yes | 22 |
| bus | 0-50 mph, s | 37.96 | 38.0 | yes | 22 |
| bus | top speed, mph | (~65) | 64.7 | yes | estimate |
| bus | 60-0 mph, ft | (~225) | 225 | yes | estimate |
| bus | turning circle, ft | 88 | 87.9 | yes | 23 |
| bus | 60-0 mph, ft (FMVSS 121) | at most 280 | 225.0 | yes | 21 |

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
| Taxi | One gear, no shifts: smooth on W, turns the tightest circle. |
| Police car | Highest top speed of the ten, all wheels pull; Space for a quick turn-around at 35 mph. |
| Ambulance | Heavy: S early, steer in small taps, Space swings the rear only a quarter turn. |
| Fire engine | 20 tons: W builds speed slowly, S needs twice the room of a car; full A or D turns tighter than its length suggests. |
| Bus | Slowest away; swing wide with A or D, the rear wheels cut the corner. |

## Looked up, estimated, invented

- **Looked up:** weight, wheelbase, times, top speed, braking, turning circle, side grip where a source is given; track widths of sedan, bus, fire engine (front) and ambulance; the bus's weight per axle.
- **Estimated:** centre height, weight share, ride frequency, damping, roll per g, drag area, wheel mass, remaining track widths and outer sizes, and every number marked ~. Dimensions go into `physics.sockets` and `physics.radius`; when a model has other ones, change them in `vehicles.py` and run `tune.py`.
- **Taken from different years or versions:** the police car's turning circle is that of the 2016 model, the van's that of a 2022 Transit 150, the ambulance's that of the 2005 chassis. The bus's 44 ft radius may be to the body and not the kerb.
- **Invented for play:** gear speeds, how much steering the keys allow at speed, the counter-steer help and slide catching (both as today). Fire engine, ambulance and bus have one wheel per side where the real rear axle has two.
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
14. [Michigan State Police, 2027 vehicle tests](https://www.michigan.gov/msp/-/media/Project/Websites/msp/training/2027-Model-Year-Police-Vehicle-Evaluation-Program-Preliminary-Results.pdf); weight and wheelbase from [J.D. Power](https://www.jdpower.com/cars/2022/ford/explorer/utility-4d-police-awd/specs) and [Ford](https://www.ford.com/content/dam/brand_ford/en_us/brand/police/legacy/FordPro_Police_MY25PIU_guide.pdf)
15. [2016 Police Interceptor Utility, J.D. Power](https://www.jdpower.com/cars/2016/ford/explorer/utility-4d-police-awd-v6/specs)
16. [Federal ambulance specification KKK-A-1822F](https://www.alabamapublichealth.gov/ems/assets/gsa.kkk.1822f061915.pdf)
17. [Ford E-Series 2005, Ford-Trucks](https://www.ford-trucks.com/specs/2005-2/2005-ford-e-series-2/) (seen in search results only)
18. [Fire apparatus standards, after NFPA 1901](https://miweblink.metro-inet.us/LakeElmoPublic/0/edoc/340115/Fire%20apparatus%20standards.pdf)
19. [Pumper turning radius, Johns Creek](https://johnscreekga.gov/app/uploads/2024/02/pumper-turning-radius.pdf)
20. [Fire Apparatus Magazine on brake tests](https://fireapparatusmagazine.com/?p=54285)
21. [NHTSA on air brake stopping distances, FMVSS 121](https://www.nhtsa.gov/document/121stoppingdistancefrpdf)
22. [Altoona bus test of a 40 ft New Flyer, 2010](https://www.pa.gov/content/dam/copapwp-pagov/en/penndot/documents/programs-and-doing-business/transit/procurement/documents/new-flyer-of-america-model-xde-40.pdf)
23. [New Flyer XD40, CPTDB](https://cptdb.ca/wiki/index.php/New_Flyer_Industries_XD40)
