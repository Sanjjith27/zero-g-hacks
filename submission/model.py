"""GRAV-LOCK — gravity-activated, 100% printed desk headphone/controller hanger.

Theme: *Defying Gravity*.  A C-clamp hangs on a 25 mm desk edge.  A
cantilever arm (hanging from a 0.8 mm living hinge) presses a gravity cam
lever down; the cam's eccentric nose lifts against the desk underside.  A
45 degree ratchet wedge with flexible teeth locks the cam, and a curved
cradle slides onto a 45 degree dovetail at the arm tip and snaps in place.

Zero screws, zero glue: four printable solids, each modelled flat on
``Plane.XY`` with a 0.8 mm bed-side chamfer.  Moving joints use 0.25 mm
clearance; the dock's snap clip uses 0.20 mm.

Run with the project virtualenv from the repository root:

    .venv\\Scripts\\python.exe submission\\model.py
"""

from __future__ import annotations

import json
import math
from pathlib import Path

from build123d import (
    Align,
    Axis,
    Box,
    Circle,
    Compound,
    Cylinder,
    Plane,
    Polyline,
    Pos,
    Rectangle,
    Rot,
    chamfer,
    export_step,
    export_stl,
    extrude,
    make_face,
    offset,
)

ROOT = Path(__file__).resolve().parents[1]
SUBMISSION = ROOT / "submission"
EXPORTS = SUBMISSION / "exports"
MODELS = ROOT / "viewer" / "public" / "models"

# --- Design constants (mm) -------------------------------------------------
DESK_THICKNESS = 25.0
DESK_OPENING = 32.0           # C-clamp throat depth and nominal jaw gap
WALL = 3.2                    # clamp wall / structural rib thickness
WIDTH = 24.0                  # clamp, arm and dock body width
CLEARANCE_MOVING = 0.25
CLEARANCE_SNAP = 0.20
CHAMFER_BASE = 0.8
TRUNNION_DIA = 8.0
TRUNNION_LEN = 17.5
CAM_THICKNESS = 17.5
DOCK_THICKNESS = 24.0
MAX_BUILD = (200.0, 200.0, 200.0)

# Functional layout: back wall x=0..3.2, throat x=3.2..35.2 (32 mm),
# opening height 32 mm (z=3.2..35.2).  The desk (25 mm) sits against the
# upper jaw; the cam takes up the remaining 7 mm.
BACK = 3.2
THROAT_FRONT = BACK + DESK_OPENING          # 35.2
JAW_TOP = WALL + DESK_OPENING               # 35.2
JAW_BOTTOM = WALL                           # 3.2
FRAME_TOP = JAW_TOP + WALL                  # 38.4
LOWER_JAW_END = 62.0
ARM_TIP = 90.0
DOCK_END = 115.0
PIVOT = (42.0, 11.0)                        # cam trunnion axis, x/z


# --- helpers ---------------------------------------------------------------
def sketch_from(points):
    """Closed polyline on Plane.XY -> face."""
    return make_face(Polyline(*points, close=True))


def bottom_chamfer(part, length: float = CHAMFER_BASE):
    """0.8 mm bevel on the bed-contact edges, longest edges first.

    A printed feature thinner than ~1.6 mm (the 0.8 mm living hinge, the
    ratchet tongue, the dock's clip) cannot absorb a 0.8 mm bevel, so OCC
    rejects those edges.  Edges are added greedily and any that would break
    the solid are skipped, which keeps the chamfer on the real base outline.
    """
    edges = sorted(
        part.edges().group_by(Axis.Z)[0], key=lambda edge: -edge.length
    )
    kept = []
    result = part
    for edge in edges:
        try:
            candidate = chamfer(kept + [edge], length)
        except Exception:  # noqa: BLE001 - OCC refuses bevels thinner than the feature
            continue
        if not candidate.is_valid or len(candidate.solids()) != 1:
            continue
        kept.append(edge)
        result = candidate
    return result


