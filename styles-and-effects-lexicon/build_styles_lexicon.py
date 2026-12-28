#!/usr/bin/env python3
"""
Compile, strictly deduplicate, cross-audit, and emit all outputs for the
Teleion Cinema Styles, Visual Looks, Optical Effects & Procedural FX Lexicon.

Pure Python standard library. Portable across machines (zero hardcoded user paths).
"""

from __future__ import annotations

import argparse
import csv
import glob
import json
import os
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
DOMAINS_DIR = ROOT / "domains"
PRESETS_PATH = ROOT / "presets" / "cinema_styles_fx_24.json"

VALID_TIERS = frozenset({
    "photoreal_cinema",
    "hyperreal_hybrid",
    "stylized_highcraft",
    "archival_opt_in",
})

EXPECTED_DOMAINS: dict[str, tuple[str, str]] = {
    "01": ("01_analog_film_stocks_photochemistry.md", "Analog Film Stocks & Photochemistry"),
    "02": ("02_cinema_lenses_anamorphic_optics_filters.md", "Cinema Lenses, Anamorphic Optics & Optical Filters"),
    "03": ("03_cinematography_lighting_color_grading_tone.md", "Cinematography Lighting, Color Grading & Tone Architecture"),
    "04": ("04_weather_atmospheric_scattering_sky_optics.md", "Weather Systems, Atmospheric Scattering & Sky Optics"),
    "05": ("05_hydrodynamics_rain_surfaces_caustics_ice_fx.md", "Hydrodynamics, Rain Surfaces, Caustics & Ice Micro-FX"),
    "06": ("06_surface_patina_aging_weathering_wear_fx.md", "Surface Patina, Aging, Corrosion & Weathering FX"),
    "07": ("07_pyro_combustion_thermal_energy_particle_fx.md", "Pyro, Combustion, Thermal, Energy & Particle FX"),
    "08": ("08_fine_art_architectural_editorial_styles.md", "Fine-Art, Architectural, Photography & Editorial Styles"),
    "09": ("09_highcraft_anime_painterly_pbr_hybrid_styles.md", "High-Craft Anime, Painterly-PBR & Graphic Cinema Hybrids"),
    "10": ("10_camera_choreography_transitions_motion_hooks.md", "Camera Choreography, Editorial Transitions & 0–5s Motion Hooks"),
    "11": ("11_neural_lookdev_embedding_style_transfer_lbl.md", "Neural Look-Dev, Embedding Style Transfer & Layer-Between-Layer (LBL)"),
    "12": ("12_archival_analog_video_optin_retro_styles.md", "Archival Analog Video, Thermal/Scientific & Opt-In Retro Styles"),
}

REQUIRED_ENTRY_FIELDS = (
    "term",
    "subcategory",
    "fidelity_tier",
    "definition",
    "optical_or_shader_mechanism",
    "key_parameters",
    "pairs_well_with",
    "avoid_with",
    "prompt_tokens",
)

TIER_LABELS = {
    "photoreal_cinema": "Photoreal Cinema",
    "hyperreal_hybrid": "Hyperreal Hybrid",
    "stylized_highcraft": "Stylized High-Craft",
    "archival_opt_in": "Archival Opt-In",
}

TIER_CODE_MAP = {
    "PC": "photoreal_cinema",
    "HH": "hyperreal_hybrid",
    "SH": "stylized_highcraft",
    "AO": "archival_opt_in",
}


def norm_key(text: str) -> str:
    """Canonical lowercase key for strict duplicate & cross-lexicon detection."""
    s = (text or "").strip().lower()
    base = re.sub(r"\s*\([^)]*\)\s*$", "", s)
    base = re.sub(r"[^a-z0-9]+", " ", base).strip()
    return base or re.sub(r"[^a-z0-9]+", " ", s).strip()


def clean_str_list(items: Any) -> list[str]:
    if not isinstance(items, list):
        return []
    out: list[str] = []
    seen: set[str] = set()
    for x in items:
        if not isinstance(x, str):
            continue
        val = " ".join(x.strip().split())
        low = val.lower()
        if val and low not in seen:
            seen.add(low)
            out.append(val)
    return out


def find_game_rendering_lexicon() -> Path | None:
    """Locate sibling game_rendering_lexicon.json portably without hardcoded home paths."""
    env_override = os.environ.get("GAME_RENDERING_LEXICON_PATH", "").strip()
    candidates: list[Path] = []
    if env_override:
        candidates.append(Path(env_override))
    candidates.append(ROOT.parent / "game-rendering-lexicon" / "game_rendering_lexicon.json")
    for cand in candidates:
        if cand.is_file():
            return cand
    return None


def compute_grl_overlap(entries: list[dict[str, Any]]) -> dict[str, Any]:
    """Audit term overlap against sibling game_rendering_lexicon.json with graceful fallback."""
    grl_path = find_game_rendering_lexicon()
    if grl_path is None:
        return {
            "available": False,
            "reference_lexicon": "game_rendering_lexicon.json",
            "reference_term_count": 0,
            "exact_overlap_count": 0,
            "canonical_overlap_count": 0,
            "overlap_rate_pct": 0.0,
            "canonical_overlap_samples": [],
        }

    try:
        doc = json.loads(grl_path.read_text(encoding="utf-8"))
        grl_entries = doc.get("entries", []) if isinstance(doc, dict) else []
    except (OSError, json.JSONDecodeError):
        return {
            "available": False,
            "reference_lexicon": "game_rendering_lexicon.json",
            "reference_term_count": 0,
            "exact_overlap_count": 0,
            "canonical_overlap_count": 0,
            "overlap_rate_pct": 0.0,
            "canonical_overlap_samples": [],
        }

    grl_exact = {str(e.get("term", "")).strip().lower() for e in grl_entries if e.get("term")}
    grl_canon = {norm_key(str(e.get("term", ""))) for e in grl_entries if e.get("term")}

    exact_hits = [e["term"] for e in entries if e["term"].strip().lower() in grl_exact]
    canon_hits = [e["term"] for e in entries if norm_key(e["term"]) in grl_canon]
    rate = round((len(canon_hits) / max(len(entries), 1)) * 100.0, 2)
    return {
        "available": True,
        "reference_lexicon": "game_rendering_lexicon.json",
        "reference_term_count": len(grl_entries),
        "exact_overlap_count": len(exact_hits),
        "canonical_overlap_count": len(canon_hits),
        "overlap_rate_pct": rate,
        "canonical_overlap_samples": canon_hits[:20],
    }


