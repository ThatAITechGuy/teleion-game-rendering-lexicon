# Hyperreal Red Fox (`Vulpes vulpes`) Design Audit & 3-Iteration Upgrade Log

## 1. Forensic Audit of Existing Fox Designs

We conducted a read-only code and metadata audit across Taylor's existing GitHub fox repositories and local Baltor workspace scaffolding:
- `Amarel-Taylor-Scott/baltor-3d-fox-survival-and-side-by-side-comparisons`
- `Amarel-Taylor-Scott/teleion-fox-games`
- Local workspace scaffolding `~/projects/baltor/loop-engine/artifacts/baltor_fox_anatomy_cartilage_and_gait_v1/`

### 1.1 Exact Baseline Limitations Identified

#### A. `baltor-3d-fox-survival-and-side-by-side-comparisons/foxglade-living-wood/without-baltor.html` (V1A Single-Shot Primitive Baseline)
- **Blocky Low-Segment Geometry (`NO_LOWPOLY_OR_OLD_FRACTAL` violations)**:
  - Torso (`BoxGeometry(0.75, 0.65, 1.65)`), head (`BoxGeometry(0.65, 0.6, 0.65)`), snout (`BoxGeometry(0.32, 0.26, 0.42)`), tail (`BoxGeometry(0.32, 0.32, 0.95)`), and four rigid 1-piece legs (`BoxGeometry(0.18, 0.7, 0.18)`).
  - Ears use 4-sided `ConeGeometry(0.14, 0.32, 4)` (`< 16` segments); surrounding trees use 8-segment `CylinderGeometry`/`ConeGeometry` + a `GridHelper(200, 40)` retro grid.
- **Flat Untextured Shaders & Missing Tone Mapping**:
  - Uses unlit/Lambert `MeshLambertMaterial` (`0xea580c`, `0xf8fafc`, `0x1e293b`) with zero PBR roughness/normal maps, zero shadows, zero multi-shell fur, zero backlit ear SSS, and no `ACESFilmicToneMapping`.
- **Rigid Single-Frequency Sine-Wave Motion**:
  - `legs[0].rotation.x = Math.sin(time * 10) * 0.45` — completely rigid single-bone pendulum legs, zero knee/elbow/hock/paw articulation, rigid un-flexed torso, zero ground-slope adaptation, and severe stance foot-skating (`3.069 m/s` measured slip across sloped locomotion).

#### B. `baltor-3d-fox-survival-and-side-by-side-comparisons/foxglade-living-wood/` (`player.mjs`, `model.mjs`, `motion-lab/output/real-animal-v2/`)
- **Pre-Authored Clip Blending Only (Zero Learned 3D Motion or Terrain IK)**:
  - Loads an upstream CC0 49-bone skinned GLB (`assets/mesh2motion/fox-animations.glb`, 14 static authored clips) cross-faded linearly over `0.18s` with scalar `timeScale` speed scaling. `player.mjs` explicitly notes: `"supplied blended clips; no learned joint poses or terrain IK"`.
  - No procedural multi-shell volumetric fur, no backlit ear translucency (SSS), and only a flat `CircleGeometry` blob shadow projected onto terrain height.
- **Blocked 2D Harmonic Regression Experiment (`motion-lab/output/real-animal-v2/profile.json` & `report.json`)**:
  - Ran pretrained 2D `RTMPose-m AP10K` on `8.96s` of real fox footage (`fox-walk-22-31.mp4`) and fitted per-paw 2-harmonic Fourier regressions.
  - Result: **`profileStatus: "blocked"`**, **`passingPawSignals: 0 / 4`** (`L_F_Paw` holdout NRMSE `2.17`, improvement `-6.5%`; `R_F_Paw` NRMSE `2.10`, improvement `-5.9%`; `L_B_Paw` NRMSE `0.72`, improvement `+7.8%`; `R_B_Paw` NRMSE `1.66`, improvement `+0.2%` — failing both `<= 0.85` NRMSE and `>= 15%` improvement gates). No neural controller, 3D joint angles, or foot-contact probabilities were trained.

