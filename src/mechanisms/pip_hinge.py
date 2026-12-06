"""Print-in-place captive barrel hinge.

The joint is a bushing around a pin, so it needs no assembly and prints flat
on the bed.  Two details make it work:

* the barrel axis sits exactly one barrel radius above ``Plane.XY``, so the
  largest cylinder is tangent to the bed and nothing overhangs;
* both ends of the pin flare into 45 degree internal cones.  The bushing
  bore is smaller than those flares, so the two halves are mechanically
  captive while still free to rotate.
"""

from __future__ import annotations

from build123d import (
    Align,
    Compound,
    Cone,
    Cylinder,
    Part,
    Plane,
    Pos,
    Rot,
)

from dfam_config import CLEARANCE_MOVING, WALL_MIN

_AXIS_ALIGN = (Align.CENTER, Align.CENTER, Align.MIN)


def build_pip_hinge(
    length: float = 30.0,
    radius: float = 4.0,
    clearance: float = CLEARANCE_MOVING,
) -> Compound:
    """Return the two captive halves of a print-in-place barrel hinge.

    Args:
        length: overall barrel length along the hinge axis (mm).
        radius: outer barrel radius (mm).
        clearance: radial play between the pin and the bushing (mm).

    The model is built along +Z and rotated onto the X axis at the end, which
    keeps every primitive axis-aligned while it is being created.
    """
    if length <= 4.0 * radius:
        raise ValueError("length must be at least four times radius")

    wall = min(WALL_MIN, radius * 0.5)
    pin_r = radius - wall
    cone_len = radius - pin_r  # 45 degree flare: equal axial and radial run
    flange_t = max(2.0, length * 0.06)

    # --- part A: pin with a flared, coned flange at each end -----------------
    pin = Cylinder(pin_r, length, align=_AXIS_ALIGN)
    flange = Cylinder(radius, flange_t, align=_AXIS_ALIGN) + Pos(
        0, 0, flange_t
    ) * Cone(radius, pin_r, cone_len, align=_AXIS_ALIGN)
    part_a = pin + flange + Pos(0, 0, length) * flange.mirror(Plane.XY)

    # --- part B: bushing trapped between the two flares ---------------------
    tube_start = flange_t + cone_len + clearance
    tube_end = length - flange_t - cone_len - clearance
    tube_len = tube_end - tube_start
    if tube_len <= clearance:
        raise ValueError("length is too short for a captive bushing")

    part_b = Cylinder(radius, tube_len, align=_AXIS_ALIGN) - Pos(
        0, 0, -1.0
    ) * Cylinder(pin_r + clearance, tube_len + 2.0, align=_AXIS_ALIGN)
    part_b = Pos(0, 0, tube_start) * part_b

    # --- lay the barrel on the bed: axis along +X, tangent to Plane.XY ------
    laid = Rot(Y=90)
    return Compound(
        children=[
            Pos(0, 0, radius) * laid * part_a,
            Pos(0, 0, radius) * laid * part_b,
        ],
        label="pip_hinge",
    )


__all__ = ["build_pip_hinge"]