def yz_prism(points, x0: float, length: float):
    """A face in the YZ plane (local u=Y, v=Z) extruded along +X."""
    face = Plane.YZ * sketch_from(points)
    return Pos(x0, 0, 0) * extrude(face, amount=length)


# --- shared cam geometry ---------------------------------------------------
CAM_BASE_R = 6.4
CAM_NOSE_R = 3.80
CAM_NOSE = (39.02, 10.65)     # eccentric nose centre; bears on desk corner
CAM_TAIL_X0, CAM_TAIL_X1 = 44.0, 51.0
CAM_TAIL_BOTTOM = 12.0
CAM_TAIL_TOP = JAW_TOP - CLEARANCE_MOVING     # 34.95, under the arm pad

# Ratchet rack (frame) and tongue teeth (wedge) share one set of positions so
# the teeth land in the notches with 0.25 mm all-round play.
RACK_X = (57.4, 59.6)
RACK_NOTCH_W = 1.8            # tooth base is 1.3 -> 0.25 mm each side
BRIDGE_X0, BRIDGE_X1 = 56.0, 60.8
BRIDGE_BOTTOM, BRIDGE_TOP = 6.0, 8.0


def cam_silhouette():
    """Cam outline in functional (X, Z): hub, eccentric nose and gravity tail."""
    return (
        Pos(*PIVOT) * Circle(CAM_BASE_R)
        + Pos(*CAM_NOSE) * Circle(CAM_NOSE_R)
        + Pos(
            (CAM_TAIL_X0 + CAM_TAIL_X1) / 2,
            (CAM_TAIL_BOTTOM + CAM_TAIL_TOP) / 2,
        )
        * Rectangle(
            CAM_TAIL_X1 - CAM_TAIL_X0, CAM_TAIL_TOP - CAM_TAIL_BOTTOM
        )
    )


