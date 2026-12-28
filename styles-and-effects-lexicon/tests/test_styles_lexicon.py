#!/usr/bin/env python3
"""Comprehensive verification suite for the Teleion Cinema Styles & FX Lexicon."""

from __future__ import annotations

import csv
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEXICON_JSON = ROOT / "styles_effects_lexicon.json"
LEXICON_CSV = ROOT / "styles_effects_lexicon.csv"
MASTER_INDEX = ROOT / "STYLES_AND_EFFECTS_MASTER_INDEX.md"
OPEN_HTML = ROOT / "Open.html"
PRESETS_JSON = ROOT / "presets" / "cinema_styles_fx_24.json"
SEARCH_CLI = ROOT / "search_styles.py"
DOMAINS_DIR = ROOT / "domains"

EXPECTED_DOMAIN_FILES = [
    "01_analog_film_stocks_photochemistry.md",
    "02_cinema_lenses_anamorphic_optics_filters.md",
    "03_cinematography_lighting_color_grading_tone.md",
    "04_weather_atmospheric_scattering_sky_optics.md",
    "05_hydrodynamics_rain_surfaces_caustics_ice_fx.md",
    "06_surface_patina_aging_weathering_wear_fx.md",
    "07_pyro_combustion_thermal_energy_particle_fx.md",
    "08_fine_art_architectural_editorial_styles.md",
    "09_highcraft_anime_painterly_pbr_hybrid_styles.md",
    "10_camera_choreography_transitions_motion_hooks.md",
    "11_neural_lookdev_embedding_style_transfer_lbl.md",
    "12_archival_analog_video_optin_retro_styles.md",
]

VALID_TIERS = {
    "photoreal_cinema",
    "hyperreal_hybrid",
    "stylized_highcraft",
    "archival_opt_in",
}

REQUIRED_ENTRY_KEYS = {
    "id",
    "term",
    "domain_id",
    "domain_name",
    "subcategory",
    "fidelity_tier",
    "definition",
    "optical_or_shader_mechanism",
    "key_parameters",
    "pairs_well_with",
    "avoid_with",
    "prompt_tokens",
}

REQUIRED_UNIFORM_KEYS = {
    "exposure",
    "contrast",
    "saturation",
    "tempShift",
    "tintShift",
    "halation",
    "anamorphicFlare",
    "grain",
    "vignette",
    "dispersion",
    "rainIntensity",
    "wetness",
    "kuwaharaStrength",
    "inkOutline",
    "halftone",
    "thermalMode",
    "fogDensity",
    "bloom",
}

REQUIRED_PRESET_KEYS = {
    "id",
    "name",
    "category",
    "fidelity_tier",
    "film_stock_or_art_basis",
    "lens_optics",
    "lighting_and_color",
    "shader_uniforms",
    "lexicon_refs",
    "recommended_subjects",
}


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SEARCH_CLI), *args],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        check=False,
    )


