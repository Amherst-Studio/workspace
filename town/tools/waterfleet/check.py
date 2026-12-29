"""Validate the shared input before dispatch or collection."""
import json
import math
from pathlib import Path
from collections import Counter

atlas = json.loads(Path(__file__).with_name("atlas.json").read_text())
ids = set()
for name, size in (("streams", 151), ("areas", 132), ("structures", 27), ("candidates", 65)):
    batch = atlas[name]
    assert len(batch) == size
    for record in batch:
        assert record["id"] not in ids
        ids.add(record["id"])
        assert record["owner"] in {"mill", "eastman", "central", "fort", "hop", "south"}
    print(name, len(batch), dict(Counter(row["owner"] for row in batch)))
for line in atlas["streams"]:
    assert line["arc"] in (4, 5)
    assert len(line["survey"]) >= 2
    assert all(len(row) == 7 and all(map(math.isfinite, row)) for row in line["survey"])
for item in atlas["candidates"]:
    assert item["line"] in ids and item["nearest"][0] > 40
assert sum(s["crosses"].startswith("WATER") for s in atlas["structures"]) == 25
assert {s["id"] for s in atlas["structures"] if s["owner"] == "fort"} >= {"A08004", "A08031", "A08015"}
print(len(ids), "unique source IDs")
