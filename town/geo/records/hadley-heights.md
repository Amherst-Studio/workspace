# Heights of Hadley's buildings

`hadley-heights.json` holds one line for each of the 3,693 Hadley records, measured in the public laser scan of spring 2024 (USGS 3DEP, MA_Western_1_B24, 39 tiles). `buildings.json` is not changed.

| Field | Meaning |
|---|---|
| `ridge` | metres from the ground beside the house to the top of the roof |
| `eave` | metres from the ground to the lower roof edge |
| `roof` | `flat` when nine tenths of the roof lie within 1.6 m, otherwise `pitched` |
| `q` | mark, see below |
| `peak` | only on 23 records: a spire, a branch or a separate high part that was left out of `ridge` |
| `why` | only with marks C and -: the reason |

| Mark | Records | Meaning |
|---|---|---|
| A | 3,098 | roof seen on at least 80 % of the outline: use it |
| B | 250 | roof seen on 50 to 80 %, or a separate high part left out: usable, less sure |
| C | 237 | look before use. 130 are sheds read through trees, 66 are probably film greenhouses (`ridge` only, the height of the frame), 41 have too little roof or ground in view |
| - | 108 | no height. 65 have trees over them and no roof was seen, 39 show only ground (gone, or not yet built, in spring 2024), 4 are open frames such as stadium stands |

## Do not use for these records
`hadley-heights-skip.json` lists records that must not take the new heights: 6 that are protected (hand-made) and 38 that have a model of their own.

## How far it can be trusted
The same measuring was done on Amherst buildings whose height the town had surveyed.

| Test | Buildings | Middle error | Nine in ten within | Within 0.5 m | Within 1 m |
|---|---|---|---|---|---|
| Ridge, 100 drawn by lot, those with mark A | 91 | 0.13 m | 0.65 m | 88 % | 95 % |
| Ridge, all with mark A | 707 | 0.18 m | 0.69 m | 85 % | 94 % |
| of these, houses | 522 | 0.16 m | 0.50 m | 89 % | 98 % |
| of these, larger buildings | 185 | 0.24 m | 1.88 m | 73 % | 83 % |
| Ridge, mark B | 43 | 0.36 m | 1.73 m | 58 % | 79 % |
| Eave, flat roofs, mark A | 140 | 0.14 m | 0.36 m | 95 % | 98 % |
| Eave, pitched roofs, mark A | 368 | 0.58 m | 2.42 m | 45 % | 65 % |

- The ridge shows no lean to either side (middle difference -0.03 m).
- **The eave of a pitched roof is only a rough figure.** It was compared with `roofs.json`, not with a survey. Porches and low wings pull it down, gable ends push it up.
- Large buildings with parts of different height have one figure only. The largest differences are there. Which of the two is right was not checked.
- One lot was drawn. A rule that leaves out spires and branches was added after the first run. The figures for the lot stayed the same, though one large building in it (toa-10776) moved further from the survey.

Rebuild with `cloud/heights_from_scan.py`. The tiles (several gigabytes) stay out of git.
