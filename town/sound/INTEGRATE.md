# Putting the sound into the game

The game repository could be read, so names below are the game's own. Nothing there was changed. The glue code at the end compiles against stand-ins for `Valley` and `MixBus`; it has **not** run in Unity.

## What to copy

| From | To | Note |
|---|---|---|
| `csharp/*.cs` (not the `.csproj`) | `Assets/Amherst/TownSound/` | C# 9, no Unity types, namespace `Amherst.TownSound`. `EngineVoice`, `RoadVoice`, `Dsp` and `Ground` exist there and in the game; the namespaces keep them apart |
| `bank/*.flac`, `bank/bank.json` | `Assets/StreamingAssets/Sound/bank/` | read as bytes, so no import setting can change a loop. 48 MB on disk, 79 MB in memory |
| `mix.json`, `map.json`, `reverb.json`, `rooms.json`, `lake.json` | `Assets/StreamingAssets/Sound/` | text |

Set **Project Settings > Audio > System Sample Rate to 48000** (it is 0 now, meaning whatever the device has). All synths and files here are 48 kHz.

## How a frame goes

1. The game fills `World`: where the ear is, hour, weather, district, the own vehicle, other vehicles.
2. `Director.Update(dt)` on the game thread (0.02 ms here) decides. Beds glide to the levels of the place. Every tenth of a second all loops in reach are ranked by loudness at the ear plus priority, the best 21 get a voice, the rest fall silent over a quarter of a second. Single sounds take a free slot or push out a less important one.
3. `Mixer.Render(buses, n)` on the audio thread, 64 samples at a time, adds to the game's four buses: engine 0, tyres 1, ambience 2, interface 3, so the volume sliders go on working. No lock, no memory.

Moving things keep their voice through a key: write each car into the **same `Movers` index** as long as it lives. The director sets angle, distance, dullness, reverb share and Doppler each frame; the audio thread glides there.

## What replaces what

| In the game now | With this |
|---|---|
| `EngineVoice`, `RoadVoice` | off; `Mixer.Engine` and `Mixer.Road` take over |
| `AirVoice`: wind, leaves, traffic, murmur, lap, falls, rain | set those targets to 0; the beds and places take over |
| `AirVoice`: nine bird calls, owl, crickets near by | **keep.** They are not repeated here. Measured at a busy morning they are −32 LUFS, about as loud as one's own steps and 10 dB over this wind: begin with half the gain in `Sing` (−38). Its crickets (−41) fit |
| `TrafficHorn` | off; set `Movers[i].Horn` for as long as the horn is pressed |
| `MixBus` limiter (.62) | keep, or use `Master` from `Mixer.cs`: it looks 2 ms ahead and starts at .82. The scenes were judged with `Master` |
| chime | keep |

## What the game calls

| When | Call |
|---|---|
| footfall (`AudioFootfall`) | `Step(surface, gait, side, x, y, own, pace)`; pace .7 slow to 1.3 fast. Others' feet: `own` false, within 32 m |
| jump, landing | `Step(surface, Gait.Jump or Gait.Land, …)` |
| hit (`AudioImpact`) | `Bump(strength)`, 0 to 1; while metal drags along something, `World.Scrape` 0 to 1 (`Hedge` for bushes) |
| a door opens | `Door(x, y, glass)`; within 4 m of a door in `map.json` its bell rings |
| lightning | `Lightning(metres, bearing)` at the flash; the thunder comes metres/343 s later |
| car door, bus doors | `Once("car/open_car", x, y)`, `car/shut_car`, `_old`, `_truck`, `bus/air`, `bus/door` |
| teleport, load, long jump in time | `Reset()` |

Hours, trains, geese, leaves along the curb, drips, shop hums and the leaf blowers come by themselves.

**Surfaces.** Asphalt, Concrete, Wood: same name. Pavements of brick: `brick`; steps: `stairs`, `stairs_wood`; floors of shops: `tile` or `wood`. Grass: `grass`, or `leaves_dry` under trees. Forest: `leaves_dry` (wet ground turns it into `leaves_wet`). Dirt: `gravel` on paths, else `grass`. Sand and Water have no steps of their own here: use `grass` 6 dB down, and nothing.

**Engines.** `EngineKind.For("bus")` knows the names in `specs.json`, and `motorcycle` and `scooter`, which are not in it yet. For traffic only speed is known: one `Gears` per car turns speed and acceleration into engine speed and load.

**Windows.** `Ear.Car` closed, `Ear.CarOpen` window down or no roof, `Ear.Bike`. The change glides over .12 s. In third person behind a closed car use `CarOpen`; `Car` is for the driver's seat.

