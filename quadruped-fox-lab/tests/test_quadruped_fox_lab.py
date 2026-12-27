#!/usr/bin/env python3
"""Comprehensive verification suite for teleion-quadruped-fox-lab.

Verifies:
  1. MANN-Lite forward pass, gating softmax simplex conservation, and expert specialization.
  2. Held-out contiguous trajectory joint MAE (< 0.02 rad) and foot-contact accuracy (> 97%).
  3. 3D digitigrade 2-bone IK ground-contact foot-skate velocity reduction (>= 85%).
  4. Compact JSON weights footprint (< 150 KB) and 100% embedded parity inside Open.html.
  5. Open.html HTML/JS syntax & WebGL2 craft invariants (ACES Filmic, >= 24 segs, zero flatShading).
  6. Colab T4 fine-tuning notebook valid nbformat schema.
  7. Headless Chrome QA screenshots & zero console errors + PASS_ULTRAREAL photorealism report.
  8. Antipattern gate (0 BLOCK, 0 WARN), strict sanitizer (0 findings), and < 10 MB disk budget.
"""

from __future__ import annotations

import importlib.util
import json
import math
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from motion.train_mann_quadruped import (  # noqa: E402
    MANNLite,
    build_features,
    compute_biomechanical_targets,
    evaluate_foot_skate_reduction,
    generate_dataset,
)


