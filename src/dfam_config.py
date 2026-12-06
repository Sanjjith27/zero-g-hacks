"""Design for Additive Manufacturing (DfAM) constants.

Baseline process: standard 0.4 mm FDM nozzle on a hobby-class printer.
All dimensions are millimetres.

Import these instead of hard-coding numbers so every part in the project
stays inside the printer's real limits.
"""

# --- Process / machine ------------------------------------------------------
NOZZLE_DIAMETER = 0.4
LAYER_HEIGHT = 0.20

# --- Fits -------------------------------------------------------------------
# Press / snap fits: the two parts are meant to stay together.
CLEARANCE_TIGHT = 0.20
# Print-in-place hinges, sliding joints, anything that must still move.
CLEARANCE_MOVING = 0.25

# --- Geometry limits --------------------------------------------------------
# Two extrusion widths: the thinnest wall that prints reliably.
WALL_MIN = 1.6
# Bed-side chamfer that stops the first layers squashing out (elephant's foot).
CHAMFER_BASE = 0.8
# Steepest wall angle that still prints without support.
OVERHANG_MAX_DEG = 45

# --- Envelope ---------------------------------------------------------------
# (X, Y, Z) usable build volume in mm.
MAX_BUILD_VOL = (200.0, 200.0, 200.0)

__all__ = [
    "NOZZLE_DIAMETER",
    "LAYER_HEIGHT",
    "CLEARANCE_TIGHT",
    "CLEARANCE_MOVING",
    "WALL_MIN",
    "CHAMFER_BASE",
    "OVERHANG_MAX_DEG",
    "MAX_BUILD_VOL",
]
