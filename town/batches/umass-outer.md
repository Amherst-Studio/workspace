# Batch umass-outer

Follow `town/CLOUD.md`, with this table in place of its trial batch. Ground heights: `town/geo/scan/ground-umass-outer.txt`. Name your scripts `cloud_umass_outer_<short name>.py` and put pictures in `town/review/umass-outer/`.

| Id | Name in the records | Footprint | Scan height | Match now |
|---|---|---|---|---|
| toa-10752 | none | 5730 m² | 17.4 m | 18% |
| toa-3637 | Furcolo (Marks Meadow) | 5768 m² | 11.4 m | 32% |
| toa-10764 | none | 2781 m² | 17.6 m | 17% |
| toa-10696 | Fernald Hall Greenhouse | 1082 m² | 17.4 m | 37% |
| toa-10511 | none | 912 m² | 10.8 m | 32% |
| toa-10697 | Butterfield House | 1078 m² | 16.9 m | 41% |
| toa-3587 | none | 1553 m² | 19.9 m | 57% |
| toa-3592 | none | 1596 m² | 19.4 m | 59% |

## From the trial
The first session got five buildings from 11-43% to 92-96%. Its scripts, `town/geo/landmarks/cloud_*.py`, are good examples.
- `cloud_common.py` is shared with other sessions running now. Import it, but do not edit it. Put your own helpers in one file named after this batch.
- Windows, doors, colours and trim are the weak part. If a public page describes the building, use what it says, and list what you invented. Do not copy pictures.
- Set the building on the ground: compare the ground file with the scan, and note any `seat` value you chose.
- Commit and push after each finished building, so nothing is lost if the session stops. If one will not reach 0.80, skip it and say why.
- At the end open one pull request against `main` with the before and after table. Do not merge it.
