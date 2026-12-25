# Amherst detail pass: foundation contract

Project: `/Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees/detail-pass`. `A/` = `Assets/Amherst/`. Compile-checked only; nothing here has been run.

## 1. Rules
- The game is `Homecoming` (partial MonoBehaviour, private state); the world renderer is `Neighborhood` (partial). Implement hooks in a NEW file: `namespace Amherst{public sealed partial class Homecoming{ partial void NightStart(){...} }}`. There you can use every private field (`data`, `town`, `lens`, `sun`, `car`, `walker`, `player`, `heading`, `speed`, `floor`, `walking`, `page`, `chassis`, `tires[]`, `traffic`). Other classes reach the game via `Homecoming.Game` (null until the first frame).
- Implement ONLY hooks carrying your system name. Unimplemented hooks compile away. Call sites are already wired; do not add any.
- Every dispatch is guarded: an exception logs `AMHERST <system> disabled: <msg>` once and that system gets no more calls (Dispose still runs).
- `Valley.Classic` is true with `-classic`, and under `-amherstTest` unless `-shotTour` or `-detail` is passed (so the old image harnesses are untouched). In classic nothing dispatches. Do not test `testing` yourself.
- Map space: `Vector2(x east, y SOUTH)` metres. World = `(x, height, -y)`. `WorldData.Direction(a)=(sin a,-cos a)`, `WorldData.Heading(v)` radians (`A/WorldData.cs:191-192`). Cells are 144 m: `WorldData.Cell(p)`, `Origin(cell)` (:189-190).
- Log exactly one `Debug.Log("AMHERST <system> ready: <counts>")` in your Start.

## 2. Valley (`A/Valley.cs`, static, read anywhere)
```csharp
Valley.Sys.Light,Night,Folk,Traffic,CarFeel,Audio,Kerbside,Roadwear,Nature,Play,Errands  // ids 0..10
bool Classic, Testing;  float Quality;            // .35..1, frame governor writes it; "-quality x" pins it
bool Off(int sys); bool Off(string name);         // "-no<name>", classic, or faulted; any feature name works ("leaffall")
void Disable(string name,string reason); bool Has(string flag);
float Hour, Night, Dusk; Vector3 SunDir; bool ClockOwned;   // light sets ClockOwned and then writes these + FogColor/FogDensity
int Weather(0 fair,1 overcast,2 rain,3 fog); float Rain, Wet; bool WetOwned;
Vector3 Wind; float Gust; bool WindOwned;         // nature sets WindOwned and writes them
Color FogColor; float FogDensity; int LightingSerial;       // serial++ on every lighting change
void RequestHour(float h,bool snap=false); void RequestWeather(int w,bool snap=false);
bool TakeHour(out float h,out bool snap);         // clock owner polls each tick
float NightAt(h), DuskAt(h); bool DayAt(h);       // shared default curves
float Time, Dt, RealDt; int Frame, Page; bool Paused, Muted;  // Time/Dt stop while paused
Vector3 PlayerPos, PlayerVel, PlayerForward; Vector2 PlayerMap; float PlayerHeading, Speed;
bool OnFoot, OnBridge, Cruise, Motoring, FirstPerson; Ground OnSurface; District Region;
Vector3 CarPos; Quaternion CarRot; Transform CarBody;
Camera Cam; Vector3 CamPos, CamForward; Plane[] Planes;
bool Visible(in Bounds b); bool Visible(Vector3 c,float r); float CamDistance2(Vector3 w);
float Rpm, Throttle, Load, Steer; int Gear; bool Braking, EngineOwned;   // estimate until carfeel sets EngineOwned
float[] WheelSlip, WheelSlipForward, WheelSlipSide, WheelLoad; bool[] WheelGrounded;
Vector3[] WheelPoint; Ground[] WheelSurface;      // 0 RF,1 LF,2 RR,3 LR, refreshed once per frame
Car[] Cars; int CarCount; bool CarsOwned; int TrafficCap(=6); float[] CarLength, CarWidth;
//  Car{Vector3 pos,forward; Vector2 map; float heading,speed,length,width; bool braking,upper; int type,id}
Walker[] Walkers; int WalkerCount;                // folk writes {pos,map,vel,crossing}; others read
int FootfallCount, FootfallSide; Vector3 FootfallPos; Ground FootfallGround;
enum Ground{Asphalt,Concrete,Grass,Dirt,Sand,Wood,Forest,Water}
enum District{Rural,Residential,Home,Downtown,College,Campus,Commercial,Woods,Waterside}
struct Cell{Vector2Int key; Vector2 origin; Bounds bounds; WorldData.Tile tile}
struct Impact{Vector2 point,probe,normal; float heading,forwardSpeed; bool front,rear,bridge; Vector3 velocity,safePosition; Quaternion safeRotation}
struct MapView{mid,center,zoom,width,height,small; Vector2 Project(Vector2 map); bool Inside(gui,margin)}
class Store{Set/GetString, Float, Int, Bool(key,..); Has; Remove}   // keys "<system>.<name>"
void Toast(string msg,float seconds=3);
float Hash01(int id); Hash01(int a,int b); Hash01(float x,float z); Hash01(float x,float z,int salt); int HashInt(int id,int count); uint Hash(uint)
Material Template(string name); Material NewMaterial(string template);  // Resources/Fx/<name>.mat; you Destroy the clone
```
Shader globals pushed every frame: `_ValleyTime(time,dt,realtime,quality)`, `_ValleyWind(xyz,gust)`, `_ValleyClimate(night,dusk,wet,rain)`, `_ValleySun(xyz,hour)`, `_ValleyFog(rgb,density)`.
Without a DayCycle, Hour is 13 or 17.75 (or the last requested hour); a request only flips the day/evening preset.

