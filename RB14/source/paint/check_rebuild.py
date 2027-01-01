"""Check editable-source reproducibility without replacing any release files."""

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from survey import here, work

root = here.parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(retrace=False):
    work.mkdir(exist_ok=True, parents=True)
    result = {}
    with TemporaryDirectory(dir=work, prefix="rebuild-") as tmp:
        check = Path(tmp)
        for folder in ["source", "work", "livery/work"]:
            (check / folder).mkdir(parents=True)
        shutil.copytree(
            root / "source/paint", check / "source/paint", ignore=shutil.ignore_patterns("__pycache__")
        )
        shutil.copytree(here / "artwork", check / "livery/artwork")
        for filename in ["work/body.npz", "work/model.json", "original"]:
            (check / filename).symlink_to(root / filename)

        def step(key, *args):
            subprocess.run([sys.executable, "source/paint/build.py", "--film", *args], cwd=check, check=True)
            files = [
                "livery/Disruptobull.png",
                "livery/Disruptobull_Film.png",
                "livery/artwork/Disruptobull.svg",
                "livery/artwork/Wing_Print.svg",
                "livery/artwork/nose-outline.path",
                "livery/artwork/stencils.json",
            ]
            tested = {}
            for f in files:
                expected = digest(root / f)
                actual = digest(check / f)
                if expected != actual:
                    raise ValueError((key, f, expected, actual))
                tested[f] = actual
            with np.load(root / "work/camo.npz") as ref, np.load(check / "work/camo.npz") as generated:
                for name in ("page", "uv", "paths"):
                    assert np.array_equal(ref[name], generated[name]), name
            result[key] = {"exact_files": tested, "equal_arrays": ["page", "uv", "paths"]}

        step("edited_svg", "--from-svg")
        step("regenerated_svg")
        if retrace:
            (check / "livery/reference").symlink_to(here / "reference")
            for script in ["trace_marks", "nose", "transfer"]:
                subprocess.run([sys.executable, f"source/paint/{script}.py"], cwd=check, check=True)
            step("photograph_traces")
    return result


if __name__ == "__main__":
    arg = argparse.ArgumentParser()
    arg.add_argument("--retrace", action="store_true")
    args = arg.parse_args()
    checked = run(args.retrace)
    name = "rebuild-all.json" if args.retrace else "rebuild.json"
    (here / name).write_text(json.dumps(checked, indent=2) + "\n")
    print("Exact packed artwork and UV reproduction", ", ".join(checked))
