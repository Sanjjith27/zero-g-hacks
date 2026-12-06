"""Build, validate and export every DfAM mechanism benchmark.

Run from the repository root:

    .venv\\Scripts\\python src\\test_mechanisms.py

Each benchmark is built with its default parameters, checked for a valid
B-Rep and for fitting inside ``MAX_BUILD_VOL``, then written to
``exports/benchmarks/<name>.step`` and ``<name>.stl``.
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from build123d import export_step, export_stl  # noqa: E402

from dfam_config import MAX_BUILD_VOL  # noqa: E402
from mechanisms import (  # noqa: E402
    build_bistable_switch,
    build_cantilever_snap,
    build_pip_hinge,
    build_planetary_gearset,
)

EXPORT_DIR = SRC_DIR.parent / "exports" / "benchmarks"

BENCHMARKS = (
    ("pip_hinge", build_pip_hinge),
    ("snap_fit", build_cantilever_snap),
    ("compliant_flexure", build_bistable_switch),
    ("herringbone_gear", build_planetary_gearset),
)


def _check(part, name: str) -> None:
    assert part.is_valid is True, f"{name}: invalid B-Rep"

    size = part.bounding_box().size
    for axis, extent, limit in zip("XYZ", (size.X, size.Y, size.Z), MAX_BUILD_VOL):
        assert extent <= limit + 1e-6, (
            f"{name}: {axis}={extent:.2f} mm exceeds MAX_BUILD_VOL {limit:.1f} mm"
        )


def main() -> int:
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)

    print(f"Exporting benchmarks to {EXPORT_DIR}")
    print("=" * 78)
    header = f"{'mechanism':<20}{'solids':>7}{'X':>8}{'Y':>8}{'Z':>8}{'time':>9}"
    print(header)
    print("-" * 78)

    written: list[Path] = []
    for name, builder in BENCHMARKS:
        started = time.perf_counter()
        part = builder()
        elapsed = time.perf_counter() - started

        _check(part, name)

        step_path = EXPORT_DIR / f"{name}.step"
        stl_path = EXPORT_DIR / f"{name}.stl"
        assert export_step(part, step_path), f"{name}: STEP export failed"
        assert export_stl(part, stl_path, tolerance=0.03, angular_tolerance=0.2), (
            f"{name}: STL export failed"
        )

        for path in (step_path, stl_path):
            size_bytes = path.stat().st_size
            assert size_bytes > 0, f"{name}: {path.name} is empty"
            written.append(path)

        size = part.bounding_box().size
        print(
            f"{name:<20}{len(part.solids()):>7}"
            f"{size.X:>8.2f}{size.Y:>8.2f}{size.Z:>8.2f}{elapsed:>8.1f}s"
        )

    print("-" * 78)
    total = sum(path.stat().st_size for path in written)
    for path in written:
        print(f"  {path.relative_to(EXPORT_DIR.parent.parent)!s:<44}"
              f"{path.stat().st_size:>10,} bytes")
    print(f"\n{len(written)} files, {total / 1024:.0f} KiB total - all valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
