"""Export every mechanism as web-ready STLs plus a viewer manifest.

The viewer needs one STL per solid so each sub-part can be exploded and tinted
independently, plus the whole-assembly STL as a single-mesh reference model.

Run from the repository root:

    .venv\\Scripts\\python.exe tools\\export_viewer_models.py
"""

from __future__ import annotations

import json
import math
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from build123d import export_stl  # noqa: E402

from dfam_config import (  # noqa: E402
    CLEARANCE_MOVING,
    LAYER_HEIGHT,
    NOZZLE_DIAMETER,
)
from mechanisms.compliant_flexure import build_bistable_switch  # noqa: E402
from mechanisms.herringbone_gear import build_planetary_gearset  # noqa: E402
from mechanisms.pip_hinge import build_pip_hinge  # noqa: E402
from mechanisms.snap_fit import build_cantilever_snap  # noqa: E402

MODELS = ROOT / "viewer" / "public" / "models"
BENCHMARKS = ROOT / "exports" / "benchmarks"

# (part id, display name, colour, explosion vector).  ``None`` means "derive a
# radial vector from the part centre", which is what the planets use.
MODEL_LIBRARY = (
    {
        "id": "planetary",
        "name": "Herringbone Planetary",
        "subtitle": "Print-in-place double-helical gearset",
        "build": build_planetary_gearset,
        "parts": (
            ("ring", "Ring gear", "#22d3ee", (0.0, 0.0, 0.0)),
            ("sun", "Sun gear", "#fbbf24", (0.0, 0.0, 26.0)),
            ("planet-0", "Planet 1", "#a78bfa", None),
            ("planet-1", "Planet 2", "#c084fc", None),
            ("planet-2", "Planet 3", "#818cf8", None),
        ),
    },
    {
        "id": "hinge",
        "name": "Pip Hinge",
        "subtitle": "Captive barrel hinge with 45° internal cones",
        "build": build_pip_hinge,
        "parts": (
            ("hinge-pin", "Pin half", "#38bdf8", (-8.0, 0.0, 0.0)),
            ("hinge-barrel", "Barrel half", "#f472b6", (8.0, 0.0, 0.0)),
        ),
    },
    {
        "id": "snap",
        "name": "Cantilever Snap",
        "subtitle": "Flexing hook and receiving slot",
        "build": build_cantilever_snap,
        "parts": (
            ("snap-hook", "Cantilever hook", "#34d399", (-9.0, 0.0, 0.0)),
            ("snap-receiver", "Receiver", "#fbbf24", (9.0, 0.0, 0.0)),
        ),
    },
    {
        "id": "flexure",
        "name": "Bistable Flexure",
        "subtitle": "Monolithic 0.8 mm compliant switch",
        "build": build_bistable_switch,
        "parts": (("flexure", "Flexure frame", "#a78bfa", (0.0, 0.0, 0.0)),),
    },
)

FILAMENT_DIAMETER = 1.75
FILAMENT_AREA = math.pi * (FILAMENT_DIAMETER / 2) ** 2  # mm^2
PLA_DENSITY = 1.24e-3  # g / mm^3
SHELL_FRACTION = 0.35  # walls + top/bottom + 15% gyroid infill, rough
FLOW_RATE = 2.0  # effective mm^3/s including travel and retractions


def _print_specs(volume: float, size) -> dict:
    material = volume * SHELL_FRACTION
    return {
        "dimensions": [round(v, 2) for v in size],
        "minClearance": CLEARANCE_MOVING,
        "nozzle": NOZZLE_DIAMETER,
        "layerHeight": LAYER_HEIGHT,
        "infill": "15% Gyroid",
        "volume": round(volume, 1),
        "materialVolume": round(material, 1),
        "filamentLength": round(material / FILAMENT_AREA),
        "weight": round(material * PLA_DENSITY, 1),
        "printTimeMinutes": max(1, round(material / FLOW_RATE / 60)),
        "layerCount": round(size[2] / LAYER_HEIGHT),
    }


def _export_model(entry: dict) -> dict:
    print(f"- {entry['name']}")
    part = entry["build"]()
    solids = part.solids()
    styles = entry["parts"]
    if len(solids) != len(styles):
        raise SystemExit(
            f"{entry['id']}: expected {len(styles)} solids, got {len(solids)}"
        )

    parts = []
    for solid, (part_id, name, colour, explode) in zip(solids, styles):
        path = MODELS / f"{part_id}.stl"
        export_stl(solid, path, tolerance=0.05, angular_tolerance=0.4)

        if explode is None:
            centre = solid.center()
            explode = [round(centre.X * 2.0, 2), round(centre.Y * 2.0, 2), 14.0]

        parts.append(
            {
                "id": part_id,
                "name": name,
                "file": f"/models/{part_id}.stl",
                "color": colour,
                "explode": [round(float(v), 2) for v in explode],
                "triangles": len(solid.tessellate(0.05, 0.4)[0]) // 3
                if hasattr(solid, "tessellate")
                else None,
            }
        )
        print(f"    {path.name:<18} {path.stat().st_size / 1024:8.1f} KiB")

    volume = sum(s.volume for s in solids)
    size = part.bounding_box().size
    specs = _print_specs(volume, (size.X, size.Y, size.Z))
    print(f"    {size.X:.1f} x {size.Y:.1f} x {size.Z:.1f} mm · {volume:,.0f} mm³")

    return {
        "id": entry["id"],
        "name": entry["name"],
        "subtitle": entry["subtitle"],
        "parts": parts,
        "specs": {**specs, "partCount": len(parts)},
    }


def main() -> int:
    MODELS.mkdir(parents=True, exist_ok=True)

    models = [_export_model(entry) for entry in MODEL_LIBRARY]

    # Whole assembly, kept as a single-mesh reference model.
    assembly = MODELS / "herringbone_gear.stl"
    shutil.copyfile(BENCHMARKS / "herringbone_gear.stl", assembly)
    print(f"- assembly: copied {assembly.name} {assembly.stat().st_size / 1024:.1f} KiB")

    planetary = models[0]
    models.append(
        {
            "id": "assembly",
            "name": "Assembly",
            "subtitle": "Single-mesh export of the gearset",
            "parts": [
                {
                    "id": "assembly",
                    "name": "Full assembly",
                    "file": "/models/herringbone_gear.stl",
                    "color": "#38bdf8",
                    "explode": [0.0, 0.0, 0.0],
                }
            ],
            "specs": {**planetary["specs"], "partCount": 1},
        }
    )

    manifest = {
        "generated": "2026-11-27",
        "units": "mm",
        "models": models,
    }

    manifest_path = MODELS / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"\nwrote {manifest_path.name} with {len(models)} models")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
