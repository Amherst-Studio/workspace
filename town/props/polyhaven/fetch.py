import concurrent.futures as cf
import hashlib
import json
import subprocess
from pathlib import Path

ids = [
    "fire_hydrant",
    "metal_trash_can",
    "painted_wooden_bench",
    "outdoor_table_chair_set_01",
    "planter_box_01",
    "planter_box_02",
    "planter_pot_clay",
    "potted_plant_01",
    "potted_plant_02",
    "potted_plant_04",
    "utility_box_01",
    "utility_box_02",
    "power_box_01",
    "plastic_crate_01",
    "wooden_crate_01",
    "plastic_monobloc_chair_01",
    "wooden_picnic_table",
    "trashbag",
    "water_manhole_cover",
    "concrete_road_barrier",
    "shrub_01",
    "shrub_02",
    "shrub_03",
    "shrub_04",
]

names = [
    "Hydrant",
    "LitterBin",
    "Bench",
    "CafeSet",
    "PlanterBox01",
    "PlanterBox02",
    "PlanterPotClay",
    "Skip",
    "Skip",
    "Skip",
    "Cabinet01",
    "Cabinet02",
    "PowerBox01",
    "PlasticCrate",
    "WoodenCrate",
    "LawnChair",
    "PicnicTable",
    "TrashBag",
    "Manhole",
    "Barrier",
    "Shrub01",
    "Shrub02",
    "Shrub03",
    "Shrub04",
]


def get(path, url, md5=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        subprocess.run(
            [
                "curl",
                "-fsSL",
                "--retry",
                "2",
                "-A",
                "StreetProps/1.0",
                url,
                "-o",
                str(path),
            ],
            check=True,
        )
    if md5 and hashlib.md5(path.read_bytes()).hexdigest() != md5:
        raise ValueError(path)
    return path


def fetch(i):
    d = Path(".work") / i
    try:
        data = json.loads(
            get(d / "api.json", "https://api.polyhaven.com/files/" + i).read_bytes()
        )
        k = "2k" if ids.index(i) < 4 else "1k"
        a = data["gltf"][k]["gltf"]
        get(d / "model.gltf", a["url"], a["md5"])
        for f, v in a["include"].items():
            assert (d / f).resolve().is_relative_to(d.resolve())
            get(d / f, v["url"], v["md5"])
        print(i, "OK", flush=True)
    except Exception as e:
        raise RuntimeError(i) from e


if __name__ == "__main__":
    with cf.ThreadPoolExecutor(6) as pool:
        list(pool.map(fetch, ids))