## 3. Homecoming hooks (`A/Hooks.cs`)
`<S>` is one of Light, Night, Folk, Traffic, CarFeel, Audio, Kerbside, Roadwear, Nature, Play, Errands; dispatch is always in that order.
```csharp
partial void <S>Start();                  // Homecoming.Start, after town, garage, travelers, Soundscape, first Place; behind the loading card
partial void <S>Load(Valley.Store s);     // right after your Start (empty store on first run and in tests)
partial void <S>Tick(float dt);           // Update, playing frames only: after Walk/Drive, Track, UpdateTraffic; before Pose
partial void <S>Late(float dt);           // every frame incl. paused/search (dt=0): camera final, Valley complete. Draw and do audio here
partial void <S>Reset();                  // end of Place(): any teleport
partial void <S>Dispose();                // OnDestroy
partial void <S>Save(Valley.Store s);     // inside Save(); never under -amherstTest
// S in Night, Folk, Traffic, Kerbside, Roadwear, Nature, Errands:
partial void <S>CellAttached(in Valley.Cell cell);  // replayed for all resident cells after Start
partial void <S>CellRetired(in Valley.Cell cell);   // tile rasters valid until you return
// Lighting (A/Lighting.cs); these three can run BEFORE LightStart
partial void LightRig();                  // end of SetLighting: lens, sun, Volume exist; town does not
partial void LightPreset(ref bool handled);  // first line of LightingPreset; handled=true replaces it all (you call town.Sky)
partial void LightApplied();              // after the stock preset, before town.Sky
partial void NightLighting(); partial void NatureLighting();   // after every lighting change
// Input
partial void PlayInput(float dt,ref float gas,ref float turn,ref bool handbrake,ref bool run);
partial void ErrandsInput(/*same*/);      // runs after PlayInput
partial void PlayTap(Key key,ref bool pressed); partial void PlayHeld(Key key,ref bool held);
// Driving (A/Handling.cs Motor, 100 Hz)
partial void CarFeelTorque(float gas,float forwardSpeed,bool handbrake,ref float torque,ref float brake);
partial void CarFeelStep(float step);     // after each clear physics step
partial void CarFeelImpact(in Valley.Impact impact,ref bool handled);
partial void AudioImpact(in Valley.Impact impact);
partial void TrafficDriveBlocked(Vector2 centre,Vector2 forward,float forwardSpeed,ref bool blocked);  // also Kerbside, Folk
partial void KerbsideWalkBlocked(Vector2 from,Vector2 to,ref bool blocked);                            // also Folk, Errands
// Camera: right after Pose(dt). view 0 chase,1 bonnet,2 foot 3rd,3 foot 1st,4 inspect
partial void CarFeelCamera(float dt,int view,ref Vector3 eye,ref Vector3 aim,ref float fov,ref bool handled); // also Play, Errands
// Characters
partial void AudioFootfall(int side,Vector3 position,Valley.Ground ground,float pace);  // also Nature; side -1 L, +1 R
// UI
partial void LightHud(); CarFeelHud(); PlayHud(); ErrandsHud();
partial void PlayPage(int page); partial void ErrandsPage(int page);
partial void PlayPause(Rect panel); partial void ErrandsPause(Rect panel);
partial void PlayMap(in Valley.MapView view); partial void ErrandsMap(in Valley.MapView view);
```
Notes: gas is +1 throttle .. -1 brake/reverse (the game has one axis); on foot gas/turn are forward/strafe. Handbrake/run are OR-ed with Space/Shift. Torque is engine N·m (split .87/1.13), brake is per-wheel N·m. An unhandled impact still stops the car dead; to handle, move the chassis to `impact.safePosition/safeRotation`, set velocities, set handled. `impact.normal` is an estimate. For 100 Hz wheel data read `tires[i].GetGroundHit` in `CarFeelStep`. The camera hook is post-Pose (not inside it): set eye/aim/fov and handled; roll is not supported; call `CameraCut(bool)` on a view change.

