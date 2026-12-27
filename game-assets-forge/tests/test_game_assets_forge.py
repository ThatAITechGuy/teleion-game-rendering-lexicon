#!/usr/bin/env python3
"""Comprehensive Pure-Stdlib Test Suite for Teleion Hyperreal 3D Game Assets Forge."""

from __future__ import annotations

import base64
import json
import math
import re
import struct
import tempfile
import unittest
from pathlib import Path

from engine.game_asset_exporter import (
    MIN_RADIAL_SEGMENTS,
    export_all_assets,
)

ROOT = Path(__file__).resolve().parent.parent


def _read_png_dimensions(png_path: Path) -> tuple[int, int]:
    raw = png_path.read_bytes()
    if not raw.startswith(b"\x89PNG\r\n\x1a\n"):
        raise AssertionError(f"{png_path.name} is not a valid PNG")
    w, h = struct.unpack(">II", raw[16:24])
    return w, h


class TestOpenCatalog(unittest.TestCase):
    def test_catalog_json_and_markdown_verified(self) -> None:
        cat_json = ROOT / "catalog" / "game_assets_and_clean_video_catalog.json"
        cat_md = ROOT / "catalog" / "ASSET_AND_VIDEO_CATALOG.md"
        self.assertTrue(cat_json.exists(), "Catalog JSON missing")
        self.assertTrue(cat_md.exists(), "Catalog Markdown missing")

        data = json.loads(cat_json.read_text(encoding="utf-8"))
        summary = data["summary"]
        self.assertGreaterEqual(summary["verified_http_200_count"], 25)
        self.assertEqual(summary["failed_count"], 0)

        required_cats = {
            "armor_and_tactical",
            "cars_and_vehicles",
            "aircraft_and_spacecraft",
            "clothed_people_3d",
            "architecture_and_props",
            "clean_public_domain_video_people",
            "clean_public_domain_video_vehicles",
        }
        self.assertTrue(required_cats.issubset(set(summary["counts_by_category"].keys())))

        for entry in data["entries"]:
            self.assertTrue(entry["verified"])
            self.assertEqual(entry["http_status"], 200)
            self.assertEqual(entry["content_safety"], "FAMILY_SAFE_G")
            self.assertTrue(entry["url"].startswith("https://"))


class TestShowroomAndVisualQA(unittest.TestCase):
    def test_showroom_html_and_offline_vendor(self) -> None:
        html_path = ROOT / "showroom" / "Open.html"
        self.assertTrue(html_path.exists())
        text = html_path.read_text(encoding="utf-8")

        self.assertIn("ACESFilmicToneMapping", text)
        self.assertIn("PMREMGenerator", text)
        self.assertIn("./vendor/three.module.js", text)
        self.assertIn("./vendor/OrbitControls.js", text)
        self.assertTrue((ROOT / "showroom" / "vendor" / "three.module.js").exists())
        self.assertTrue((ROOT / "showroom" / "vendor" / "three.module.min.js").exists())
        self.assertTrue((ROOT / "showroom" / "vendor" / "OrbitControls.js").exists())

        # Anti-lowpoly & zero-TTS guardrails
        self.assertNotRegex(text, r"\bflatShading\s*:\s*true\b")
        self.assertNotRegex(text, r"\bwireframe\s*:\s*true\b")
        self.assertNotIn("speechSynthesis.speak", text)

    def test_headless_chrome_qa_screenshots(self) -> None:
        report_path = ROOT / "qa" / "showroom_qa_report.json"
        self.assertTrue(report_path.exists(), "Showroom QA report missing")
        report = json.loads(report_path.read_text(encoding="utf-8"))
        self.assertEqual(report["captures_count"], 3)

        for fname in ("qa_tank.png", "qa_supercar.png", "qa_fighter_jet.png"):
            p = ROOT / "qa" / fname
            self.assertTrue(p.exists(), f"Missing screenshot {fname}")
            w, h = _read_png_dimensions(p)
            self.assertEqual((w, h), (1280, 720))
            self.assertGreater(p.stat().st_size, 50_000)


class TestCleanPublicDomainStereoProof(unittest.TestCase):
    def test_clean_stereo_proof_artifacts(self) -> None:
        jpg_path = ROOT / "outputs" / "clean_public_domain_stereo_proof.jpg"
        rep_path = ROOT / "outputs" / "clean_stereo_proof_report.json"
        self.assertTrue(jpg_path.exists())
        self.assertTrue(rep_path.exists())

        raw = jpg_path.read_bytes()
        self.assertTrue(raw.startswith(b"\xff\xd8"), "Invalid JPEG header")
        self.assertLessEqual(len(raw), int(1.2 * 1024 * 1024))

        rep = json.loads(rep_path.read_text(encoding="utf-8"))
        self.assertIn("FAMILY_SAFE_G", rep["source"]["content_safety"])
        self.assertIn("Public Domain", rep["source"]["license"])
        self.assertLessEqual(rep["downloaded_clip"]["size_mb"], 8.0)
        self.assertEqual(len(rep["looks_rendered"]), 4)
        self.assertGreater(rep["stereo_metrics"]["mean_lr_abs_diff_u8"], 1.0)


