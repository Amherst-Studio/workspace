"""Check a patched game checkout and optionally census the packed near shells."""

import json
from pathlib import Path
import struct
import sys
import zlib

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent


def graph(path):
    raw = path.read_text().strip()
    objects = {}
    while raw:
        obj, end = json.JSONDecoder().raw_decode(raw)
        raw = raw[end:].strip()
        key = obj["m_ObjectId"]
        assert key not in objects
        objects[key] = obj
    root = next(iter(objects.values()))
    assert len(root["m_ActiveTargets"]) == 1
    target = objects[root["m_ActiveTargets"][0]["m_Id"]]
    lit = objects[target["m_ActiveSubTarget"]["m_Id"]]
    assert lit["m_Type"].endswith(".UniversalLitSubTarget")
    props = [objects[p["m_Id"]] for p in root["m_Properties"]]
    assert {p["m_OverrideReferenceName"] for p in props} == {
        "_BaseMap", "_BumpMap", "_Finish", "_Clay", "_Mortar", "_Age"
    }
    assert sum(p.get("useTilingAndOffset", False) for p in props) == 3
    for edge in root["m_Edges"]:
        for ref in edge.values():
            node = objects[ref["m_Node"]["m_Id"]]
            assert ref["m_SlotId"] in {objects[s["m_Id"]]["m_Id"] for s in node["m_Slots"]}
    print(len(objects), "graph objects,", len(root["m_Edges"]), "edges")


def assets(game):
    resources = game / "Assets/Resources"
    fx = resources / "Fx/FabricBrick"
    graph(fx.with_suffix(".shadergraph"))
    guids = set()
    textures = [HERE / "trial_lap_base.png", HERE / "clapboard_mask.png"]
    for name in ("red", "brown", "buff", "roof"):
        for channel in ("normal", "base", "mask"):
            textures.append(HERE / f"trial_{name}_{channel}.png")
    for path in [fx.with_suffix(".mat"), fx.with_suffix(".shadergraph"),
                 *(resources / "Fabric" / src.name for src in textures)]:
        meta = Path(str(path) + ".meta").read_text()
        guid = meta.split("guid: ")[1].splitlines()[0]
        assert len(guid) == 32 and guid not in guids
        guids.add(guid)
        if path.suffix == ".shadergraph":
            assert guid in fx.with_suffix(".mat").read_text()
        if path.suffix == ".png":
            assert path.read_bytes() == (HERE / path.name).read_bytes()
            assert "sRGBTexture: 0" in meta and "enableMipMap: 1" in meta
            assert ("textureType: 1\n" in meta) == path.name.endswith("_normal.png")
            with Image.open(path) as im:
                assert im.size == (1024, 1024)
                if "_mask" in path.name:
                    assert im.getextrema()[0] == (0, 0) and im.mode == "RGBA"
                elif path.name == "trial_roof_base.png":
                    assert np.allclose(np.asarray(im).mean((0, 1)), 102, atol=1)
    print(len(guids), "unique asset GUIDs,", len(textures), "textures")


def kit_slots(path, slots):
    packed = path.read_bytes()
    magic, size = struct.unpack_from("<4sI", packed)
    data = zlib.decompress(packed[8:], -15)
    assert magic == b"FKT1" and len(data) == size
    kits = []
    at = 2
    for _ in range(int.from_bytes(data[:2], "little")):
        at += 10 + data[at]
        used = set()
        for lod in range(2):
            subs = data[at]
            at += 1
            for _ in range(subs):
                index, nv, ni = struct.unpack_from("<BHI", data, at)
                used.add(slots[index])
                at += 7 + nv * 25 + ni * 2
        kits.append(used)
    assert at == len(data)
    return kits


def census(path):
    # FAB1 format from geo/engine/pack.py. Inspect each run once, without unpacking geometry.
    found = {slot: set() for slot in ("brick", "clapboard", "roof_asphalt", "paint")}
    paints = {slot: set() for slot in found}
    with path.open("rb") as f:
        magic, version, count = struct.unpack("<4sII", f.read(12))
        assert (magic, version) == (b"FAB1", 1)
        f.seek(3 * count, 1)
        slots = []
        for _ in range(f.read(1)[0]):
            slot = f.read(f.read(1)[0]).decode()
            slots.append(slot)
            period, = struct.unpack("<f", f.read(4))
            if slot in found:
                assert (period > 0) == (slot != "paint")
        kits = kit_slots(path.with_name("fabrickit.bin"), slots)
        placed = {slot: set() for slot in found}
        f.seek(96, 1)
        buildings, cells, size, raw = struct.unpack("<4I", f.read(16))
        directory = zlib.decompress(f.read(size), -15)
        assert len(directory) == raw
        entry = struct.Struct("<hhIH6I")
        at = 0
        for _ in range(buildings):
            at += 10 + 8 * struct.unpack_from("<H", directory, at + 8)[0]
            at += 1 + 8 * directory[at]
        table = directory[at:at + cells * entry.size]
        for _, _, first, n, offset, size, expected, *_ in entry.iter_unpack(table):
            f.seek(offset)
            data = zlib.decompress(f.read(size), -15)
            assert len(data) == expected
            at = 5 + 11 * data[4]
            for index, runs, nv, ni in struct.iter_unpack("<BHII", data[5:at]):
                slot = slots[index]
                if slot in found:
                    for b, _, _ in struct.iter_unpack("<HHI", data[at:at + 8 * runs]):
                        assert b < n
                        found[slot].add(first + b)
                    colors = np.frombuffer(data, "<u2", nv, at + 8 * runs + 9 * nv)
                    assert colors.max() < count
                    paints[slot].update(np.unique(colors))
                at += 8 * runs + 15 * nv + 2 * ni
            pieces, = struct.unpack_from("<I", data, at)
            assert at + 4 + 18 * pieces == len(data)
            homes, codes = np.frombuffer(data, "<u2", 2 * pieces, at + 4).reshape(2, pieces)
            for home, code in zip(homes.tolist(), codes.tolist()):
                assert home < n
                for slot in kits[code].intersection(found):
                    placed[slot].add(first + home)
    print("Including kits", len(set.union(*found.values(), *placed.values())))
    print(buildings, "buildings,", cells, "cells,", len(set.union(*found.values())), "matching")
    for slot in found:
        assert found[slot]
        print(slot, len(found[slot]), "shells,", len(placed[slot]), "with kits,", len(paints[slot]), "palette entries")


if __name__ == "__main__":
    assets(Path(sys.argv[1]))
    if len(sys.argv) > 2:
        census(Path(sys.argv[2]))
