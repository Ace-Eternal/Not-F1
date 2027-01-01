"""Run with Blender -b --factory-startup -P source/tyre_bake.py.

Copy the exact non-colour 8-bit RGB data embedded by photo_trim to the
offline game's map staging area. PNG row zero is Blender V=1 (outboard).
"""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
sys.dont_write_bytecode = True
from photo_trim import _rubber_data


if __name__ == "__main__":
    image = _rubber_data()
    png = image.packed_file.data
    if png[:8] != b"\x89PNG\r\n\x1a\n" or png[24:26] != bytes((8, 2)):
        raise RuntimeError(f"Blender packed unexpected data: {png[:26]}")
    path = here.parent / "work/photographic/surface/tyre.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png)
    print("Exported", path, tuple(image.size), len(png))
