#!/usr/bin/env python3
"""Fail if a file or folder under Assets/ is in Git without its .meta file.

  python3 scripts/check-meta.py            check the last commit
  python3 scripts/check-meta.py <commit>   check another commit or branch

Reads Git only, so it needs neither Unity nor the downloaded assets.
Exit code: 0 all there, 1 some are missing.
"""
import subprocess
import sys

HELP = """
How to fix this, on ONE computer only so there is one set of IDs:
  1. Look first whether the .meta files already exist, uncommitted, where the assets were made.
  2. Otherwise run scripts/restore-assets, then open the project once in Unity 6000.7.0f1.
     Unity creates the missing files. Never write a .meta file by hand.
  3. git add only the .meta files listed above, commit and push.
     Leave out other files Unity rewrites, such as UniversalRenderPipelineGlobalSettings.asset.
Do not merge until this check passes."""


def ignored_by_unity(path):
    return any(p.startswith(".") or p.endswith("~") or p.lower() == "cvs" or p.lower().endswith(".tmp")
               for p in path.split("/"))


def missing(paths):
    paths = set(paths)
    need = set()
    for path in paths:
        if path.endswith(".meta") or ignored_by_unity(path):
            continue
        need.add(path)
        parts = path.split("/")
        need.update("/".join(parts[:i]) for i in range(2, len(parts)))  # folders below Assets
    return sorted(p for p in need if p + ".meta" not in paths)


def main():
    commit = sys.argv[1] if len(sys.argv) > 1 else "HEAD"
    out = subprocess.run(["git", "ls-tree", "-r", "-z", "--full-tree", "--name-only", commit, "--", "Assets"],
                         check=True, capture_output=True).stdout.decode("utf-8", "replace")
    paths = [p for p in out.split("\0") if p]
    if not paths:
        sys.exit("No files found under Assets/, so nothing was checked.")
    lost = missing(paths)
    if not lost:
        print(f"OK: every file and folder under Assets/ has its .meta file ({len(paths)} files read).")
        return
    print(f"MISSING: {len(lost)} .meta files are not in Git:\n")
    for path in lost:
        print("  " + (path + ".meta").replace("\n", "?").replace("\r", "?"))
    print(HELP)
    sys.exit(1)


if __name__ == "__main__":
    main()
