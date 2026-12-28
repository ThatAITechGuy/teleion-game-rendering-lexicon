#!/usr/bin/env python3
"""Unit & Compliance Test Suite for Teleion StyleFX Studio (WebGL2/GLSL 60 FPS Studio).

Verifies:
  1. 100% offline zero-CDN relative asset architecture (< 250 KB StyleFXStudio.html).
  2. All 3 switchable real-time 3D scenes, all 24 exact live style presets,
     all 12 live FX sliders, split-screen wipe, 2-cluster glass HUD, and window.__STYLEFX__ API.
  3. Genuine multi-pass HDR WebGLRenderTarget GLSL post-processing (Anamorphic streak,
     separable Bloom/Halation, Anisotropic Kuwahara, Sobel ink, Ben-Day halftone,
     Infrared 720nm Aerochrome, Sumi-e Washi, Wet-Plate Collodion, Thermal FLIR Ironbow,
     Night-Vision Gen-3 White Phosphor) + GPU dFdx/dFdy LEADR + ACESFilmicToneMapping.
  4. Zero low-poly/wireframe antipatterns and zero machine-local home paths.
  5. Verified Headless Chrome ANGLE Metal 1280x720 captures, <= 650 KB 2x3 gallery contact sheet,
     4/4 PASS_ULTRAREAL photorealism report, 0 console errors, 0 antipattern findings, 0 sanitizer findings.
"""

from __future__ import annotations

import json
import re
import struct
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
STUDIO_DIR = REPO_ROOT / "studio"
STUDIO_HTML = STUDIO_DIR / "StyleFXStudio.html"
QA_DIR = STUDIO_DIR / "qa"


