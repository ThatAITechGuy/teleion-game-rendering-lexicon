# Teleion Cinema Styles, Visual Looks, Optical Effects & Procedural FX Lexicon

A deeply researched, strictly deduplicated, executable reference encyclopedia of **1,131 unique cinematography, film-stock, optical-physics, lighting, color-grading, weather, hydrodynamics, patina, pyro, fine-art, high-craft anime/painterly-PBR, camera-choreography, neural look-dev, and opt-in archival styles & FX** across **12 domains**, accompanied by **24 executable multi-layer shader presets**, a CLI synergy composer & conflict validator, and a zero-CDN offline interactive explorer.

---

## Core Quality & Guardrail Principles

1. **Zero Overlap with GPU-Pipeline Rendering Lexicon:** Cross-audited automatically against sibling `game_rendering_lexicon.json` (when present) with **0 exact / 0 canonical duplicate terms** — focusing deeply on creative direction, photochemistry, optical physics, color science, art history, VFX phenomenology, camera grammar, and neural look-dev.
2. **Strict Fidelity Tiers (`NO_LOWPOLY_OR_OLD_FRACTAL`):**
   - `photoreal_cinema` — Authentic theatrical film stocks, cinema glass, physical lighting, meteorology, fluids, surface weathering, combustion, and editorial photography.
   - `hyperreal_hybrid` — High-craft cinema-meets-CG looks (ACES 2.0 motorsport wetness, optical prism dispersion, Arcane/Shinkai hybrids, neural relighting & LBL).
   - `stylized_highcraft` — Master fine-art movements, physical printmaking media, Anisotropic Kuwahara painterly pipelines, comic halftones, and expressive anime compositing.
   - `archival_opt_in` — Strictly isolated to **Domain 12** (VHS, CRT phosphor, small-gauge archival film, FLIR thermal, night-vision, vintage print/dither). **Excluded by default** in both `Open.html` and `search_styles.py --compose` unless explicitly opted in.
3. **Zero Filler, Portable & Offline-First:** Every entry contains a unique technical definition, exact optical/shader mechanism, real parameter ranges/units, synergy pairings, conflict antipatterns, and art-direction prompt tokens. Zero CDN dependencies and zero machine-local paths.

---

## 12-Domain Architecture

| Domain | Reference Book | Terms | Focus |
|---|---|---:|---|
| **01** | [01_analog_film_stocks_photochemistry.md](domains/01_analog_film_stocks_photochemistry.md) | 95 | Motion-picture negatives, reversal/print stocks, photochemical lab craft, sensitometry & halation physics |
| **02** | [02_cinema_lenses_anamorphic_optics_filters.md](domains/02_cinema_lenses_anamorphic_optics_filters.md) | 95 | Spherical & vintage cinema glass, 2x/1.5x anamorphic optics, aberrations, bokeh & matte-box filtration |
| **03** | [03_cinematography_lighting_color_grading_tone.md](domains/03_cinematography_lighting_color_grading_tone.md) | 95 | Master lighting setups & contrast ratios, ACES/Log color science, PFE & Digital Intermediate grading |
| **04** | [04_weather_atmospheric_scattering_sky_optics.md](domains/04_weather_atmospheric_scattering_sky_optics.md) | 94 | Atmospheric halos/optics, cloud morphology, regional fog/dust aerosols & severe atmospheric electricity |
| **05** | [05_hydrodynamics_rain_surfaces_caustics_ice_fx.md](domains/05_hydrodynamics_rain_surfaces_caustics_ice_fx.md) | 94 | Raindrop micro-dynamics, wet asphalt speculars, underwater caustics, ocean surf & cryospheric ice/frost FX |
| **06** | [06_surface_patina_aging_weathering_wear_fx.md](domains/06_surface_patina_aging_weathering_wear_fx.md) | 94 | Metallic oxidation/heat patina, coating/paint degradation, masonry/wood aging & textile/glass wear |
| **07** | [07_pyro_combustion_thermal_energy_particle_fx.md](domains/07_pyro_combustion_thermal_energy_particle_fx.md) | 94 | Blackbody flame/combustion, smoke/shockwaves, ballistics/debris & plasma/laser/bioluminescent energy |
| **08** | [08_fine_art_architectural_editorial_styles.md](domains/08_fine_art_architectural_editorial_styles.md) | 94 | Old Masters lighting movements, physical printmaking media, architectural styles & editorial photography |
| **09** | [09_highcraft_anime_painterly_pbr_hybrid_styles.md](domains/09_highcraft_anime_painterly_pbr_hybrid_styles.md) | 94 | Fortiche/Spider-Verse/Shinkai/Ghibli pipelines, Kuwahara brushwork, graphic linework & anime compositing |
| **10** | [10_camera_choreography_transitions_motion_hooks.md](domains/10_camera_choreography_transitions_motion_hooks.md) | 94 | Camera rigs & blocking, seamless editorial transitions, Frame-0 0–5s visual hooks & broadcast grammar |
| **11** | [11_neural_lookdev_embedding_style_transfer_lbl.md](domains/11_neural_lookdev_embedding_style_transfer_lbl.md) | 94 | CLIP/IP-Adapter/LoRA/ControlNet conditioning, temporal anti-shimmer & LBL, neural relighting & perceptual gates |
| **12** | [12_archival_analog_video_optin_retro_styles.md](domains/12_archival_analog_video_optin_retro_styles.md) | 94 | **Opt-In Only (`archival_opt_in`):** Analog magnetic tape, CRT phosphor, small-gauge film, FLIR/NVG & vintage print |

