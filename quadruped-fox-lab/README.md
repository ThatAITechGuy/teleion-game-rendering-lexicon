# Teleion Quadruped Fox Lab (`Vulpes vulpes`)

Hyperreal anatomical Red Fox WebGL2 studio powered by a real trained **Mode-Adaptive Neural Network (`MANN-Lite`)**, analytical **2-Bone Digitigrade Ground-Contact IK**, **Vestibulo-Ocular Gaze Stabilization**, and **12-Shell Anisotropic Kajiya-Kay Volumetric Fur + Backlit Ear SSS**.

## Quick Start

1. **Launch Interactive Studio**:
   ```bash
   python3 -m http.server 8765
   # Open http://127.0.0.1:8765/Open.html in any WebGL2 browser
   ```
   *(Works completely offline with vendored Three.js ES modules and embedded trained weights.)*

2. **Re-train `MANN-Lite` in NumPy (`~20s`)**:
   ```bash
   python3 motion/train_mann_quadruped.py
   ```

3. **Run Unit & Integration Verification Suite**:
   ```bash
   PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
   ```

4. **Capture Headless Chrome Visual QA**:
   ```bash
   PYTHONDONTWRITEBYTECODE=1 python3 qa/capture_qa.py
   ```

## Architecture & Measured Performance

| Component | Details | Verified Metric |
|---|---|---|
| **Gating Network (`G_phi`)** | `6 -> 24 (tanh) -> 4 (softmax)` over Idle/Alert, Stalking Walk, Diagonal Trot, Rotary Gallop | Softmax simplex error `0.00000000` |
| **Motion Experts (`E_1..E_4`)** | Weight-blended `8 -> 32 (ELU) -> 28` (`24-DOF` joint angles + `4` foot-contact probs) | `5,116` params (`44.7 KB` JSON) |
| **Held-Out Generalization** | Strictly disjoint contiguous trajectories across 5 gaits & slopes `[-18°, +18°]` | **`0.01023 rad` (`0.586°`) MAE**, **`99.44%`** contact accuracy |
| **Digitigrade 2-Bone IK Lock** | Contact-latched world terrain pinning across sloped gaits | **`-94.27%`** foot-skate vs V1 (`3.069 -> 0.176 m/s`), **`-86.71%`** vs open-loop |
| **WebGL2 Visual Studio** | Continuous spline-skinned 40-seg anatomy, 12-shell Kajiya-Kay fur, ear SSS, ACES Filmic | **`PASS_ULTRAREAL`** (`91.96/100` Trot, `91.89/100` Gallop), `0` console errors |
| **Colab T4 Wildlife Pipeline** | `gpu/Quadruped-MANN-Wildlife-T4.ipynb` (PyTorch parity for USFWS/NPS + MANN/Animal3D/SMAL) | Drop-in `< 150 KB` JSON weight export |
| **Quality & Hygiene Gates** | `antipattern_gate.py` + `sanitizer.py --strict-local-paths` | **`0 BLOCK, 0 WARN`**, **`PASS (0 findings)`** |

## Repository Structure

- `Open.html` — Self-contained interactive WebGL2 Fox Showroom with live 60fps `MANN-Lite` JS inference, 4-expert gating bars, foot-contact phase diagram, V1 vs V3 side-by-side comparison, and ACES Filmic forest creek scene.
- `docs/FOX_DESIGN_AUDIT_AND_ITERATION_LOG.md` — Forensic audit of existing GitHub fox repositories + 3-iteration upgrade log (`V1 -> V2 -> V3`).
- `motion/train_mann_quadruped.py` — End-to-end NumPy `MANN-Lite` trainer, 3D FK/IK foot-skate benchmark, and JSON exporter.
- `motion/fox_mann_weights.json` — Trained compact neural weights (`44.7 KB`).
- `motion/training_metrics.json` — Epoch convergence log, per-gait holdout breakdown, and foot-skate telemetry.
- `gpu/Quadruped-MANN-Wildlife-T4.ipynb` — Google Colab Tesla T4 PyTorch fine-tuning notebook for public-domain USFWS/NPS wildlife clips + open quadruped datasets.
- `qa/` — Headless Chrome verification script (`capture_qa.py`), rendered frames (`qa_fox_trot.png`, `qa_fox_gallop.png`), and structured audit report (`qa_report.json`).
- `tests/test_quadruped_fox_lab.py` — End-to-end unit, parity, syntax, visual QA, antipattern, and sanitizer test suite.
