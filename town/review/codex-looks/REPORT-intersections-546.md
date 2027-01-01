# Intersection exteriors · first review

These are draft models for two visible roof errors. Both still need independent façade evidence. The gameplay pack is unchanged. The orange figure in previews is the standard height marker.

| Record | Baseline roof match | Draft | Median offset | Near / far triangles | Verified façades |
|---|---:|---:|---:|---:|---:|
| [toa-5209](toa-5209-three.jpg) | 18% | 98% | +0.05 m | 4,320 / 980 | 0/4 |
| [toa-9620](toa-9620-back.jpg) | 34% | 95% | −0.08 m | 3,398 / 786 | 0/4 |

The 2015 USGS returns were filtered to a five-metre buffer of each record and converted to local east, north and height above the recorded ground. The baseline was regenerated with engine/compile.py. Both versions were evaluated on identical returns using lib/scan.py's compare function at 0.5 m spacing. The score uses interior samples within 0.75 m after median alignment. It measures the roof and does not rate windows, color or the condition of the building today. The same survey guided the corrections.

Run from town/geo with the usual assets installed.

```sh
./run.sh py lib/landmark.py landmarks/codex_street_7.py
./run.sh py cloud/neighbours.py toa-5209 toa-9620
```

Both geometry checks passed without warnings and the neighbor check found zero overlaps. Local Blender preview cameras face the recorded street and entrances. Confirm present-day materials, window counts, access steps and colors before promotion.

## Remaining local scan review

A low score is a review flag. Tree cover, a newer building or a wrong candidate match can all lower the score. No other building was replaced.

| Record | Baseline match | Offset (m) | Disposition |
|---|---:|---:|---|
| toa-9787 | 82% | -0.03 | Within roof thresholds |
| toa-16126 | 98% | -0.03 | Within roof thresholds |
| toa-112 | 100% | +0.11 | Within roof thresholds |
| toa-9315 | 53% | -0.15 | Investigate |
| toa-459 | 72% | +0.04 | Investigate |
| toa-453 | 42% | +1.05 | Investigate |
| toa-209 | 78% | +0.01 | Investigate |
| toa-15981 | 94% | +0.02 | Within roof thresholds |
| toa-16062 | 73% | -0.05 | Investigate |
| toa-9809 | 71% | -0.71 | Investigate |
| toa-9910 | 80% | -0.10 | Within roof thresholds |
| toa-15140 | 97% | +0.07 | Within roof thresholds |
| toa-15989 | 82% | -0.05 | Within roof thresholds |
| toa-15210 | 23% | +1.38 | Investigate |
| toa-15468 | 99% | -0.08 | Within roof thresholds |
| toa-16835 | 79% | -0.09 | Investigate |
| toa-9876 | 54% | -1.35 | Investigate |
| toa-17034 | 38% | -0.73 | Investigate |
| toa-10570 | 75% | +0.02 | Investigate |
| toa-363 | 96% | -0.10 | Within roof thresholds |
| toa-5254 | 76% | -0.03 | Investigate |
| toa-4875 | 100% | +0.04 | Within roof thresholds |
| toa-15224 | 81% | -0.08 | Within roof thresholds |
| toa-376 | 83% | -0.05 | Within roof thresholds |
| toa-10725 | 81% | -0.84 | Investigate |
| toa-10711 | 83% | -0.53 | Investigate |
| toa-9111 | 57% | -0.62 | Investigate |
| toa-9505 | 53% | +0.04 | Investigate |