**Walls.** `World.Blocked` answers 0 (clear) to 1 (nine metres of house). It is asked at most a few times a frame. `Walls` in `tool/Stage.cs` does it from the grids in `town/people/out/` for downtown and campus; elsewhere return 0. `WallLeft` and `WallRight`, metres to the nearest wall, set the slap of a street.

**Unity's own sources.** For sounds that stay outside this mixer, `reverb.json` has the nearest Audio Reverb Zone settings under `unity`.

**Levels.** Change `mix.json`; only wind, rain, murmur and the cafe's room have theirs in `Director.Bed`. The last rule that fits a name wins, `lufs` is the loudness at the ear at `at` metres.

## Boat, rooms and drivers

The boat (`town/lake`), most of the rooms (`town/interiors`) and the drivers (`Drivers13`, `town/people`) were on their own branches when this was written: `claude/affectionate-wozniak-yimh3j`, `claude/funny-hamilton-0jmo4a`, `claude/compassionate-franklin-qlfst2`. They were read, not changed. **None of the three snippets below has run in the game.**

### Every event, its sound, its place, its distance

"Distance" is how far it can carry at most; a louder town hides it sooner. "By itself" means the director starts it from the values it is given.

| Event | Sound | Where it plays | Distance |
|---|---|---|---|
| Boat: engine starts, stops (`Running`) | `boat/start`, `boat/stop` | at the ear when aboard, else at the boat | 200 m, 90 m |
| Boat: engine, on and off throttle | own engine `outboard` when aboard; else loops `engine/outboard/900…5200_on/_off` | at the ear; at the stern | 600 m |
| Propeller in air (`Thrust` near 0 at high revs) | `boat/prop_air`, and the engine loses its load | stern | 300 m |
| Water along the hull; at rest | `boat/wash`, `boat/spray`; `boat/lap` | boat | 140, 110; 90 m |
| Hull falls onto a wave (jump of `Vz` over 2.2 m/s) | `boat/slap` | boat | 200 m |
| Boat knocks on a dock (by itself, or `Knock(strength)`) | `boat/bump` | boat | 130 m |
| Aground (`Aground` > 0) and moving | `boat/scrape` | boat | 90 m |
| Oar stroke, tied boat moving | `boat/oar`, `boat/rope` | boat | 90, 25 m |
| Trailer rolls (`Trailer`), winch, launch | `boat/trailer` by itself; `Once("boat/winch"…)`, `Once("boat/launch"…)` | ramp | 90 m |
| Small waves, by wind | `lake/calm`, `lake/windy` | nearest shore | 85 m |
| Waves under a dock; floating dock works | `lake/dock`, `lake/dock_creak` | nearest dock | 25, 30 m |
| Frog chorus in spring, in summer | `lake/peepers`, `lake/frogs` | two coves | 500, 350 m |
| Single frog, warm wet autumn evening | `lake/peeper` | trees by the shore | 120 m |
| Loon | `lake/loon_wail`, `lake/loon_tremolo` | out on the water, 250 to 600 m off | 2.5, 2 km |
| Fish | `lake/fish` | water near by | 80 m |
| Player is in a room (`World.Room`) | that room's `bed/*`; `voices/few` or `voices/hall` with guests | all round | the room |
| Machines of the room | `room/fridge`, `griddle`, `oven`, `compressor`, `jukebox`, … | their place in `rooms.json` | 30 m, compressor 60 |
| Work and guests | `room/plate`, `page`, `scissors`, `impact`, `tray`, … | their place in `rooms.json` | 30 m, impact and clank 60 |
| Door of the room | `Door(x, y)`: `door/glass`, `door/wood`, `room/chime` or `room/lift` | door | as in `mix.json` |
| Steps in the room | `Step(null, …)` takes the room's floor | feet | 32 m |
| Friendly tap | `driver/tap_car`, `_big`, `_bus` | that car | 300 m |
| Annoyed; long | `driver/annoyed_*`; `driver/long_*` | that car | 450 m, bus 700 |
| Hard braking | `driver/chirp`, `driver/squeal` | that car | 120, 180 m |
| Window goes down; music from inside | `driver/window`; `driver/music_a…c`, dull until it is down | that car | 18; 70 m |
| Two cars touch | `Bumped(i, strength)`: a `car/bump_*`, then `driver/oh`, `driver/sigh`, and a door | that car | 35 m for the voice |

### The boat

Fill `World.Boat` each frame from `Skiff`. **The skiff's y points north, this map's south: turn the sign of `Vy`.** The director sets `World.Kind`, engine speed and load itself while `Aboard`, so write the boat after the vehicle.