class TestGltf2AndEngineExport(unittest.TestCase):
    def _validate_gltf_file(self, gltf_path: Path) -> None:
        doc = json.loads(gltf_path.read_text(encoding="utf-8"))
        self.assertEqual(doc["asset"]["version"], "2.0")
        self.assertEqual(len(doc["buffers"]), 1)

        buf_entry = doc["buffers"][0]
        prefix = "data:application/octet-stream;base64,"
        self.assertTrue(buf_entry["uri"].startswith(prefix))
        raw = base64.b64decode(buf_entry["uri"][len(prefix) :])
        self.assertEqual(len(raw), buf_entry["byteLength"])
        self.assertEqual(len(raw) % 4, 0)

        bviews = doc["bufferViews"]
        accs = doc["accessors"]
        for bv in bviews:
            self.assertGreaterEqual(bv["byteOffset"], 0)
            self.assertLessEqual(bv["byteOffset"] + bv["byteLength"], len(raw))

        for mesh in doc["meshes"]:
            for prim in mesh["primitives"]:
                attrs = prim["attributes"]
                pos_acc = accs[attrs["POSITION"]]
                nrm_acc = accs[attrs["NORMAL"]]
                idx_acc = accs[prim["indices"]]

                self.assertEqual(pos_acc["count"], nrm_acc["count"])
                self.assertEqual(len(pos_acc["min"]), 3)
                self.assertEqual(len(pos_acc["max"]), 3)
                self.assertEqual(idx_acc["count"] % 3, 0)

                # Verify normals are smooth non-degenerate unit vectors
                nbv = bviews[nrm_acc["bufferView"]]
                n_slice = raw[nbv["byteOffset"] : nbv["byteOffset"] + nbv["byteLength"]]
                sample_step = max(1, nrm_acc["count"] // 64)
                for i in range(0, nrm_acc["count"], sample_step):
                    nx, ny, nz = struct.unpack_from("<fff", n_slice, i * 12)
                    ln = math.sqrt(nx * nx + ny * ny + nz * nz)
                    self.assertAlmostEqual(ln, 1.0, places=3)

                # Verify all triangle indices stay in vertex bounds
                ibv = bviews[idx_acc["bufferView"]]
                i_slice = raw[ibv["byteOffset"] : ibv["byteOffset"] + ibv["byteLength"]]
                max_idx = max(
                    struct.unpack_from("<I", i_slice, j * 4)[0]
                    for j in range(idx_acc["count"])
                )
                self.assertLess(max_idx, pos_acc["count"])

    def test_shipped_exports_and_fresh_export(self) -> None:
        expected_ids = (
            "m1a4_main_battle_tank",
            "apex_gt3_carbon_supercar",
            "f29_stealth_fighter_jet",
        )
        for aid in expected_ids:
            gltf_p = ROOT / "exports" / f"{aid}.gltf"
            mat_p = ROOT / "exports" / f"{aid}.engine_materials.json"
            self.assertTrue(gltf_p.exists())
            self.assertTrue(mat_p.exists())
            self._validate_gltf_file(gltf_p)

            mat_doc = json.loads(mat_p.read_text(encoding="utf-8"))
            self.assertEqual(mat_doc["asset_id"], aid)
            self.assertGreaterEqual(mat_doc["geometry_stats"]["min_radial_segments"], MIN_RADIAL_SEGMENTS)
            for m in mat_doc["materials"]:
                self.assertIn("unreal_engine_5_5", m)
                self.assertIn("unity_hdrp", m)
                self.assertIn("godot_4", m)

        # Also exercise live export into a temporary directory
        with tempfile.TemporaryDirectory(prefix="forge_export_test_") as tmp:
            summary = export_all_assets(Path(tmp))
            self.assertEqual(summary["exported_count"], 3)
            self.assertGreater(summary["total_triangles"], 10_000)
            for aid in expected_ids:
                self._validate_gltf_file(Path(tmp) / f"{aid}.gltf")


class TestRepoHygiene(unittest.TestCase):
    def test_no_hardcoded_local_home_paths(self) -> None:
        pat = re.compile(r"/Users/[A-Za-z0-9._-]+/")
        exts = {".py", ".html", ".js", ".json", ".md"}
        for path in ROOT.rglob("*"):
            if not path.is_file() or path.suffix.lower() not in exts:
                continue
            parts = set(path.parts)
            if "vendor" in parts or "fetched_clean_media" in parts or "__pycache__" in parts:
                continue
            txt = path.read_text(encoding="utf-8", errors="replace")
            self.assertIsNone(
                pat.search(txt),
                f"Hardcoded local home path found in {path.relative_to(ROOT)}",
            )


if __name__ == "__main__":
    unittest.main()
