# Status

**Part 1, clean edges downtown: done.** `town/downtown/check.py` passes with no failure, also after merging `main`.

**Part 2, the malls: unfinished, not for the game yet.** `out/malls.json` is a trial run without the last steps.

## Where to go on

1. `main` brought new models for Mountain Farms, the hardware store, the supermarket plazas and hotels. Make `out/doors.json` anew (`./run.sh py ../malls/doors.py` from `town/geo`) and compare: door and dock places, walls, what now stands outside them. `FOOD`, `tables` and the front runs in `fronts.py` and the docks in `service.py` were placed for the old models. The makers named in `doors.py` (`piers`) may have changed.
2. Run `./run.sh py ../malls/lay.py` (about fifteen minutes or more: great lots, fronts, service yards, small lots, verges, then `settle`, `finish`, `wear` of `town/downtown`). The last run was stopped in the finishing steps; settling had taken away only 62 of some 6,000 things. New since the trial file: short trailers at the docks, bays round the banks and small shops, `walks` and `fill`.
3. `SITE=malls ./run.sh py ../downtown/check.py --list`. Its comparison with surveyed edges does not fit here, because the lots are inferred: give it a switch for `SITE`.
4. Pictures: `view.py` and `render.py` here (16 places in `views.json`), not tried yet. Look at every one.
5. README with surveyed, inferred and invented; second pull request.

**Order of the files:** `ground.py` (lots, walks, ways in), `doors.py`, `lay.py` with `big.py`, `fronts.py`, `service.py`, `small.py`, `verge.py`; `kit.py` holds the helpers.

**Format:** `walks`, `lawn` and `fill` are in the form of `town/campus/out/campus.json` (`{m, h, edge, eh, use, p}`), not the lists named in `MALLS.md`, so that one loader reads all three files.
