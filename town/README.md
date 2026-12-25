# Town geometry

Tools, public building records and custom building models for the Amherst and Hadley map.

- `geo/` builds the town. Read `geo/GEO.md` first, then `geo/LANDMARKS.md` for custom buildings.
- `geo/records/` holds building facts from public records. Never add owner names, sale data or house numbers.
- `geo/landmarks/` holds one script per custom building; `geo/out/landmarks/` holds the finished models.
- `tools/` builds, tests and releases the game. `tools/bespoke_guard.py` stops a release that covers a hand-made building.

**Hand-made buildings are never replaced, covered or hidden.**

This is a copy of the working folders on the build Mac, made by `tools/save-town.sh`. Many scripts still contain that Mac's folder paths. The laser scan, the generated house shells (`geo/out/shells7`) and the game project are not here.