Accessors (internal, `A/Hooks.cs:179-280`):
```csharp
WorldData TownData; Neighborhood TownView; Camera GameCamera; Light SunLight;      // free
float GroundHeight(Vector2 map); Vector3 GroundPoint(Vector2 map,float lift=0);     // bilinear, ~60 ns
Vector3 StandingPoint(Vector2 map,float lift=0);  // adds raised sidewalk/bridge; scans triangles, few per frame only
Valley.Ground GroundKind(Vector2 map,bool precise=true);  // raster only when false (~.1 µs); true adds sand/water/road
bool RoadNear(Vector2 map,out WorldData.Match road);      // point,distance,heading,width(half),name,type,id; resident cells only
bool LaneNear(Vector2 map,Vector2 toward,out Vector2 lane,out float bearing);
bool SidewalkNear(Vector2 map,out Vector2 walk);          // steps out from the kerb through the walk field
List<Vector2> RouteBetween(Vector2 from,Vector2 to);      // A*, allocates, on demand only
Valley.District DistrictOf(Vector2 map);
void Teleport(Vector2 map,float bearing); void OpenPage(int page);
void HoldCamera(Vector3 eye,Vector3 aim,float fov); void ReleaseCamera();
```

## 4. Neighborhood hooks and access (`A/NeighborhoodHooks.cs`)
For systems needing the private `Block` (fields: tile, root, bounds, grove, lights, indicators, elements, fixedCars, walks). `<S>` in Night, Folk, Traffic, Kerbside, Roadwear, Nature, Errands.
```csharp
partial void <S>BlockAttached(Block block);  // end of Attach (A/Neighborhood.cs:870), before the Homecoming cell hook
partial void <S>BlockRetired(Block block);   // first line of Retire (A/Streaming.cs:177)
partial void <S>Draw(Camera cam);            // in Draw (A/Neighborhood.cs:1013): after fleet and tree shadows, before element batches
bool Resident(Vector2Int cell); int ResidentCells(List<Valley.Cell> into);
int Paving(Vector2 map);                     // 2 concrete, 1 asphalt, 0 neither, -1 unknown; two array reads
int LampPoses(Vector2Int cell,List<Matrix4x4> into);   // lamp lens poses
int PolePoses(Vector2Int cell,List<Matrix4x4> into);   // pole bases
int SignalPoses(Vector2Int cell,List<Matrix4x4> into);
List<WorldData.Footprint> Houses(Vector2Int cell);     // center, half, sin, cos, poly (map space)
Dictionary<int,List<Matrix4x4>> Elements(Vector2Int cell); // model id -> poses; 24..39 houses, 40..43 shop fronts, 44..49 parked cars
List<Vector3> WalkTriangles(Vector2Int cell);
Material WindowGlass, LampLens;              // shared by ALL panes / lenses
static Material NewLit(Texture tex,float smoothness);
Plane[] Frustum; Matrix4x4[] Scratch;        // 1023 scratch, valid inside Draw hooks
IReadOnlyList<PassingCar> Passing;
```
All `into` lists are appended to. There is no per-window data: window panes are sub-mesh 2 of the house models. Extra character rigs are NOT provided: `CastRig`, `BodySide`, `MotionTrack` are private to `A/Travelers.cs`; the folk builder owns that file and must expose what it needs.

