"""Monolithic bistable compliant switch.

A rigid frame and a central paddle are joined by four pre-curved flexure
beams.  All four beams bow in the same rotational sense, so the paddle has
two stable rotary states: the beams are straight in the middle of the travel
and snap through to the opposite bow.  Nothing is assembled - the part is a
single printed solid.
"""

from __future__ import annotations

import math

from build123d import (
    BuildLine,
    BuildPart,
    BuildSketch,
    Mode,
    Part,
    Plane,
    Rectangle,
    ThreePointArc,
    extrude,
    trace,
)

from dfam_config import WALL_MIN


def build_bistable_switch(
    size: float = 35.0,
    flexure_thickness: float = 0.8,
) -> Part:
    """Return a bistable in-plane snap switch.

    Args:
        size: outside edge length of the square frame (mm).
        flexure_thickness: in-plane width of each compliant beam (mm).
    """
    frame_wall = max(WALL_MIN, size * 0.06)
    paddle = size * 0.30
    bulge = size * 0.05
    height = 3.0

    r_frame = size / 2 - frame_wall
    r_paddle = paddle / 2
    beam_span = r_frame - r_paddle
    if beam_span < 4.0 * flexure_thickness:
        raise ValueError("frame too small for the requested flexure thickness")

    with BuildPart() as switch:
        with BuildSketch(Plane.XY) as sketch:
            Rectangle(size, size)
            Rectangle(size - 2 * frame_wall, size - 2 * frame_wall, mode=Mode.SUBTRACT)
            Rectangle(paddle, paddle)

            with BuildLine() as beams:
                for index in range(4):
                    angle = math.radians(90.0 * index)
                    ux, uy = math.cos(angle), math.sin(angle)
                    tx, ty = -uy, ux  # CCW tangent
                    start = (r_frame * ux, r_frame * uy)
                    end = (r_paddle * ux, r_paddle * uy)
                    mid = (
                        (start[0] + end[0]) / 2 + tx * bulge,
                        (start[1] + end[1]) / 2 + ty * bulge,
                    )
                    ThreePointArc(start, mid, end)
            trace(beams.line, line_width=flexure_thickness)

        extrude(amount=height)

    return switch.part


__all__ = ["build_bistable_switch"]
