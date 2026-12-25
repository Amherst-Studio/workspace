# Where to go on (paused 25 December, 18:05 UTC)

Done and pushed: parts 1 and 2 (plan, ground, roads, water, woods). Part 3 and 4 are half done:
- `records.py` -> `out/buildings.json` (382 outlines with scanned roofs); `cottage.py` + `houses.py` -> `out/houses/*.npz`, `out/houses.json`; `houses/park.py` four park buildings; `houses/shore_*.py` the houses of the stretch in LAKE.md.
- `models/*.py` + `build.py` -> `out/models`: docks, small craft, signs, beach and garden things. The two helpers were stopped before their last look: **look at every one of these near and far** before use.
- `shot.py` makes the test pictures.

Open, in this order:
1. Four generated houses still fail their check: lw-121 and lw-190 (faces in one plane), lw-137 and lw-174 (stairs reach over 7 m from the outline).
2. `cover.py` must take the shifted outlines of `out/buildings.json`; then houses against roads and water.
3. The dressing of the lake: docks (DOCKS in `places.py` and more), reeds, stones, dam, spillway, bridge, beach, ramp, swim lines, shrubs, birches; a placement file in the form of town/campus.
4. The stretch of LAKE.md as a set placed by one line in `out/friend.json`, on a stretch chosen by a neutral rule (never by looking for the real houses).
5. `check.py`, `INTEGRATE.md`, pictures in `town/review/lake`. Then part 5, the boat motion.

The join to the old ground at y -9300 is inferred until `edge/REQUEST.md` is answered.
