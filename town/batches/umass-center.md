# Batch umass-center

Follow `town/CLOUD.md`, with this table in place of its trial batch. Ground heights: `town/geo/scan/ground-umass-center.txt`. Name your scripts `cloud_umass_center_<short name>.py` and put pictures in `town/review/umass-center/`.

| Id | Name in the records | Footprint | Scan height | Match now |
|---|---|---|---|---|
| toa-10799 | Cold Storage Building | 4489 m² | 18.0 m | 12% |
| ma-115711_905124 | none | 4607 m² | 31.6 m | 30% |
| ma-115134_904712 | none | 2054 m² | 25.9 m | 7% |
| ma-115108_904624 | none | 2010 m² | 22.1 m | 11% |
| ma-114966_904720 | none | 4380 m² | 13.9 m | 50% |
| toa-10595 | NEWMAN'S CENTER | 1867 m² | 11.8 m | 35% |
| ma-115183_904681 | none | 2850 m² | 33.7 m | 48% |
| ma-115524_904999 | none | 3791 m² | 21.0 m | 55% |

## From the trial
The first session got five buildings from 11-43% to 92-96%. Its scripts, `town/geo/landmarks/cloud_*.py`, are good examples.
- `cloud_common.py` is shared with other sessions running now. Import it, but do not edit it. Put your own helpers in one file named after this batch.
- Windows, doors, colours and trim are the weak part. If a public page describes the building, use what it says, and list what you invented. Do not copy pictures.
- Set the building on the ground: compare the ground file with the scan, and note any `seat` value you chose.
- Commit and push after each finished building, so nothing is lost if the session stops. If one will not reach 0.80, skip it and say why.
- At the end open one pull request against `main` with the before and after table. Do not merge it.
