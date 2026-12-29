"""Single solar frame shared by Cycles, the WebGL camera and the canopy raster."""

import math

# Local east, north, up. This is an artistic choice of afternoon rather than
# an estimate of the time of capture of the orthophotos or laser strips.
EAST, NORTH, UP = -0.265, -0.963, 0.642
# Brightest point of the 4096x2048 Kloppenheim 03 environment, at the pixel centre.
LONGITUDE = 180 - 360 * 2458.5 / 4096
ALTITUDE = 90 - 180 * 356.5 / 2048
ROTATION = LONGITUDE - math.degrees(math.atan2(NORTH, EAST))
VERTICAL_SCALE = math.tan(math.radians(ALTITUDE)) * math.hypot(EAST, NORTH) / UP
