"""Match the extra four detail cameras in the previous scene, without saving over it."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio import scene, collection
from cameras import make_cameras

scene.timeline_markers.clear()
make_cameras(collection("HD reference views"))