## 5. Materials
`Assets/Editor/BuildExtras.cs` (`BuildExtras.Ensure()`, called from `BuildAmherst.Mac()`) writes into `Assets/Resources/Fx/` at BUILD time: one instanced `<Name>.mat` per `Fx/*.shader`, plus templates:
`Lit` (TownSurface copy, double sided, already warm), `LitEmissive` (`_EmissiveColor` in nits, `_EmissiveColorMap`), `LitCutout` (alpha test .5), `LitTransparent`, `LitDecal` (transparent, sort priority -20, for ground overlays), `Unlit`, `UnlitTransparent`, `UnlitAdditive` (`_UnlitColor`, `_UnlitColorMap`).
Never `new Material(Shader.Find(..))`: the variant is stripped. Use `Valley.NewMaterial("LitCutout")`, set properties on the clone, Destroy it in Dispose. A missing template logs a warning and falls back to TownSurface.
New variant: append ONE row to `Table` in BuildExtras.cs (append only):
```csharp
("PuddleDecal","LitDecal","_Smoothness=.92;_BaseColor=.1,.1,.12,.6"),
// base: "HDRP/Lit", "HDRP/Unlit" or an earlier row. overrides: _Float=1; _Color=r,g,b,a; _Tex=tex:Assets/Resources/x.png; surface=transparent; queue=+5; keyword=_NAME
```
Draw with `Graphics.RenderMeshInstanced(new RenderParams(mat){shadowCastingMode=..,receiveShadows=true},mesh,0,matrices,count)` in batches of at most 1023 from preallocated arrays, after a `Valley.Visible` test. Ground overlays: lift the mesh 5.5 mm (`data.World(p,.0055f)`); HDRP decals are off.

## 6. Custom unlit forward shader (put in `Assets/Resources/Fx/Name.shader`, load `Valley.Template("Name")`)
```hlsl
Shader "Amherst/Fx/Name" {
 Properties{_Tint("Tint",Color)=(1,1,1,1)}
 SubShader{
  Tags{"RenderPipeline"="HDRenderPipeline" "Queue"="Transparent" "RenderType"="Transparent"}
  Pass{
   Name "ForwardOnly" Tags{"LightMode"="ForwardOnly"}
   ZWrite Off ZTest LEqual Cull Off Blend One One      // or SrcAlpha OneMinusSrcAlpha
   HLSLPROGRAM
   #pragma target 4.5
   #pragma multi_compile_instancing
   #pragma vertex Vert
   #pragma fragment Frag
   #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Common.hlsl"
   #include "Packages/com.unity.render-pipelines.high-definition/Runtime/ShaderLibrary/ShaderVariables.hlsl"
   float4 _Tint,_ValleyFog;
   struct A{float3 p:POSITION;float2 uv:TEXCOORD0;UNITY_VERTEX_INPUT_INSTANCE_ID};
   struct V{float4 pos:SV_POSITION;float2 uv:TEXCOORD0;float dist:TEXCOORD1;};
   V Vert(A a){UNITY_SETUP_INSTANCE_ID(a);V o;
     float3 w=TransformObjectToWorld(a.p);            // camera-relative; GetAbsolutePositionWS(w) for world
     o.pos=TransformWorldToHClip(w);o.uv=a.uv;o.dist=length(w);return o;}
   float4 Frag(V i):SV_Target{
     float haze=exp(-i.dist*_ValleyFog.a);
     float3 c=_Tint.rgb*GetCurrentExposureMultiplier()*haze;  // _Tint in nits
     return float4(c,1);}
   ENDHLSL
 }}}
```
Colour written without the exposure multiplier is display-referred (same brightness day and night), as in HDRP/Unlit. For alpha blending mix toward `_ValleyFog.rgb` instead of scaling. Keep custom shaders transparent; opaque ones would need HDRP depth passes: use Lit templates.

