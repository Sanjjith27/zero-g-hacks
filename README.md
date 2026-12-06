# Zero-G Hacks — Code-CAD workspace

Parametric, print-in-place mechanisms generated with [`build123d`](https://build123d.readthedocs.io/)
for a Design-for-Additive-Manufacturing hackathon.

Everything is driven by one shared constants file, so a process change
(nozzle, layer height, fit allowance) propagates to every part.

## Setup

```powershell
py -3.13 -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install build123d
```

## Layout

```
src/
  dfam_config.py            DfAM constants for a 0.4 mm FDM nozzle
  test_pipeline.py          tolerance-test block (STEP + STL + bbox/volume check)
  test_mechanisms.py        builds, validates and exports every mechanism
  mechanisms/
    pip_hinge.py            captive barrel hinge, 45 degree internal cones
    snap_fit.py             cantilever snap hook + receiving slot
    compliant_flexure.py    monolithic bistable switch (0.8 mm flexures)
    herringbone_gear.py     double-helical planetary gearset
exports/
  test_part.step/.stl
  benchmarks/<mechanism>.step/.stl
tools/
  export_viewer_models.py      multi-part STLs + viewer manifest.json
viewer/                          dark-mode 3D DfAM inspector (React + three.js)
```

## Run

```powershell
.venv\Scripts\python.exe src\test_pipeline.py
.venv\Scripts\python.exe src\test_mechanisms.py
```

Both scripts assert that every solid has a valid B-Rep and fits inside
`MAX_BUILD_VOL`, then write STEP and STL into `exports/`.

## DfAM Inspector

`viewer/` is a dark-mode 3D inspector for the exported meshes (React + Vite +
Tailwind + three.js). It reads `viewer/public/models/manifest.json`, which lists
each part's STL, colour and explosion vector.

```powershell
cd viewer
npm install
npm run dev       # http://localhost:5173
npm run build     # static output in viewer/dist
npm run preview   # serve the build on http://localhost:4173
```

The panel controls an exploded-view slider (0–100%), a live clipping-plane
cross-section on X/Y/Z, and a 45° overhang check: orange faces need support,
cyan faces are downward but printable, and slate faces are self-supporting.
The specs card reports the bounding box, clearances, material usage and a
rough print estimate. Regenerate the STLs and manifest after changing geometry:

```powershell
.venv\Scripts\python.exe tools\export_viewer_models.py
```

## Design rules encoded

| Constant | Value | Used for |
|---|---|---|
| `NOZZLE_DIAMETER` | 0.4 mm | extrusion width baseline |
| `LAYER_HEIGHT` | 0.20 mm | layer count / bridge heights |
| `CLEARANCE_TIGHT` | 0.20 mm | press and snap fits |
| `CLEARANCE_MOVING` | 0.25 mm | hinges, sliding joints, gear backlash |
| `WALL_MIN` | 1.6 mm | minimum printable wall |
| `CHAMFER_BASE` | 0.8 mm | bed-side chamfer against elephant's foot |
| `OVERHANG_MAX_DEG` | 45° | support-free limit |
| `MAX_BUILD_VOL` | 200 × 200 × 200 mm | envelope check |

## Mechanism notes

* **Hinge** — the barrel axis sits one radius above the bed, so the largest
  cylinder is tangent to `Plane.XY`; nothing overhangs. Both pin ends flare
  into 45° cones that are wider than the bushing bore, so the halves stay
  captive while rotating freely.
* **Snap fit** — the cantilever prints upright (no support). A 45° lead-in
  ramp deflects the beam into the slot's clearance pocket; the flat face
  underneath then rests on the receiver lip. The beam root is filleted.
* **Flexure** — four pre-curved 0.8 mm beams join a rigid frame to a central
  paddle. All four bow the same way, so the paddle snaps between two rotary
  states with no assembly.
* **Herringbone** — every gear is a V-shaped loft: the tooth angle peaks at
  mid height and returns to zero at both faces, which traps the sun and
  planets axially. Meshing uses the same *tangential* tooth travel at each
  pitch circle (`s = r_pitch · θ`), not a common twist angle, and the sun
  twists opposite to the ring and planets because external meshes need
  opposite hands.
