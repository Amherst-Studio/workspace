# Batch college-2

Follow `town/CLOUD.md`, with this table in place of its trial batch. Ground heights: `town/geo/scan/ground-college-2.txt`. Name your scripts `cloud_college_2_<short name>.py` and put pictures in `town/review/college-2/`.

| Id | Name in the records | Footprint | Scan height | Match now |
|---|---|---|---|---|
| toa-16776 | none | 981 m² | 9.8 m | 32% |
| toa-16816 | none | 3015 m² | 12.6 m | 65% |
| toa-16931 | none | 491 m² | 14.5 m | 39% |
| toa-9264 | none | 1139 m² | 6.8 m | 60% |
| toa-16955 | none | 826 m² | 20.0 m | 63% |
| toa-16925 | none | 4241 m² | 10.1 m | 13% |
| toa-9174 | none | 4339 m² | 12.2 m | 38% |

## From the trial
The first session got five buildings from 11-43% to 92-96%. Its scripts, `town/geo/landmarks/cloud_*.py`, are good examples.
- `cloud_common.py` is shared with other sessions running now. Import it, but do not edit it. Put your own helpers in one file named after this batch.
- Windows, doors, colours and trim are the weak part. If a public page describes the building, use what it says, and list what you invented. Do not copy pictures.
- Set the building on the ground: compare the ground file with the scan, and note any `seat` value you chose.
- Commit and push after each finished building, so nothing is lost if the session stops. If one will not reach 0.80, skip it and say why.
- At the end open one pull request against `main` with the before and after table. Do not merge it.