## 7. UI and input
UI is IMGUI (`OnGUI`, `A/Dashboard.cs:48`) on a 1280x720 virtual canvas `W`x`H` (GUI.matrix scaled). Helpers (:32-42, :134): `Fill(x,y,w,h,Color)`, `Circle(p,r,c,tex)`, `Text(s,x,y,w,h,size,color,font,align,wrap)`, `Center`, `Right`, `Button(s,Rect,bright)`, `Line(a,b,width,c)`; colours `Ink, Milk, Gold, Mint, Muted, Glass`; fonts `normal, bold, script`. Pages: 0 play, 1 map, 2 journal, 3 pause, 4..7 play (`Valley.PagePlay+n`), 8..11 errands (`Valley.PageErrands+n`). Set `page` to open one: the game pauses and Esc returns. Toast: `Tell(msg,seconds)` or `Valley.Toast`. No HUD is drawn when rendering offscreen.
Keys: `Tap(Key)`, `Held(Key)` (`A/Homecoming.cs:46-47`); analog axes via `PlayInput`. Ticks do not run while a page is open: read keys for open pages in `PlayLate`/`ErrandsLate` or via `Event.current`.

## 8. World queries
- Height: `data.Height(p)` `A/WorldData.cs:317`, `data.World(p,lift)` :324; bridges `data.spans.Position(p,deck,lift)` `A/Overpasses.cs:134`.
- Roads: `data.roads[]` {name,type,id,widths,points} :113, `data.Nearest(tile,p)` :480, `data.LanePoint(road,p,dir)` :122, `data.Route(p,stop)` :580, `data.Pin` :548, `data.stops[]` :114, signals `data.controls`.
- Sidewalks: walk field via `town.Paving` / `SidewalkNear`; raised walks `town.WalkLift(p)` `A/Neighborhood.cs:577` (slow).
- Obstacles: `town.Blocked(p,margin)` :628 (slow), `town.InBuilding(p)` :621.
- Time: `clearDay` and `LightingPreset()` `A/Lighting.cs:60`. Weather: `weather`, `rain`, `ChangeWeather(n)`, `Climate(dt)` `A/Weather.cs:8-24`. Prefer `Valley.Request*`.
- Traffic: `Valley.Cars`; private list `traffic` in `A/Traffic.cs`; spawn cap `Valley.TrafficCap` (:34).

## 9. ShotTour (`A/ShotTour.cs`)
`Amherst -amherstTest -shotTour` with `AMHERST_SHOTS=<csv>` and `AMHERST_OUTPUT=<folder>`; add `-classic` for a before picture, `-shotHud` to capture the screen with HUD, `-no<system>` to isolate. List: `/Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees/tools/shots.csv` (14 shots).
```
name,eyeX,eyeZ,aimX,aimZ,eyeHeightAboveGround,fovDegrees,hour,weather,mode,settleSeconds
```
Map metres; weather 0..3 or clear/cloud/rain/mist; mode `drive` (car on the lane 6.5 m ahead of the eye, chase camera), `walk` (traveler 3.1 m ahead, third person), `free` (fixed camera at eye, aimed at .35x eye height above the aim point). Height/fov apply to `free` only. Logs `AMHERST shot <name> saved`, `AMHERST shot <name> timing frames N mean X ms p95 Y ms cpu .. gpu ..`, then `AMHERST shot tour passed`; any exception logs `AMHERST failed ...` and exits 3. The governor is off in tests.