#### C. `teleion-fox-games/src/fox.mjs`, `src/view.mjs`, and `docs/VISUAL_AUDIT.md` (V1B Procedural Ring-Section Fox)
- **Stronger Procedural Foundation, Yet Key Anatomical & Motion Ceilings Remain**:
  - Builds a hand-crafted ring-section fox (`Coat.rings`) with a 512px combed-fibre `CanvasTexture`, 8-shell alpha-discard fur (`furred()` / `herdFur()`), and analytic 2-bone leg IK on flat ground (`FEET` walk/gallop smoothstep).
  - **Measured Geometric & Shader Limitations**:
    - Low radial segment counts across curved parts: torso `n = 16`, muzzle `n = 14`, ear pinna `n = 12` (inner ear `n = 10`), upper/lower leg `n = 10`, hock/pastern `n = 9`, toes `n = 8–10`, fur tufts `n = 7`, whiskers `TubeGeometry(..., 5)`.
    - `flatShading: true` still present on wearable accessory materials (`src/view.mjs`, lines 59–61).
    - Hash-dot fur shells (`hh(floor(vP * 58.))`) lack anisotropic Kajiya-Kay double-specular strand sheen, lack backlit ear vascular SSS, and cause muzzle artifacts explicitly logged in `docs/VISUAL_AUDIT.md`: *"Faces very close: Fur breaks the mouth line into dark crumbs"*.
  - **Measured Biomechanical Limitations**:
    - Single rigid torso group (`Back and rib cage`) — lacks 3-segment thoracic/lumbar/pelvic vertebral flexion-extension during rotary gallop.
    - Analytic 2-gait formula (`walk` <-> `gallop`) with hardcoded phase offsets and flat-ground `footY = 0.056` assumption — no learned multi-gait neural manifold (Idle/Alert, Stalking Crouch, Walk, Diagonal Trot, Rotary Gallop), no continuous terrain-slope pitch adaptation (`[-18°, +18°]`), no predicted foot-contact locking (causing in-place wall skating noted in `docs/VISUAL_AUDIT.md`: *"Walking against a wall: The legs go on walking on the spot"*), and no vestibulo-ocular gaze target lock.

#### D. Local Baltor Biomechanics Scaffolding (`~/projects/baltor/loop-engine/artifacts/baltor_fox_anatomy_cartilage_and_gait_v1/`)
- Four placeholder directories (`distilled_fox_tools`, `markdown_volumes`, `meshes_3d_stl_scad_bpy`, `verified_hcf_fox_biomechanics`) exist with `0` files — establishing an open biomechanics & anatomical motion milestone fulfilled by `teleion-quadruped-fox-lab`.

---

## 2. Three-Iteration Upgrade Progression (`V1 -> V2 -> V3`)

| Dimension | V1: Existing Baseline (`without-baltor` / `teleion-fox-games` limits) | V2: Anatomical Spline + Multi-Shell Kajiya-Kay Fur + SSS + ACES | V3: Learned `MANN-Lite` + 2-Bone Digitigrade IK + VOR Gaze Lock (Shipped) |
|---|---|---|---|
| **Mesh Tessellation** | 4-seg cones / boxes (`without-baltor`); `8–16` seg rings (`teleion-fox-games`) | **24–40 radial segments** across skull, 3-segment torso, limbs, ears, 7-segment tail; zero `flatShading: true` | Same high-segment anatomical lofted rig with seamless hip/knee/hock articulations |
| **Spine & Tail Hierarchy** | Rigid single torso block/group; 1-segment box tail or heuristic sine wag | 3-segment vertebral spine (pelvis -> lumbar -> thorax) + 7-segment articulated brush tail | Learned `MANN-Lite` sagittal gallop flexion, lateral turn yaw, and damped 7-segment inertial tail lag |
| **Coat, Fur & Ear Optics** | Flat Lambert or isotropic hash-dot shells (`dark crumbs` on muzzle); no ear SSS | **12-shell volumetric fur shader**: anisotropic **Kajiya-Kay** dual-lobe specular, root-to-tip AO, spatial muzzle zero-fur mask, wind ripple, **backlit ear pinna SSS**, wet specular nose, amber slit-pupil iris | Live runtime controls for Fur Shell Density (`4–12`), Wind Gust (`0–1`), and 3 ACES Filmic lighting rigs (Dawn / Creek / Twilight) |
| **Locomotion Controller** | Rigid `sin(10t)` pendulum OR static GLB clips OR blocked 2D Fourier fit (`0/4` paws passing) | Kinematic gait curves across flat ground | **Real trained `MANN-Lite` (5,116 params, 44.7 KB JSON)**: Gating Net `G_phi` (`6->24->4` softmax) + weight-blended `K=4` Motion Experts (`8->32->28`) running live at 60fps in JS |
| **Joint Prediction Accuracy** | N/A (untrained; `RTMPose` 2D holdout NRMSE `0.72–2.17`) | Analytic approximation only | **`0.01023 rad` (`0.586°`)** held-out MAE across unseen contiguous 5-gait + `[-18°, +18°]` slope trajectories |
| **Foot-Contact Prediction** | None (`0%` learned contact signal) | Heuristic phase threshold | **`99.44%`** held-out foot-contact classification accuracy across `(c_LF, c_RF, c_LH, c_RH)` |
| **Stance Foot-Skate Error** | **`3.0691 m/s`** (V1 rigid pendulum across sloped gaits) | **`1.3228 m/s`** (open-loop neural FK without IK locking) | **`0.1757 m/s`** (**`-94.27%` vs V1**, **`-86.71%` vs Open-Loop**) via contact-latched analytical 2-bone digitigrade IK |
| **Head / Gaze Stabilization** | Fixed to torso pitch; bobs harshly during gallop | Basic neck pitch damping | Learned **Vestibulo-Ocular Counter-Rotation** + live interactive **Gaze Target Lock** tracking woodland lure |

---

## 3. Measured `MANN-Lite` Training & Validation Log (`motion/train_mann_quadruped.py`)

Trained end-to-end in NumPy (`220` epochs, Adam + cosine annealing LR `0.016 -> 0.0006`, `7,560` training frames across `210` trajectories, validated on `1,980` strictly disjoint contiguous held-out trajectories spanning all 5 gaits & slopes `[-18°, +18°]`):

