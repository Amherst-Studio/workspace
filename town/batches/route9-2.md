# Batch route9-2

Follow `town/CLOUD.md`, with this table in place of its trial batch. Ground heights: `town/geo/scan/ground-route9-2.txt`. Name your scripts `cloud_route9_2_<short name>.py` and put pictures in `town/review/route9-2/`.

| Id | Name in the records | Footprint | Scan height | Match now |
|---|---|---|---|---|
| ma-113893_902416 | none | 7212 m² | 12.7 m | 52% |
| ma-112090_900655 | none | 1134 m² | 12.1 m | 18% |
| toa-16943 | none | 2356 m² | 7.5 m | 53% |
| ma-114338_901842 | none | 2488 m² | 14.7 m | 61% |
| ma-113042_901026 | none | 1146 m² | 13.6 m | 43% |
| ma-112876_901022 | none | 752 m² | 22.8 m | 32% |
| toa-16782 | none | 682 m² | 8.1 m | 43% |

## From the trial
The first session got five buildings from 11-43% to 92-96%. Its scripts, `town/geo/landmarks/cloud_*.py`, are good examples.
- `cloud_common.py` is shared with other sessions running now. Import it, but do not edit it. Put your own helpers in one file named after this batch.
- Windows, doors, colours and trim are the weak part. If a public page describes the building, use what it says, and list what you invented. Do not copy pictures.
- Set the building on the ground: compare the ground file with the scan, and note any `seat` value you chose.
- Commit and push after each finished building, so nothing is lost if the session stops. If one will not reach 0.80, skip it and say why.
- At the end open one pull request against `main` with the before and after table. Do not merge it.