class TestStylesEffectsLexicon(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.lexicon = json.loads(LEXICON_JSON.read_text(encoding="utf-8"))
        cls.entries = cls.lexicon["entries"]
        cls.entry_by_id = {e["id"]: e for e in cls.entries}
        cls.presets_doc = json.loads(PRESETS_JSON.read_text(encoding="utf-8"))
        cls.presets = cls.presets_doc["presets"]

    def test_01_min_unique_terms_and_zero_duplicates(self) -> None:
        self.assertGreaterEqual(len(self.entries), 1050)
        lower_terms = [e["term"].strip().lower() for e in self.entries]
        self.assertEqual(len(lower_terms), len(set(lower_terms)), "Case-insensitive duplicate terms found")
        ids = [e["id"] for e in self.entries]
        self.assertEqual(len(ids), len(set(ids)), "Duplicate FX IDs found")
        self.assertEqual(self.lexicon["stats"]["duplicates_removed"], 0)

    def test_02_all_12_domains_populated_and_markdown_books_exist(self) -> None:
        self.assertEqual(len(self.lexicon["domains"]), 12)
        by_dom: dict[str, int] = {}
        for e in self.entries:
            by_dom[e["domain_id"]] = by_dom.get(e["domain_id"], 0) + 1
        self.assertEqual(len(by_dom), 12)
        for idx, md_name in enumerate(EXPECTED_DOMAIN_FILES, start=1):
            did = f"{idx:02d}"
            self.assertGreaterEqual(by_dom.get(did, 0), 85, f"Domain {did} underpopulated")
            md_path = DOMAINS_DIR / md_name
            self.assertTrue(md_path.is_file(), f"Missing domain Markdown book: {md_name}")
            self.assertGreater(md_path.stat().st_size, 15_000)

    def test_03_required_schema_fields_and_unique_technical_content(self) -> None:
        id_re = re.compile(r"^FX-(0[1-9]|1[0-2])-\d{3}$")
        defs = set()
        mechs = set()
        for e in self.entries:
            self.assertEqual(set(e.keys()), REQUIRED_ENTRY_KEYS)
            self.assertRegex(e["id"], id_re)
            self.assertGreaterEqual(len(e["definition"]), 40)
            self.assertGreaterEqual(len(e["optical_or_shader_mechanism"]), 30)
            self.assertTrue(e["key_parameters"].strip())
            self.assertIsInstance(e["pairs_well_with"], list)
            self.assertGreaterEqual(len(e["pairs_well_with"]), 2)
            self.assertIsInstance(e["avoid_with"], list)
            self.assertGreaterEqual(len(e["avoid_with"]), 2)
            self.assertIsInstance(e["prompt_tokens"], list)
            self.assertGreaterEqual(len(e["prompt_tokens"]), 3)
            defs.add(e["definition"])
            mechs.add(e["optical_or_shader_mechanism"])
        self.assertEqual(len(defs), len(self.entries), "Duplicate boilerplate definitions detected")
        self.assertEqual(len(mechs), len(self.entries), "Duplicate boilerplate mechanisms detected")

    def test_04_fidelity_tier_guardrail_and_domain12_isolation(self) -> None:
        for e in self.entries:
            self.assertIn(e["fidelity_tier"], VALID_TIERS)
            if e["domain_id"] == "12":
                self.assertEqual(e["fidelity_tier"], "archival_opt_in")
            else:
                self.assertNotEqual(e["fidelity_tier"], "archival_opt_in")

    def test_05_csv_and_master_index_in_sync(self) -> None:
        with LEXICON_CSV.open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), len(self.entries))
        self.assertEqual({r["id"] for r in rows}, set(self.entry_by_id.keys()))
        idx_text = MASTER_INDEX.read_text(encoding="utf-8")
        self.assertIn("FX-01-001", idx_text)
        self.assertIn("FX-12-001", idx_text)

    def test_06_presets_24_schema_and_exact_shader_uniforms(self) -> None:
        self.assertEqual(len(self.presets), 24)
        ids = [p["id"] for p in self.presets]
        self.assertEqual(len(ids), len(set(ids)))
        for p in self.presets:
            self.assertEqual(set(p.keys()), REQUIRED_PRESET_KEYS)
            self.assertIn(p["fidelity_tier"], VALID_TIERS)
            uniforms = p["shader_uniforms"]
            self.assertEqual(set(uniforms.keys()), REQUIRED_UNIFORM_KEYS)
            for uk, uv in uniforms.items():
                self.assertIsInstance(uv, (int, float), f"{p['id']} uniform {uk} must be numeric")
            self.assertGreaterEqual(len(p["recommended_subjects"]), 3)

    def test_07_presets_lexicon_refs_valid_and_tier_safe(self) -> None:
        archival_presets = []
        for p in self.presets:
            refs = p["lexicon_refs"]
            self.assertGreaterEqual(len(refs), 3)
            for rid in refs:
                self.assertIn(rid, self.entry_by_id, f"Invalid lexicon_ref {rid} in {p['id']}")
                if p["fidelity_tier"] != "archival_opt_in":
                    self.assertNotEqual(
                        self.entry_by_id[rid]["fidelity_tier"],
                        "archival_opt_in",
                        f"Non-archival preset {p['id']} references archival term {rid}",
                    )
            if p["fidelity_tier"] == "archival_opt_in":
                archival_presets.append(p)
        self.assertGreaterEqual(len(archival_presets), 2)
        names_low = " ".join(p["name"].lower() for p in archival_presets)
        self.assertIn("flir", names_low)
        self.assertIn("super 16", names_low)

    def test_08_cli_stats_domain_tier_query(self) -> None:
        r_stats = run_cli("--stats", "--json")
        self.assertEqual(r_stats.returncode, 0, r_stats.stderr)
        parsed = json.loads(r_stats.stdout)
        self.assertGreaterEqual(parsed["stats"]["unique_verified_entries"], 1050)
        self.assertEqual(parsed["preset_count"], 24)

        r_dom = run_cli("--domain", "05", "--json")
        self.assertEqual(r_dom.returncode, 0, r_dom.stderr)
        dom_rows = json.loads(r_dom.stdout)
        self.assertTrue(dom_rows)
        self.assertTrue(all(row["domain_id"] == "05" for row in dom_rows))

        r_tier = run_cli("--tier", "photoreal_cinema", "--query", "halation anamorphic rain", "--json")
        self.assertEqual(r_tier.returncode, 0, r_tier.stderr)
        tier_rows = json.loads(r_tier.stdout)
        self.assertTrue(tier_rows)
        self.assertTrue(all(row["fidelity_tier"] == "photoreal_cinema" for row in tier_rows))

    def test_09_cli_preset_list(self) -> None:
        r = run_cli("--preset-list", "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        plist = json.loads(r.stdout)
        self.assertEqual(len(plist), 24)

    def test_10_cli_compose_default_excludes_archival_zero_conflicts(self) -> None:
        r = run_cli("--compose", "forza wet asphalt twilight", "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        recipe = json.loads(r.stdout)
        self.assertFalse(recipe["archival_opt_in_allowed"])
        self.assertEqual(recipe["conflicts_detected"], 0)
        self.assertGreaterEqual(len(recipe["layers"]), 4)
        for item in recipe["layers"].values():
            self.assertNotEqual(item["fidelity_tier"], "archival_opt_in")
        self.assertIsNotNone(recipe["matched_preset"])
        self.assertNotEqual(recipe["matched_preset"]["fidelity_tier"], "archival_opt_in")
        self.assertTrue(recipe["prompt_pack"].strip())

    def test_11_cli_compose_excludes_archival_even_on_retro_prompt_without_opt_in(self) -> None:
        r = run_cli("--compose", "VHS CRT FLIR thermal retro night", "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        recipe = json.loads(r.stdout)
        self.assertFalse(recipe["archival_opt_in_allowed"])
        self.assertEqual(recipe["conflicts_detected"], 0)
        for item in recipe["layers"].values():
            self.assertNotEqual(item["fidelity_tier"], "archival_opt_in")
        if recipe["matched_preset"]:
            self.assertNotEqual(recipe["matched_preset"]["fidelity_tier"], "archival_opt_in")

    def test_12_cli_compose_explicit_archival_opt_in(self) -> None:
        r = run_cli("--compose", "FLIR thermal white-hot night", "--tier", "archival_opt_in", "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        recipe = json.loads(r.stdout)
        self.assertTrue(recipe["archival_opt_in_allowed"])
        self.assertEqual(recipe["conflicts_detected"], 0)
        self.assertTrue(recipe["layers"])
        for item in recipe["layers"].values():
            self.assertEqual(item["fidelity_tier"], "archival_opt_in")
        self.assertEqual(recipe["matched_preset"]["id"], "PRE-24")

    def test_13_open_html_size_zero_cdn_and_archival_excluded_default(self) -> None:
        self.assertTrue(OPEN_HTML.is_file())
        size_bytes = OPEN_HTML.stat().st_size
        self.assertLess(size_bytes, int(1.6 * 1024 * 1024), f"Open.html {size_bytes:,} B exceeds 1.6 MiB")
        text = OPEN_HTML.read_text(encoding="utf-8")
        cdn_patterns = [
            r"https?://cdn\.",
            r"unpkg\.com",
            r"jsdelivr\.net",
            r"cdnjs\.cloudflare\.com",
            r"fonts\.googleapis\.com",
            r"fonts\.gstatic\.com",
            r"<script[^>]+src=",
            r"<link[^>]+href=[\"']https?://",
        ]
        for pat in cdn_patterns:
            self.assertIsNone(re.search(pat, text, re.IGNORECASE), f"External CDN link matched {pat}")
        self.assertIn('id="excludeArchival" type="checkbox" checked', text)
        self.assertIn("PRE-01", text)
        self.assertIn("PRE-24", text)

    def test_14_file_size_and_total_lexicon_footprint_limits(self) -> None:
        max_single = int(1.90 * 1024 * 1024)
        total_bytes = 0
        for p in ROOT.rglob("*"):
            if not p.is_file():
                continue
            if "studio" in p.relative_to(ROOT).parts or "__pycache__" in p.parts:
                continue
            sz = p.stat().st_size
            self.assertLess(sz, max_single, f"{p.name} ({sz:,} B) exceeds 1.90 MiB cap")
            total_bytes += sz
        self.assertLess(total_bytes, 5_000_000, f"Lexicon footprint {total_bytes:,} B exceeds 5 MB cap")

    def test_15_zero_local_home_paths_across_all_lexicon_files(self) -> None:
        home_re = re.compile(r"/(?:Users|home)/[A-Za-z0-9._-]+/")
        for p in ROOT.rglob("*"):
            if not p.is_file():
                continue
            rel = p.relative_to(ROOT)
            if "studio" in rel.parts or "__pycache__" in rel.parts:
                continue
            if p.suffix.lower() not in {".py", ".json", ".csv", ".md", ".html"}:
                continue
            txt = p.read_text(encoding="utf-8", errors="replace")
            m = home_re.search(txt)
            self.assertIsNone(m, f"Local home path leaked in {rel}: {m.group(0) if m else ''}")

    def test_16_grl_overlap_metadata_present(self) -> None:
        ov = self.lexicon["stats"]["game_rendering_lexicon_overlap"]
        self.assertIn("available", ov)
        self.assertIn("exact_overlap_count", ov)
        self.assertIn("canonical_overlap_count", ov)
        self.assertEqual(ov["exact_overlap_count"], 0)

    def test_17_antipattern_gate_zero_blocks_zero_warns(self) -> None:
        gate_script = ROOT.parent / "teleion-creative-qa" / "engine" / "antipattern_gate.py"
        if not gate_script.is_file():
            self.skipTest("Sibling antipattern_gate.py not present in standalone environment")
        targets = [
            ROOT / "build_styles_lexicon.py",
            ROOT / "search_styles.py",
            ROOT / "Open.html",
            ROOT / "tests" / "test_styles_lexicon.py",
        ]
        for tgt in targets:
            res = subprocess.run(
                [sys.executable, str(gate_script), "--scan-code", str(tgt), "--json"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, f"antipattern_gate failed on {tgt.name}: {res.stdout}\n{res.stderr}")
            rep = json.loads(res.stdout)
            self.assertEqual(rep["block_count"], 0, f"BLOCK findings on {tgt.name}: {rep['findings']}")
            self.assertEqual(rep["warn_count"], 0, f"WARN findings on {tgt.name}: {rep['findings']}")

    def test_18_sanitizer_strict_paths_zero_findings(self) -> None:
        san_script = ROOT.parent / "github-teleion-publisher" / "sanitizer.py"
        if not san_script.is_file():
            self.skipTest("Sibling sanitizer.py not present in standalone environment")
        # Scan every top-level lexicon file & directory cleanly (skipping unrelated studio/ symlinks)
        targets = [
            ROOT / "build_styles_lexicon.py",
            ROOT / "search_styles.py",
            ROOT / "Open.html",
            ROOT / "README.md",
            ROOT / "styles_effects_lexicon.json",
            ROOT / "styles_effects_lexicon.csv",
            ROOT / "STYLES_AND_EFFECTS_MASTER_INDEX.md",
            ROOT / "data",
            ROOT / "domains",
            ROOT / "presets",
            ROOT / "tests",
        ]
        for tgt in targets:
            res = subprocess.run(
                [sys.executable, str(san_script), str(tgt), "--strict-paths", "--json"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, f"sanitizer failed on {tgt.name}: {res.stdout}\n{res.stderr}")
            rep = json.loads(res.stdout)
            self.assertTrue(rep["ok"], f"Sanitizer not ok on {tgt.name}: {rep['findings']}")
            self.assertEqual(len(rep["findings"]), 0, f"Sanitizer findings on {tgt.name}: {rep['findings']}")


if __name__ == "__main__":
    unittest.main()
