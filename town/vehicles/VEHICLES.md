# Ways to get around

The owner wants the range of transport that Grand Theft Auto V has, fitted to Amherst. GTA is the yardstick for variety and feel only: every shape, name and livery here is our own, no maker's logos, no copied designs or names.

## Today
Two cars can be driven (a coupe and a roadster, switched with B). Traffic has six body types that cannot be entered. There are bus stops (80 in `src/transit.json`) and a rail line (`src/rail.json`: track, two sidings, nine crossings), but nothing runs on them. Movement on foot has running, climbing and falling.

## The plan

| GTA has | Amherst gets | Wave |
|---|---|---|
| Any car on the street can be taken | Walk up to any parked or stopped car, get in, drive it; each type feels different | 1 |
| Compacts, sedans, SUVs, coupes, muscle, vans, pickups | Old hatchback, family sedan, wagon, SUV, pickup, delivery van, 1970s muscle car | 1 |
| Bicycles | Town bike, road bike, mountain bike: Norwottuck Rail Trail, campus, racks | 1 |
| Motorcycles | Small scooter, standard motorcycle, dirt bike | 1 |
| Buses | Town bus on real stops: ride as a passenger or drive it; school bus | 1 |
| Taxis | Hail or call one, ride to a point on the map, skip the ride | 1 |
| Emergency | Police car, ambulance, fire engine, with lights and siren, at their real stations | 1 |
| Service, utility, commercial | Garbage truck, snowplow, flatbed, box truck, truck with trailer | 2 |
| Off-road, farm | Tractor with trailer, all-terrain vehicle, golf cart | 2 |
| Small electric things | Stand-up scooter, skateboard | 2 |
| Boats | First the aluminium skiff of `town/phone/boat/BOAT.md`, then canoe, kayak, rowing shell (two boathouses are on the river), small motorboat; swimming | 3 |
| Trains | A freight train on the line, with working crossing gates; climb on and ride | 3 |
| Planes | Two-seat trainer from the airfield across the river (one runway, 14/32, about 1,020 x 15 m) | 4 |
| Helicopters, parachute | Medical helicopter; parachute | 4 |
| Blimp, cable car | Hot-air balloon over the valley (invented) | 4 |

Left out: military vehicles and weapons on vehicles; submarines.

Waves 3 and 4 need water you can enter and a world that loads at 50 m/s and is seen from 600 m up. That is separate work in the game; models and physics can be made ahead of it.

## Two jobs

### A. The fleet: models (`town/vehicles/models/`)
One Python script per vehicle, as with the downtown things in `town/downtown/models` (look there for style, helpers and the npz layout: `pos0 nrm0 uv0 slot0 color0 colors0` and level 1, plus a level 2 for traffic at a distance).
- Units metres, x right, y forward, z up, origin on the ground in the middle between the axles. Separate parts with their own pivot in the metadata: every wheel, steering wheel or bars, doors, hood, trunk, fork, pedals, crank, rotor, propeller, control surfaces, gates, trailer.
- Metadata per vehicle: wheel radius and width, axle and hinge points, seats (point, facing, pose), handholds, foot points, door side, lamp points by kind, plate, exhaust, number of passengers, collision boxes (at most 6), crumple zones.
- Triangles near / middle / far: car 25-35,000 / 5,000 / 600 with an interior one can sit in; bus or truck 35-45,000 / 7,000 / 900; bicycle 9,000 / 1,500 / 200; motorcycle 18,000 / 3,000 / 300; boat 8,000 / 1,500 / 200; plane 25,000 / 4,000 / 500. Round wheel arches, panel gaps, thick glass edges, door seams, lamps with depth, wear and dirt by age.
- Several honest colours and ages per type; own invented fleet liveries in plain shapes. Real town names may be written on town vehicles; no logos.
- Four pictures each (front, back, side, seat) next to a 1.8 m person, looked at by you.

### B. How they move: physics (`town/vehicles/physics/`)
A plain simulation in Python with numbers per vehicle, tested in the cloud, then a C# core without Unity types (namespace `Amherst`, C# 9, .NET Standard 2.1, no memory per step, floats). Today's car code is in `reference/`: keep its tyre model and gears, and make it take a table of numbers so that one core drives every wheeled thing. **The two cars of today must come out the same as now.**
- Cars, trucks, buses: mass, height of the centre, wheelbase, track, gears, brakes, springs, roll, trailer with a hitch (jack-knife, reversing).
- Two wheels: balance through lean and counter-steer, helped enough to be fun on a keyboard; wheel slip, wheelie, falling off above a clear limit; bicycle with pedalling, stamina, uphill and coasting; kerbs and gravel.
- Boats: buoyancy from hull points, paddle and oar strokes, current, wake, capsizing. Plane: lift, drag, stall, ground run. Helicopter and balloon: simple and stable. Train: along a track, with weight.
- Controls for keyboard (WASD, Space, Shift) and the same for a gamepad; one line per vehicle on what the keys do.
- Tests per vehicle against public figures of the real kind: 0-60 mph, top speed, braking distance, turning circle, lean angle, take-off run. A table with target, result and source. At most 0.15 ms per step for the player's vehicle.

## Order and hand-over
Wave 1 first, in both jobs: bicycle, pickup, van, sedan, hatchback, SUV, motorcycle, scooter, bus, police car, ambulance, fire engine, taxi, then the rest. Commit and push after each vehicle. A pull request after every six to eight vehicles, not merged by you, with a table and what is invented. A shared file `town/vehicles/specs.json` holds the numbers both jobs need (wheelbase, track, wheel radius, mass, seats): job A writes the shapes to it, job B the masses and forces; if both need a field first, take a public figure of the real kind and note it.
