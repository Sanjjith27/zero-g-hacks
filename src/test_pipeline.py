"""Parametric FDM tolerance-test block for Zero-G Hacks.

Builds a 40 x 20 x 10 mm block that exercises the shop-floor DfAM rules:

  * flat bottom on Plane.XY with a CHAMFER_BASE chamfer around the perimeter
    (kills elephant's foot on the print bed)
  * three vertical through-holes sized for the tight, moving and 0.30 mm fits
  * 1.0 mm fillets on the top perimeter

The part is exported as STEP and STL, then measured and checked against
MAX_BUILD_VOL before the script exits.
"""

from __future__ import annotations

from pathlib import Path

from build123d import (
    Align,
    Axis,
    Box,
    BuildPart,
    Cylinder,
    Locations,
    Mode,
    chamfer,
    export_step,
    export_stl,
    fillet,
)

from dfam_config import (
    CHAMFER_BASE,
    CLEARANCE_MOVING,
    CLEARANCE_TIGHT,
    MAX_BUILD_VOL,
)

# --- Part parameters --------------------------------------------------------
BLOCK_X = 40.0
BLOCK_Y = 20.0
BLOCK_Z = 10.0
TOP_FILLET = 1.0

# Nominal pin the holes are cut for: hole = PIN_DIAMETER + clearance.
PIN_DIAMETER = 5.0
HOLE_PITCH = 12.0

# (label, diametral clearance) left to right across the block.
FITS = (
    ("tight", CLEARANCE_TIGHT),
    ("moving", CLEARANCE_MOVING),
    ("loose_0.30", 0.30),
)

EXPORT_DIR = Path(__file__).resolve().parent.parent / "exports"
STEP_PATH = EXPORT_DIR / "test_part.step"
STL_PATH = EXPORT_DIR / "test_part.stl"


def build_block():
    """Return the tolerance-test solid as a build123d Part."""
    with BuildPart() as block:
        # Flat bottom sits exactly on Plane.XY, growing upwards in +Z.
        Box(BLOCK_X, BLOCK_Y, BLOCK_Z, align=(Align.CENTER, Align.CENTER, Align.MIN))

        # Bed-side chamfer on the four bottom perimeter edges.
        chamfer(block.edges().group_by(Axis.Z)[0], length=CHAMFER_BASE)

        # Soften the top perimeter. Done before the holes so the hole rims
        # never get swept into the fillet selection.
        fillet(block.edges().group_by(Axis.Z)[-1], radius=TOP_FILLET)

        # Three vertical through-holes, evenly spaced around the centre.
        span = (len(FITS) - 1) / 2
        for index, (_label, clearance) in enumerate(FITS):
            x = (index - span) * HOLE_PITCH
            with Locations((x, 0.0, -1.0)):
                Cylinder(
                    radius=(PIN_DIAMETER + clearance) / 2,
                    height=BLOCK_Z + 2.0,
                    align=(Align.CENTER, Align.CENTER, Align.MIN),
                    mode=Mode.SUBTRACT,
                )

    return block.part


def export(part) -> None:
    """Write STEP + STL into exports/, creating the folder if needed."""
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    export_step(part, str(STEP_PATH))
    export_stl(part, str(STL_PATH), tolerance=0.01, angular_tolerance=0.1)


def report(part) -> None:
    """Print the measured envelope and volume, and assert it fits the bed."""
    size = part.bounding_box().size
    volume = part.volume

    print("Tolerance test block")
    print("-" * 40)
    print(f"  Bounding box : X={size.X:6.2f}  Y={size.Y:6.2f}  Z={size.Z:6.2f}  mm")
    print(f"  Volume       : {volume:9.2f} mm^3  ({volume / 1000.0:.3f} cm^3)")
    print(f"  Build volume : {MAX_BUILD_VOL[0]:.0f} x {MAX_BUILD_VOL[1]:.0f} x "
          f"{MAX_BUILD_VOL[2]:.0f} mm")
    print("-" * 40)

    print("  Fit test holes (nominal pin {:.2f} mm):".format(PIN_DIAMETER))
    for index, (label, clearance) in enumerate(FITS):
        print(f"    {label:<10} hole {PIN_DIAMETER + clearance:5.2f} mm "
              f"(clearance {clearance:.2f} mm)")

    assert size.X <= MAX_BUILD_VOL[0], f"X {size.X} mm exceeds build volume"
    assert size.Y <= MAX_BUILD_VOL[1], f"Y {size.Y} mm exceeds build volume"
    assert size.Z <= MAX_BUILD_VOL[2], f"Z {size.Z} mm exceeds build volume"
    print("  [ok] part fits inside MAX_BUILD_VOL")


def main() -> int:
    part = build_block()
    export(part)
    report(part)

    for path in (STEP_PATH, STL_PATH):
        print(f"  wrote {path} ({path.stat().st_size:,} bytes)")

    print("Done.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
