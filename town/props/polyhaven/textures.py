"""Build URP maps after fetch.py. Run with Python 3, NumPy and Pillow."""

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

from fetch import get, ids


def source(asset, part, key):
    api = json.loads((Path(".work") / asset / "api.json").read_text())
    if part:
        key = part + "_" + ("diff" if key == "Diffuse" else key.lower())
    if key not in api:
        return None
    size = "2k" if asset in ids[:4] else "1k"
    # The standalone trashbag AO PNG returns HTTP 500.
    fmt = "jpg" if (asset, key) == ("trashbag", "AO") else "png"
    item = api[key][size][fmt]
    path = Path(".work/tex") / Path(item["url"]).name
    return get(path, item["url"], item["md5"])


def parts(asset):
    if asset == "outdoor_table_chair_set_01":
        return [(asset, "chair"), (asset, "table")]
    if asset == "wooden_picnic_table":
        return [(asset, "bottom"), (asset, "top")]
    if asset.startswith("planter_box"):
        return [(asset, ""), ("potted_plant_02", "leaves")]
    if asset == "planter_pot_clay":
        return [(asset, ""), ("potted_plant_04", "")]
    return [(asset, "")]


def maps(asset, part, size):
    def read(key, default=None):
        path = source(asset, part, key)
        if path is None:
            assert default is not None, key
            return Image.new("L", size, default)
        with Image.open(path) as im:
            if key in ("Diffuse", "nor_gl"):
                data = im.convert("RGB")
            elif im.mode.startswith("I"):
                data = Image.fromarray((np.asarray(im) >> 8).astype("uint8"))
            else:
                data = im.convert("L")
        return data.resize(size, Image.Resampling.LANCZOS)

    base = read("Diffuse")
    base.putalpha(read("Alpha", 255))
    mask = Image.merge(
        "RGBA",
        (
            read("Metal", 0),
            read("AO", 255),
            Image.new("L", size),
            ImageOps.invert(read("Rough")),
        ),
    )
    return base, read("nor_gl"), mask


def build(pair):
    asset, name = pair
    layers = parts(asset)
    length = 2048 if asset in ids[:4] else 1024
    width = length // len(layers)
    base, normal, mask = [
        Image.new(m, (length, length)) for m in ("RGBA", "RGB", "RGBA")
    ]
    for i, (model, part) in enumerate(layers):
        for sheet, tile in zip(
            (base, normal, mask), maps(model, part, (width, length))
        ):
            sheet.paste(tile, (i * width, 0))

    out = Path(name)
    out.mkdir(exist_ok=True)
    if asset.startswith(("planter", "shrub")):
        base.save(out / (name + "_Base.png"))
    else:
        base.convert("RGB").save(out / (name + "_Base.jpg"), quality=90, optimize=True)

    # Round linear channels to reduce PNG entropy, keeping end points and flat normals.
    for suffix, image, step in [("Normal", normal, 4), ("Mask", mask, 8)]:
        lut = [min(255, round(x / step) * step) for x in range(256)]
        image.point(lut * len(image.getbands())).save(
            out / (name + "_" + suffix + ".png")
        )
    print(
        name,
        sum(f.stat().st_size for f in out.glob("*.*") if f.suffix in (".jpg", ".png")),
        flush=True,
    )


if __name__ == "__main__":
    from fetch import names

    with ThreadPoolExecutor(3) as pool:
        list(pool.map(build, [(a, n) for a, n in zip(ids, names) if n and n != "Skip"]))
