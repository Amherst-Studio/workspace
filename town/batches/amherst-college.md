# Batch amherst-college

Follow `town/CLOUD.md`, with this table in place of its trial batch. Ground heights: `town/geo/scan/ground-amherst-college.txt`. Name your scripts `cloud_amherst_college_<short name>.py` and put pictures in `town/review/amherst-college/`.

| Id | Name in the records | Footprint | Scan height | Match now |
|---|---|---|---|---|
| toa-16988 | none | 5781 m² | 21.9 m | 24% |
| toa-16960 | none | 2981 m² | 21.3 m | 3% |
| toa-9021 | none | 1192 m² | 19.2 m | 45% |
| toa-8947 | none | 1487 m² | 12.5 m | 51% |
| toa-9008 | none | 1420 m² | 8.5 m | 51% |
| toa-9009 | none | 1065 m² | 10.3 m | 46% |
| toa-9055 | none | 490 m² | 13.0 m | 29% |
| toa-8974 | none | 1111 m² | 17.0 m | 56% |

## From the trial
The first session got five buildings from 11-43% to 92-96%. Its scripts, `town/geo/landmarks/cloud_*.py`, are good examples.
- `cloud_common.py` is shared with other sessions running now. Import it, but do not edit it. Put your own helpers in one file named after this batch.
- Windows, doors, colours and trim are the weak part. If a public page describes the building, use what it says, and list what you invented. Do not copy pictures.
- Set the building on the ground: compare the ground file with the scan, and note any `seat` value you chose.
- Commit and push after each finished building, so nothing is lost if the session stops. If one will not reach 0.80, skip it and say why.
- At the end open one pull request against `main` with the before and after table. Do not merge it.
