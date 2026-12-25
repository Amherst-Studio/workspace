# Town tools: what runs where

- **Any computer:** the Python scripts find every folder by themselves (`../geo/lib/places.py`; the settings are listed there). Run them with `geo/run.sh py tools/<script>.py`. That needs bash and `uv`. Not tried on Windows yet.
- **Mac only:** `lab.sh`, `swap.sh`, `release.sh`, `compile-check.sh`, `groundedge.sh`, `dn.sh` and the sprint scripts (`s9b*`, `s1*`, `sprint*`, `town*`, `trial7b`). They expect Unity 6000.7.0f1 in `/Applications/Unity/Hub/Editor`. The sprint scripts also expect that sprint's lab and are kept as a record.
- **Extra data, not in Git:** `geo/engine/records.py` and `geo/engine/ground.py` need the public property records and the 2009 town survey. The scripts that compare with the 2015 scan need that scan.
