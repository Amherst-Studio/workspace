# Batch umass-2

Follow `town/CLOUD.md`, with this table in place of its trial batch. Ground heights: `town/geo/scan/ground-umass-2.txt`. Name your scripts `cloud_umass_2_<short name>.py` and put pictures in `town/review/umass-2/`.

| Id | Name in the records | Footprint | Scan height | Match now |
|---|---|---|---|---|
| toa-10754 | Thompson Hall | 579 m² | 37.3 m | 46% |
| toa-10693 | Memorial Hall | 712 m² | 11.7 m | 62% |
| toa-10757 | Wilder Hall | 606 m² | 12.5 m | 59% |
| toa-10735 | Brett House | 1026 m² | 12.3 m | 65% |
| toa-10780 | Flint Lab | 772 m² | 14.6 m | 65% |
| toa-3550 | Lewis House | 751 m² | 19.5 m | 70% |
| toa-10730 | Abattoir Slaughter House | 573 m² | 9.2 m | 59% |
| toa-10495 | none | 742 m² | 14.8 m | 65% |

## From the trial
The first session got five buildings from 11-43% to 92-96%. Its scripts, `town/geo/landmarks/cloud_*.py`, are good examples.
- `cloud_common.py` is shared with other sessions running now. Import it, but do not edit it. Put your own helpers in one file named after this batch.
- Windows, doors, colours and trim are the weak part. If a public page describes the building, use what it says, and list what you invented. Do not copy pictures.
- Set the building on the ground: compare the ground file with the scan, and note any `seat` value you chose.
- Commit and push after each finished building, so nothing is lost if the session stops. If one will not reach 0.80, skip it and say why.
- At the end open one pull request against `main` with the before and after table. Do not merge it.