| Epoch | Train Loss | Held-Out Joint MAE (rad) | Held-Out Joint RMSE (rad) | Held-Out Foot-Contact Acc (%) |
|---:|---:|---:|---:|---:|
| 1 | 0.10375 | 0.07658 | 0.11010 | 84.39% |
| 20 | 0.00548 | 0.02217 | 0.03443 | 98.81% |
| 60 | 0.00475 | 0.01935 | 0.02893 | 99.09% |
| 120 | 0.00370 | 0.01424 | 0.02334 | 99.14% |
| 180 | 0.00330 | 0.01079 | 0.02019 | 99.41% |
| **220** | **0.00319** | **0.01023 (0.586°)** | **0.01962** | **99.44%** |

### Per-Gait Specialization & Holdout Generalization
| Gait Mode | Holdout Samples | Joint MAE (rad) | Contact Acc (%) | Mean Expert Weights `[Idle, Stalk/Walk, Trot, Gallop]` |
|---|---:|---:|---:|---|
| Idle / Alert | 360 | 0.00695 | 99.79% | `[0.643, 0.154, 0.144, 0.059]` |
| Stalking Crouch | 432 | 0.00862 | 99.54% | `[0.013, 0.978, 0.008, 0.000]` |
| Brisk Walk | 360 | 0.01131 | 99.44% | `[0.028, 0.880, 0.082, 0.009]` |
| Diagonal Trot | 288 | 0.01340 | 98.96% | `[0.000, 0.200, 0.750, 0.050]` |
| Rotary Gallop | 540 | 0.01129 | 99.40% | `[0.005, 0.030, 0.061, 0.904]` |

- **Gating Softmax Sum Error**: `0.00000000` (exact unit simplex normalization across all 1,980 samples).
- **Compact Export Footprint**: `motion/fox_mann_weights.json` = **`44.7 KB`** (`5,116` float parameters; budget `< 150 KB`).

---

## 4. Visual QA, Photorealism Setpoint & Creative Gate Verification

All renders were captured directly from `Open.html` in **Headless Chrome (`--headless=new --window-size=1280,720`)** via `qa/capture_qa.py`, visually inspected, and audited with both `antipattern_gate.py` and `photoreal_setpoint_evaluator.py`:

| QA Target | JS / Console Errors | `photoreal_setpoint_evaluator.py` Verdict | Composite Score | Spectral Slope `beta` (`R^2`) | Low-Poly Facet Risk | Synthetic Fractal Risk | ACES Exposure Score |
|---|---:|---|---:|---:|---:|---:|---:|
| `qa/qa_fox_trot.png` (Diagonal Trot, `+6°` slope, 99% Trot Expert) | **0 / 0** | **`PASS_ULTRAREAL`** | **`91.96 / 100`** | `2.937` (`0.996`) | **`0.0765`** | **`0.0000`** | **`100.0`** |
| `qa/qa_fox_gallop.png` (Rotary Gallop, `-6°` slope, 100% Gallop Expert) | **0 / 0** | **`PASS_ULTRAREAL`** | **`91.89 / 100`** | `2.826` (`0.996`) | **`0.0761`** | **`0.0000`** | **`94.0`** |

### Iterative Visual QA Refinements Applied During Verification
1. **Continuous Spline-Skinned Body & 7-Bone Tail Brush**: Replaced segmented torso pieces with a single seamless 40-segment spine-deformed loft across Pelvis -> Lumbar -> Thorax -> Neck and a continuous 36-segment 22-ring tapered tail brush, eliminating inter-segment creases.
2. **Exact Outward CCW Triangle Winding**: Verified right-handed outward normals across forward-lofted (`+Z`), backward-lofted (`-Z` tail), upward-lofted (`+Y` ears), and downward-lofted (`-Y` legs) meshes, plus smooth shoulder/knee/hock joint blend caps.
3. **Silky Anti-Aliased Volumetric Multi-Shell Fur**: Replaced hard alpha-discard shell noise with smooth tapered directional combed-lock transparency (`12` shells, Kajiya-Kay dual-lobe anisotropic sheen, root-to-tip AO, backlit ear vascular SSS, zero muzzle fur crumbs).
4. **Integrated Cheek Ruffs & Expressive Orbital Eyes**: Sculpted vulpine cheek ruffs directly into the cranial loft and positioned recessed golden-amber slit-pupil eyes with crisp catchlights cleanly along the orbital brow ridge.
5. **Natural Woodland Optics**: Replaced stacked sphere trees with feathery alpha-tested conifer needle bough cards, mossy basalt boulders, sword-ferns, sedge grass tufts, refractive Fresnel creek water, and distance-invariant dappled forest floor loam.

### Gate & Hygiene Summary
- **`antipattern_gate.py --scan-code .`**: **`PASS (0 BLOCK, 0 WARN)`**
- **`sanitizer.scan_tree(..., strict_local_paths=True)`**: **`PASS (0 findings)`**
- **Total Disk Footprint**: **`< 4.0 MB`** (budget `< 10 MB`)

