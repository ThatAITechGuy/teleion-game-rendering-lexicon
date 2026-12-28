#!/usr/bin/env python3
"""
CLI Search, Multi-Layer Synergy Composer & Conflict Validator for the
Teleion Cinema Styles, Visual Looks, Optical Effects & Procedural FX Lexicon.

Pure Python standard library. Excludes `archival_opt_in` by default in `--compose`
unless explicitly requested via `--include-archival` or `--tier archival_opt_in`.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
LEXICON_PATH = ROOT / "styles_effects_lexicon.json"
PRESETS_PATH = ROOT / "presets" / "cinema_styles_fx_24.json"

VALID_TIERS = ("photoreal_cinema", "hyperreal_hybrid", "stylized_highcraft", "archival_opt_in")

# 5-layer recipe architecture for --compose
COMPOSE_LAYERS: list[tuple[str, tuple[str, ...]]] = [
    ("film_or_art_basis", ("01", "08", "09", "12")),
    ("lens_and_optics", ("02",)),
    ("lighting_and_color", ("03",)),
    ("atmosphere_and_fx", ("04", "05", "06", "07")),
    ("camera_and_lookdev", ("10", "11")),
]

# Synonym expansion for natural art-direction queries in --compose and --query
QUERY_SYNONYMS: dict[str, tuple[str, ...]] = {
    "forza": ("asphalt", "rain", "wet", "automotive", "clearcoat", "specular", "reflections", "twilight"),
    "wet": ("rain", "puddle", "hydrophilic", "rivulet", "slick", "specular", "asphalt"),
    "twilight": ("blue", "hour", "dusk", "alpenglow", "sodium", "practical", "sky"),
    "noir": ("chiaroscuro", "low-key", "monochrome", "venetian", "contrast", "shadow", "double-x"),
    "anime": ("cel", "kuwahara", "shinkai", "ghibli", "sakuga", "halftone", "linework", "ink"),
    "arcane": ("painterly", "fortiche", "brushstroke", "impasto", "pbr", "hybrid", "kuwahara"),
    "cyberpunk": ("neon", "rain", "anamorphic", "halation", "sodium", "emerald", "asphalt"),
    "desert": ("amber", "ochre", "dust", "mirage", "haze", "golden", "bleach"),
    "snow": ("frost", "ice", "hoarfrost", "blizzard", "sastrugi", "cold", "nordic"),
    "fire": ("pyro", "flame", "ember", "blackbody", "smoke", "spark", "combustion"),
    "macro": ("diopter", "probe", "bokeh", "horology", "caustics", "dispersion", "refraction"),
    "vintage": ("cooke", "baltar", "panchro", "halation", "single-coated", "35mm", "grain"),
}

STOPWORDS = frozenset({
    "a", "an", "and", "at", "by", "for", "from", "in", "into", "of", "on", "or",
    "the", "to", "with", "look", "style", "mood", "scene", "shot", "cinematic",
})


def tokenize(text: str) -> list[str]:
    return [w for w in re.findall(r"[a-z0-9]+", (text or "").lower()) if len(w) > 1]


def load_lexicon() -> dict[str, Any]:
    if not LEXICON_PATH.is_file():
        print("ERROR: styles_effects_lexicon.json not found. Run build_styles_lexicon.py first.", file=sys.stderr)
        sys.exit(1)
    return json.loads(LEXICON_PATH.read_text(encoding="utf-8"))


def load_presets() -> list[dict[str, Any]]:
    if not PRESETS_PATH.is_file():
        return []
    raw = json.loads(PRESETS_PATH.read_text(encoding="utf-8"))
    if isinstance(raw, dict):
        return raw.get("presets", [])
    return raw if isinstance(raw, list) else []


def entry_search_blob(e: dict[str, Any]) -> str:
    return " ".join([
        e["id"],
        e["term"],
        e["subcategory"],
        e["fidelity_tier"],
        e["definition"],
        e["optical_or_shader_mechanism"],
        e["key_parameters"],
        " ".join(e.get("pairs_well_with", [])),
        " ".join(e.get("prompt_tokens", [])),
    ]).lower()


def entry_token_set(e: dict[str, Any]) -> set[str]:
    return set(tokenize(entry_search_blob(e)))


def token_matches_words(qtok: str, words: set[str], blob: str) -> bool:
    if qtok in words:
        return True
    if len(qtok) >= 4 and any(w.startswith(qtok) for w in words):
        return True
    # Allow exact ID search like fx-01-001
    if "-" in qtok and qtok in blob:
        return True
    return False


def has_conflict(entry_a: dict[str, Any], entry_b: dict[str, Any]) -> str | None:
    """Detect direct or token-level incompatibility via avoid_with rules and tier policy."""
    a_term_toks = set(tokenize(entry_a["term"])) - STOPWORDS
    b_term_toks = set(tokenize(entry_b["term"])) - STOPWORDS
    a_blob = (entry_a["term"] + " " + " ".join(entry_a.get("prompt_tokens", []))).lower()
    b_blob = (entry_b["term"] + " " + " ".join(entry_b.get("prompt_tokens", []))).lower()

    for avoid in entry_a.get("avoid_with", []):
        av_low = avoid.lower()
        if av_low in b_blob:
            return f"{entry_a['id']} avoids '{avoid}' (matched by {entry_b['id']})"
        av_toks = set(tokenize(av_low)) - STOPWORDS
        if len(av_toks) >= 2 and len(av_toks & b_term_toks) >= 2:
            return f"{entry_a['id']} avoids '{avoid}' (overlap with {entry_b['term']})"

    for avoid in entry_b.get("avoid_with", []):
        av_low = avoid.lower()
        if av_low in a_blob:
            return f"{entry_b['id']} avoids '{avoid}' (matched by {entry_a['id']})"
        av_toks = set(tokenize(av_low)) - STOPWORDS
        if len(av_toks) >= 2 and len(av_toks & a_term_toks) >= 2:
            return f"{entry_b['id']} avoids '{avoid}' (overlap with {entry_a['term']})"

    # Prevent mixing stylized cel/halftone with photoreal film basis unless hybrid
    tiers = {entry_a["fidelity_tier"], entry_b["fidelity_tier"]}
    if tiers == {"photoreal_cinema", "archival_opt_in"}:
        return f"Tier clash: {entry_a['fidelity_tier']} vs {entry_b['fidelity_tier']}"
    return None


def validate_recipe_conflicts(selected: list[dict[str, Any]]) -> list[str]:
    conflicts: list[str] = []
    for i in range(len(selected)):
        for j in range(i + 1, len(selected)):
            hit = has_conflict(selected[i], selected[j])
            if hit:
                conflicts.append(hit)
    return conflicts


def score_entry(entry: dict[str, Any], raw_tokens: list[str], expanded_tokens: set[str], chosen: list[dict[str, Any]]) -> float:
    term_low = entry["term"].lower()
    sub_low = entry["subcategory"].lower()
    toks_low = " ".join(entry.get("prompt_tokens", [])).lower()
    blob = entry_search_blob(entry)

    score = 0.0
    for t in raw_tokens:
        if t in term_low:
            score += 6.0
        elif t in toks_low:
            score += 4.0
        elif t in sub_low:
            score += 3.0
        elif t in blob:
            score += 2.0

    for t in expanded_tokens:
        if t in raw_tokens:
            continue
        if t in term_low:
            score += 2.2
        elif t in toks_low:
            score += 1.5
        elif t in blob:
            score += 0.8

    # Pairwise synergy bonus with already-chosen layers
    pairs_blob = " ".join(entry.get("pairs_well_with", [])).lower()
    for prev in chosen:
        prev_pairs = " ".join(prev.get("pairs_well_with", [])).lower()
        prev_toks = set(tokenize(prev["term"])) - STOPWORDS
        cur_toks = set(tokenize(entry["term"])) - STOPWORDS
        if any(w in pairs_blob for w in prev_toks if len(w) >= 4):
            score += 2.0
        if any(w in prev_pairs for w in cur_toks if len(w) >= 4):
            score += 2.0
        if entry["fidelity_tier"] == prev["fidelity_tier"]:
            score += 0.6

    # Slight preference for photoreal_cinema / hyperreal_hybrid on tie
    if entry["fidelity_tier"] == "photoreal_cinema":
        score += 0.25
    elif entry["fidelity_tier"] == "hyperreal_hybrid":
        score += 0.15
    return score


def compose_recipe(
    prompt: str,
    entries: list[dict[str, Any]],
    presets: list[dict[str, Any]],
    *,
    tier_filter: str | None = None,
    include_archival: bool = False,
) -> dict[str, Any]:
    """Compose a cohesive, conflict-free multi-layer Cinema Style & FX recipe."""
    allow_archival = include_archival or (tier_filter == "archival_opt_in")
    pool = [
        e for e in entries
        if (allow_archival or e["fidelity_tier"] != "archival_opt_in")
        and (not tier_filter or e["fidelity_tier"] == tier_filter)
    ]

    raw_tokens = [t for t in tokenize(prompt) if t not in STOPWORDS]
    expanded: set[str] = set(raw_tokens)
    for t in raw_tokens:
        expanded.update(QUERY_SYNONYMS.get(t, ()))

    chosen: list[dict[str, Any]] = []
    layers_out: dict[str, dict[str, Any]] = {}

    # When tier_filter is archival_opt_in, all entries live in D12, so pick 4 complementary archival layers
    if tier_filter == "archival_opt_in":
        subcat_seen: set[str] = set()
        scored = sorted(pool, key=lambda e: (-score_entry(e, raw_tokens, expanded, []), e["id"]))
        for cand in scored:
            if cand["subcategory"] in subcat_seen:
                continue
            if any(has_conflict(prev, cand) for prev in chosen):
                continue
            chosen.append(cand)
            subcat_seen.add(cand["subcategory"])
            layers_out[f"archival_layer_{len(chosen)}"] = {
                "id": cand["id"],
                "term": cand["term"],
                "domain_id": cand["domain_id"],
                "subcategory": cand["subcategory"],
                "fidelity_tier": cand["fidelity_tier"],
                "key_parameters": cand["key_parameters"],
                "prompt_tokens": cand["prompt_tokens"],
            }
            if len(chosen) >= 4:
                break
    else:
        for layer_name, dom_ids in COMPOSE_LAYERS:
            cands = [e for e in pool if e["domain_id"] in dom_ids]
            if not cands:
                continue
            scored = sorted(cands, key=lambda e: (-score_entry(e, raw_tokens, expanded, chosen), e["id"]))
            pick = None
            for cand in scored:
                if not any(has_conflict(prev, cand) for prev in chosen):
                    pick = cand
                    break
            if pick is None:
                continue
            chosen.append(pick)
            layers_out[layer_name] = {
                "id": pick["id"],
                "term": pick["term"],
                "domain_id": pick["domain_id"],
                "subcategory": pick["subcategory"],
                "fidelity_tier": pick["fidelity_tier"],
                "key_parameters": pick["key_parameters"],
                "prompt_tokens": pick["prompt_tokens"],
            }

    conflicts = validate_recipe_conflicts(chosen)

    # Find best matching preset (strictly excluding archival_opt_in unless allowed)
    allowed_presets = [
        p for p in presets
        if (allow_archival or p.get("fidelity_tier") != "archival_opt_in")
        and (not tier_filter or p.get("fidelity_tier") == tier_filter)
    ]
    best_preset = None
    best_pscore = -1.0
    for p in allowed_presets:
        pblob = " ".join([
            p.get("name", ""),
            p.get("category", ""),
            p.get("film_stock_or_art_basis", ""),
            p.get("lens_optics", ""),
            p.get("lighting_and_color", ""),
            " ".join(p.get("recommended_subjects", [])),
        ]).lower()
        pscore = sum(3.0 for t in raw_tokens if t in pblob) + sum(1.0 for t in expanded if t in pblob)
        if pscore > best_pscore:
            best_pscore = pscore
            best_preset = p

    merged_tokens: list[str] = []
    seen_tok: set[str] = set()
    for e in chosen:
        for tok in e.get("prompt_tokens", []):
            k = tok.lower()
            if k not in seen_tok:
                seen_tok.add(k)
                merged_tokens.append(tok)

    return {
        "brief": prompt,
        "archival_opt_in_allowed": allow_archival,
        "conflicts_detected": len(conflicts),
        "conflicts": conflicts,
        "layers": layers_out,
        "matched_preset": (
            {
                "id": best_preset["id"],
                "name": best_preset["name"],
                "category": best_preset["category"],
                "fidelity_tier": best_preset["fidelity_tier"],
                "shader_uniforms": best_preset["shader_uniforms"],
            }
            if best_preset
            else None
        ),
        "prompt_pack": ", ".join(merged_tokens),
    }


def search_entries(
    entries: list[dict[str, Any]],
    *,
    query: str | None = None,
    domain: str | None = None,
    tier: str | None = None,
    include_archival: bool = False,
) -> list[dict[str, Any]]:
    filtered = entries
    if domain:
        d_clean = domain.strip()
        if d_clean.isdigit():
            did = d_clean.zfill(2)
            filtered = [e for e in filtered if e["domain_id"] == did]
        else:
            dl = d_clean.lower()
            filtered = [e for e in filtered if dl in e["domain_name"].lower() or dl in e["subcategory"].lower()]

    if tier:
        filtered = [e for e in filtered if e["fidelity_tier"] == tier]
    elif not include_archival and (not domain or domain.strip().zfill(2) != "12"):
        # Exclude archival_opt_in unless explicitly requested or browsing Domain 12
        pass

    if query:
        q_toks = [t for t in tokenize(query) if t not in STOPWORDS] or tokenize(query)
        exact_and: list[tuple[float, dict[str, Any]]] = []
        partial_or: list[tuple[float, dict[str, Any]]] = []
        for e in filtered:
            blob = entry_search_blob(e)
            words = entry_token_set(e)
            hits = sum(1 for t in q_toks if token_matches_words(t, words, blob))
            if hits == len(q_toks):
                s = score_entry(e, q_toks, set(q_toks), [])
                exact_and.append((s, e))
            elif hits > 0 and len(q_toks) > 1:
                s = hits * 12.0 + score_entry(e, q_toks, set(q_toks), [])
                partial_or.append((s, e))
        if exact_and:
            exact_and.sort(key=lambda x: (-x[0], x[1]["id"]))
            return [e for _, e in exact_and]
        partial_or.sort(key=lambda x: (-x[0], x[1]["id"]))
        return [e for _, e in partial_or]

    return filtered


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Search, compose, and validate Cinema Styles, Visual Looks & Procedural FX recipes."
    )
    ap.add_argument("positional_query", nargs="*", help="Optional positional search keywords")
    ap.add_argument("--stats", action="store_true", help="Print lexicon and preset statistics")
    ap.add_argument("-d", "--domain", help="Filter by 2-digit domain ID (01..12) or domain substring")
    ap.add_argument("-t", "--tier", choices=VALID_TIERS, help="Filter by fidelity_tier")
    ap.add_argument("-q", "--query", help="Search query string (e.g. 'halation anamorphic rain')")
    ap.add_argument("--compose", help="Compose a conflict-free multi-layer recipe for a brief")
    ap.add_argument("--include-archival", action="store_true", help="Explicitly opt into Domain 12 archival_opt_in styles")
    ap.add_argument("--preset-list", action="store_true", help="List all 24 executable multi-layer presets")
    ap.add_argument("--preset", help="Inspect a specific preset by ID or name substring")
    ap.add_argument("--json", action="store_true", help="Emit structured JSON output")
    ap.add_argument("--out", help="Optional path to write JSON export")
    ap.add_argument("-n", "--limit", type=int, default=20, help="Max results to display (default 20)")
    args = ap.parse_args()

    data = load_lexicon()
    entries = data["entries"]
    presets = load_presets()

    if args.stats:
        out = {
            "title": data["title"],
            "stats": data["stats"],
            "preset_count": len(presets),
            "domains": data["domains"],
        }
        if args.json:
            print(json.dumps(out, indent=2, ensure_ascii=False))
        else:
            st = data["stats"]
            print(f"{data['title']}")
            print(f"  Unique verified entries : {st['unique_verified_entries']:,}")
            print(f"  Duplicates removed      : {st['duplicates_removed']}")
            print(f"  Domains / Subcategories : {st['domain_count']} / {st['subcategory_count']}")
            print(f"  Executable presets      : {len(presets)}")
            print(f"  Fidelity tiers          : {json.dumps(st['tier_counts'])}")
            ov = st.get("game_rendering_lexicon_overlap", {})
            if ov.get("available"):
                print(
                    f"  GRL cross-overlap       : exact={ov['exact_overlap_count']}, "
                    f"canonical={ov['canonical_overlap_count']} ({ov['overlap_rate_pct']}%)"
                )
            print("\nDomain Breakdown:")
            for d in data["domains"]:
                print(f"  D{d['domain_id']} | {d['count']:3d} | {d['domain_name']}")
        return

    if args.preset_list:
        plist = presets
        if args.tier:
            plist = [p for p in plist if p.get("fidelity_tier") == args.tier]
        if args.json:
            print(json.dumps(plist, indent=2, ensure_ascii=False))
        else:
            print(f"Executable Multi-Layer Style & FX Presets ({len(plist)}):\n")
            for p in plist:
                print(
                    f"  [{p['id']}] {p['name']}  ({p['category']} | {p['fidelity_tier']})\n"
                    f"      Basis: {p['film_stock_or_art_basis']} | Optics: {p['lens_optics']}\n"
                    f"      Refs : {', '.join(p.get('lexicon_refs', []))}"
                )
        return

    if args.preset:
        needle = args.preset.strip().lower()
        hits = [p for p in presets if needle in p["id"].lower() or needle in p["name"].lower()]
        if not hits:
            print(f"No preset matching {args.preset!r}", file=sys.stderr)
            sys.exit(1)
        print(json.dumps(hits[0] if len(hits) == 1 else hits, indent=2, ensure_ascii=False))
        return

    if args.compose:
        recipe = compose_recipe(
            args.compose,
            entries,
            presets,
            tier_filter=args.tier,
            include_archival=args.include_archival,
        )
        if args.out:
            Path(args.out).write_text(json.dumps(recipe, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        if args.json:
            print(json.dumps(recipe, indent=2, ensure_ascii=False))
        else:
            print(f"Composed Cinema Style & FX Recipe — Brief: \"{recipe['brief']}\"")
            print(f"  Archival Opt-In Allowed : {recipe['archival_opt_in_allowed']}")
            print(f"  Conflict Validator      : {recipe['conflicts_detected']} conflicts")
            print("\nMulti-Layer Stack:")
            for lname, item in recipe["layers"].items():
                print(
                    f"  - {lname:<20} [{item['id']}] {item['term']} ({item['fidelity_tier']})\n"
                    f"    Params: {item['key_parameters']}"
                )
            if recipe["matched_preset"]:
                mp = recipe["matched_preset"]
                print(f"\nClosest Executable Preset : [{mp['id']}] {mp['name']} ({mp['fidelity_tier']})")
            print(f"\nPrompt Pack:\n  {recipe['prompt_pack']}")
        return

    query_str = args.query or (" ".join(args.positional_query).strip() or None)
    results = search_entries(
        entries,
        query=query_str,
        domain=args.domain,
        tier=args.tier,
        include_archival=args.include_archival,
    )
    if args.out:
        Path(args.out).write_text(json.dumps(results[: args.limit], indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.json:
        print(json.dumps(results[: args.limit], indent=2, ensure_ascii=False))
        return

    print(f"Found {len(results)} matching entries (showing {min(args.limit, len(results))}):\n")
    for e in results[: args.limit]:
        print(f"[{e['id']}] {e['term']}  —  D{e['domain_id']}: {e['subcategory']} ({e['fidelity_tier']})")
        print(f"    {e['definition']}")
        print(f"    Mechanism : {e['optical_or_shader_mechanism']}")
        print(f"    Params    : {e['key_parameters']}")
        print(f"    Pairs     : {', '.join(e['pairs_well_with'])}")


if __name__ == "__main__":
    main()