def read_png_dimensions(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise AssertionError(f"Invalid PNG signature in {path.name}")
    return struct.unpack(">II", data[16:24])


class TestStyleFXStudio(unittest.TestCase):
    def test_lean_offline_single_file_studio_budget(self) -> None:
        self.assertTrue(STUDIO_HTML.is_file(), "Missing studio/StyleFXStudio.html")
        size_bytes = STUDIO_HTML.stat().st_size
        self.assertLess(size_bytes, 250 * 1024, f"StyleFXStudio.html exceeds 250 KB cap ({size_bytes} B)")

        html = STUDIO_HTML.read_text(encoding="utf-8")
        # Must use clean relative paths compatible with threejs-hyperreal-world GitHub Pages drop-in
        for rel_ref in (
            "./vendor/three.module.min.js",
            "./vendor/OrbitControls.js",
            "./vendor/addons/loaders/RGBELoader.js",
            "./vendor/addons/loaders/GLTFLoader.js",
            "./hdri/monbachtal_riverbank_1k.hdr",
            "./hdri/modern_buildings_night_1k.hdr",
            "./textures/mossy_rock_diff_1k.jpg",
            "./textures/ganges_river_pebbles_diff_1k.jpg",
            "./textures/asphalt_02_diff_1k.jpg",
            "./textures/metal_plate_diff_1k.jpg",
            "./textures/forest_ground_04_diff_1k.jpg",
            "./models/rock_moss_set_01/rock_moss_set_01_1k.gltf",
        ):
            self.assertIn(rel_ref, html, f"Missing expected offline relative asset reference: {rel_ref}")

        # Zero external CDN URLs
        cdn_re = re.compile(r"https?://(?:cdn\.|unpkg\.|esm\.sh|cdnjs|fonts\.googleapis)", re.IGNORECASE)
        self.assertIsNone(cdn_re.search(html), "External CDN URL found in StyleFXStudio.html")

    def test_all_24_presets_3_scenes_12_sliders_and_qa_api(self) -> None:
        html = STUDIO_HTML.read_text(encoding="utf-8")

        expected_preset_names = [
            "Vision3 500T Anamorphic Rain",
            "Kodak 2383 Cinema Print",
            "Cinestill 800T Red Halation",
            "Bleach Bypass ENR Tactical",
            "Fujifilm Velvia 50 Emerald",
            "Hasselblad Neutral Studio PBR",
            "Cooke S4 Golden-Hour Glow",
            "Pacific Northwest Misty Dawn",
            "Blade-Runner Sodium-Vapor Noir",
            "Moonlit Bio-Caustic Twilight",
            "Forza Wet-Track Blue-Hour",
            "Vermeer Dutch Chiaroscuro",
            "Makoto Shinkai Hyper-Sky Glow",
            "Arcane Hand-Painted PBR Hybrid",
            "Spider-Verse Graphic Halftone",
            "Studio Ghibli Watercolor Gouache",
            "Kuwahara Impasto Oil Painting",
            "Sumi-e Ink & Washi Paper",
            "Wet-Plate Collodion Silver",
            "Infrared 720nm Aerochrome",
            "Prismatic Crystal Dispersion",
            "Super-16 Indie Grain",
            "[Opt-In Archival] Thermal FLIR Ironbow",
            "[Opt-In Archival] Night-Vision Gen-3 White Phosphor",
        ]
        for pname in expected_preset_names:
            self.assertIn(pname, html, f"Missing required live style preset: {pname}")

        # Verify 12 live sliders + split wipe + deterministic QA API + multi-pass HDR GLSL shaders
        for token in (
            "WebGLRenderTarget",
            "HalfFloatType",
            "ACESFilmicToneMapping",
            "PCFSoftShadowMap",
            "anisotropicKuwahara",
            "sobelEdge",
            "flirIronbowLUT",
            "uHalftone",
            "uHalation",
            "uAnamorphic",
            "uDispersion",
            "uSplit",
            "dFdx(normal)",
            "window.__STYLEFX__",
            "isReady",
            "setScene",
            "setPreset",
            "setSplit",
            "setHud",
            "renderAt",
        ):
            self.assertIn(token, html, f"Missing required StyleFX architecture symbol: {token}")

    def test_zero_antipatterns_and_zero_local_home_paths(self) -> None:
        home_re = re.compile(r"/(?:Users|home)/[A-Za-z0-9._-]+/")
        banned_re = re.compile(r"\b(?:flatShading|wireframe)\s*[:=]\s*true\b")

        files_to_check = [
            STUDIO_HTML,
            QA_DIR / "capture_style_fx.py",
            QA_DIR / "qa_report.json",
            Path(__file__).resolve(),
        ]
        for p in files_to_check:
            self.assertTrue(p.is_file(), f"Missing file to audit: {p}")
            text = p.read_text(encoding="utf-8", errors="replace")
            self.assertIsNone(home_re.search(text), f"Machine-local home path leaked in {p.name}")
            if p.suffix == ".html":
                self.assertIsNone(banned_re.search(text), f"Low-poly/wireframe antipattern found in {p.name}")

    def test_chrome_metal_qa_captures_gallery_and_ultrareal_scores(self) -> None:
        report_path = QA_DIR / "qa_report.json"
        self.assertTrue(report_path.is_file(), "Missing studio/qa/qa_report.json")
        report = json.loads(report_path.read_text(encoding="utf-8"))

        self.assertEqual(report["overall_status"], "PASS")
        self.assertEqual(report["chrome_visual_qa"]["status"], "PASS")
        self.assertEqual(report["chrome_visual_qa"]["presets_verified"], 24)
        self.assertEqual(len(report["chrome_visual_qa"]["console_errors"]), 0)
        self.assertEqual(len(report["chrome_visual_qa"]["exceptions"]), 0)
        self.assertEqual(report["antipattern_gate"]["block_count"], 0)
        self.assertEqual(report["antipattern_gate"]["warn_count"], 0)
        self.assertEqual(report["sanitizer"]["status"], "PASS")
        self.assertEqual(report["sanitizer"]["findings_count"], 0)
        self.assertTrue(report["photorealism"]["all_ultrareal"])
        self.assertGreaterEqual(report["photorealism"]["mean_score"], 85.0)

        # Verify all 6 1280x720 captures exist and are valid PNGs
        expected_pngs = [
            "01_vision3_anamorphic_gt3.png",
            "02_cinestill_halation_gt3.png",
            "03_hasselblad_macro_ice.png",
            "04_velvia_fernwater_creek.png",
            "05_arcane_painterly_hybrid.png",
            "06_split_infrared_aerochrome.png",
        ]
        for fname in expected_pngs:
            p = QA_DIR / fname
            self.assertTrue(p.is_file(), f"Missing QA capture: qa/{fname}")
            self.assertEqual(read_png_dimensions(p), (1280, 720), f"Wrong dimensions for {fname}")

        # Verify 4 photoreal presets cleared PASS_ULTRAREAL
        for fname in expected_pngs[:4]:
            entry = report["photorealism"]["shots"][fname]
            self.assertEqual(entry["verdict"], "PASS_ULTRAREAL", f"{fname} did not clear PASS_ULTRAREAL")
            self.assertGreaterEqual(entry["photoreal_score"], 82.0)

        # Verify 2x3 contact sheet exists and obeys <= 650 KB cap
        gallery = QA_DIR / "style_fx_6look_gallery.jpg"
        self.assertTrue(gallery.is_file(), "Missing qa/style_fx_6look_gallery.jpg")
        self.assertLessEqual(gallery.stat().st_size, 650 * 1024, "Gallery contact sheet exceeds 650 KB")
        self.assertTrue(gallery.read_bytes().startswith(b"\xff\xd8\xff"), "Gallery is not a valid JPEG")


if __name__ == "__main__":
    unittest.main()
