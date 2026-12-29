"""Check one graphics test player against the 60 fps budget and an optional baseline.

Use a player built with AMHERST_TESTS=1. Set AMHERST_SHOTS to world_views.csv,
AMHERST_OUTPUT to a fresh folder, and pass -amherstTest -detail -shotTour
-logFile candidate.log. Check the player's exit status before this command.
Run both builds on the same machine with the same graphics settings.

python3 world_perf.py candidate.log --baseline previous.log

The 25 town views use downtown11 and sprint7-road. The road views sample
terrain_drives, farms follow surveyed tracks, and woods look from roads toward
parcels marked T in parcel_fields. These are fixed camera samples. They include
settling time but cannot measure moving-car hitches. Capture those separately
with -amherstTest -detail -gfxDrive 60, then supply --drive and --baseline-drive.
Without baseline logs only the absolute budget can be checked.
"""
import argparse
import csv
from decimal import Decimal
import hashlib
from pathlib import Path
import re

VIEWS = Path(__file__).with_name("world_views.csv")
START = re.compile(r"AMHERST shot tour (\d+) shots (\d+x\d+) quality=([\d.]+) offscreen=(True|False)")
SHOT = re.compile(
    r"AMHERST shot (\S+) timing frames (\d+) mean (\d+\.\d+) ms p95 (\d+\.\d+) ms "
    r"cpu .*? mode (\S+) hour (\d+\.\d+) night \S+ weather (\d+) "
    r"cars \d+ walkers \d+ quality (\d+\.\d+)"
)
RIDE = re.compile(r"AMHERST gfx drive (\d+) s, (\d+x\d+), riding True")
DRIVE = re.compile(
    r"AMHERST gfx drive result: (\d+) frames, (\d+) m, (\d+\.\d+) fps, "
    r"frame \S+ p95 (\d+\.\d+) p99 (\d+\.\d+) worst "
)


def views(path=VIEWS):
    with path.open(newline="") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 100 or len({(float(r['eyeX']), float(r['eyeZ'])) for r in rows}) != 100:
        raise ValueError("Need 100 distinct camera positions")
    for row in rows:
        # Carry the camera settings into the log so a moved camera invalidates old baselines.
        signature = hashlib.sha256(','.join(list(row.values())[1:]).encode()).hexdigest()[:8]
        if not row['name'].endswith('-' + signature) or row['mode'] != 'free':
            raise ValueError(f"Changed camera settings for {row['name']}")
    return rows


def timing(frames, mean, p95):
    if int(frames) < 12 or int(frames) >= 7200 or min(Decimal(mean), Decimal(p95)) <= 0:
        raise ValueError("Invalid or capped frame sample")
    return {'mean': Decimal(mean), 'p95': Decimal(p95)}


def tour(log, rows):
    starts = list(START.finditer(log))
    completions = list(re.finditer(r"^AMHERST shot tour passed\r?$", log, re.MULTILINE))
    if len(starts) != 1 or 'AMHERST failed shot tour' in log or len(completions) != 1:
        raise ValueError("Expected one completed shot tour")
    start = starts[0]
    count, size, quality, offscreen = start.groups()
    if int(count) != len(rows) or size != '1920x1080' or offscreen != 'True':
        raise ValueError("Wrong shot count, resolution or output mode")
    matches = list(SHOT.finditer(log))
    if len(matches) != len(rows) or log.count(" timing frames ") != len(rows):
        raise ValueError("Missing, malformed or duplicate shot timings")
    samples = {}
    for row, match in zip(rows, matches):
        name, frames, mean, p95, mode, hour, weather, level = match.groups()
        if not start.end() < match.start() < completions[0].start():
            raise ValueError("Timing outside the tour")
        if name in samples or name != row['name'] or mode != row['mode']:
            raise ValueError(f"Unexpected shot {name}, expected {row['name']}")
        if Decimal(hour) != Decimal(row['hour']) or weather != row['weather'] or level != quality:
            raise ValueError(f"Changed lighting, weather or quality for {name}")
        samples[name] = timing(frames, mean, p95)
    return quality, samples


def ride(log):
    starts, results = list(RIDE.finditer(log)), list(DRIVE.finditer(log))
    if len(starts) != 1 or len(results) != 1 or starts[0].end() >= results[0].start():
        raise ValueError("Expected one completed guided drive")
    frames, metres, fps, p95, p99 = results[0].groups()
    if min(int(frames), int(metres), Decimal(fps), Decimal(p95)) <= 0 or Decimal(p99) < Decimal(p95):
        raise ValueError("Invalid drive sample")
    return starts[0].groups(), {'mean': Decimal(1000) / Decimal(fps), 'p95': Decimal(p95), 'p99': Decimal(p99)}


def issues(candidate, baseline=None):
    for name, values in candidate.items():
        for key, ms in values.items():
            # Unity logs frame times to hundredths of a millisecond.
            if key in ('mean', 'p95') and ms > Decimal('16.67'):
                yield f"{name} {key} {ms:.2f} ms exceeds 60 fps budget"
            if baseline:
                old = baseline[name][key]
                if ms > old * Decimal('1.10'):
                    yield f"{name} {key} {old:.2f} -> {ms:.2f} ms exceeds 10% regression limit"


def collect(log, drive):
    settings, samples = tour(log.read_text(errors='replace'), views())
    condition = None
    if drive:
        condition, samples['drive'] = ride(drive.read_text(errors='replace'))
    return (settings, condition), samples


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('--baseline', type=Path)
    parser.add_argument('--drive', type=Path)
    parser.add_argument('--baseline-drive', type=Path)
    args = parser.parse_args()
    if bool(args.baseline_drive) != bool(args.baseline and args.drive):
        parser.error("Pair both drive logs for a comparison")
    previous = None
    try:
        conditions, data = collect(args.candidate, args.drive)
        if args.baseline:
            if args.baseline.samefile(args.candidate) or (args.drive and args.drive.samefile(args.baseline_drive)):
                parser.error("Baseline and candidate must be distinct files")
            old, previous = collect(args.baseline, args.baseline_drive)
            if conditions != old:
                parser.error("Quality, drive duration or drive resolution changed")
    except (ValueError, OSError) as e:
        parser.error(str(e))
    failures = list(issues(data, previous))
    for message in failures:
        print(message)
    print("100 views", "plus guided drive" if args.drive else "only",
          "compared to baseline" if previous else "without baseline", f"— {len(failures)} violations")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
