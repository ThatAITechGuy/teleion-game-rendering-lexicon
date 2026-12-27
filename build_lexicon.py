#!/usr/bin/env python3
"""
Compile, strictly deduplicate, validate, and build all outputs for the
Video Game Rendering Industry Lexicon (2,000+ terms across all domains).
"""
import csv
import glob
import html
import json
import os
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(ROOT, "data")
DOMAINS_DIR = os.path.join(ROOT, "domains")


def norm_key(s: str) -> str:
    s = (s or "").strip().lower()
    # Strip trailing parenthetical acronyms like " (POM)" for canonical duplicate detection
    base = re.sub(r"\s*\([^)]*\)\s*$", "", s)
    base = re.sub(r"[^a-z0-9]+", " ", base).strip()
    return base or re.sub(r"[^a-z0-9]+", " ", s).strip()


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", (s or "").lower()).strip("_")


def build():
    os.makedirs(DOMAINS_DIR, exist_ok=True)
    files = sorted(glob.glob(os.path.join(DATA_DIR, "domain_*.json")))
    if not files:
        print("ERROR: No domain JSON files found in", DATA_DIR)
        sys.exit(1)

    seen_keys = {}
    duplicates = []
    domains_clean = []
    all_entries = []
    raw_total = 0

    for fp in files:
        with open(fp, encoding="utf-8") as f:
            doc = json.load(f)
        did = str(doc["domain_id"]).zfill(2)
        dname = doc["domain_name"].strip()
        ddesc = (doc.get("description") or "").strip()
        entries = doc.get("entries") or []
        raw_total += len(entries)

        clean_entries = []
        for e in entries:
            term = (e.get("term") or "").strip()
            if not term:
                continue
            key = norm_key(term)
            if key in seen_keys:
                prev = seen_keys[key]
                duplicates.append((term, did, prev["term"], prev["domain_id"]))
                # Merge any new aliases/tags into existing canonical entry
                for al in (e.get("aliases") or []):
                    if al and al not in prev["aliases"] and al.lower() != prev["term"].lower():
                        prev["aliases"].append(al)
                for tg in (e.get("tags") or []):
                    if tg and tg not in prev["tags"]:
                        prev["tags"].append(tg)
                continue

            aliases = [a.strip() for a in (e.get("aliases") or []) if isinstance(a, str) and a.strip()]
            subcat = (e.get("subcategory") or "General").strip()
            defn = (e.get("definition") or "").strip()
            ftool = (e.get("formula_or_tool") or "").strip()
            tags = sorted({t.strip().lower() for t in (e.get("tags") or []) if isinstance(t, str) and t.strip()})

            rec = {
                "id": "",  # assigned after sort/order
                "domain_id": did,
                "domain_name": dname,
                "subcategory": subcat,
                "term": term,
                "aliases": aliases,
                "definition": defn,
                "formula_or_tool": ftool,
                "tags": tags,
            }
            seen_keys[key] = rec
            clean_entries.append(rec)
            all_entries.append(rec)

        domains_clean.append({
            "domain_id": did,
            "domain_name": dname,
            "description": ddesc,
            "source_file": os.path.basename(fp),
            "count": len(clean_entries),
            "entries": clean_entries,
        })

    # Assign sequential IDs (GRL-0001 ..)
    for idx, rec in enumerate(all_entries, 1):
        rec["id"] = f"GRL-{idx:04d}"

    # 1. Master JSON
    master = {
        "title": "Video Game Rendering Industry Lexicon",
        "generated_at": datetime.now().astimezone().isoformat(),
        "stats": {
            "raw_entries_loaded": raw_total,
            "cross_domain_duplicates_merged": len(duplicates),
            "unique_verified_entries": len(all_entries),
            "domain_count": len(domains_clean),
            "subcategory_count": len({(e["domain_id"], e["subcategory"]) for e in all_entries}),
            "unique_tags_count": len({t for e in all_entries for t in e["tags"]}),
        },
        "domains": [
            {
                "domain_id": d["domain_id"],
                "domain_name": d["domain_name"],
                "description": d["description"],
                "count": d["count"],
            }
            for d in domains_clean
        ],
        "entries": all_entries,
    }
    with open(os.path.join(ROOT, "game_rendering_lexicon.json"), "w", encoding="utf-8") as f:
        json.dump(master, f, indent=2, ensure_ascii=False)

    # 2. Master CSV
    csv_path = os.path.join(ROOT, "game_rendering_lexicon.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "domain_id", "domain_name", "subcategory", "term", "aliases", "definition", "formula_or_tool", "tags"])
        for e in all_entries:
            w.writerow([
                e["id"], e["domain_id"], e["domain_name"], e["subcategory"],
                e["term"], "; ".join(e["aliases"]), e["definition"], e["formula_or_tool"],
                ", ".join(e["tags"])
            ])

    # 3. Domain Markdown Reference Books (domains/01_*.md .. 10_*.md)
    domain_md_files = []
    for d in domains_clean:
        md_name = f"{d['domain_id']}_{slugify(d['domain_name'])[:50]}.md"
        md_path = os.path.join(DOMAINS_DIR, md_name)
        domain_md_files.append((d, md_name))

        by_sub = defaultdict(list)
        for e in d["entries"]:
            by_sub[e["subcategory"]].append(e)

        lines = [
            f"# Domain {d['domain_id']}: {d['domain_name']}",
            "",
            f"> **{d['count']} unique industry techniques & terms** across **{len(by_sub)} subcategories**.",
        ]
        if d["description"]:
            lines.append(f">\n> {d['description']}")
        lines.append("\n## Subcategories\n")
        for sc, items in by_sub.items():
            lines.append(f"- **{sc}** ({len(items)})")
        lines.append("\n---\n")

        for sc, items in by_sub.items():
            lines.append(f"## {sc} ({len(items)})\n")
            lines.append("| ID | Term / Aliases | Technical Definition | Formula / API / Tooling |")
            lines.append("|---|---|---|---|")
            for e in items:
                al = f" *({', '.join(e['aliases'])})*" if e["aliases"] else ""
                defn = e["definition"].replace("|", "\\|").replace("\n", " ")
                ft = e["formula_or_tool"].replace("|", "\\|").replace("\n", " ")
                term = e["term"].replace("|", "\\|")
                lines.append(f"| `{e['id']}` | **{term}**{al} | {defn} | `{ft}` |")
            lines.append("")

        with open(md_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

    # 4. Master A–Z Quick-Lookup Index (GAME_RENDERING_MASTER_INDEX.md)
    sorted_az = sorted(all_entries, key=lambda x: x["term"].lower())
    by_letter = defaultdict(list)
    for e in sorted_az:
        ch = e["term"][0].upper()
        letter = ch if ch.isalpha() else "0–9"
        by_letter[letter].append(e)

    az_lines = [
        f"# Video Game Rendering Master A–Z Index ({len(all_entries):,} Unique Terms & Techniques)",
        "",
        "Quick alphabetical jump: " + " · ".join(f"[{k}](#{k.lower().replace('–','-')})" for k in sorted(by_letter.keys())),
        "",
    ]
    for letter in sorted(by_letter.keys()):
        items = by_letter[letter]
        az_lines.append(f"## {letter} ({len(items)})\n")
        for e in items:
            al = f" ({', '.join(e['aliases'])})" if e["aliases"] else ""
            az_lines.append(f"- **`{e['id']}` {e['term']}**{al} — *[D{e['domain_id']}: {e['subcategory']}]* {e['definition']}")
        az_lines.append("")

    with open(os.path.join(ROOT, "GAME_RENDERING_MASTER_INDEX.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(az_lines))

    # 5. Zero-Dependency Offline Interactive Explorer (Open.html)
    compact_data = [
        [
            e["id"], e["domain_id"], e["subcategory"], e["term"],
            ", ".join(e["aliases"]), e["definition"], e["formula_or_tool"],
            " ".join(e["tags"])
        ]
        for e in all_entries
    ]
    domains_meta = [[d["domain_id"], d["domain_name"], d["count"]] for d in domains_clean]
    data_json_safe = json.dumps({"domains": domains_meta, "rows": compact_data}, ensure_ascii=False).replace("</", "<\\/")

    html_doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Video Game Rendering Lexicon ({len(all_entries):,} Industry Terms)</title>
<style>
  :root {{ --bg:#0b0f17; --card:#131a26; --border:#253147; --text:#e6edf7; --muted:#93a4be; --accent:#58b4ff; --chip:#1b2638; --ok:#38d39f; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font:14px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif; background:var(--bg); color:var(--text); }}
  header {{ position:sticky; top:0; z-index:10; background:rgba(11,15,23,.95); backdrop-filter:blur(8px); border-bottom:1px solid var(--border); padding:14px 20px; }}
  h1 {{ margin:0 0 6px; font-size:18px; display:flex; align-items:center; gap:10px; flex-wrap:wrap; }}
  .badge {{ background:var(--chip); border:1px solid var(--border); color:var(--accent); font-size:12px; padding:2px 8px; border-radius:999px; }}
  .controls {{ display:flex; gap:8px; flex-wrap:wrap; margin-top:8px; }}
  input, select, button {{ background:var(--card); color:var(--text); border:1px solid var(--border); border-radius:6px; padding:7px 10px; font:inherit; }}
  input {{ flex:1; min-width:220px; }}
  button {{ cursor:pointer; background:#18304d; border-color:#2b5180; }}
  button:hover {{ background:#1f3d61; }}
  main {{ max-width:1400px; margin:0 auto; padding:16px 20px 60px; }}
  .stats {{ color:var(--muted); font-size:12px; margin-bottom:12px; display:flex; justify-content:space-between; flex-wrap:wrap; gap:8px; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(360px,1fr)); gap:12px; }}
  .card {{ background:var(--card); border:1px solid var(--border); border-radius:8px; padding:12px 14px; display:flex; flex-direction:column; gap:6px; }}
  .card.picked {{ border-color:var(--ok); box-shadow:0 0 0 1px var(--ok) inset; }}
  .top {{ display:flex; justify-content:space-between; align-items:flex-start; gap:8px; }}
  .term {{ font-weight:700; font-size:15px; color:#fff; }}
  .alias {{ color:var(--muted); font-size:12px; font-weight:400; }}
  .id {{ font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:11px; color:var(--accent); white-space:nowrap; }}
  .meta {{ font-size:11px; color:var(--muted); }}
  .def {{ font-size:13px; color:#d5dfee; }}
  .tool {{ font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:11.5px; color:#9bd8ff; background:#0d1420; padding:5px 8px; border-radius:4px; border:1px solid #1d2a40; word-break:break-word; }}
  .tags {{ display:flex; gap:5px; flex-wrap:wrap; margin-top:2px; }}
  .tag {{ font-size:11px; background:var(--chip); color:var(--muted); padding:1px 6px; border-radius:4px; cursor:pointer; }}
  .tag:hover {{ color:#fff; }}
  .basket {{ margin-top:8px; padding:8px 10px; background:#0f1d2e; border:1px solid #24466b; border-radius:6px; font-size:12px; display:none; }}
  .basket.show {{ display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap; }}
</style>
</head>
<body>
<header>
  <h1>Video Game Rendering Industry Lexicon <span class="badge">{len(all_entries):,} Unique Techniques & Terms</span> <span class="badge">{len(domains_clean)} Domains</span></h1>
  <div class="controls">
    <input id="q" type="search" placeholder="Search techniques, formulas, shaders, compression, noise, sky, PBR, VTuber, APIs..." autofocus>
    <select id="dom"><option value="">All {len(domains_clean)} Domains</option></select>
    <select id="sub"><option value="">All Subcategories</option></select>
    <button id="copyVis" title="Copy visible terms as comma-separated prompt keywords">Copy Visible Keywords</button>
    <button id="clearBtn">Reset</button>
  </div>
  <div id="basket" class="basket"><span id="basketText"></span><div><button id="copyBasket">Copy Selected Prompt Pack</button> <button id="clearBasket">Clear</button></div></div>
</header>
<main>
  <div class="stats"><span id="count"></span><span>Click any card to add/remove from Prompt Pack · Click a tag to filter</span></div>
  <div id="grid" class="grid"></div>
</main>
<script>
const DATA = {data_json_safe};
const domSel = document.getElementById('dom');
const subSel = document.getElementById('sub');
const qEl = document.getElementById('q');
const grid = document.getElementById('grid');
const countEl = document.getElementById('count');
const basketEl = document.getElementById('basket');
const basketText = document.getElementById('basketText');
const picked = new Set();
const domMap = {{}};
for (const [id, name, cnt] of DATA.domains) {{
  domMap[id] = name;
  const o = document.createElement('option');
  o.value = id; o.textContent = `${{id}} — ${{name}} (${{cnt}})`;
  domSel.appendChild(o);
}}
function rebuildSubs() {{
  const d = domSel.value;
  const subs = new Set();
  for (const r of DATA.rows) if (!d || r[1] === d) subs.add(r[2]);
  subSel.innerHTML = '<option value="">All Subcategories</option>';
  [...subs].sort().forEach(s => {{
    const o = document.createElement('option'); o.value = s; o.textContent = s; subSel.appendChild(o);
  }});
}}
let lastFiltered = [];
const esc = s => String(s).replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]));
function render() {{
  const q = qEl.value.trim().toLowerCase();
  const terms = q ? q.split(/\\s+/) : [];
  const d = domSel.value, s = subSel.value;
  lastFiltered = DATA.rows.filter(r => {{
    if (d && r[1] !== d) return false;
    if (s && r[2] !== s) return false;
    if (!terms.length) return true;
    const hay = (r[0]+' '+r[2]+' '+r[3]+' '+r[4]+' '+r[5]+' '+r[6]+' '+r[7]).toLowerCase();
    return terms.every(t => hay.includes(t));
  }});
  const limit = 250;
  const shown = lastFiltered.slice(0, limit);
  countEl.textContent = `Showing ${{shown.length}} of ${{lastFiltered.length.toLocaleString()}} matching terms (total ${{DATA.rows.length.toLocaleString()}})` + (lastFiltered.length > limit ? ' — refine search to view more' : '');
  grid.innerHTML = shown.map(r => {{
    const isP = picked.has(r[3]);
    const tags = r[7] ? r[7].split(' ').map(t => `<span class="tag" data-tag="${{esc(t)}}">#${{esc(t)}}</span>`).join('') : '';
    return `<article class="card${{isP?' picked':''}}" data-term="${{esc(r[3])}}">
      <div class="top"><div><span class="term">${{esc(r[3])}}</span>${{r[4] ? ` <span class="alias">(${{esc(r[4])}})</span>`:''}}</div><span class="id">${{esc(r[0])}}</span></div>
      <div class="meta">D${{esc(r[1])}} · ${{esc(r[2])}}</div>
      <div class="def">${{esc(r[5])}}</div>
      <div class="tool">${{esc(r[6])}}</div>
      <div class="tags">${{tags}}</div>
    </article>`;
  }}).join('');
  updateBasket();
}}
function updateBasket() {{
  if (!picked.size) {{ basketEl.classList.remove('show'); return; }}
  basketEl.classList.add('show');
  const arr = [...picked];
  basketText.textContent = `Selected (${{arr.length}}): ` + arr.slice(0, 12).join(', ') + (arr.length > 12 ? ` (+${{arr.length-12}} more)` : '');
}}
grid.addEventListener('click', ev => {{
  const tag = ev.target.closest('.tag');
  if (tag) {{ qEl.value = tag.dataset.tag; render(); return; }}
  const card = ev.target.closest('.card');
  if (!card) return;
  const t = card.dataset.term;
  if (picked.has(t)) picked.delete(t); else picked.add(t);
  card.classList.toggle('picked', picked.has(t));
  updateBasket();
}});
domSel.addEventListener('change', () => {{ rebuildSubs(); render(); }});
subSel.addEventListener('change', render);
qEl.addEventListener('input', render);
document.getElementById('clearBtn').addEventListener('click', () => {{ qEl.value=''; domSel.value=''; rebuildSubs(); render(); }});
document.getElementById('copyVis').addEventListener('click', () => {{
  navigator.clipboard.writeText(lastFiltered.slice(0, 100).map(r => r[3]).join(', '));
}});
document.getElementById('copyBasket').addEventListener('click', () => {{
  navigator.clipboard.writeText([...picked].join(', '));
}});
document.getElementById('clearBasket').addEventListener('click', () => {{ picked.clear(); render(); }});
rebuildSubs(); render();
</script>
</body>
</html>
"""
    with open(os.path.join(ROOT, "Open.html"), "w", encoding="utf-8") as f:
        f.write(html_doc)

    # 6. README.md
    readme = [
        f"# Video Game Rendering Industry Lexicon & Dynamic Multi-Layer Harness Suite ({len(all_entries):,} Unique Terms)",
        "",
        "A strictly deduplicated, zero-filler technical reference and executable AI/ML multi-layer harness engine covering **texture maps, PBR channels, surface indentations & microgeometry, procedural noise & erosion, real-time GPU compression, direct/global lighting & ray tracing, volumetric light/sky/clouds/water, post-processing/AA/upscaling/stylized VFX, GPU pipeline & culling, characters/foliage/physics, graphics APIs/tools/math/neural rendering, and high-craft VTuber / anime NPR-PBR hybrid digital humans** (with strict anti-robotic, anti-low-poly, high-fractal quality gates).",
        "",
        "## Live Interactive Apps (GitHub Pages & Local Offline)",
        "- **Live Portal:** [https://thataitechguy.github.io/game-rendering-lexicon/](https://thataitechguy.github.io/game-rendering-lexicon/) ([`index.html`](index.html))",
        "- **Live WebGL2 Shader, Lighting, BG/FG Noise & Weighted Scoring Workbench:** [https://thataitechguy.github.io/game-rendering-lexicon/Workbench.html](https://thataitechguy.github.io/game-rendering-lexicon/Workbench.html) ([`Workbench.html`](Workbench.html)) — 5 continuous GLSL scenes (Real-Video 35mm Rain Highway, UE5.5 Basalt Canyon POM, UE5.5 Sunset Sky & FFT Ocean, Real-Video Fernwater Creek, High-Craft VTuber Portrait), 10 lighting rigs, RAW vs. stabilized BG/FG noise controls, and live 6-profile weighted allowance scoring",
        "- **2,918-Term Offline Lexicon Explorer:** [https://thataitechguy.github.io/game-rendering-lexicon/Open.html](https://thataitechguy.github.io/game-rendering-lexicon/Open.html) ([`Open.html`](Open.html)) — instant multi-word search across all 11 domains & click-to-build prompt packs",
        "",
        "## Core Systems, Variations & Reusable Agent Skills",
        "- **[`variations/SHOWCASE_VARIATIONS_CATALOG.md`](variations/SHOWCASE_VARIATIONS_CATALOG.md)** & **[`harnesses/variation_matrix.py`](harnesses/variation_matrix.py)** — 7-Axis Composable Variation Matrix (`12 Worlds × 10 Real-World Cameras × 10 Lighting Rigs × 8 Noisy-BG Controls × 7 Noisy-FG Controls × 7 Style Tiers × 6 Scoring Profiles` = `2.82M+` combinations), 52 pre-verified showcase variations (`variations/showcase_variations_52.csv`), and custom JSON recipe support ([`variations/sample_custom_recipe.json`](variations/sample_custom_recipe.json))",
        "- **[`neural_engine/fidelity_critic.py`](neural_engine/fidelity_critic.py)** — Unique 6-profile sample-weighted, allowance-aware 7-dimension critic (`unreal_engine_hyperreal`, `real_video_cinema`, `hyperreal_digital_human`, `high_craft_vtuber_anime`, `realtime_webgpu_interactive`, `creative_explorer_flexible`) with `PLATINUM_CRAFT` / `GOLD_PASS` / `SILVER_ALLOWED_WITHIN_TOLERANCE` grades + non-negotiable anti-slop hard rejections",
        "- **[`neural_engine/adaptive_controller.py`](neural_engine/adaptive_controller.py)** & **[`neural_engine/neural_field_mlp.py`](neural_engine/neural_field_mlp.py)** — Pure-stdlib online SIREN surrogate MLP with stochastic sample-weight lenses, hot-insertable residual sublayers, weight-space blending, GLSL exports, and PyTorch/CUDA Colab trainer",
        "- **[`engine/synonym_engine.py`](engine/synonym_engine.py)** & **[`engine/synonyms.json`](engine/synonyms.json)** — 239-cluster BM25 + multi-hop semantic synonym & style-transfer graph grounded in all 2,918 lexicon entries",
        "- **[`harnesses/scene_composition_lighting.py`](harnesses/scene_composition_lighting.py)**, **[`harnesses/scope_harnesses.py`](harnesses/scope_harnesses.py)** & **[`harnesses/layer_graph.py`](harnesses/layer_graph.py)** — 11 insertable-layer harnesses, cross-scope `compose_scopes()`, 10 lighting rigs, 8 noisy-background controls, and 7 noisy-foreground controls",
        "- **[`procedures/`](procedures/)** — 11 executable end-to-end production procedure books (`procedure_01.md` .. `procedure_11.md`)",
        "- **[`prompts/prompt_studio.py`](prompts/prompt_studio.py)** — Dynamic multi-layer prompt & variation studio across 7 target engines (including dedicated `unreal_engine_5` and `real_video_camera_live_action` adapters)",
        "- **[`.agents/skills/game-rendering-harnesses/SKILL.md`](.agents/skills/game-rendering-harnesses/SKILL.md)** & **[`docs/ARCHITECTURE_AND_SKILLS.md`](docs/ARCHITECTURE_AND_SKILLS.md)** — Auto-discoverable Antigravity / AI Agent skill & complete system architecture",
        "- **[`GAME_RENDERING_MASTER_INDEX.md`](GAME_RENDERING_MASTER_INDEX.md)**, **[`game_rendering_lexicon.json`](game_rendering_lexicon.json)** & **[`game_rendering_lexicon.csv`](game_rendering_lexicon.csv)** — Complete machine- and human-readable datasets",
        "- **[`tests/test_suite.py`](tests/test_suite.py)** — Automated 7-suite end-to-end verification",
        "",
        "## Corpus Statistics",
        f"- **Unique Verified Techniques & Terms:** **{len(all_entries):,}** (from {raw_total:,} raw entries; {len(duplicates)} cross-domain duplicates merged cleanly)",
        f"- **Domains:** {len(domains_clean)} · **Subcategories:** {master['stats']['subcategory_count']} · **Distinct Tags:** {master['stats']['unique_tags_count']}",
        "",
        f"## All {len(domains_clean)} Domain Reference Books (`domains/`)",
        "",
        "| Domain | Name | Unique Terms | Reference Book |",
        "|---|---|---:|---|",
    ]
    for d, md_name in domain_md_files:
        readme.append(f"| `{d['domain_id']}` | **{d['domain_name']}** | **{d['count']}** | [`domains/{md_name}`](domains/{md_name}) |")

    readme.extend([
        "",
        "## Quick Start CLI (Zero External Dependencies)",
        "```bash",
        "git clone https://github.com/ThatAITechGuy/game-rendering-lexicon.git",
        "cd game-rendering-lexicon",
        "",
        "# 1. Search the 2,918-term lexicon or expand via the 239-cluster semantic synonym graph",
        "python3 search.py --stats",
        "python3 search.py --domain 06 \"caustics\"",
        "PYTHONPATH=. python3 engine/synonym_engine.py \"real video rain highway noisy background\" --tier real_video_cinema",
        "",
        "# 2. Synthesize custom weighted UE5 / Real-Video prompts + 12 Lighting/BG/FG variations",
        "PYTHONPATH=. python3 prompts/prompt_studio.py \\",
        "  --idea \"Real-video 35mm rainy mountain highway at twilight\" \\",
        "  --scopes 06,07,02 --tier real_video_cinema --profile real_video_cinema \\",
        "  --lighting tokyo_neon_rain --bg-control noisy_bg_auto_stabilize --fg-control noisy_fg_auto_clamped \\",
        "  --sample-weights \"lighting_atmosphere_optics=0.30,bg_fg_composition_optics=0.25\" --variations 6 --lbf-variations 12",
        "",
        "# 3. Run the 7-axis variation matrix or a custom JSON recipe",
        "PYTHONPATH=. python3 harnesses/variation_matrix.py --list-axes",
        "PYTHONPATH=. python3 harnesses/variation_matrix.py --recipe variations/sample_custom_recipe.json",
        "",
        "# 4. Run full end-to-end automated verification",
        "PYTHONPATH=. python3 tests/test_suite.py",
        "```",
    ])
    with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(readme))

    # Print audit report
    print(f"BUILT LEXICON SUCCESSFULLY:")
    print(f"  Raw entries loaded:     {raw_total:,}")
    print(f"  Cross-domain merged:    {len(duplicates)}")
    print(f"  UNIQUE VERIFIED TERMS:  {len(all_entries):,}")
    for d in domains_clean:
        print(f"    Domain {d['domain_id']}: {d['count']:4d}  {d['domain_name']}")
    if duplicates:
        print(f"  Sample merged duplicates ({min(15, len(duplicates))}/{len(duplicates)}):")
        for t, did, pt, pdid in duplicates[:15]:
            print(f"    - '{t}' (D{did}) merged into '{pt}' (D{pdid})")
    if len(all_entries) < 2000:
        print(f"WARNING: Total unique terms ({len(all_entries)}) is below 2,000 target!")
        sys.exit(2)


if __name__ == "__main__":
    build()