---

## Quick Start

### 1. Open the Offline Interactive Explorer
Open [`Open.html`](Open.html) directly in any browser (zero internet / zero CDN required):
- Instant multi-word search across all 1,131 entries
- Domain & fidelity-tier filter pills (`Exclude Archival Opt-In` enabled by default)
- Slide-over **24-Preset Recipe Drawer** with live shader uniform readouts and clickable lexicon cross-links
- 1-click **Copy Style Prompt Pack** for selected or filtered terms

### 2. CLI Search, Synergy Composer & Conflict Validator (`search_styles.py`)

```bash
# Summary statistics & domain breakdown
python3 search_styles.py --stats

# Filter by domain or fidelity tier
python3 search_styles.py --domain 05 --limit 15
python3 search_styles.py --tier photoreal_cinema --query "halation anamorphic rain"

# Compose a conflict-free 5-layer cinema recipe (excludes archival_opt_in by default)
python3 search_styles.py --compose "forza wet asphalt twilight"
python3 search_styles.py --compose "forza wet asphalt twilight" --json

# Explicitly opt into Domain 12 archival styles when desired
python3 search_styles.py --compose "FLIR thermal night target" --tier archival_opt_in

# List or inspect the 24 executable presets
python3 search_styles.py --preset-list
python3 search_styles.py --preset PRE-07
```

### 3. Rebuild & Validate

```bash
# Recompile JSON, CSV, 12 domain Markdown books, Master A-Z Index, and Open.html
python3 build_styles_lexicon.py --strict-source

# Run verification suite
python3 -m unittest discover -s tests -v
```

---

## Files & Deliverables

- `build_styles_lexicon.py` — Deterministic compiler, strict deduplicator, cross-lexicon overlap auditor & offline HTML generator
- `search_styles.py` — Pure-stdlib CLI search, 5-layer synergy composer & conflict validator
- `styles_effects_lexicon.json` / `styles_effects_lexicon.csv` — Machine-readable master lexicon datasets
- `STYLES_AND_EFFECTS_MASTER_INDEX.md` — Alphabetical A–Z quick-lookup index
- `domains/01_*.md` .. `domains/12_*.md` — 12 structured Markdown reference books
- `presets/cinema_styles_fx_24.json` — 24 executable multi-layer recipes with 18 calibrated `shader_uniforms`
- `Open.html` — Zero-CDN dark-cinema interactive offline explorer
- `tests/test_styles_lexicon.py` — Comprehensive verification suite
