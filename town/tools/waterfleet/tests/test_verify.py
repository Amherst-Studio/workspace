"""Run from waterfleet with python3 -m unittest discover -s tests -p 'test_verify.py'."""

from contextlib import redirect_stderr, redirect_stdout
import copy
import importlib.util
import io
import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch, mock_open

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("verify", ROOT / "jobs" / "verify.py")
verify = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verify)


def decision(key, **fields):
    return dict(id=key, status="ready", notes="Prototype only",
                evidence=["Survey and mapped alignment"], **fields)


def mesh(key, role, vertices):
    return dict(id=key, role=role, material="prototype", vertices=vertices,
                triangles=[[0, 1, 2]])


def fixture():
    line = dict(id="L", owner="fort", arc=4, points=[[30, 100], [40, 100]],
                survey=[[30, 100, 3, 2, 1, 2, 3], [40, 100, 2, 1, 0, 1, 2]])
    area = dict(id="P", owner="mill", code=6, rings=[
        [[30, 100], [50, 100], [50, 120], [30, 120], [30, 100]],
        [[34, 104], [36, 104], [36, 106], [34, 106], [34, 104]]])
    truss = dict(id="A08031", owner="fort", xy=[40, 100], kind="Truss - Deck")
    candidate = dict(id="X", line="L", owner="south", xy=[30, 100])
    atlas = dict(version=1, base="fixture", town=[[0, 0], [200, 0], [200, 200],
                                                 [0, 200], [0, 0]],
                 streams=[line], areas=[area], structures=[truss], candidates=[candidate])
    rows = [decision("L", direction=1, width_m=2, regime="flowing"),
            decision("P", treatment="open"),
            decision("A08031", road_index=0, bearing_deg=0, span_m=12, form="truss"),
            decision("X", disposition="inspect")]
    channels = {"L": dict(active=True, flags=["estimated bed"],
                          samples=[[30, 100, 0, 1, 1, 0, 2], [40, 100, -1, 0, 1, 0, 2]])}
    meshes = [mesh("L", "water", [[30, 1, -99], [30, 1, -101], [40, 0, -99]]),
              mesh("P", "water", [[30, 1, -100], [33, 1, -100], [30, 1, -103]]),
              mesh("A08031", "truss", [[40, 4, -100], [40, 6, -100], [40, 4, -105]])]
    return atlas, rows, channels, meshes


class Verification(unittest.TestCase):
    def setUp(self):
        self.args = fixture()
        self.atlas, self.rows, self.channels, self.meshes = self.args

    def check_issue(self, fragment):
        issues = verify.run(*self.args)
        self.assertIn(fragment, "\n".join(issues))

    def test_valid_and_pure(self):
        before = copy.deepcopy(self.args)
        self.assertEqual(verify.run(*self.args), [])
        self.assertEqual(before, self.args)

    def test_coverage(self):
        self.rows[-1] = self.rows[0]
        self.check_issue("X: missing")
        self.check_issue("L: duplicate")

    def test_invalid_records(self):
        for i, field, value in [(0, "direction", True), (0, "width_m", -1),
                                (1, "owner", "fort"), (1, "evidence", []),
                                (2, "road_index", False), (2, "form", "girder"),
                                (2, "span_m", None), (3, "disposition", "build")]:
            with self.subTest(field=field), patch.dict(self.rows[i], {field: value}):
                self.check_issue(self.rows[i]["id"])

    def test_wetland(self):
        self.atlas["areas"][0]["code"] = 2
        self.check_issue("treatment")
        self.rows[1]["treatment"] = "wetland"
        self.check_issue("wetland")
        self.meshes[1]["role"] = "wetland_mask"
        self.assertFalse(verify.run(*self.args))

    def test_protected_review_and_candidate(self):
        self.rows[1]["status"] = "protect"
        self.rows[2]["status"] = "review"
        self.meshes.append(mesh("X", "deck", []))
        for key in ("P", "A08031", "X"):
            self.check_issue(key + " mesh")
        del self.meshes[1:]
        self.assertFalse(verify.run(*self.args))

    def test_dry(self):
        self.atlas["streams"][0]["arc"] = 5
        self.rows[0].update(regime="intermittent", direction=0)
        self.check_issue("unsafe active")
        self.channels["L"].update(active=False, samples=[], flags=["dry"])
        self.check_issue("unauthorized")
        self.meshes.pop(0)
        self.assertFalse(verify.run(*self.args))

    def test_hydraulics(self):
        samples = self.channels["L"]["samples"]
        for index, value, message in [(0, 40, "position"), (2, 2, "bed"),
                                      (4, -1, "velocity"), (6, 0, "width")]:
            with self.subTest(index=index):
                old = samples[0][index]
                samples[0][index] = value
                self.check_issue(message)
                samples[0][index] = old
        samples.pop()
        self.check_issue("count")
        self.channels.clear()
        self.check_issue("missing channel")

    def test_join(self):
        self.atlas["streams"].append(dict(self.atlas["streams"][0], id="L2"))
        self.rows.append(dict(self.rows[0], id="L2"))
        self.channels["L2"] = copy.deepcopy(self.channels["L"])
        self.channels["L2"]["samples"][0][3] += .1
        self.check_issue("discontinuity")

    def test_faces(self):
        for face in ([0, 1, 3], [-1, 1, 2], [False, 1, 2], [1, 1, 2], [0, 1]):
            with self.subTest(face=face):
                self.meshes[0]["triangles"] = [face]
                self.check_issue("triangle")
        self.meshes[0]["triangles"] = [[0, 1, 2], [2, 1, 0]]
        self.check_issue("duplicate")
        self.meshes.pop(0)
        self.check_issue("missing mesh")

    def test_duplicate_geometry(self):
        self.meshes.append(copy.deepcopy(self.meshes[2]))
        self.check_issue("duplicate mesh")

    def test_channel_limits(self):
        sample = self.channels["L"]["samples"][1]
        sample[3] = 2
        sample[4] = 21
        self.check_issue("rises downstream")
        self.check_issue("implausible velocity")

    def test_collinear(self):
        self.meshes[2]["vertices"][2] = [40, 5, -100]
        self.check_issue("degenerate")

    def test_hole_and_shared_edge(self):
        self.meshes[1]["vertices"] = [[34, 1, -104], [36, 1, -104], [35, 1, -100]]
        self.assertFalse(verify.run(*self.args))
        self.meshes[1]["vertices"] = [[30, 1, -100], [50, 1, -100], [30, 1, -120]]
        self.check_issue("hole")

    def test_coordinates_and_metadata(self):
        self.meshes[0]["vertices"][0][2] = 99
        self.check_issue("bounds")
        self.meshes[0]["flow"] = [[float("inf"), 0]]
        self.check_issue("nonfinite")

    def test_malformed(self):
        for i in range(4):
            args = list(self.args)
            args[i] = None
            self.assertTrue(verify.run(*args))

    def test_real_packet_if_available(self):
        path = Path(os.environ.get("WATERFLEET_ATLAS", ROOT / "atlas.json"))
        if not path.exists():
            self.skipTest("atlas not installed")
        atlas = json.loads(path.read_bytes())
        rows, channels = [], {}
        fields = dict(streams=dict(regime="protected", direction=0, width_m=None),
                      areas=dict(treatment="protected"),
                      structures=dict(form="unknown", road_index=None, bearing_deg=None, span_m=None),
                      candidates=dict(disposition="inspect"))
        for group in verify.GROUPS:
            for src in atlas[group]:
                rows.append(dict(decision(src["id"], **fields[group]), status="protect"))
                if group == "streams":
                    channels[src["id"]] = dict(active=False, flags=["protected"], samples=[])
        self.assertEqual(len(rows), 375)
        self.assertEqual(verify.run(atlas, rows, channels, []), [])
        atlas["candidates"].pop()
        self.assertIn("expected 65", " ".join(verify.run(atlas, rows, channels, [])))