```csharp
ref var b=ref w.Boat;b.Live=true;b.Aboard=playerSitsInIt;
b.X=(float)mapX;b.Y=(float)mapY;b.Heading=headingRadians;b.Vx=skiff.Vx;b.Vy=-skiff.Vy;b.Vz=skiff.Vz;
b.Running=skiff.Running;b.Gear=skiff.Gear;b.Rpm=skiff.Rpm;b.Throttle=skiff.Throttle;
b.Thrust=skiff.Thrust;b.Wet=skiff.Wet;b.Aground=skiff.Aground;b.Stroke=skiff.Stroke;
```

**Pitch.** Aboard, the engine is computed from `Rpm`: one cylinder, one stroke of power in two turns, so its note is `Rpm/120` Hz. From the shore the nearest loop of 900, 2000, 3500 and 5200 rpm is played at `Rpm / its own rpm`, between .6 and 1.7. Above a load of about .4 it is `_on`, below .28 `_off`.

`Skiff` gives no "touched a dock". A knock is taken from a sudden sideways jump of its speed away from a dock less than 3.5 m off. In the recorded ride it finds the one landing and none of the waves. If the skiff ever reports contact, call `Knock` and drop that guess.

`World.Month` (10.5 is mid October) decides about frogs and loons.

### The rooms

```csharp
w.Room=inside?"diner":null;w.Ear=inside?T.Ear.Room:T.Ear.Outside;w.DoorOpen=door;   // door 0..1
if(justWentThrough)d.Door(d.Rooms["diner"].DoorX,d.Rooms["diner"].DoorY);
d.Run("room/jukebox",40);                                                           // a machine, for so many seconds; 0 stops it
```

Names: `antonios`, `barber`, `books`, `diner`, `franklin` (dining hall), `garage`, `library`, `lookout` (cafe), `store` (night shop), `tower` (study floor). `World.People` are the guests. `World.Height` counts from the room's floor. The street is dulled by each room's wall (14 to 27 dB) and comes louder near the front window and through the open door.

### The drivers

One `Tempers` for the town, `Step(dt)` once a frame, then `Drive(i, state, dt)` for each car, with `i` its place in `Movers`:

| State in `Drivers13` | Sound |
|---|---|
| `why` 1, and `why` of the car in `blame` is 0 (nothing holds it), both standing | tap after 3 s, annoyed after 14, long after 32 |
| `manner` | stretches those times: hurried × .55, lost × 1.5, new licence × 1.8, careful × 2.2 and never more than a tap |
| `acc` under −4.5 m/s² and 1.2 times harder than `car.dec` | chirp or squeal |
| the same under −6 with `why` 1 or 5 (somebody pulled out) | also a horn, at night too |
| `waved` | one in four taps thanks |
| `still` over 12 s, dry, 8 to 21 h, every third car | window down, music |
| `man` becomes 3 or 4, `gotOut` | car door opens or shuts |
| `why` 2, 3, 6, 9 (light, sign, people, crossing) | nothing: they wait in peace |

No impatient horn from 22:00 to 6:30, and never two at once. `Drivers13` has no state for a collision: the game calls `Bumped`.

## Glue

In `MixBus`: a field `public TownSound.Mixer town;`, and in `Render` instead of `engine.Render(…)` and `road.Render(…)`, after `air.Render(…)`:

```csharp
if(town!=null)town.Render(all,n);     // all={el,er,tl,tr,al,ar,ul,ur}, made once in the constructor
```

Beside `AudioSystem.cs`:

