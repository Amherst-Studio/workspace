# Status

**Part 1, clean edges downtown: done.** `town/downtown/check.py` passes with no failure.

**Part 2, the malls: unfinished, not for the game yet.** The ground (`ground.py`), the great lots (`big.py`), store fronts, service yards, small lots and verges are laid out by `lay.py`; settling, checks and pictures are next. The lots there are not surveyed, so all of them are inferred.

**Format:** `walks`, `lawn` and `fill` are in the form of `town/campus/out/campus.json` (`{m, h, edge, use, p}`), not the lists named in `MALLS.md`, so that one loader reads all three files.
