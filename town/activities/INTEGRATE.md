# Putting the activities into the game

For whoever sits at Unity. Copy `csharp/Json.cs`, `Book.cs`, `Engine.cs`, `Save.cs` (C# 9, .NET Standard 2.1, no Unity types, namespace `Amherst.Activities`) and the folder `data/`. Nothing in the texts or stories is in code.

The hook names below (`Valley…`, `Errands…`) are from `town/tools/CONTRACT.md`. The game project is not in this repository, so **I could not see whether an Errands system already exists**; if it does, the engine goes beside or into it. Suggested off switch: `-noactivities`.

## Units

Map metres, x east, y south, as `Valley.PlayerMap`. Unity world = (x, height, −y). Headings in **degrees**, 0 north, clockwise; `Valley.PlayerHeading` is in radians. Speeds in m/s. Clock: hours since the first midnight, counting on past 24 (`day * 24 + Valley.Hour`).

## Each frame, in this order

1. Fill `engine.In`.
2. `engine.Step(dt)`. While the game is paused or a page is open, don't.
3. `while (engine.Take(out var e))` carry out the events.
4. For each `k < CastCount` whose `Cast[k].Serial` changed, give the actor its new order.
5. Draw.

### What goes in: `World In`

| field | |
|---|---|
| `X Y Heading Speed` | the player, in the vehicle or on foot |
| `Clock Weather` | weather 0 fair, 1 overcast, 2 rain, 3 fog, as in `Valley.Weather` |
| `Vehicle` | −1 on foot, else the index in `Book.Vehicles` (coupe 0 … bus 11, bicycle 12, motorcycle, scooter). Names in `town/vehicles/specs.json` differ, see below |
| `Car` | the actor number if the player sits in a vehicle **of the activity**, else −1 |
| `Driving` | at the wheel, not a passenger of the friend |
| `Hit` | change of speed by a collision, m/s, only in the frame it happens (from `CarFeelImpact`) |
| `Lean` | sideways acceleration in g, smoothed over about 0.2 s, never negative. Without smoothing a kerb counts as a corner |
| `Actors[k]` | `Here` it exists now · `X Y Heading` · `Aboard` it sits in the player's vehicle · `Arrived` it has reached the end of its `Walk` or `Drive` · `Down` run over, or wrecked |
| `Talk` | the actor the player just spoke to. The engine takes it only within 4 m |
| `Answer` | the option chosen, from 0, while `Question` is set |
| `Shot ShotHeading ShotWidth` | a picture was taken: where the camera points and its **horizontal** field of view in degrees |

`Talk`, `Answer`, `Shot` and `Hit` are cleared by `Step`. Not-a-number and infinity do no harm.

Vehicle names: `specs.json` → `Book.Vehicles`. Same name where it is not listed.

| `specs.json` | here |
|---|---|
| `townbus`, `schoolbus` | `bus` |
| `bike_town`, `bike_road`, `bike_mountain` | `bicycle` |
| `fireengine` | `fire_engine` |
| `wagon` | `sedan` |
| `muscle` | `coupe` |
| `dirtbike` | `motorcycle` |

The other way round, for a vehicle an activity asks for: `bus` → `townbus`, `bicycle` → `bike_town`. The phone's Acura and Triumph: `sedan` and `motorcycle`.

### What comes out: events

| event | do |
|---|---|
| `Message` | phone message from `Who`: `Text`; `A` = activity. Answers: `Texts[a.Yes]` → `Start(A)`, `Texts[a.No]` → nothing, it stays open in the list |
| `Say` | subtitle: `Who`, `Text`, for `Seconds`. Lines come one after the other. Speaker not near: show it as a phone call |
| `Goal` | new goal text |
| `Clock` | set the clock to `Clock`, behind a short fade |
| `PutPlayer` | after `Retry`: `X Y Heading`, `A` vehicle kind or −1, `B` actor number if it is a vehicle of the activity, `C` 1 at the wheel. Behind the same fade, with `Teleport` |
| `PutActor` | after `Retry`: put actor `A` there, `B` = 1 into the player's vehicle, undamaged |
| `Release` | actor `A` is no longer needed. A person walks off, a thing or vehicle disappears **when out of sight**. If the player sits in it, let them out first |
| `Checkpoint` | small sign, and a good moment to save |
| `Found` | `B` of `C` · `Wrong`: short sound |
| `Failed` | big line with `Text`, then *Again* (`Retry`) and *Leave it* (`Quit`) |
| `Done` `Star` `Cash` `Unlock` | the closing card: title, `B` stars, `Seconds`; each star's text; dollars; the word of what is unlocked |
| `Quit` | put everything away without comment |

### Orders for actors: `Cast[k]`, who it is: `Now.Actors[k]`

If the actor does not exist yet, create it at `X Y Heading`. People and things of a street place are already moved to the kerb, and several at one place stand in a row. Tested against walls and water, **not** against the ground height, lamp posts, hydrants or parked cars: use your own free-spot test within 2 m.

| order | |
|---|---|
| `Gone` | not there |
| `Stand` | stay. With a `Place`: at `X Y` (if already in town: get out, walk there) |
| `Ride` | when the player's vehicle stands within about 60 m: walk to it, get in, `Aboard` = true. Stay in while the player gets out |
| `Follow` | person: walk behind. Vehicle: drive the player's line about 12 m behind, up to 34 mph |
| `Walk` | along `Book.Ways[Way]`, or to `Place`; walking speed × `Pace`; then `Arrived` |
| `Drive` | by the traffic rules to `Place`, limit × `Pace`; then `Arrived` |

`Is` tells person, vehicle or thing; `Model` is a word: people see `look` in `data/cast.json`, vehicles as in `Book.Vehicles`.

### Also wanted from the game

- **`Sky`**: −1 or the weather to ask for with `RequestWeather`.
- **`DayPace`**: multiply the speed of the day by it: 1 normally, 0.15 to 0.4 in an activity, 0 after failing. A day lasts 48 minutes; without this it is noon when the night bus gets home. The contract has no such call: the clock's owner (`DayCycle.cs`) must take it.
- **`Can`**: the set of things the game is able to do. At the start it holds everything any activity needs. Remove what does not exist yet and those activities are simply not offered: `engine.Can.Remove("bus")`.
- **The player's own car.** After `Retry`, bring it to the nearest street if it is more than 60 m away; after `Done` or `Quit`, if more than 200 m. Otherwise somebody who came home in Marnie's pickup walks two miles.
- **The friend with the Highlander** may drive the player during an activity if no vehicle is asked for. If the ride is skipped: `engine.Skip(seconds)`, so that pies cool and clocks run.

## What to draw

| | from |
|---|---|
| goal | `GoalText`; with `Count` / `Of` if `Of > 0` |
| what is missing | `Missing`: `Is.In` or `Is.Drive` "back to the vehicle", `Is.Foot` "get out" |
| clock | `TimeLeft` if ≥ 0 |
| cargo bar | `Cargo` 0 to 1 if ≥ 0, with `CargoName` |
| wait ring | `Holding` 0 to 1 |
| warning | `WarnText` with `Warn` 0 to 1: at 1 it is lost |
| question | `Question` if not null: `Option(i)` for each of `Question.Options`; keys 1 to 4 or the phone's arrows |
| failed | `State.Stopped`: `Why`. With `Resumed` it is a loaded game: "go on?" |
| markers | `Markers[0..MarkerCount)`: `Kind`, `X Y`, `Radius`, in the world, on `ErrandsMap` and the phone's map |

Marker kinds: `Go` drive or walk through · `Stop` come to a halt inside · `Person` and `Vehicle` over the head or roof (follows the actor) · `Photo` where to stand, `Place` is what to look at · `Search` try here · `Next` the gate after this one, pale. Show the route to the first marker with `RouteBetween`, on a new goal only: it uses memory.

**Between activities** (`State.Idle`): draw the giver of each `Here[i]` with `OfferPlace >= 0` at that place. Within reach, `Reach` is the activity: show `Texts[Message]` and the two answers. Phone app "Around town": `Open[i]` can be started now, `Here[i]` and it is the right hour, `Stars[i]`, `Best[i]`, `Texts[Blurb]`.

## Saving

`Save()` gives a few lines of text, `Load(text)` returns null or what was wrong; a damaged text changes nothing. It holds money, stars, unlocked things and, during an activity, the last checkpoint. After loading such a one `State` is `Stopped` and `Resumed` true: `Retry()` goes on, `Quit()` drops it. The text has line breaks; if `Valley.Store` does not keep those, replace them, or use a file of its own. Not under `-amherstTest`.

## Example

Compiled and run by the tests (`csharp/test/Example.cs`), with `ITown` standing for the game:

```csharp
sealed class Errands {
    public readonly Engine E;readonly ITown town;readonly int[] serial=new int[Book.MaxActors];
    public Errands(Book book,ITown town,string save){E=new Engine(book,(uint)save.Length+1);this.town=town;if(save!="")E.Load(save);}
    public void Tick(float dt){
        var w=E.In;w.X=town.X;w.Y=town.Y;w.Heading=town.HeadingDegrees;w.Speed=town.Speed;w.Clock=town.Clock;w.Weather=town.Weather;
        w.Vehicle=town.VehicleKind;w.Car=town.LoanedCar;w.Driving=w.Vehicle>=0;w.Hit=town.HitThisFrame;w.Lean=town.SideG;
        for(int k=0;k<E.CastCount;k++)w.Actors[k]=town.Actor(k);
        if(town.Pressed("use")){if(E.Reach>=0)E.Start(E.Reach);else for(int i=0;i<E.MarkerCount;i++)if(E.Markers[i].Kind==Mark.Person)w.Talk=E.Markers[i].Actor;}
        if(E.State==State.Stopped){if(town.Pressed("retry"))E.Retry();else if(town.Pressed("quit"))E.Quit();}
        E.Step(dt);
        while(E.Take(out var e))town.Event(e);                     // events first: they say where to put people ...
        for(int k=0;k<E.CastCount;k++)if(serial[k]!=E.Cast[k].Serial){serial[k]=E.Cast[k].Serial;town.Carry(k,E.Now.Actors[k],E.Cast[k]);}     // ... then what they do from now on
        town.Draw(E);
    }
}
```

The book: `Book.Load(places, ways, cast, activityTexts, fileNames)`, once, behind the loading card. A mistake in a file throws `BookError` with file and line; show it and play on without activities.

## What must exist first

| for | needed | today, as far as the repository says |
|---|---|---|
| 10 of the 16 | own car, on foot, a standing and a riding person, markers, subtitles, photo mode, the phone or a simple message box | cars, walking and photo mode exist; people who get in and out I did not find |
| `couch` `gourd` | `pickup` to get into | physics and model are there |
| `nightbus` | `bus` to get into | physics and model (`townbus`) are there |
| `railtrail` | `bicycle` | physics and model (`bike_town`) are there |
| `shortcut` `stuck` | `driver`: a car that drives to a place, or behind the player | traffic exists, this order does not |

**Things** (simple models will do): couch, giant_pumpkin, tin_box, golden_spoon, long_table, lantern_lit, paper_stack, board_stack, boards_laid. **Looks**: 29 in `cast.json`, from ordinary clothes to a pumpkin suit and one goose. **Unlocks** are only words (`raincoat`, `horn_kazoo`, `cap_driver` …); until the game has them, show the word and nothing breaks.

Start with `overdue`: it needs one person, one car and the four texts of a phone message, and it uses goal, markers, cargo, checkpoint, fail and retry.

## Tested, inferred, not proven

- **Tested** here, without Unity: [review/results.md](review/results.md). No memory in `Step`; about half a microsecond per step on the cloud machine in .NET 8. Unity's Mono or IL2CPP will differ, but the limit of 0.2 ms is 400 times that.
- **Tested against the map**: every place and every standing spot against roads, one-way signs, walls and water. Not against trees, fences and street furniture, which are not in those files.
- **Inferred**: hook and field names, from `CONTRACT.md`; `Hit` and `Lean` thresholds, from ordinary driving values, not from this game's cars.
- **Not proven**: anything seen or heard; lengths with traffic; whether actors reach a car parked in an odd place. If somebody cannot get there within 20 s, put them in behind the camera.
