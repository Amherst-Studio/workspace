# Status

**Part 1, clean edges downtown: unfinished.** The clean ground is there (`town/downtown/edges.py`, `ground.py`, `out/ground.npz`): straight curbs and walks, round corners, paving up to the walls. Slivers, gaps, lost paths and lost doors passed in the last runs. Left: the kink test, `out/downtown.json` made anew (the one here has no `walks`, `lawn` and `fill` yet), all checks, pictures before and after, README, pull request.

**Part 2, the malls: not started**, only the map is read. The lots there are not surveyed, so they will be inferred.

**What held it up:** too long spent on narrow garden paths and the last kinks, without a push in between.

**Format:** `walks`, `lawn` and `fill` will be written for downtown and the malls in the form of `town/campus/out/campus.json` (`{m, h, edge, use, p}`), not as the lists named in `MALLS.md`, so that one loader reads all three files.