```csharp
using UnityEngine;
using System.IO;
using T=Amherst.TownSound;
namespace Amherst
{
    public sealed class TownAudio
    {
        readonly T.Director d;readonly T.Gears[] gears=new T.Gears[48];readonly float[] was=new float[48];readonly int[] who=new int[48];
        static readonly string[] places=System.Enum.GetNames(typeof(Valley.District));
        // Reads 48 MB and unpacks it to 79 MB (one to two seconds): call it on a worker thread behind the loading card, then set MixBus.town=audio.Mixer.
        public TownAudio(string folder){
            string Text(string f)=>File.ReadAllText(Path.Combine(folder,f));
            var bank=new T.Bank(Text("bank/bank.json"),Text("mix.json"),f=>File.ReadAllBytes(Path.Combine(folder,"bank",f)));
            d=new T.Director(bank,Text("mix.json"),Text("map.json"),Text("reverb.json"),null,Text("rooms.json"),Text("lake.json"));
        }
        public T.Mixer Mixer=>d.mix;public T.Director Director=>d;
        public void Late(float dt,string vehicle,bool closed,float canopy){
            var w=d.world;var ride=Valley.OnFoot?null:T.EngineKind.For(vehicle);
            w.X=Valley.PlayerMap.x;w.Y=Valley.PlayerMap.y;w.Heading=Valley.PlayerHeading;                // on foot better the heading of the camera
            w.Hour=Valley.Hour;w.Wind=new Vector2(Valley.Wind.x,Valley.Wind.z).magnitude;w.Gust=Valley.Gust;w.Rain=Valley.Rain;w.Wet=Valley.Wet;
            w.District=places[(int)Valley.Region];w.Canopy=canopy;
            w.Ear=ride==null?T.Ear.Outside:vehicle=="motorcycle"||vehicle=="scooter"?T.Ear.Bike:closed&&Valley.FirstPerson?T.Ear.Car:T.Ear.CarOpen;
            w.Kind=ride;w.EngineOn=ride!=null;w.Rpm=Valley.Rpm;w.Load=Mathf.Clamp01(Valley.Load);w.Speed=Mathf.Abs(Valley.Speed);
            w.SlipFront=Slip(0);w.SlipRear=Slip(2);w.GroundRight=Under(Valley.WheelSurface[0]);w.GroundLeft=Under(Valley.WheelSurface[1]);
            w.Grounded=Valley.WheelGrounded[0]||Valley.WheelGrounded[1]||Valley.WheelGrounded[2]||Valley.WheelGrounded[3];
            int near=0;for(int i=0;i<Valley.WalkerCount;i++)if((Valley.Walkers[i].map-Valley.PlayerMap).sqrMagnitude<1600)near++;
            w.People=near;w.Talk=.6f;
            for(int i=0;i<w.Movers.Length;i++)w.Movers[i].Live=false;
            for(int i=0;i<Valley.CarCount;i++)Traffic(Valley.Cars[i],dt);
            for(int i=0;i<who.Length;i++)if(!w.Movers[i].Live)who[i]=0;
            d.Update(dt);
        }
        void Traffic(in Valley.Car c,float dt){
            if((c.map-Valley.PlayerMap).sqrMagnitude>270*270)return;
            int at=-1,free=-1;                                                                       // the same place for as long as the car lives
            for(int i=0;i<who.Length;i++){if(who[i]==c.id+1){at=i;break;}if(free<0&&who[i]==0)free=i;}
            if(at<0){if(free<0)return;at=free;who[at]=c.id+1;was[at]=c.speed;gears[at]=default;}
            ref var m=ref d.world.Movers[at];float v=Mathf.Abs(c.speed);
            m.Live=true;m.Kind=T.EngineKind.Four;                                                     // choose by c.type once the fleet has its names
            m.X=c.map.x;m.Y=c.map.y;m.Vx=Mathf.Sin(c.heading)*c.speed;m.Vy=-Mathf.Cos(c.heading)*c.speed;
            gears[at].Step(m.Kind,v,dt>0?(v-was[at])/dt:0,dt,out m.Rpm,out m.Load);was[at]=v;
        }
        // The game's own measure of sliding, one axle at a time; 0 rolls, 1 is locked or spinning.
        static float Slip(int first){
            float most=0;
            for(int i=first;i<first+2;i++)if(Valley.WheelGrounded[i])most=Mathf.Max(most,Mathf.Max(Mathf.Abs(Valley.WheelSlipSide[i])-.17f,Mathf.Abs(Valley.WheelSlipForward[i])-.3f));
            return Mathf.Clamp01(most*3.2f)*Mathf.Clamp01((Mathf.Abs(Valley.Speed)-2)/4);
        }
        static T.Ground Under(Valley.Ground g)=>g switch{
            Valley.Ground.Concrete=>T.Ground.Concrete,Valley.Ground.Grass=>T.Ground.Grass,Valley.Ground.Dirt=>T.Ground.Dirt,Valley.Ground.Sand=>T.Ground.Dirt,
            Valley.Ground.Wood=>T.Ground.Wood,Valley.Ground.Forest=>T.Ground.Leaves,_=>T.Ground.Asphalt};
        public void Footfall(int side,Valley.Ground g,float pace,bool trees){
            string s=g switch{Valley.Ground.Concrete=>"concrete",Valley.Ground.Wood=>"wood",Valley.Ground.Dirt=>"gravel",Valley.Ground.Forest=>"leaves_dry",
                Valley.Ground.Grass=>trees?"leaves_dry":"grass",Valley.Ground.Sand=>"grass",Valley.Ground.Water=>null,_=>"asphalt"};
            if(s!=null)d.Step(s,pace>.5f?T.Gait.Run:T.Gait.Walk,side,Valley.PlayerMap.x,Valley.PlayerMap.y,true,.85f+.3f*pace);
        }
    }
}
```
