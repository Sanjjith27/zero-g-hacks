# GRAV-LOCK — gravity-cam desk hanger

A 100 % 3D-printed, hardware-free headphone / controller hanger for a desk edge.
Four printed solids, no screws, no glue, no inserts.

Theme: **Defying Gravity** — the load does the clamping. Weight hanging on the
cantilever arm is reacted by an eccentric cam that pinches a 25 mm desk edge.

```
.venv\Scripts\python.exe submission\model.py
```

The script builds all four parts, validates them, measures every printed
interface, exports the assembly and refreshes `viewer/public/models/`.

## The mechanism

1. **Cantilever frame** — a C-clamp with a 32 × 32 mm throat, 3.2 mm walls and
   a 0.8 mm living hinge at the top of the front face. The arm (24 mm wide,
   3.2 mm thick) carries the dock at its tip; a raised boss on the lower jaw
   holds the cam pocket and an 8.0 mm trunnion pin.
2. **Gravity cam lever** — rides on the trunnion with a 0.25 mm radial gap.
   An R3.8 eccentric nose bears on the desk's lower front corner; the long
   tail sits 0.25 mm under the arm's pad. Arm load → cam rotates → nose lifts
   the desk into the upper jaw. Self-energising: more weight, more clamp.
3. **Ratchet wedge** — slides in a 0.25 mm channel between the lower-jaw rails.
   Its 45° ramp and a 1.4 mm locking finger stop 0.25 mm under the cam tail,
   so the cam cannot unwind. The wedge's 0.8 mm spring tongue carries two
   0.8 mm teeth that drop into the frame's ratchet notches with 0.25 mm play;
   the thumb tab releases it. No screws, no tools.
4. **Suspended dock** — a curved cradle that slides onto a 45° dovetail
   (13 mm at the top, 3 mm at the bottom) cut through the arm tip. Gravity pulls
   the taper tighter; a 10 mm wide, 2.4 mm thick snap clip hooks over the tip
   with 0.20 mm clearance and keeps it from sliding out.

## Measured fits

The build script asserts these, so they cannot silently drift:

| Interface                | Target | Measured |
| ------------------------ | ------ | -------- |
| cam bore / trunnion      | 0.25   | 0.250 mm |
| wedge / lower-jaw rails  | 0.25   | 0.250 mm |
| cam tail / wedge lock    | 0.25   | 0.250 mm |
| dock dovetail / slot     | 0.20   | 0.200 mm |
| cam nose / desk corner   | touch  | 0.020 mm |

A 25 mm desk sample is also dropped into the throat: it touches the upper
jaw's pad, clears the lower jaw by 7 mm, and no printed part intersects it.

## Parts as printed (flat on `Plane.XY`)

| Part                | Footprint (mm) | Height | Volume      |
| ------------------- | -------------- | ------ | ----------- |
| `grav-lock-frame`   | 90.0 × 40.4    | 24.0   | 17 431 mm³  |
| `grav-lock-cam`     | 15.8 × 30.4    | 17.5   | 3 792 mm³   |
| `grav-lock-wedge`   | 16.0 × 8.3     | 17.5   | 739 mm³     |
| `grav-lock-dock`    | 32.8 × 18.5    | 24.0   | 3 486 mm³   |
| **assembly**        | 115.0 × 24.0   | 41.8   | 25 449 mm³  |

Every part gets a 0.8 mm bevel on its bed-contact outline. Edges that belong
to a 0.8 mm flexure (living hinge, ratchet tongue, snap clip) are skipped —
OCC refuses a bevel thicker than the feature, and the script reports what it
could apply instead of failing.

## Print settings

- Nozzle 0.40 mm, layer 0.20 mm, 15 % gyroid, 3 walls.
- PETG recommended for the flexures; PLA works but the living hinge and the
  ratchet tongue will fatigue faster.
- Prints in place, no supports. Lay the parts exactly as exported (Z up); the
  0.8 mm base bevel is the first layer. A 5 mm brim helps the wedge, which
  stands on a 16 × 8.3 mm face.

## Outputs

- `submission/exports/grav_lock_assembly.step` — 4-solid assembly (round-trips
  back as 4 valid solids).
- `submission/exports/grav_lock_assembly.stl` — 0.05 mm / 0.4 rad mesh.
- `viewer/public/models/grav-lock-{frame,cam,wedge,dock}.stl` — one posed mesh
  per part plus explode vectors and dimensions in `viewer/public/models/manifest.json`.
