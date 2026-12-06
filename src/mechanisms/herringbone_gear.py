"""Print-in-place double-helical (herringbone) planetary gearset.

A sun, three planets and an internal ring gear share one module.  Every gear
is a herringbone: the tooth angle peaks at mid height and returns to zero at
both faces, so the teeth form a V.  That V is what keeps the sun and the
planets captive - they cannot slide out along the axis - and because the
flank angle stays well inside the 45 degree overhang limit the teeth print
without support.

Two geometric rules make the train actually mesh at every layer:

* **Helix angle, not twist angle.**  A meshing pair needs the same helix
  angle at its pitch circles, which means the same tangential displacement
  ``s = r_pitch * theta``.  Since the gears have different pitch radii the
  angular twist per gear is ``s / r_pitch``.  Applying one common angle to
  all of them (the obvious thing to do) drives the teeth straight into each
  other.
* **Hands.**  External meshes need opposite hands, internal meshes need the
  same hand.  The ring and the planets therefore twist together while the
  sun twists the other way.
"""

from __future__ import annotations

import math

from build123d import (
    Align,
    Axis,
    Compound,
    Cylinder,
    Face,
    Part,
    Polyline,
    Pos,
    loft,
    make_face,
)

from dfam_config import CLEARANCE_MOVING, OVERHANG_MAX_DEG, WALL_MIN

TEETH_SUN = 12
TEETH_PLANET = 12
TEETH_RING = 36
PLANET_COUNT = 3

PRESSURE_ANGLE = math.radians(20.0)
ADDENDUM = 1.0
DEDENDUM = 1.25

PROFILE_SAMPLES = 6  # points per involute flank
TWIST_SEGMENTS = 2  # loft steps from a face to the mid plane
FLANK_RATIO = 0.25  # tangential travel s = FLANK_RATIO * height

_BED_ALIGN = (Align.CENTER, Align.CENTER, Align.MIN)


def _involute(alpha: float) -> float:
    return math.tan(alpha) - alpha


def _toothed_face(
    teeth: int, module: float, backlash: float, internal: bool
) -> Face:
    """Build an involute gear profile centred on the origin.

    ``internal`` produces the toothed hole of a ring gear; otherwise the
    profile is a solid gear disc.
    """
    r_pitch = module * teeth / 2
    r_base = r_pitch * math.cos(PRESSURE_ANGLE)
    # Angular half thickness at the pitch circle, minus half the backlash.
    psi = math.pi / (2 * teeth) - backlash / (2 * r_pitch)

    if internal:
        r_tip = r_pitch - ADDENDUM * module
        r_root = r_pitch + DEDENDUM * module
        # Material protrudes inward: the tooth narrows towards the tip.
        def half(r: float) -> float:
            if r <= r_base:
                return psi - _involute(PRESSURE_ANGLE)
            return psi + _involute(math.acos(r_base / r)) - _involute(PRESSURE_ANGLE)

        r_lo, r_hi = r_tip, r_root
    else:
        r_tip = r_pitch + ADDENDUM * module
        r_root = r_pitch - DEDENDUM * module
        # Material grows outward: the tooth narrows towards the tip.
        def half(r: float) -> float:
            if r <= r_base:
                return psi + _involute(PRESSURE_ANGLE)
            return psi + _involute(PRESSURE_ANGLE) - _involute(math.acos(r_base / r))

        r_lo, r_hi = r_root, r_tip

    radii = [
        r_lo + (r_hi - r_lo) * k / (PROFILE_SAMPLES - 1)
        for k in range(PROFILE_SAMPLES)
    ]
    pitch = 2 * math.pi / teeth

    def polar(r: float, angle: float) -> tuple[float, float]:
        return r * math.cos(angle), r * math.sin(angle)

    points: list[tuple[float, float]] = []
    for index in range(teeth):
        base = index * pitch
        if internal:
            # From the root circle inwards along one flank, across the tip,
            # back out along the other flank, then the root arc to the next
            # tooth.
            for r in reversed(radii):
                points.append(polar(r, base - half(r)))
            for r in radii:
                points.append(polar(r, base + half(r)))
            start, end = base + half(r_hi), base + pitch - half(r_hi)
            arc_radius = r_hi
        else:
            for r in radii:
                points.append(polar(r, base - half(r)))
            for r in reversed(radii):
                points.append(polar(r, base + half(r)))
            start, end = base + half(r_lo), base + pitch - half(r_lo)
            arc_radius = r_lo
        for k in (1, 2):
            points.append(polar(arc_radius, start + (end - start) * k / 3))

    return make_face(Polyline(*points, close=True))


