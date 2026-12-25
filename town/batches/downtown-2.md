# Batch downtown-2

Follow `town/CLOUD.md`, with this table in place of its trial batch. Ground heights: `town/geo/scan/ground-downtown-2.txt`. Name your scripts `cloud_downtown_2_<short name>.py` and put pictures in `town/review/downtown-2/`.

| Id | Name in the records | Footprint | Scan height | Match now |
|---|---|---|---|---|
| toa-9205 | none | 2084 m² | 9.5 m | 28% |
| ma-115518_902637 | none | 753 m² | 12.5 m | 42% |
| toa-9144 | none | 382 m² | 22.7 m | 19% |
| toa-10238 | none | 562 m² | 9.8 m | 34% |
| toa-10028 | none | 278 m² | 13.9 m | 16% |
| toa-9721 | none | 395 m² | 12.9 m | 30% |
| toa-17021 | none | 306 m² | 12.6 m | 24% |
| toa-8981 | none | 891 m² | 13.0 m | 56% |

## From the trial
The first session got five buildings from 11-43% to 92-96%. Its scripts, `town/geo/landmarks/cloud_*.py`, are good examples.
- `cloud_common.py` is shared with other sessions running now. Import it, but do not edit it. Put your own helpers in one file named after this batch.
- Windows, doors, colours and trim are the weak part. If a public page describes the building, use what it says, and list what you invented. Do not copy pictures.
- Set the building on the ground: compare the ground file with the scan, and note any `seat` value you chose.
- Commit and push after each finished building, so nothing is lost if the session stops. If one will not reach 0.80, skip it and say why.
- At the end open one pull request against `main` with the before and after table. Do not merge it.
