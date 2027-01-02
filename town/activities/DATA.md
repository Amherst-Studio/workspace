# Writing an activity

One JSON file in `data/activities/`. The loader refuses anything that cannot work and says which file, line and step. Then run the simulated player (below): it needs no script for a new activity.

`data/places.json` is made by `places.py` (edit the list there), `data/ways.json` by `ways.py`, `data/cast.json` by hand.

| field | |
|---|---|
| `id` `rank` `kind` `title` `blurb` `giver` | `kind`: favour, job, race, mission. `rank`: order in lists and of messages |
| `offer` | `by` phone or person (`at` a place) · `message` `yes` `no` · conditions: `after` [ids], `count` of different activities done, `weather` [...] |
| `hours` `hour` | may start between [from, to], over midnight too; outside, the clock is moved to `hour` |
| `day` | speed of the day while it runs, 0 to 1, else 0.25 |
| `weather` | wanted sky from the start: fair, overcast, rain, fog |
| `needs` | what the game must be able to do: pickup, bus, bicycle, driver |
| `actors` | `id`, one of `person` / `vehicle` (with `driver`, if somebody drives it) / `thing`, `at` a place, `gone` until called, `after` an activity: only there if that was done |
| `pick` | `{"door": {"from": [places], "count": 3}}` draws at the start; use `@door.1` as a place, `{door.1}` in texts |
| `cargo` | `name`, `bump` [from m/s, loss per m/s above], `lean` [from g, loss per g and second], `cooling` loss per minute; whole is 1 |
| `steps` | below |
| `always` | ways to fail in every step, or `since` a step |
| `barks` | lines for `hit` `lean` `late` `again` `wrong` `found`; each kind at most every 9 s |
| `bonus` | exactly two, a `text` and one of `seconds` `cargo` `hits` `fails` |
| `cash` `tip` `unlock` `again` `ending` | `tip` is paid by the state of the cargo; `again`: hours of the game until it can be repeated, else only once |
| `hurt` `wreck` `timer` | texts for the three built-in ways to fail, else those of `cast.json` |

**A step**: `id`, `goal`, `need` [all at once], `fail` [any], `say`, `set`, `cargo` load / unload, `timer` seconds (0 stops it; it runs on through later steps), `weather`, `checkpoint`. The first step always is one. A checkpoint while a timer runs must set the timer again.

**Lines**: `["who", "words"]`; third, the earliest second of the step; fourth, an activity that must have been done. Lines with a second that has not come when the step ends are dropped, the others are always said.

**Orders in `set`**: `gone` · `stand` · `stand:place` · `ride` (gets into the player's vehicle) · `follow` · `walk:way` · `walk:place` · `drive:place` · `drive:place:0.85` (share of normal speed).

**Conditions** `{"is": …}`, all with `not` and `hold` seconds; as a way to fail also `text`, and `warn` if it has a `hold`:

| | |
|---|---|
| `at` place, radius 7, stop · `away` place, radius 60 | |
| `in` actor (that vehicle) · `drive` types (`car` = anything with four wheels but the bus) · `foot` | |
| `near` actor, min, max · `aboard` actor · `arrived` actor · `talk` actor (within 4 m) | |
| `photo` place (a sight) or actor, range 40 | |
| `collect` places, radius 7, stop, order, count, photo, keep (each one is a checkpoint) | at most one of these two in a step |
| `search` places, right | |
| `answer` options, right (1 = first; left out: all are right) · `heard` (all lines said) | |
| `time` seconds, total · `speed` min, max in mph · `lean` min, max in g · `hits` count · `cargo` below, above | |
| `weather` any · `hour` from, to | |

`talk`, `photo`, `answer`, `collect` and `search` happen once and stay done; they cannot be ways to fail.

## Run it

From the workspace root, run `git submodule update --init Unity` before the C# checks. They compile the activity engine from the pinned Unity project.

```bash
python3 places.py && python3 ways.py && python3 check_map.py
```
```bash
cd csharp/test && dotnet run -c Release
```
```bash
cd csharp/test && dotnet run -c Release -- play nightbus hurried
```

The first needs numpy, the others the .NET 8 SDK. The tests take about 6 seconds and write `review/results.md`; `play` prints one run with all lines. After moving somebody run `check_map.py` once more: it also tests where the engine makes people stand.
