"""Cantilever snap hook and its matching receiver slot.

The hook is a vertical cantilever (printed upright, so it needs no support)
with a 45 degree lead-in ramp and a flat retaining face underneath.  The
receiver is a block with a closed-top slot: the hook is pushed in from below,
the beam deflects into the slot's clearance pocket, and the hook snaps out
onto the lip.  The beam root is filleted to spread the bending stress.
"""

from __future__ import annotations

from build123d import (
    Align,
    Box,
    BuildLine,
    BuildPart,
    BuildSketch,
    Compound,
    Mode,
    Plane,
    Polyline,
    Pos,
    Rectangle,
    extrude,
    fillet,
    make_face,
)

from dfam_config import CLEARANCE_TIGHT

_BED_ALIGN = (Align.CENTER, Align.CENTER, Align.MIN)


def build_cantilever_snap(
    width: float = 8.0,
    beam_length: float = 14.0,
    hook_depth: float = 1.2,
    clearance: float = CLEARANCE_TIGHT,
) -> Compound:
    """Return the snap hook and its receiver as one compound.

    Args:
        width: extrusion width of the beam (mm).
        beam_length: free length of the cantilever above its base (mm).
        hook_depth: how far the hook protrudes past the beam (mm).
        clearance: diametral play in the receiver slot (mm).
    """
    if hook_depth >= beam_length * 0.5:
        raise ValueError("hook_depth must be well below beam_length")

    beam_t = 2.4
    base_t = 3.0
    base_half = 5.0
    root_fillet = 1.0
    z_top = base_t + beam_length
    lip_z = z_top - hook_depth  # underside of the hook = top of the receiver lip

    # --- hook profile in the YZ plane (u = Y, v = Z), CCW -------------------
    profile = [
        (-base_half, 0.0),
        (base_half, 0.0),
        (base_half, base_t),
        (beam_t, base_t),
        (beam_t, lip_z),                 # up the +Y face of the beam
        (beam_t + hook_depth, lip_z),    # flat retaining face, faces -Z
        (beam_t, z_top),                 # 45 degree lead-in ramp
        (0.0, z_top),
        (0.0, base_t),
        (-base_half, base_t),
    ]

    with BuildPart() as hook_part:
        with BuildSketch(Plane.YZ) as hook_sketch:
            with BuildLine():
                Polyline(*profile, close=True)
            make_face()
            roots = [
                min(
                    hook_sketch.vertices(),
                    key=lambda v, u=u, w=w: (v.Y - u) ** 2 + (v.Z - w) ** 2,
                )
                for u, w in ((beam_t, base_t), (0.0, base_t))
            ]
            fillet(roots, radius=root_fillet)
        extrude(amount=width)
    hook = hook_part.part

    # --- receiver: block, through-slot open at the bottom, catch pocket -----
    slot_y0 = -(hook_depth + clearance)
    slot_y1 = beam_t + clearance
    pocket_y1 = slot_y1 + hook_depth + clearance
    pocket_z1 = lip_z + hook_depth + 2.0 * clearance
    roof = 3.0
    height = pocket_z1 + roof

    block = Pos(width / 2, 1.0, 0.0) * Box(width + 2.0, 14.0, height, align=_BED_ALIGN)
    slot = Pos(width / 2, (slot_y0 + slot_y1) / 2, -1.0) * Box(
        width + 4.0, slot_y1 - slot_y0, lip_z + 1.0, align=_BED_ALIGN
    )
    pocket = Pos(width / 2, (slot_y1 + pocket_y1) / 2, lip_z) * Box(
        width + 4.0, pocket_y1 - slot_y1, pocket_z1 - lip_z, align=_BED_ALIGN
    )
    receiver = block - slot - pocket

    return Compound(
        children=[hook, Pos(width + 12.0, 0.0, 0.0) * receiver],
        label="cantilever_snap",
    )


__all__ = ["build_cantilever_snap"]