class Command(unittest.TestCase):
    def setUp(self):
        atlas, rows, channels, meshes = fixture()
        self.packet = json.dumps(atlas).encode()
        self.jobs = {name: (lambda a: []) for name in verify.OWNERS}
        self.jobs.update(fort=lambda a: [rows[0], rows[2]], mill=lambda a: [rows[1]],
                         south=lambda a: [rows[3]], hydraulics=lambda a, r: channels,
                         surface=lambda a, r, c: meshes[:2], structures=lambda a, r: meshes[2:])
        self.output = mock_open()

    def invoke(self, *argv):
        stream = io.StringIO()
        with (redirect_stdout(stream), redirect_stderr(stream),
              patch.object(Path, "read_bytes", return_value=self.packet),
              patch.object(Path, "open", self.output),
              patch.object(verify, "_load", side_effect=self.jobs.__getitem__)):
            result = verify.main(argv)
        return result, stream.getvalue()

    def test_dry_run_and_export(self):
        self.assertEqual(self.invoke()[0], 0)
        self.output.assert_not_called()
        result, log = self.invoke("--export", "/tmp/prototype.json")
        self.assertEqual(result, 0, log)
        self.assertIn("Unity bounds", log)
        self.output.assert_called_once_with("x", encoding="utf-8")
        data = json.loads(self.output().write.call_args.args[0])
        self.assertEqual(len(data["meshes"]), 3)

    def test_block_checkout_and_overwrite(self):
        self.assertEqual(self.invoke("--export", str(ROOT / "atlas.json"))[0], 1)
        self.output.assert_not_called()
        self.output.side_effect = FileExistsError()
        self.assertEqual(self.invoke("--export", "/tmp/prototype.json")[0], 1)

    def test_missing_jobs(self):
        self.jobs.clear()
        result, log = self.invoke("--export", "/tmp/prototype.json")
        self.assertEqual(result, 1)
        for name in verify.JOBS:
            self.assertIn(name, log)
        self.output.assert_not_called()

    def test_wrong_owner(self):
        self.jobs["mill"], self.jobs["fort"] = self.jobs["fort"], self.jobs["mill"]
        result, log = self.invoke("--export", "/tmp/prototype.json")
        self.assertEqual(result, 1)
        self.assertIn("owner", log)
        self.output.assert_not_called()

    def test_bad_geometry(self):
        self.jobs["surface"] = lambda a, r, c: []
        result, log = self.invoke("--export", "/tmp/prototype.json")
        self.assertEqual(result, 1)
        self.assertIn("missing mesh", log)
        self.output.assert_not_called()