def load_presets_optional() -> list[dict[str, Any]]:
    if not PRESETS_PATH.is_file():
        return []
    try:
        raw = json.loads(PRESETS_PATH.read_text(encoding="utf-8"))
        if isinstance(raw, dict) and isinstance(raw.get("presets"), list):
            return raw["presets"]
        if isinstance(raw, list):
            return raw
    except (OSError, json.JSONDecodeError):
        return []
    return []


def build_open_html(
    domains_clean: list[dict[str, Any]],
    all_entries: list[dict[str, Any]],
    presets: list[dict[str, Any]],
    stats: dict[str, Any],
) -> str:
    """Emit a fast, zero-CDN, dark-cinema single-file offline explorer (<= 1.6 MiB)."""
    tier_order = ["photoreal_cinema", "hyperreal_hybrid", "stylized_highcraft", "archival_opt_in"]
    tier_idx_map = {t: i for i, t in enumerate(tier_order)}

    subcats: list[str] = []
    sub_idx_map: dict[str, int] = {}
    for e in all_entries:
        sc = e["subcategory"]
        if sc not in sub_idx_map:
            sub_idx_map[sc] = len(subcats)
            subcats.append(sc)

    compact_rows = [
        [
            e["id"],
            e["domain_id"],
            tier_idx_map[e["fidelity_tier"]],
            sub_idx_map[e["subcategory"]],
            e["term"],
            e["definition"],
            e["optical_or_shader_mechanism"],
            e["key_parameters"],
            "|".join(e["pairs_well_with"]),
            "|".join(e["avoid_with"]),
            "|".join(e["prompt_tokens"]),
        ]
        for e in all_entries
    ]
    domains_meta = [[d["domain_id"], d["domain_name"], d["count"]] for d in domains_clean]

    payload = {
        "tiers": tier_order,
        "subcats": subcats,
        "domains": domains_meta,
        "rows": compact_rows,
        "presets": presets,
    }
    payload_json = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    total_terms = len(all_entries)
    total_domains = len(domains_clean)
    total_presets = len(presets)
    archival_cnt = stats["tier_counts"].get("archival_opt_in", 0)

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Teleion Cinema Styles, Looks &amp; FX Lexicon ({total_terms:,} Terms)</title>
<style>
  :root {{
    --bg:#070a10; --panel:#0f141e; --card:#131a26; --card-hi:#182132;
    --border:#232f44; --border-hi:#354a6b; --text:#e9eef7; --muted:#93a3bc;
    --accent:#e6a94c; --accent-soft:rgba(230,169,76,.14); --cyan:#5bc0f8;
    --mint:#3dd6a5; --violet:#b892ff; --rose:#f07178; --chip:#192334;
    --ease:cubic-bezier(0.16, 1, 0.3, 1);
  }}
  * {{ box-sizing:border-box; }}
  html,body {{ margin:0; padding:0; background:var(--bg); color:var(--text);
    font:14px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
    -webkit-font-smoothing:antialiased; }}
  header {{
    position:sticky; top:0; z-index:20;
    background:rgba(7,10,16,.94); backdrop-filter:blur(10px);
    border-bottom:1px solid var(--border); padding:14px 20px 12px;
  }}
  .head-top {{ display:flex; align-items:center; justify-content:space-between; gap:12px; flex-wrap:wrap; }}
  h1 {{ margin:0; font-size:18px; letter-spacing:-0.01em; display:flex; align-items:center; gap:9px; flex-wrap:wrap; }}
  .brand-dot {{ width:10px; height:10px; border-radius:50%; background:var(--accent); box-shadow:0 0 12px var(--accent); display:inline-block; }}
  .badge {{
    background:var(--chip); border:1px solid var(--border); color:var(--accent);
    font-size:11.5px; font-weight:600; padding:2px 9px; border-radius:999px;
    font-variant-numeric:tabular-nums;
  }}
  .badge.cyan {{ color:var(--cyan); }}
  .controls {{ display:flex; gap:8px; flex-wrap:wrap; margin-top:10px; align-items:center; }}
  input[type="search"], select {{
    background:var(--card); color:var(--text); border:1px solid var(--border);
    border-radius:7px; padding:8px 11px; font:inherit; outline:none;
    transition:border-color 180ms var(--ease), background-color 180ms var(--ease);
  }}
  input[type="search"] {{ flex:1; min-width:240px; }}
  input[type="search"]:focus, select:focus {{ border-color:var(--accent); background:var(--card-hi); }}
  button {{
    cursor:pointer; background:#192638; color:var(--text); border:1px solid #2b4263;
    border-radius:7px; padding:8px 12px; font:600 12.5px/1.2 inherit;
    transition:background-color 180ms var(--ease), border-color 180ms var(--ease), transform 180ms var(--ease);
  }}
  button:hover {{ background:#22354f; border-color:#446899; }}
  button:active {{ transform:scale(0.98, 0.98); }}
  button.primary {{ background:var(--accent-soft); border-color:var(--accent); color:#ffd891; }}
  button.primary:hover {{ background:rgba(230,169,76,.24); }}
  .toggle-pill {{
    display:inline-flex; align-items:center; gap:7px; cursor:pointer; user-select:none;
    background:var(--card); border:1px solid var(--border); border-radius:7px;
    padding:7px 11px; font-size:12.5px; color:var(--text);
  }}
  .toggle-pill input {{ accent-color:var(--mint); margin:0; }}
  .pills-row {{ display:flex; gap:6px; flex-wrap:wrap; margin-top:9px; }}
  .pill {{
    background:var(--panel); border:1px solid var(--border); color:var(--muted);
    border-radius:999px; padding:4px 10px; font-size:11.5px; cursor:pointer;
    font-variant-numeric:tabular-nums;
    transition:background-color 160ms var(--ease), color 160ms var(--ease), border-color 160ms var(--ease);
  }}
  .pill:hover {{ color:var(--text); border-color:var(--border-hi); }}
  .pill.active {{ background:var(--accent-soft); border-color:var(--accent); color:#ffe0a3; }}
  .tier-row {{ display:flex; gap:6px; flex-wrap:wrap; margin-top:7px; align-items:center; }}
  .tier-chip {{
    font-size:11px; font-weight:600; padding:3px 9px; border-radius:999px;
    border:1px solid var(--border); background:var(--panel); color:var(--muted); cursor:pointer;
    transition:background-color 160ms var(--ease), border-color 160ms var(--ease), color 160ms var(--ease);
  }}
  .tier-chip.active {{ color:#fff; border-color:var(--cyan); background:rgba(91,192,248,.16); }}
  .basket {{
    margin-top:9px; padding:9px 12px; background:#0f1d2d; border:1px solid #2b4c73;
    border-radius:7px; font-size:12.5px; display:none;
    justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap;
  }}
  .basket.show {{ display:flex; }}
  main {{ max-width:1460px; margin:0 auto; padding:16px 20px 72px; }}
  .stats-bar {{
    color:var(--muted); font-size:12.5px; margin-bottom:13px;
    display:flex; justify-content:space-between; flex-wrap:wrap; gap:8px;
    font-variant-numeric:tabular-nums;
  }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(370px,1fr)); gap:13px; }}
  .card {{
    background:var(--card); border:1px solid var(--border); border-radius:9px;
    padding:13px 15px; display:flex; flex-direction:column; gap:7px; cursor:pointer;
    transition:border-color 180ms var(--ease), background-color 180ms var(--ease);
  }}
  .card:hover {{ border-color:var(--border-hi); background:var(--card-hi); }}
  .card.picked {{ border-color:var(--mint); box-shadow:0 0 0 1px var(--mint) inset; }}
  .card-top {{ display:flex; justify-content:space-between; align-items:flex-start; gap:8px; }}
  .term {{ font-weight:700; font-size:15px; color:#fff; line-height:1.3; }}
  .id-tag {{ font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:11px; color:var(--accent); white-space:nowrap; }}
  .meta-line {{ display:flex; gap:6px; align-items:center; flex-wrap:wrap; font-size:11.5px; color:var(--muted); }}
  .tbadge {{ font-size:10.5px; font-weight:700; padding:1px 7px; border-radius:4px; text-transform:uppercase; letter-spacing:.03em; }}
  .t-photoreal_cinema {{ background:rgba(61,214,165,.14); color:var(--mint); border:1px solid rgba(61,214,165,.35); }}
  .t-hyperreal_hybrid {{ background:rgba(91,192,248,.14); color:var(--cyan); border:1px solid rgba(91,192,248,.35); }}
  .t-stylized_highcraft {{ background:rgba(184,146,255,.15); color:var(--violet); border:1px solid rgba(184,146,255,.35); }}
  .t-archival_opt_in {{ background:rgba(240,113,120,.15); color:var(--rose); border:1px solid rgba(240,113,120,.38); }}
  .def {{ font-size:13px; color:#d7e1f0; }}
  .mech {{
    font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:11.5px; color:#9bd8ff;
    background:#0a1019; padding:6px 8px; border-radius:5px; border:1px solid #1b283d; word-break:break-word;
  }}
  .params {{ font-size:12px; color:#f2c97d; font-variant-numeric:tabular-nums; }}
  .kv-row {{ font-size:11.5px; color:var(--muted); line-height:1.45; }}
  .kv-row strong {{ color:#c2d0e6; font-weight:600; }}
  .tokens {{ display:flex; gap:5px; flex-wrap:wrap; margin-top:2px; }}
  .tok {{
    font-size:11px; background:var(--chip); color:#b7c6dd; padding:2px 7px; border-radius:4px;
    border:1px solid #24334b;
  }}
  .tok:hover {{ color:#fff; border-color:var(--accent); }}
  .drawer-backdrop {{
    position:fixed; inset:0; background:rgba(3,6,11,.72); z-index:40;
    opacity:0; pointer-events:none; transition:opacity 240ms var(--ease);
  }}
  .drawer-backdrop.open {{ opacity:1; pointer-events:auto; }}
  .drawer {{
    position:fixed; top:0; right:0; width:min(560px, 94vw); height:100vh; z-index:50;
    background:#0c111b; border-left:1px solid var(--border-hi);
    transform:translateX(100%); transition:transform 280ms var(--ease);
    display:flex; flex-direction:column;
  }}
  .drawer.open {{ transform:translateX(0); }}
  .drawer-head {{
    padding:15px 18px; border-bottom:1px solid var(--border);
    display:flex; justify-content:space-between; align-items:center; gap:10px;
  }}
  .drawer-head h2 {{ margin:0; font-size:16px; }}
  .drawer-body {{ overflow-y:auto; padding:14px 18px 36px; display:flex; flex-direction:column; gap:12px; }}
  .preset-card {{
    background:var(--card); border:1px solid var(--border); border-radius:8px; padding:12px 14px;
    display:flex; flex-direction:column; gap:7px;
  }}
  .preset-top {{ display:flex; justify-content:space-between; gap:8px; align-items:flex-start; }}
  .preset-title {{ font-weight:700; font-size:14.5px; color:#fff; }}
  .uniform-grid {{
    display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:4px 8px;
    background:#090e17; border:1px solid #1b283d; border-radius:5px; padding:7px 9px;
    font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:11px; color:#b7d7f5;
    font-variant-numeric:tabular-nums;
  }}
  .ref-chip {{
    display:inline-block; font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:11px;
    background:#172436; color:var(--accent); border:1px solid #2b4263; border-radius:4px;
    padding:2px 6px; margin:2px 4px 2px 0; cursor:pointer;
  }}
  .ref-chip:hover {{ border-color:var(--accent); color:#fff; }}
  .toast {{
    position:fixed; bottom:20px; right:20px; z-index:80; background:#12253a; color:#fff;
    border:1px solid var(--mint); border-radius:8px; padding:10px 14px; font-size:13px;
    opacity:0; transform:translateY(10px); pointer-events:none;
    transition:opacity 200ms var(--ease), transform 200ms var(--ease);
  }}
  .toast.show {{ opacity:1; transform:translateY(0); }}
</style>
</head>
<body>
<header>
  <div class="head-top">
    <h1>
      <span class="brand-dot"></span>
      Teleion Cinema Styles, Visual Looks &amp; FX Lexicon
      <span class="badge">{total_terms:,} Unique Terms</span>
      <span class="badge cyan">{total_domains} Domains</span>
      <span class="badge">{total_presets} Executable Presets</span>
    </h1>
    <div style="display:flex;gap:8px;flex-wrap:wrap;">
      <button id="openPresets" class="primary">24-Preset Recipe Drawer ({total_presets})</button>
      <button id="copyPackBtn">Copy Style Prompt Pack</button>
      <button id="resetBtn">Reset</button>
    </div>
  </div>
  <div class="controls">
    <input id="q" type="search" placeholder="Search film stocks, lenses, halation, rain caustics, patina, pyro, Kuwahara, LBL, camera hooks..." autofocus>
    <select id="sub"><option value="">All Subcategories</option></select>
    <label class="toggle-pill" title="Hide Domain 12 legacy/archival opt-in styles from default photoreal browsing">
      <input id="excludeArchival" type="checkbox" checked>
      Exclude Archival Opt-In ({archival_cnt})
    </label>
  </div>
  <div id="domainPills" class="pills-row"></div>
  <div id="tierPills" class="tier-row"></div>
  <div id="basket" class="basket">
    <span id="basketText"></span>
    <div style="display:flex;gap:6px;">
      <button id="copySelected" class="primary">Copy Selected Prompt Pack</button>
      <button id="clearSelected">Clear Selection</button>
    </div>
  </div>
</header>

<main>
  <div class="stats-bar">
    <span id="count"></span>
    <span>Click any card to add/remove from Style Prompt Pack · Click a prompt token to search</span>
  </div>
  <div id="grid" class="grid"></div>
</main>

<div id="drawerBackdrop" class="drawer-backdrop"></div>
<aside id="presetDrawer" class="drawer" aria-label="24-Preset Recipe Drawer">
  <div class="drawer-head">
    <h2>24-Preset Cinema Styles &amp; FX Recipes</h2>
    <button id="closePresets">Close</button>
  </div>
  <div style="padding:10px 18px 0;display:flex;gap:8px;">
    <input id="presetSearch" type="search" placeholder="Filter 24 presets by look, category, lens, or tier...">
  </div>
  <div id="drawerBody" class="drawer-body"></div>
</aside>

<div id="toast" class="toast"></div>

<script>
const DATA = {payload_json};
const TIER_LABELS = {{
  photoreal_cinema: "Photoreal Cinema",
  hyperreal_hybrid: "Hyperreal Hybrid",
  stylized_highcraft: "Stylized High-Craft",
  archival_opt_in: "Archival Opt-In"
}};

const qEl = document.getElementById('q');
const subSel = document.getElementById('sub');
const excludeArchivalEl = document.getElementById('excludeArchival');
const domainPillsEl = document.getElementById('domainPills');
const tierPillsEl = document.getElementById('tierPills');
const gridEl = document.getElementById('grid');
const countEl = document.getElementById('count');
const basketEl = document.getElementById('basket');
const basketTextEl = document.getElementById('basketText');
const drawerEl = document.getElementById('presetDrawer');
const backdropEl = document.getElementById('drawerBackdrop');
const drawerBodyEl = document.getElementById('drawerBody');
const presetSearchEl = document.getElementById('presetSearch');
const toastEl = document.getElementById('toast');

let activeDomain = "";
let activeTier = "";
let lastFiltered = [];
const pickedIds = new Set();
const rowById = new Map();
for (const r of DATA.rows) rowById.set(r[0], r);

const esc = s => String(s).replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]));

function showToast(msg) {{
  toastEl.textContent = msg;
  toastEl.classList.add('show');
  clearTimeout(showToast._t);
  showToast._t = setTimeout(() => toastEl.classList.remove('show'), 2200);
}}

function copyText(text, label) {{
  if (navigator.clipboard && navigator.clipboard.writeText) {{
    navigator.clipboard.writeText(text).then(() => showToast(label)).catch(() => fallbackCopy(text, label));
  }} else {{
    fallbackCopy(text, label);
  }}
}}

function fallbackCopy(text, label) {{
  const ta = document.createElement('textarea');
  ta.value = text;
  ta.style.position = 'fixed';
  ta.style.opacity = '0';
  document.body.appendChild(ta);
  ta.select();
  try {{ document.execCommand('copy'); showToast(label); }} catch (_) {{ showToast('Copy blocked by browser'); }}
  document.body.removeChild(ta);
}}

function buildDomainPills() {{
  const pills = [`<button class="pill${{activeDomain===''?' active':''}}" data-dom="">All Domains (${{DATA.rows.length.toLocaleString()}})</button>`];
  for (const [did, dname, cnt] of DATA.domains) {{
    const shortName = dname.split('&')[0].split(',')[0].trim();
    pills.push(`<button class="pill${{activeDomain===did?' active':''}}" data-dom="${{did}}" title="${{esc(dname)}}">D${{did}} ${{esc(shortName)}} (${{cnt}})</button>`);
  }}
  domainPillsEl.innerHTML = pills.join('');
}}

function buildTierPills() {{
  const chips = [`<span style="font-size:11.5px;color:var(--muted);margin-right:2px;">Fidelity Tier:</span>`,
    `<button class="tier-chip${{activeTier===''?' active':''}}" data-tier="">All Allowed</button>`];
  for (const t of DATA.tiers) {{
    chips.push(`<button class="tier-chip${{activeTier===t?' active':''}}" data-tier="${{t}}">${{TIER_LABELS[t]}}</button>`);
  }}
  tierPillsEl.innerHTML = chips.join('');
}}

function rebuildSubcats() {{
  const cur = subSel.value;
  const subs = new Set();
  for (const r of DATA.rows) {{
    if (activeDomain && r[1] !== activeDomain) continue;
    subs.add(DATA.subcats[r[3]]);
  }}
  subSel.innerHTML = '<option value="">All Subcategories</option>' +
    [...subs].sort().map(s => `<option value="${{esc(s)}}">${{esc(s)}}</option>`).join('');
  if ([...subs].includes(cur)) subSel.value = cur;
}}

function updateBasket() {{
  if (!pickedIds.size) {{
    basketEl.classList.remove('show');
    return;
  }}
  const names = [...pickedIds].map(id => rowById.get(id)?.[4] || id);
  basketTextEl.textContent = `Style Prompt Pack (${{pickedIds.size}} selected): ${{names.slice(0, 6).join(', ')}}${{names.length > 6 ? ' …' : ''}}`;
  basketEl.classList.add('show');
}}

function buildPromptPackText(rows) {{
  const tokens = [];
  const seen = new Set();
  for (const r of rows) {{
    for (const tok of (r[10] ? r[10].split('|') : [])) {{
      const k = tok.toLowerCase();
      if (!seen.has(k)) {{ seen.add(k); tokens.push(tok); }}
    }}
  }}
  const terms = rows.map(r => `${{r[4]}} [${{r[0]}}]`).join(' + ');
  return `STYLE PACK: ${{terms}}\\nPROMPT TOKENS: ${{tokens.join(', ')}}`;
}}

function render() {{
  const q = qEl.value.trim().toLowerCase();
  const terms = q ? q.split(/\\s+/) : [];
  const subVal = subSel.value;
  const hideArchival = excludeArchivalEl.checked && activeTier !== 'archival_opt_in' && activeDomain !== '12';

  lastFiltered = DATA.rows.filter(r => {{
    const tier = DATA.tiers[r[2]];
    if (hideArchival && tier === 'archival_opt_in') return false;
    if (activeDomain && r[1] !== activeDomain) return false;
    if (activeTier && tier !== activeTier) return false;
    if (subVal && DATA.subcats[r[3]] !== subVal) return false;
    if (!terms.length) return true;
    const hay = (r[0]+' '+DATA.subcats[r[3]]+' '+r[4]+' '+r[5]+' '+r[6]+' '+r[7]+' '+r[8]+' '+r[10]).toLowerCase();
    return terms.every(t => hay.includes(t));
  }});

  const limit = 180;
  const shown = lastFiltered.slice(0, limit);
  const archivalNote = hideArchival ? ' · Archival Opt-In hidden' : ' · Archival Opt-In included';
  countEl.textContent = `Showing ${{shown.length}} of ${{lastFiltered.length.toLocaleString()}} matching terms (total ${{DATA.rows.length.toLocaleString()}}${{archivalNote}})` +
    (lastFiltered.length > limit ? ' — refine query to narrow' : '');

  gridEl.innerHTML = shown.map(r => {{
    const tier = DATA.tiers[r[2]];
    const sub = DATA.subcats[r[3]];
    const isPicked = pickedIds.has(r[0]);
    const pairsArr = r[8] ? r[8].split('|') : [];
    const avoidArr = r[9] ? r[9].split('|') : [];
    const tokArr = r[10] ? r[10].split('|') : [];
    const toks = tokArr.map(t => `<span class="tok" data-tok="${{esc(t)}}">${{esc(t)}}</span>`).join('');
    return `<article class="card${{isPicked?' picked':''}}" data-id="${{r[0]}}">
      <div class="card-top">
        <div class="term">${{esc(r[4])}}</div>
        <span class="id-tag">${{r[0]}}</span>
      </div>
      <div class="meta-line">
        <span class="tbadge t-${{tier}}">${{TIER_LABELS[tier]}}</span>
        <span>D${{r[1]}} · ${{esc(sub)}}</span>
      </div>
      <div class="def">${{esc(r[5])}}</div>
      <div class="mech">${{esc(r[6])}}</div>
      <div class="params">Params: ${{esc(r[7])}}</div>
      <div class="kv-row"><strong>Pairs well:</strong> ${{esc(pairsArr.join(' · '))}}</div>
      <div class="kv-row"><strong>Avoid with:</strong> ${{esc(avoidArr.join(' · '))}}</div>
      <div class="tokens">${{toks}}</div>
    </article>`;
  }}).join('');
}}

function renderPresets() {{
  const pq = presetSearchEl.value.trim().toLowerCase();
  const hideArch = excludeArchivalEl.checked;
  const list = DATA.presets.filter(p => {{
    if (hideArch && p.fidelity_tier === 'archival_opt_in' && !pq) return false;
    if (!pq) return true;
    const hay = `${{p.id}} ${{p.name}} ${{p.category}} ${{p.fidelity_tier}} ${{p.film_stock_or_art_basis}} ${{p.lens_optics}} ${{p.lighting_and_color}} ${{(p.recommended_subjects||[]).join(' ')}}`.toLowerCase();
    return pq.split(/\\s+/).every(t => hay.includes(t));
  }});

  if (!list.length) {{
    drawerBodyEl.innerHTML = '<div style="color:var(--muted);padding:12px;">No matching presets. Uncheck "Exclude Archival Opt-In" to inspect archival presets.</div>';
    return;
  }}

  drawerBodyEl.innerHTML = list.map(p => {{
    const u = p.shader_uniforms || {{}};
    const uCells = Object.entries(u).map(([k, v]) => `<div>${{esc(k)}}: <b>${{v}}</b></div>`).join('');
    const refs = (p.lexicon_refs || []).map(rid => {{
      const row = rowById.get(rid);
      const label = row ? `${{rid}} ${{row[4]}}` : rid;
      return `<span class="ref-chip" data-ref="${{esc(rid)}}">${{esc(label)}}</span>`;
    }}).join('');
    return `<section class="preset-card">
      <div class="preset-top">
        <div>
          <div class="preset-title">${{esc(p.name)}}</div>
          <div class="meta-line" style="margin-top:3px;">
            <span class="tbadge t-${{p.fidelity_tier}}">${{TIER_LABELS[p.fidelity_tier] || p.fidelity_tier}}</span>
            <span>${{esc(p.id)}} · ${{esc(p.category)}}</span>
          </div>
        </div>
        <div style="display:flex;gap:5px;">
          <button data-copy-preset="${{esc(p.id)}}" class="primary">Copy Prompt</button>
          <button data-copy-json="${{esc(p.id)}}">JSON</button>
        </div>
      </div>
      <div class="kv-row"><strong>Basis:</strong> ${{esc(p.film_stock_or_art_basis)}}</div>
      <div class="kv-row"><strong>Optics:</strong> ${{esc(p.lens_optics)}}</div>
      <div class="kv-row"><strong>Lighting &amp; Color:</strong> ${{esc(p.lighting_and_color)}}</div>
      <div class="kv-row"><strong>Subjects:</strong> ${{esc((p.recommended_subjects||[]).join(' · '))}}</div>
      <div class="uniform-grid">${{uCells}}</div>
      <div>${{refs}}</div>
    </section>`;
  }}).join('');
}}

function setDrawer(open) {{
  drawerEl.classList.toggle('open', open);
  backdropEl.classList.toggle('open', open);
  if (open) renderPresets();
}}

domainPillsEl.addEventListener('click', e => {{
  const btn = e.target.closest('[data-dom]');
  if (!btn) return;
  activeDomain = btn.dataset.dom;
  if (activeDomain === '12') excludeArchivalEl.checked = false;
  buildDomainPills();
  rebuildSubcats();
  render();
}});

tierPillsEl.addEventListener('click', e => {{
  const btn = e.target.closest('[data-tier]');
  if (!btn) return;
  activeTier = btn.dataset.tier;
  if (activeTier === 'archival_opt_in') excludeArchivalEl.checked = false;
  buildTierPills();
  render();
}});

gridEl.addEventListener('click', e => {{
  const tok = e.target.closest('[data-tok]');
  if (tok) {{
    e.stopPropagation();
    qEl.value = tok.dataset.tok;
    render();
    return;
  }}
  const card = e.target.closest('.card');
  if (!card) return;
  const id = card.dataset.id;
  if (pickedIds.has(id)) pickedIds.delete(id); else pickedIds.add(id);
  card.classList.toggle('picked', pickedIds.has(id));
  updateBasket();
}});

drawerBodyEl.addEventListener('click', e => {{
  const ref = e.target.closest('[data-ref]');
  if (ref) {{
    const rid = ref.dataset.ref;
    const row = rowById.get(rid);
    if (row && DATA.tiers[row[2]] === 'archival_opt_in') excludeArchivalEl.checked = false;
    qEl.value = rid;
    activeDomain = "";
    activeTier = "";
    buildDomainPills();
    buildTierPills();
    rebuildSubcats();
    render();
    setDrawer(false);
    return;
  }}
  const cp = e.target.closest('[data-copy-preset]');
  if (cp) {{
    const p = DATA.presets.find(x => x.id === cp.dataset.copyPreset);
    if (p) {{
      const txt = `${{p.name}} (${{p.category}}) — ${{p.film_stock_or_art_basis}}; ${{p.lens_optics}}; ${{p.lighting_and_color}}`;
      copyText(txt, `Copied prompt for ${{p.name}}`);
    }}
    return;
  }}
  const cj = e.target.closest('[data-copy-json]');
  if (cj) {{
    const p = DATA.presets.find(x => x.id === cj.dataset.copyJson);
    if (p) copyText(JSON.stringify(p, null, 2), `Copied JSON for ${{p.id}}`);
  }}
}});

qEl.addEventListener('input', render);
subSel.addEventListener('change', render);
excludeArchivalEl.addEventListener('change', () => {{
  if (excludeArchivalEl.checked && activeTier === 'archival_opt_in') {{
    activeTier = '';
    buildTierPills();
  }}
  render();
  if (drawerEl.classList.contains('open')) renderPresets();
}});
presetSearchEl.addEventListener('input', renderPresets);

document.getElementById('openPresets').addEventListener('click', () => setDrawer(true));
document.getElementById('closePresets').addEventListener('click', () => setDrawer(false));
backdropEl.addEventListener('click', () => setDrawer(false));
document.addEventListener('keydown', e => {{ if (e.key === 'Escape') setDrawer(false); }});

document.getElementById('copyPackBtn').addEventListener('click', () => {{
  const rows = pickedIds.size ? [...pickedIds].map(id => rowById.get(id)).filter(Boolean) : lastFiltered.slice(0, 12);
  if (!rows.length) return showToast('No visible terms to copy');
  copyText(buildPromptPackText(rows), `Copied Style Prompt Pack (${{rows.length}} terms)`);
}});

document.getElementById('copySelected').addEventListener('click', () => {{
  const rows = [...pickedIds].map(id => rowById.get(id)).filter(Boolean);
  copyText(buildPromptPackText(rows), `Copied Selected Style Prompt Pack (${{rows.length}} terms)`);
}});

document.getElementById('clearSelected').addEventListener('click', () => {{
  pickedIds.clear();
  updateBasket();
  render();
}});

document.getElementById('resetBtn').addEventListener('click', () => {{
  qEl.value = '';
  activeDomain = '';
  activeTier = '';
  excludeArchivalEl.checked = true;
  buildDomainPills();
  buildTierPills();
  rebuildSubcats();
  subSel.value = '';
  render();
}});

buildDomainPills();
buildTierPills();
rebuildSubcats();
render();
</script>
</body>
</html>
"""


def build(strict_source: bool = False) -> dict[str, Any]:
    DOMAINS_DIR.mkdir(parents=True, exist_ok=True)
    files = sorted(glob.glob(str(DATA_DIR / "domain_*.json")))
    if not files:
        print("ERROR: No domain_*.json source files found in data/", file=sys.stderr)
        sys.exit(1)

    seen_exact: dict[str, dict[str, Any]] = {}
    seen_canon: dict[str, dict[str, Any]] = {}
    duplicates: list[tuple[str, str, str, str]] = []
    domains_clean: list[dict[str, Any]] = []
    all_entries: list[dict[str, Any]] = []
    raw_total = 0

    for fp in files:
        doc = json.loads(Path(fp).read_text(encoding="utf-8"))
        did = str(doc["domain_id"]).zfill(2)
        if did not in EXPECTED_DOMAINS:
            raise ValueError(f"Unexpected domain_id {did!r} in {Path(fp).name}")
        md_filename, default_dname = EXPECTED_DOMAINS[did]
        dname = str(doc.get("domain_name") or default_dname).strip()
        ddesc = str(doc.get("description") or "").strip()
        entries: list[dict[str, Any]] = []
        if isinstance(doc.get("entries"), list):
            entries = doc["entries"]
        elif isinstance(doc.get("subcategories"), dict):
            for sc_name, rows in doc["subcategories"].items():
                for row in rows:
                    entries.append({
                        "term": row[0],
                        "subcategory": sc_name,
                        "fidelity_tier": TIER_CODE_MAP.get(row[1], row[1]),
                        "definition": row[2],
                        "optical_or_shader_mechanism": row[3],
                        "key_parameters": row[4],
                        "pairs_well_with": row[5],
                        "avoid_with": row[6],
                        "prompt_tokens": row[7],
                    })
        raw_total += len(entries)

        clean_entries: list[dict[str, Any]] = []
        seq = 0
        for raw in entries:
            for field in REQUIRED_ENTRY_FIELDS:
                if field not in raw:
                    raise ValueError(f"Missing field {field!r} in domain {did}: {raw.get('term')!r}")

            term = " ".join(str(raw["term"]).strip().split())
            if not term:
                continue

            tier = str(raw["fidelity_tier"]).strip()
            if tier not in VALID_TIERS:
                raise ValueError(f"Invalid fidelity_tier {tier!r} on term {term!r}")
            if did == "12" and tier != "archival_opt_in":
                raise ValueError(f"Domain 12 term {term!r} must have fidelity_tier='archival_opt_in', got {tier!r}")
            if did != "12" and tier == "archival_opt_in":
                raise ValueError(f"Non-Domain-12 term {term!r} (D{did}) cannot have fidelity_tier='archival_opt_in'")

            exact_k = term.lower()
            canon_k = norm_key(term)
            if exact_k in seen_exact or canon_k in seen_canon:
                prev = seen_exact.get(exact_k) or seen_canon[canon_k]
                duplicates.append((term, did, prev["term"], prev["domain_id"]))
                if strict_source:
                    raise ValueError(f"Duplicate term detected: {term!r} (D{did}) duplicates {prev['term']!r} (D{prev['domain_id']})")
                continue

            seq += 1
            rec = {
                "id": f"FX-{did}-{seq:03d}",
                "term": term,
                "domain_id": did,
                "domain_name": dname,
                "subcategory": " ".join(str(raw["subcategory"]).strip().split()) or "General",
                "fidelity_tier": tier,
                "definition": " ".join(str(raw["definition"]).strip().split()),
                "optical_or_shader_mechanism": " ".join(str(raw["optical_or_shader_mechanism"]).strip().split()),
                "key_parameters": " ".join(str(raw["key_parameters"]).strip().split()),
                "pairs_well_with": clean_str_list(raw["pairs_well_with"]),
                "avoid_with": clean_str_list(raw["avoid_with"]),
                "prompt_tokens": clean_str_list(raw["prompt_tokens"]),
            }
            if not rec["definition"] or not rec["optical_or_shader_mechanism"] or not rec["key_parameters"]:
                raise ValueError(f"Empty technical description on term {term!r} (D{did})")
            if not rec["pairs_well_with"] or not rec["avoid_with"] or not rec["prompt_tokens"]:
                raise ValueError(f"Empty list metadata on term {term!r} (D{did})")

            seen_exact[exact_k] = rec
            seen_canon[canon_k] = rec
            clean_entries.append(rec)
            all_entries.append(rec)

        domains_clean.append({
            "domain_id": did,
            "domain_name": dname,
            "md_file": md_filename,
            "description": ddesc,
            "count": len(clean_entries),
            "entries": clean_entries,
        })

    # Assert 0 exact duplicates (case-insensitive) in compiled output
    lower_terms = [e["term"].lower() for e in all_entries]
    assert len(lower_terms) == len(set(lower_terms)), "Exact duplicate terms remain in compiled lexicon!"
    assert len(domains_clean) == 12, f"Expected 12 domains, found {len(domains_clean)}"

    tier_counts = dict(sorted(Counter(e["fidelity_tier"] for e in all_entries).items()))
    grl_overlap = compute_grl_overlap(all_entries)

    stats = {
        "raw_entries_loaded": raw_total,
        "duplicates_removed": len(duplicates),
        "unique_verified_entries": len(all_entries),
        "domain_count": len(domains_clean),
        "subcategory_count": len({(e["domain_id"], e["subcategory"]) for e in all_entries}),
        "tier_counts": tier_counts,
        "game_rendering_lexicon_overlap": grl_overlap,
    }

    # 1. Master JSON (compact-clean formatting to stay well below GitHub file size limit)
    master = {
        "title": "Teleion Cinema Styles, Visual Looks, Optical Effects & Procedural FX Lexicon",
        "version": "1.0.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "stats": stats,
        "domains": [
            {
                "domain_id": d["domain_id"],
                "domain_name": d["domain_name"],
                "md_file": f"domains/{d['md_file']}",
                "description": d["description"],
                "count": d["count"],
            }
            for d in domains_clean
        ],
        "entries": all_entries,
    }
    json_path = ROOT / "styles_effects_lexicon.json"
    with json_path.open("w", encoding="utf-8") as f:
        header = {k: v for k, v in master.items() if k != "entries"}
        header_str = json.dumps(header, indent=2, ensure_ascii=False)
        f.write(header_str[:-2] + ',\n  "entries": [\n')
        for idx, rec in enumerate(all_entries):
            comma = "," if idx < len(all_entries) - 1 else ""
            f.write(json.dumps(rec, ensure_ascii=False, separators=(",", ":")) + comma + "\n")
        f.write("  ]\n}\n")

    # 2. Master CSV
    csv_path = ROOT / "styles_effects_lexicon.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "id", "term", "domain_id", "domain_name", "subcategory", "fidelity_tier",
            "definition", "optical_or_shader_mechanism", "key_parameters",
            "pairs_well_with", "avoid_with", "prompt_tokens",
        ])
        for e in all_entries:
            writer.writerow([
                e["id"], e["term"], e["domain_id"], e["domain_name"], e["subcategory"],
                e["fidelity_tier"], e["definition"], e["optical_or_shader_mechanism"],
                e["key_parameters"], "; ".join(e["pairs_well_with"]),
                "; ".join(e["avoid_with"]), ", ".join(e["prompt_tokens"]),
            ])

    # 3. 12 Domain Markdown Books
    for d in domains_clean:
        md_path = DOMAINS_DIR / d["md_file"]
        by_sub: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for e in d["entries"]:
            by_sub[e["subcategory"]].append(e)

        lines = [
            f"# Domain {d['domain_id']}: {d['domain_name']}",
            "",
            f"> **{d['count']} unique terms** across **{len(by_sub)} subcategories**.",
        ]
        if d["description"]:
            lines.append(f">\n> {d['description']}")
        if d["domain_id"] == "12":
            lines.append(">\n> **Guardrail (`archival_opt_in`):** All entries in Domain 12 are opt-in archival, broadcast-tape, thermal, or retro aesthetics and are excluded from default photoreal recommendations.")
        lines.append("\n## Subcategories\n")
        for sc, items in by_sub.items():
            lines.append(f"- **{sc}** ({len(items)})")
        lines.append("\n---\n")

        for sc, items in by_sub.items():
            lines.append(f"## {sc} ({len(items)})\n")
            lines.append("| ID | Term | Tier | Definition | Optical / Shader Mechanism | Key Parameters | Pairs Well With |")
            lines.append("|---|---|---|---|---|---|---|")
            for e in items:
                def esc_md(val: str) -> str:
                    return val.replace("|", "\\|").replace("\n", " ")

                lines.append(
                    f"| `{e['id']}` | **{esc_md(e['term'])}** | `{e['fidelity_tier']}` "
                    f"| {esc_md(e['definition'])} | {esc_md(e['optical_or_shader_mechanism'])} "
                    f"| `{esc_md(e['key_parameters'])}` | {esc_md(', '.join(e['pairs_well_with']))} |"
                )
            lines.append("")

        md_path.write_text("\n".join(lines), encoding="utf-8")

    # 4. Master A-Z Index
    sorted_az = sorted(all_entries, key=lambda x: x["term"].lower())
    by_letter: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for e in sorted_az:
        ch = e["term"][0].upper()
        letter = ch if ch.isalpha() else "0-9"
        by_letter[letter].append(e)

    az_lines = [
        f"# Cinema Styles, Visual Looks & FX Master A–Z Index ({len(all_entries):,} Unique Terms)",
        "",
        "Domains: " + " · ".join(f"[D{d['domain_id']}](domains/{d['md_file']})" for d in domains_clean),
        "",
        "Jump: " + " · ".join(f"[{k}](#{k.lower()})" for k in sorted(by_letter.keys())),
        "",
    ]
    for letter in sorted(by_letter.keys()):
        items = by_letter[letter]
        az_lines.append(f"## {letter} ({len(items)})\n")
        for e in items:
            az_lines.append(
                f"- `{e['id']}` **{e['term']}** — D{e['domain_id']} · `{e['fidelity_tier']}` · *{e['subcategory']}*"
            )
        az_lines.append("")

    index_path = ROOT / "STYLES_AND_EFFECTS_MASTER_INDEX.md"
    index_path.write_text("\n".join(az_lines), encoding="utf-8")

    # 5. Offline Zero-CDN Explorer (Open.html)
    presets = load_presets_optional()
    open_html_path = ROOT / "Open.html"
    open_html_path.write_text(build_open_html(domains_clean, all_entries, presets, stats), encoding="utf-8")

    print(f"Built Cinema Styles & FX Lexicon: {len(all_entries):,} unique terms across {len(domains_clean)} domains")
    print(f"  Exact/canonical duplicates removed: {len(duplicates)}")
    print(f"  Fidelity tiers: {tier_counts}")
    if grl_overlap["available"]:
        print(
            f"  Cross-overlap vs game_rendering_lexicon.json ({grl_overlap['reference_term_count']} terms): "
            f"exact={grl_overlap['exact_overlap_count']}, canonical={grl_overlap['canonical_overlap_count']} "
            f"({grl_overlap['overlap_rate_pct']}%)"
        )
    else:
        print("  Cross-overlap vs game_rendering_lexicon.json: standalone mode (sibling file not present)")
    for d in domains_clean:
        print(f"  D{d['domain_id']} | {d['count']:3d} | {d['md_file']}")
    print(f"  Presets embedded in Open.html: {len(presets)}")
    for artifact in (json_path, csv_path, index_path, open_html_path):
        print(f"  {artifact.name}: {artifact.stat().st_size / 1024:.1f} KiB")

    return master


def main() -> None:
    ap = argparse.ArgumentParser(description="Build and deduplicate the Teleion Cinema Styles & FX Lexicon.")
    ap.add_argument("--strict-source", action="store_true", help="Fail immediately if source data contains any duplicate terms.")
    args = ap.parse_args()
    build(strict_source=args.strict_source)


if __name__ == "__main__":
    main()
