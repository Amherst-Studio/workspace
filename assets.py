"""Restore the exact binary inputs for this workspace, preserving local edits."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent
LOCK = json.loads((ROOT / "asset-lock.json").read_text())
TAG = "assets-brookside-1"


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def target(name):
    path = ROOT / name
    if not path.resolve().is_relative_to(ROOT) or path.is_symlink():
        raise SystemExit(f"Unsafe path: {name}")
    return path


def restore(name, spec, folder, verify):
    missing = []
    for rel, expected in spec["files"].items():
        path = target(rel)
        found = digest(path) if path.exists() else None
        if found is None or found in spec.get("replaces", {}).get(rel, []):
            missing.append(rel)      # not there, or the untouched file of an earlier release
        elif found != expected:
            raise SystemExit(f"Local change in {rel}. Back it up before restoring.")
    if missing and verify:
        raise SystemExit(f"{len(missing)} missing or out of date from {name}, starting with {missing[0]}")
    if missing:
        with tempfile.TemporaryDirectory() as tmp:
            archive = (folder or Path(tmp)) / name
            if not folder:
                subprocess.run(["gh", "release", "download", spec.get("tag", TAG), "--pattern", name,
                                "--dir", tmp], cwd=ROOT, check=True)
            if digest(archive) != spec["sha256"]:
                raise SystemExit(f"Wrong archive checksum: {name}")
            with zipfile.ZipFile(archive) as bundle:
                for rel in missing:
                    path = target(rel)
                    path.parent.mkdir(parents=True, exist_ok=True)
                    with bundle.open(rel) as source, tempfile.NamedTemporaryFile(dir=tmp) as fp:
                        shutil.copyfileobj(source, fp)
                        # Hash the open file: Windows cannot open it a second time by name.
                        fp.seek(0)
                        if hashlib.file_digest(fp, "sha256").hexdigest() != spec["files"][rel]:
                            raise SystemExit(f"Wrong file checksum: {rel}")
                        fp.seek(0)
                        with path.open("wb") as dest:
                            shutil.copyfileobj(fp, dest)
    print(f"{name}: {len(spec['files'])} verified, {len(missing)} restored")


def sounds(verify):
    """The town sounds live in this repository. Unity reads its own copy."""
    source, dest = ROOT / "town/sound/bank", ROOT / "Unity/Assets/StreamingAssets/Sound/bank"
    files = [p for p in sorted(source.glob("*")) if p.suffix in (".wav", ".json")]
    if not files or not dest.parent.is_dir():
        return
    stale = [p for p in files if not (dest / p.name).exists() or digest(dest / p.name) != digest(p)]
    if stale and verify:
        raise SystemExit(f"{len(stale)} town sounds missing or out of date")
    dest.mkdir(exist_ok=True)
    for p in stale:
        shutil.copyfile(p, dest / p.name)
    print(f"Town sounds: {len(files)} verified, {len(stale)} restored")


def licensed():
    """Files whose licence keeps them out of public repositories. The game runs without them but looks different."""
    game = ROOT / "Unity"
    if not (game / "Assets/PrivateClothes").is_dir():
        print("Missing: the hero's clothes. Run scripts/private-clothes.sh (or .ps1) in the Unity folder.")
    if not (game / "Assets/Resources/Store22").is_dir():
        print("Missing: four free Asset Store packs for road, grass, sky and smoke. See Unity/STORE22.md.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from-dir", type=Path, help="Use downloaded release ZIPs")
    parser.add_argument("--verify", action="store_true", help="Check only, without writing")
    parser.add_argument("--web", action="store_true", help="Only restore the native data pack")
    args = parser.parse_args()
    if not args.web and not (ROOT / "Unity/ProjectSettings/ProjectVersion.txt").is_file():
        raise SystemExit("Run git submodule update --init --recursive before restoring assets.")
    for name, spec in LOCK.items():
        if not args.web or name == "native-data.zip":
            restore(name, spec, args.from_dir, args.verify)
    if not args.web:
        sounds(args.verify)
        licensed()