## 10. Pitfalls
- Hot path: no allocation, no LINQ, lambdas or string building in Tick/Late/Draw/Step; preallocate.
- Scale counts by `Valley.Quality`; place with `Valley.Hash01`, never `UnityEngine.Random` or time.
- Physics runs only inside `Motor()` (`Physics.simulationMode=Script`): colliders you add get no callbacks, and `Physics.Simulate` moves them only while driving.
- New shader variants are not in `ValleyDrive.graphicsstate`: expect a first-use hitch; create materials in Start.
- OnDestroy order against Neighborhood is undefined: do not touch `town` in Dispose.
- `LightPreset`/`LightApplied` can run before `LightStart` and during save load.
- `<S>Late` runs while paused: animate with `Valley.Dt`, not `Time.deltaTime`.
- Do not read input devices when `Valley.Testing`.
- `Valley.Cars[].braking` is derived from speed loss; `GroundKind` Forest/Grass/Dirt are colour heuristics.
- The Fx materials exist only after a build has run `BuildExtras.Ensure()`.
- Owners of existing files: keep the one-line calls (`*Hooks(...)`, `PresetTaken()`, `ExtraPage()`, `DriveBarred`, `ImpactHandled`, `WalkBarred`, `Valley.TrafficCap`) when you edit around them.
## 11. Wave 1 systems already in the game (merged; do not rebuild them, build on them)
All of these are on unless `-classic` or their own `-no<system>` flag is given. Read the named file before relying on a detail.
- **DayCycle.cs (Light)**: continuous clock, one game day per 48 real minutes. `Valley.Hour` (0-24), `Valley.Night` (0 day .. 1 full night), `Valley.Dusk`, `Valley.SunDir` are live and continuous; after sunset the one directional light is the moon. Night is genuinely dark (exposure about EV 8.35): anything that should be seen at night must emit or be lit by you. The existing lamp lenses still switch in one step at about 17:50 and 07:15. T steps dawn, noon, golden hour, dusk, night; Y changes weather with a 2.5 s blend. `Valley.RequestHour(h)` sets the clock.
- **Townsfolk.cs, FolkWalks.cs, FolkLooks.cs (Folk)**: 15-37 pedestrians near the player on sidewalks and campus walks; all are in `Valley.Walkers` / `Valley.WalkerCount` (position, heading, speed).
- **TrafficLife.cs (Traffic, with Traffic.cs and Fleet.cs)**: up to 28 moving cars within 300 m by road class and hour, signals, stop signs, turns, yields to walkers. All cars are in `Valley.Cars` / `Valley.CarCount` (`Valley.CarsOwned` is true). `Traffic.Approaching(Vector2 map, float metres)`.
- **KerbsideProps.cs, KerbsideKit.cs, PropField.cs (Kerbside)**: 22 instanced street-furniture types per cell. `KerbsideProps.Near(Vector2 map, float radius, List<KerbsideProps.Hit> into)` returns nearby props. `PropField` is a small cell-bucketed instanced renderer (Register a near and far mesh, Add poses per cell, Draw with frustum planes); read it before writing your own.
- **Drivetrain.cs, BodySway.cs, DriverSeat.cs (CarFeel)**: automatic gearbox publishing `Valley.Rpm`, `Valley.Gear`, `Valley.Throttle`, `Valley.Load` (`Valley.EngineOwned` true); body pitch and roll; C cycles chase, bonnet and driver's seat views; hold Q looks back; gear and rev bar on the HUD.
- **AudioSystem.cs, MixBus.cs, EngineVoice.cs, RoadVoice.cs, AirVoice.cs (Audio)**: 48 kHz stereo mix with engine, tyre, ambience and UI buses (`MixBus.EngineVolume`, `TyreVolume`, `AmbienceVolume`, `UiVolume` are public static floats). New sounds are added as a voice rendered into a bus on the audio thread: read MixBus.Render and one voice first. Nothing may allocate on the audio thread.
- **Probes**: `-dayProbe`, `-feelProbe`, `-audioProbe`, `-trafficProbe`, `-folkProbe`, `-kerbProbe`, `-kerbGallery`. Each has one dispatch line in PlayCheck.cs directly ABOVE the `-shotTour` line; yours goes there too.
- **Names**: Homecoming and Neighborhood are partial classes shared by every engineer. Prefix every private field, method and nested type you add to them with your system name (for example `wearCells`, `WearProbe`), never a generic name such as `probeLine`, `cells` or `timer`: two engineers already collided on generic names.