# --- part 1: cantilever frame ---------------------------------------------
def build_frame() -> "Part":
    """C-clamp + living-hinge arm + dovetail tip + trunnion pocket."""
    # 2-D side profile in functional (X, Z), extruded across the width.
    c_pts = [
        (0.0, 0.0),
        (0.0, FRAME_TOP),
        (THROAT_FRONT, FRAME_TOP),
        (THROAT_FRONT, JAW_TOP),
        (BACK, JAW_TOP),
        (BACK, JAW_BOTTOM),
        (LOWER_JAW_END, JAW_BOTTOM),
        (LOWER_JAW_END, 0.0),
    ]
    profile = sketch_from(c_pts)

    # Raised bearing boss on the lower jaw that houses the cam pocket.
    profile += Pos(41.875, 10.6) * Rectangle(11.75, 14.8)  # x 36..47.75, z 3.2..18
    # Living hinge leaf (0.8 mm) then the cantilever arm and the tip block.
    profile += Pos(36.7, 38.0) * Rectangle(3.0, 0.8)      # x 35.2..38.2, z 37.6..38.4
    profile += Pos(58.1, 36.8) * Rectangle(39.8, 3.2)     # arm x 38.2..78, z 35.2..38.4
    profile += Pos(84.0, 36.0) * Rectangle(12.0, 8.8)     # tip  x 78..90, z 31.6..40.4

    frame = extrude(profile, amount=WIDTH)

    # Ratchet guide rails and the bridge over the wedge's flexible tongue.
    # +Y rail is at print z 0..3, -Y rail at print z 21..24.
    rail = Box(13.0, 4.8, 3.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    frame += Pos(55.5, 5.6, 0.0) * rail
    frame += Pos(55.5, 5.6, 21.0) * rail
    bridge = Box(BRIDGE_X1 - BRIDGE_X0, 2.0, 18.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    frame += Pos((BRIDGE_X0 + BRIDGE_X1) / 2, 7.0, 3.0) * bridge
    # Ratchet notches in the bridge underside (0.8 mm deep, 0.25 mm side play).
    for notch_x in RACK_X:
        frame -= Pos(notch_x, 6.4, 12.0) * Box(RACK_NOTCH_W, 0.8, 18.0)

    # Cam sweep pocket: cut from the -Y face (print top) to a 3 mm floor.
    pocket = offset(cam_silhouette(), CLEARANCE_MOVING + 0.75)
    pocket &= Pos(42.0, 10.5) * Rectangle(20.0, 15.0)   # keep it in the boss
    frame -= Pos(0, 0, 3.0) * extrude(pocket, amount=22.0)

    # 8.0 mm trunnion pin, 17.5 mm exposed, rooted 0.5 mm into the pocket floor.
    pin = Pos(PIVOT[0], PIVOT[1], 2.5) * Cylinder(
        TRUNNION_DIA / 2, TRUNNION_LEN + 0.5, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
    frame += pin

    # 45-degree dovetail slot at the tip: wider at the underside of the arm.
    # Cross-section lives in (functional y, functional z); print z is y.
    slot_pts = [
        (38.6, 12.0 - 6.5),
        (38.6, 12.0 + 6.5),
        (33.6, 12.0 + 1.5),
        (33.6, 12.0 - 1.5),
    ]
    frame -= yz_prism(slot_pts, 82.0, 8.5)

    return bottom_chamfer(frame)


# --- part 2: gravity cam lever --------------------------------------------
def build_cam() -> "Part":
    """Eccentric cam on an 8.0 mm trunnion, with a long gravity tail.

    Profile is in functional (X, Z); print thickness runs along Z.
    """
    body = cam_silhouette()
    cam = extrude(body, amount=CAM_THICKNESS)
    cam -= Pos(PIVOT[0], PIVOT[1], -1.0) * Cylinder(
        TRUNNION_DIA / 2 + CLEARANCE_MOVING,
        CAM_THICKNESS + 2.0,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    return bottom_chamfer(cam)


# --- part 3: ratchet wedge -------------------------------------------------
WEDGE_TOP = 3.2 + CLEARANCE_MOVING          # 3.45: sliding floor clearance
WEDGE_LOCK_Z = 8.5                          # pad height under the cam tail
WEDGE_LOCK_X0, WEDGE_LOCK_X1 = 49.6, 51.0   # finger sits under the cam tail
WEDGE_FINGER_TOP = CAM_TAIL_BOTTOM - CLEARANCE_MOVING   # 11.75
WEDGE_SLOPE_END = 54.5
WEDGE_END = 64.0                            # tongue overhangs the jaw by 2 mm


def build_wedge() -> "Part":
    """45-degree slider with a 0.8 mm flexible ratchet tongue.

    Profile is in functional (X, Z); print thickness runs along print Z.
    """
    z0 = WEDGE_TOP
    body_pts = [
        (48.0, z0),
        (48.0, 6.95),                  # 45 deg lead-in, 0.7 mm off the cam hub
        (49.55, WEDGE_LOCK_Z),
        (51.0, WEDGE_LOCK_Z),
        (WEDGE_SLOPE_END, 5.0),        # exact 45 deg: 3.5 mm rise over 3.5 mm
        (WEDGE_SLOPE_END, z0),
    ]
    body = sketch_from(body_pts)

    # Locking finger: its flat top stops exactly 0.25 mm under the cam tail.
    body += Pos(
        (WEDGE_LOCK_X0 + WEDGE_LOCK_X1) / 2,
        (WEDGE_LOCK_Z + WEDGE_FINGER_TOP) / 2,
    ) * Rectangle(WEDGE_LOCK_X1 - WEDGE_LOCK_X0, WEDGE_FINGER_TOP - WEDGE_LOCK_Z)

    # 0.8 mm spring tongue, held 1.2 mm above the slide floor.
    tongue_y = z0 + 1.2
    tongue_top = tongue_y + 0.8
    tongue = (
        Pos((54.2 + WEDGE_END) / 2, (tongue_y + tongue_top) / 2)
        * Rectangle(WEDGE_END - 54.2, 0.8)
    )
    body += tongue
    # Thumb tab at the free end, clear of the frame bridge (ends at 60.8).
    tab_top = tongue_top + 0.85
    body += Pos(63.2, (z0 + tab_top) / 2) * Rectangle(1.6, tab_top - z0)
    # Two 0.8 mm ratchet teeth, 45-degree lead-ins, on the rack pitch.
    for tooth_x in RACK_X:
        body += sketch_from(
            [
                (tooth_x - 0.5, tongue_top - 0.2),
                (tooth_x - 0.4, tongue_top + 0.8),
                (tooth_x + 0.4, tongue_top + 0.8),
                (tooth_x + 0.8, tongue_top - 0.2),
            ]
        )

    wedge = extrude(body, amount=CAM_THICKNESS)
    return bottom_chamfer(wedge)


# --- part 4: suspended dock ------------------------------------------------
def build_dock() -> "Part":
    """Curved headphone/controller cradle with dovetail tongue and snap clip.

    Profile is in functional (X, Z); thickness runs along print Z.
    """
    cradle_pts = [
        (90.25, 31.0),
        (90.25, 38.6),
        (93.5, 38.6),
        (93.5, 31.0),
        (98.0, 26.5),
        (108.0, 26.5),
        (111.8, 30.3),
        (111.8, 33.5),
        (115.0, 33.5),
        (115.0, 28.0),
        (110.2, 23.3),
        (95.7, 23.3),
        (91.2, 27.8),
        (90.25, 27.8),
    ]
    profile = sketch_from(cradle_pts)
    # Dovetail tongue: 12.3 mm across the top, 2.3 mm at the bottom, held
    # 0.25 mm off the 13/3 mm slot's 45 deg flanks.
    profile += Pos(86.4, 36.1) * Rectangle(8.35, 4.5)
    dock = extrude(profile, amount=DOCK_THICKNESS)

    # 45-degree dovetail flanks: remove the outside of the tapered tongue.
    # Flanks are parallel to the slot's 45 deg faces and inset 0.25 mm
    # perpendicular to each flank (0.354 mm in Z on a 45 deg face).
    dock -= yz_prism(
        [(38.35, 17.90), (38.35, 24.0), (33.85, 24.0), (33.85, 13.40)],
        82.0,
        8.6,
    )
    dock -= yz_prism(
        [(38.35, 0.0), (38.35, 6.10), (33.85, 10.60), (33.85, 0.0)],
        82.0,
        8.6,
    )

    # Snap-fit clip: a 10 mm wide cantilever that hooks 0.20 mm above and in
    # front of the arm tip (block top z=40.4, face x=90).
    clip_pts = [
        (90.2, 36.0),
        (90.2, 41.8),
        (88.6, 41.8),
        (88.6, 40.6),
        (90.2, 40.6),
    ]
    clip = sketch_from(clip_pts)
    clip += Pos(91.4, 38.9) * Rectangle(2.4, 5.8)
    dock += extrude(clip, amount=DOCK_THICKNESS)
    # Narrow the clip arm and hook to 10 mm: cut the two side slabs.
    for zs in (0.0, 17.0):
        dock -= Pos(91.8, 40.0, zs + 3.5) * Box(
            2.6, 4.4, 7.0, align=(Align.CENTER, Align.CENTER, Align.CENTER)
        )
        dock -= Pos(89.4, 41.2, zs + 3.5) * Box(
            2.0, 1.4, 7.0, align=(Align.CENTER, Align.CENTER, Align.CENTER)
        )

    return bottom_chamfer(dock)


# --- assembly --------------------------------------------------------------
def assembly_parts():
    frame = build_frame()
    cam = build_cam()
    wedge = build_wedge()
    dock = build_dock()

    frame_asm = Pos(0, WIDTH / 2, 0) * Rot(90, 0, 0) * frame
    cam_asm = Pos(0, CAM_THICKNESS / 2, 0) * Rot(90, 0, 0) * cam
    wedge_asm = Pos(0, CAM_THICKNESS / 2, 0) * Rot(90, 0, 0) * wedge
    dock_asm = Pos(0, DOCK_THICKNESS / 2, 0) * Rot(90, 0, 0) * dock
    return {
        "frame": (frame, frame_asm),
        "cam": (cam, cam_asm),
        "wedge": (wedge, wedge_asm),
        "dock": (dock, dock_asm),
    }


PART_META = {
    "frame": ("grav-lock-frame", "Cantilever frame", "#22d3ee"),
    "cam": ("grav-lock-cam", "Gravity cam lever", "#fbbf24"),
    "wedge": ("grav-lock-wedge", "Ratchet wedge", "#f472b6"),
    "dock": ("grav-lock-dock", "Suspended dock", "#a78bfa"),
}
EXPLODE = {
    "frame": (0.0, 0.0, 0.0),
    "cam": (0.0, -30.0, 0.0),
    "wedge": (22.0, 0.0, 10.0),
    "dock": (60.0, 0.0, 0.0),
}


def check(name: str, part) -> None:
    assert part.is_valid, f"{name}: invalid B-Rep"
    solids = part.solids()
    assert len(solids) == 1, f"{name}: expected one solid, got {len(solids)}"
    size = part.bounding_box().size
    for axis, extent, limit in zip("XYZ", (size.X, size.Y, size.Z), MAX_BUILD):
        assert extent <= limit + 1e-6, (
            f"{name}: {axis}={extent:.2f} exceeds {limit:.0f} mm"
        )
    print(
        f"  {name:<12} solid  {size.X:6.2f} x {size.Y:6.2f} x {size.Z:6.2f} mm"
        f"  V={part.volume:8.1f} mm3"
    )


def verify_fits(parts) -> None:
    """Measure every printed interface instead of trusting the sketch.

    A 25 mm desk sample is also dropped into the throat: the upper jaw rests
    on its top face and the cam's nose bears on its lower front corner.
    """
    frame, cam = parts["frame"][1], parts["cam"][1]
    wedge, dock = parts["wedge"][1], parts["dock"][1]

    pairs = [
        ("cam bore / trunnion", cam, frame, CLEARANCE_MOVING),
        ("wedge / lower-jaw rails", wedge, frame, CLEARANCE_MOVING),
        ("cam tail / wedge lock", cam, wedge, CLEARANCE_MOVING),
        ("dock dovetail / slot", dock, frame, CLEARANCE_SNAP),
    ]
    for label, a, b, target in pairs:
        overlap = (a & b).volume
        gap = a.distance_to(b)
        assert overlap < 1e-6, f"{label}: printed parts interfere ({overlap:.3f})"
        assert gap >= target - 0.03, f"{label}: {gap:.3f} mm < {target} mm target"
        print(f"  fit  {label:<26} {gap:5.3f} mm   target {target:.2f} mm")

    desk = Pos(
        BACK + DESK_OPENING / 2,
        0,
        (JAW_TOP - DESK_THICKNESS + JAW_TOP) / 2,
    ) * Box(DESK_OPENING, WIDTH, DESK_THICKNESS)
    for name, part in (("frame", frame), ("cam", cam), ("wedge", wedge), ("dock", dock)):
        overlap = (part & desk).volume
        assert overlap < 1e-6, f"{name} intersects the 25 mm desk sample ({overlap:.3f})"
    print(
        "  desk  25 mm sample clears all parts; "
        f"cam nose gap {cam.distance_to(desk):.3f} mm at the corner"
    )


def print_specs(volume: float, size) -> dict:
    material = volume * 0.35
    filament_area = math.pi * (1.75 / 2) ** 2
    return {
        "dimensions": [round(float(v), 2) for v in size],
        "minClearance": CLEARANCE_SNAP,
        "nozzle": 0.4,
        "layerHeight": 0.2,
        "infill": "15% Gyroid",
        "volume": round(volume, 1),
        "materialVolume": round(material, 1),
        "filamentLength": round(material / filament_area),
        "weight": round(material * 1.24e-3, 1),
        "printTimeMinutes": max(1, round(material / 2.0 / 60)),
        "layerCount": round(float(size[2]) / 0.2),
    }


def update_manifest(entry: dict) -> None:
    manifest_path = MODELS / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    models = [m for m in manifest["models"] if m["id"] != "grav-lock"]
    models.insert(0, entry)
    manifest["models"] = models
    manifest["generated"] = "2026-12-06"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    EXPORTS.mkdir(parents=True, exist_ok=True)
    MODELS.mkdir(parents=True, exist_ok=True)

    print("GRAV-LOCK — validating printable solids (flat on Plane.XY)")
    parts = assembly_parts()
    for key, (part, _) in parts.items():
        check(PART_META[key][0], part)

    assembly = Compound(
        children=[asm for _, asm in parts.values()], label="grav_lock_assembly"
    )
    assert assembly.is_valid, "assembly: invalid compound"
    size = assembly.bounding_box().size
    for axis, extent, limit in zip("XYZ", (size.X, size.Y, size.Z), MAX_BUILD):
        assert extent <= limit + 1e-6, f"assembly {axis}={extent:.2f} exceeds {limit}"
    print(
        f"\n  assembly     {size.X:6.2f} x {size.Y:6.2f} x {size.Z:6.2f} mm"
        f"  ({len(assembly.solids())} solids)"
    )

    verify_fits(parts)

    step_path = EXPORTS / "grav_lock_assembly.step"
    stl_path = EXPORTS / "grav_lock_assembly.stl"
    assert export_step(assembly, step_path), "assembly STEP export failed"
    assert export_stl(assembly, stl_path, tolerance=0.05, angular_tolerance=0.4), (
        "assembly STL export failed"
    )
    print(f"  wrote {step_path.relative_to(ROOT)}")
    print(f"  wrote {stl_path.relative_to(ROOT)}")

    viewer_parts = []
    total_volume = 0.0
    for key, (print_part, asm_part) in parts.items():
        part_id, name, colour = PART_META[key]
        stl = MODELS / f"{part_id}.stl"
        export_stl(asm_part, stl, tolerance=0.05, angular_tolerance=0.4)
        bbox = asm_part.bounding_box().size
        dims = [round(float(v), 2) for v in (bbox.X, bbox.Y, bbox.Z)]
        total_volume += print_part.volume
        viewer_parts.append(
            {
                "id": part_id,
                "name": name,
                "file": f"/models/{part_id}.stl",
                "color": colour,
                "explode": [round(v, 2) for v in EXPLODE[key]],
                "dimensions": dims,
                "clearance": CLEARANCE_SNAP if key == "dock" else CLEARANCE_MOVING,
            }
        )
        print(f"  wrote viewer/public/models/{part_id}.stl")

    entry = {
        "id": "grav-lock",
        "name": "GRAV-LOCK",
        "subtitle": "Gravity-cam desk hanger — zero screws, zero glue",
        "parts": viewer_parts,
        "specs": {
            **print_specs(total_volume, (size.X, size.Y, size.Z)),
            "partCount": 4,
            "deskThickness": DESK_THICKNESS,
            "deskOpening": DESK_OPENING,
            "wallThickness": WALL,
            "trunnionDiameter": TRUNNION_DIA,
            "dovetailAngle": 45,
        },
    }
    update_manifest(entry)

    print(
        "\nAll 4 parts valid, each inside 200 x 200 x 200 mm.\n"
        "Assembly + 4 viewer STLs + manifest.json written."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
