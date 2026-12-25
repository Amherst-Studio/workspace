# Modelling buildings in a Claude cloud session

You are on a Linux machine with this repository only. The game, Unity and the full laser scan are not here, and you do not need them. Another machine puts your models into the game.

## Trial batch

| Id | Name in the records | Current generic shape matches the scan |
|---|---|---|
| toa-10805 | Stockbridge Hall, UMass | 24% |
| toa-3578 | Totman Gymnasium, UMass | 25% |
| toa-10781 | Skinner Hall, UMass | 29% |
| toa-10766 | University Health Center, UMass | 43% |
| toa-9464 | none (a former church, downtown) | 11% |

Names in the records are sometimes wrong. Trust the position, the outline and the scan. If a name does not fit the shape, say so.

## Steps

1. Run `town/geo/cloud/check.sh`. It must end with `READY`. If it does not, stop and report exactly what it printed.
2. Read `town/geo/GEO.md`, `town/geo/LANDMARKS.md` and one finished example, `town/geo/landmarks/old_campus_boyden.py`. Where they say `./run.sh`, run it from `town/geo`. Where they say no git, you may commit to your own branch.
3. Look at `out/shots/<id>-scan.png` for each building. The scan is the evidence for roof shape and height. Get exact heights from `scan/<id>.npz`, not from the colours. Tall blobs outside or over the edge are trees.
4. Write one file per building, `landmarks/cloud_<short name>.py`. `scan/ground.txt` gives the ground along each wall. If you use subagents, give each one building, at most three at a time.
5. Loop on each: `./run.sh py lib/landmark.py landmarks/cloud_<name>.py`, then `./run.sh py lib/scan.py <id>`, then `./run.sh blender lib/preview.py out/shots/<id>-street.png --view street out/landmarks/<id>.npz` (also `three` and `back`). Look at every picture.
6. A building is done when `landmark.py` prints `ok`, the scan match is at least 0.80, the offset is within 0.5 m, and the street view looks like a real building. If one cannot get there, say why. Do not change the checking tools.
7. Commit only `landmarks/cloud_*.py`, `out/landmarks/<id>.npz` for these ids, and pictures in `town/review/cloud-1/` (scan, street and three-quarter view of each). Push your branch. Do not merge it.

## Rules

- **Hand-made buildings are never replaced, covered or hidden.** Never make a model for a record whose `protected` field is set. Work only on the ids above.
- Never add owner names, sale data or house numbers.
- Report what is measured, what is inferred and what is invented. Window positions are usually inferred.
