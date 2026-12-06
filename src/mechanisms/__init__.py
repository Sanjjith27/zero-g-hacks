"""Parameterised print-in-place mechanisms built on ``build123d``.

Every module exposes a single ``build_*`` entry point that returns a
``build123d`` shape (``Part`` or ``Compound``) laid out on ``Plane.XY``.
"""

from .compliant_flexure import build_bistable_switch
from .herringbone_gear import build_planetary_gearset
from .pip_hinge import build_pip_hinge
from .snap_fit import build_cantilever_snap

__all__ = [
    "build_pip_hinge",
    "build_cantilever_snap",
    "build_bistable_switch",
    "build_planetary_gearset",
]