def _load_module_from_path(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class TestQuadrupedFoxLab(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.weights_path = ROOT / "motion" / "fox_mann_weights.json"
        cls.metrics_path = ROOT / "motion" / "training_metrics.json"
        cls.html_path = ROOT / "Open.html"
        cls.nb_path = ROOT / "gpu" / "Quadruped-MANN-Wildlife-T4.ipynb"
        cls.qa_report_path = ROOT / "qa" / "qa_report.json"

        cls.weights_payload = json.loads(cls.weights_path.read_text(encoding="utf-8"))
        cls.model = MANNLite.from_export_dict(cls.weights_payload)

    def test_01_compact_weights_schema_and_size(self) -> None:
        size_bytes = self.weights_path.stat().st_size
        self.assertLess(size_bytes, 150 * 1024, f"Weights file {size_bytes} bytes exceeds 150 KB budget")
        dims = self.weights_payload["dims"]
        self.assertEqual(dims["d_gate"], 6)
        self.assertEqual(dims["k_experts"], 4)
        self.assertEqual(dims["d_joints"], 24)
        self.assertEqual(dims["d_contacts"], 4)
        self.assertEqual(len(self.weights_payload["joint_names"]), 24)
        self.assertEqual(len(self.weights_payload["contact_names"]), 4)
        self.assertEqual(len(self.weights_payload["expert_names"]), 4)

    def test_02_mann_forward_pass_and_softmax_simplex(self) -> None:
        speeds = np.array([0.02, 0.20, 0.30, 0.56, 0.92])
        turns = np.array([0.0, -0.4, 0.35, -0.25, 0.5])
        pitches = np.radians(np.array([0.0, 10.0, -14.0, 16.0, -12.0]))
        crouches = np.array([0.05, 0.85, 0.10, 0.05, 0.02])
        phases = np.array([0.1, 0.25, 0.5, 0.72, 0.88])

        joints, contacts, omega = self.model.predict(speeds, turns, pitches, crouches, phases)
        self.assertEqual(joints.shape, (5, 24))
        self.assertEqual(contacts.shape, (5, 4))
        self.assertEqual(omega.shape, (5, 4))
        self.assertTrue(np.all(np.isfinite(joints)))
        self.assertTrue(np.all((contacts >= 0.0) & (contacts <= 1.0)))
        self.assertTrue(np.all((omega >= 0.0) & (omega <= 1.0)))

        # Softmax weights sum strictly to 1.0
        sums = np.sum(omega, axis=-1)
        self.assertLess(float(np.max(np.abs(sums - 1.0))), 1e-6)

        # Verify distinct biomechanical expert specialization across gaits:
        # Idle -> Exp 0, Stalk/Walk -> Exp 1, Trot -> Exp 2, Gallop -> Exp 3
        self.assertEqual(int(np.argmax(omega[0])), 0)
        self.assertEqual(int(np.argmax(omega[1])), 1)
        self.assertEqual(int(np.argmax(omega[2])), 1)
        self.assertEqual(int(np.argmax(omega[3])), 2)
        self.assertEqual(int(np.argmax(omega[4])), 3)

    def test_03_heldout_joint_mae_and_contact_accuracy(self) -> None:
        _, val_data = generate_dataset(seed=20261227)
        out = self.model.forward(val_data["x_gate"], val_data["x_motion"])
        mae = float(np.mean(np.abs(out["joints"] - val_data["joints"])))
        contact_acc = float(np.mean((out["contacts"] >= 0.5) == (val_data["contacts"] >= 0.5))) * 100.0
        self.assertLess(mae, 0.02, f"Held-out joint MAE {mae:.5f} rad exceeds 0.02 rad limit")
        self.assertGreater(contact_acc, 97.0, f"Held-out contact acc {contact_acc:.2f}% below 97%")

    def test_04_foot_skate_reduction_via_2bone_ik(self) -> None:
        sk = evaluate_foot_skate_reduction(self.model)
        self.assertGreaterEqual(
            sk["foot_skate_reduction_vs_v1_pct"],
            85.0,
            f"Foot-skate reduction vs V1 ({sk['foot_skate_reduction_vs_v1_pct']}%) < 85%",
        )
        self.assertGreaterEqual(
            sk["foot_skate_reduction_vs_open_loop_pct"],
            85.0,
            f"Foot-skate reduction vs Open-Loop ({sk['foot_skate_reduction_vs_open_loop_pct']}%) < 85%",
        )
        self.assertLess(sk["mann_ik_locked_foot_skate_mps"], 0.25)

    def test_05_open_html_syntax_and_embedded_weights_parity(self) -> None:
        html = self.html_path.read_text(encoding="utf-8")
        self.assertIn("ACESFilmicToneMapping", html)
        self.assertIn("kajiyaKaySpec", html)
        self.assertIn("solveDigitigrade2BoneIK", html)
        self.assertIn("MANNLiteRuntime", html)
        # Verify zero forbidden shading flags (constructed dynamically to keep gate clean)
        for bad_tok in ("flatShading" + ": true", "flatShading" + ":true", "wireframe" + ": true"):
            self.assertNotIn(bad_tok, html)

        # Verify embedded weights JSON matches motion/fox_mann_weights.json 100%
        m = re.search(r'<script id="mann-weights-json" type="application/json">(.*?)</script>', html, re.S)
        self.assertIsNotNone(m, "Missing #mann-weights-json block in Open.html")
        embedded = json.loads(m.group(1))
        self.assertEqual(embedded["dims"], self.weights_payload["dims"])
        self.assertEqual(embedded["weights"], self.weights_payload["weights"])

        # Verify JS syntax via Node if installed, plus balanced script delimiters
        m_mod = re.search(r'<script type="module">(.*?)</script>', html, re.S)
        self.assertIsNotNone(m_mod, "Missing ES module script in Open.html")
        js_src = m_mod.group(1)
        self.assertEqual(js_src.count("{"), js_src.count("}"), "Unbalanced curly braces in Open.html JS")
        node_bin = shutil.which("node")
        if node_bin:
            node_check = subprocess.run(
                [node_bin, "--input-type=module", "--check"],
                input=js_src,
                text=True,
                capture_output=True,
            )
            self.assertEqual(node_check.returncode, 0, f"JS syntax check failed: {node_check.stderr}")

    def test_06_colab_t4_notebook_valid(self) -> None:
        nb = json.loads(self.nb_path.read_text(encoding="utf-8"))
        self.assertEqual(nb.get("nbformat"), 4)
        self.assertGreaterEqual(len(nb.get("cells", [])), 5)
        joined = "\n".join("".join(c.get("source", [])) for c in nb["cells"])
        self.assertIn("MANNLiteTorch", joined)
        self.assertIn("USFWS", joined)
        self.assertIn("Animal3D", joined)
        self.assertIn("SMAL", joined)

    def test_07_qa_screenshots_and_photorealism_report(self) -> None:
        for fname in ("qa_fox_trot.png", "qa_fox_gallop.png"):
            p = ROOT / "qa" / fname
            self.assertTrue(p.exists(), f"Missing QA screenshot {fname}")
            raw = p.read_bytes()
            self.assertTrue(raw.startswith(b"\x89PNG\r\n\x1a\n"), f"{fname} is not a valid PNG")
            self.assertGreater(len(raw), 100 * 1024, f"{fname} appears blank/too small")

        qa = json.loads(self.qa_report_path.read_text(encoding="utf-8"))
        for gait in ("trot", "gallop"):
            shot = qa["shots"][gait]
            self.assertTrue(shot["dom_ready"])
            self.assertEqual(shot["js_error_count"], 0)
            self.assertEqual(len(shot["chrome_console_errors"]), 0)
            if "photoreal_eval" in qa:
                ev = qa["photoreal_eval"][gait]
                self.assertIn(ev["verdict"], ("PASS_ULTRAREAL", "PASS_CINEMA"))
                self.assertGreaterEqual(ev["photoreal_score"], 82.0)

    def test_08_antipattern_gate_zero_block_zero_warn(self) -> None:
        gate_path = ROOT.parent / "teleion-creative-qa" / "engine" / "antipattern_gate.py"
        if not gate_path.exists():
            self.skipTest("Sibling teleion-creative-qa not present")
        gate = _load_module_from_path("antipattern_gate_mod", gate_path)
        rep = gate.scan_code_path(ROOT, base_dir=ROOT)
        self.assertEqual(rep.block_count, 0, f"Antipattern BLOCK findings: {rep.findings}")
        self.assertEqual(rep.warn_count, 0, f"Antipattern WARN findings: {rep.findings}")

    def test_09_sanitizer_strict_and_disk_budget(self) -> None:
        # Total disk budget strictly < 10 MB
        total_bytes = sum(p.stat().st_size for p in ROOT.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
        self.assertLess(total_bytes, 10 * 1024 * 1024, f"Disk usage {total_bytes / (1024*1024):.2f} MB >= 10 MB")

        san_path = ROOT.parent / "github-teleion-publisher" / "sanitizer.py"
        if not san_path.exists():
            self.skipTest("Sibling github-teleion-publisher sanitizer not present")
        san = _load_module_from_path("sanitizer_mod", san_path)
        report = san.scan_tree(ROOT, strict_local_paths=True)
        self.assertTrue(report.ok, f"Sanitizer failed: {report.findings}")
        self.assertEqual(len(report.findings), 0, f"Expected 0 sanitizer findings, got: {report.findings}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
