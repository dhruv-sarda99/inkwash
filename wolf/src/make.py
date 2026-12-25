"""Rebuild either wolf with stock Python, then assemble it in Blender.

The SciPy tools run outside of Blender. Intermediate files are edition-specific.
No network access, external textures, Python add-ons or reference images are used.
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SIZES = {"lite": (0.66, 0.16), "full": (0.94, 1.0)}
NAMES = {"lite": "Winter-Wolf-Lite.blend", "full": "Winter-Wolf.blend"}


def generate(edition):
    env = dict(os.environ, WOLF_EDITION=edition, OPENBLAS_NUM_THREADS="1")
    mesh, density = SIZES[edition]
    for script, args in [
        ("form", [str(mesh)]),
        ("features", []),
        ("coat", []),
        ("groom", [str(density)]),
        ("vellus", []),
        ("binding", []),
    ]:
        print(f"Building {edition} / {script}", flush=True)
        subprocess.run(
            [sys.executable, "-u", str(ROOT / (script + ".py")), *args], env=env, check=True, cwd=ROOT
        )


def blender(exe, script, *args):
    env = dict(os.environ)
    for key in ("PYTHONPATH", "PYTHONHOME"):
        env.pop(key, None)
    subprocess.run(
        [
            exe,
            "--background",
            "--factory-startup",
            "--disable-autoexec",
            "--threads",
            "6",
            "--python-exit-code",
            "1",
            "--python",
            str(ROOT / (script + ".py")),
            "--",
            *map(str, args),
        ],
        env=env,
        cwd=ROOT,
        check=True,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--edition", choices=SIZES, default="lite")
    parser.add_argument("--blender", default="blender", help="Blender 4.5 LTS executable")
    parser.add_argument("--out", type=Path, default=ROOT / "release", help="Destination directory")
    parser.add_argument("--stage", choices=("all", "geometry", "assemble", "check"), default="all")
    args = parser.parse_args()
    asset = args.out.resolve() / NAMES[args.edition]
    if args.stage in ("all", "geometry"):
        generate(args.edition)
    if args.stage in ("all", "assemble"):
        blender(args.blender, "finish", args.edition, asset)
    if args.stage in ("all", "check"):
        blender(args.blender, "validate", asset, args.edition)


if __name__ == "__main__":
    main()