def _herringbone(
    face: Face,
    height: float,
    twist: float,
    spin: float = 0.0,
    segments: int = TWIST_SEGMENTS,
) -> Part:
    """Loft a profile into a V-shaped (double helical) solid.

    ``twist`` is the angular displacement at the mid plane in degrees; the
    teeth return to ``spin`` at both faces.
    """
    steps = 2 * segments
    sections = []
    for index in range(steps + 1):
        t = index / steps
        angle = spin + twist * (1.0 - abs(2.0 * t - 1.0))
        sections.append(face.rotate(Axis.Z, angle).moved(Pos(0, 0, height * t)))
    return loft(sections, ruled=True)


def build_planetary_gearset(
    outer_radius: float = 25.0,
    height: float = 10.0,
    clearance: float = CLEARANCE_MOVING,
) -> Compound:
    """Return a print-in-place herringbone planetary set (five solids).

    Args:
        outer_radius: outside radius of the ring gear (mm).
        height: axial height of every gear (mm).
        clearance: diametral backlash between meshing teeth (mm).
    """
    rim = max(2.0 * WALL_MIN, outer_radius * 0.16)
    module = (outer_radius - rim) / (TEETH_RING / 2 + DEDENDUM)
    if module * TEETH_SUN / 2 < 2.0 * WALL_MIN:
        raise ValueError("outer_radius is too small for this tooth count")

    r_pitch_ring = module * TEETH_RING / 2
    r_pitch_sun = module * TEETH_SUN / 2
    r_pitch_planet = module * TEETH_PLANET / 2
    planet_orbit = r_pitch_sun + r_pitch_planet

    # Tangential tooth travel from face to mid plane.  The flank angle is
    # atan(2 * s / height), so this is a constant, support-free 26.6 degrees.
    travel = FLANK_RATIO * height
    flank_deg = math.degrees(math.atan(2.0 * travel / height))
    if flank_deg > OVERHANG_MAX_DEG:
        raise ValueError("helix is too steep to print without support")

    ring = Cylinder(outer_radius, height, align=_BED_ALIGN) - _herringbone(
        _toothed_face(TEETH_RING, module, clearance, internal=True),
        height,
        math.degrees(travel / r_pitch_ring),
    )

    sun = _herringbone(
        _toothed_face(TEETH_SUN, module, clearance, internal=False),
        height,
        -math.degrees(travel / r_pitch_sun),  # opposite hand to the planets
    )
    sun -= Cylinder(r_pitch_sun * 0.3, height + 2.0, align=_BED_ALIGN).moved(
        Pos(0, 0, -1.0)
    )

    planets: list[Part] = []
    for index in range(PLANET_COUNT):
        # Half a sun pitch off the sun's tooth grid keeps a sun gap facing
        # every planet; the same offset puts the planet's outer teeth into
        # the ring's spaces.
        angle = 360.0 / PLANET_COUNT * index + 180.0 / TEETH_SUN
        planet = _herringbone(
            _toothed_face(TEETH_PLANET, module, clearance, internal=False),
            height,
            math.degrees(travel / r_pitch_planet),
            spin=angle + 180.0,
        )
        planet -= Cylinder(
            r_pitch_planet * 0.2, height + 2.0, align=_BED_ALIGN
        ).moved(Pos(0, 0, -1.0))
        radians = math.radians(angle)
        planets.append(
            planet.moved(
                Pos(
                    planet_orbit * math.cos(radians),
                    planet_orbit * math.sin(radians),
                    0,
                )
            )
        )

    return Compound(children=[ring, sun, *planets], label="herringbone_planetary")


__all__ = ["build_planetary_gearset"]
