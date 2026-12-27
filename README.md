<!-- TELEION_CAPSTONE_HERO -->
![Teleion Game Rendering, Optical PBR & Shader Math Lexicon](assets/capstone_hero.jpg)

> **Offline 10-Domain Real-Time Graphics, Optical Refraction, PBR Microgeometry & Shader Math Reference (`98.8 PASS_ULTRAREAL` capstone visual).**

---

![Hyperreal 3D Game Engine Asset Targets — Main Battle Tank, GT3 Supercar, Stealth Fighter Jet](assets/gallery_game_assets_tank_car_jet.jpg)

> **Included in `game-assets-forge/`:** 52 live-verified open 3D assets & family-safe public-domain videos, interactive WebGL2/Three.js PBR showroom (`0 BLOCK / 0 WARN`), and 3 exported glTF 2.0 smooth-normal `.gltf` meshes (Tank, GT3 Supercar, F-29 Stealth Jet) + UE5.5/Unity/Godot material specs.


---

![Hyperreal Red Fox Photographic Target Setpoint (99.5 PASS_ULTRAREAL)](assets/gallery_red_fox_capstone.jpg)

| Live 60fps WebGL2 `MANN-Lite` — Diagonal Trot (`91.96 PASS_ULTRAREAL`) | Live 60fps WebGL2 `MANN-Lite` — Rotary Gallop (`91.89 PASS_ULTRAREAL`) |
|---|---|
| ![MANN-Lite Diagonal Trot](quadruped-fox-lab/qa/qa_fox_trot.png) | ![MANN-Lite Rotary Gallop](quadruped-fox-lab/qa/qa_fox_gallop.png) |

> **Included in [`quadruped-fox-lab/`](quadruped-fox-lab/README.md):** Forensic 3-iteration upgrade (`V1 -> V2 -> V3`) over legacy GitHub fox builds, featuring a real trained **Mode-Adaptive Neural Network (`MANN-Lite`, `5,116` params / `44.7 KB` JSON)** with **`0.01023 rad` (`0.586°`)** held-out joint MAE, **`99.44%`** foot-contact accuracy, **`-94.27%` stance foot-skate reduction** via analytical 2-bone digitigrade IK (`3.069 -> 0.176 m/s`), 12-shell Kajiya-Kay volumetric fur + backlit ear SSS, interactive offline [`quadruped-fox-lab/Open.html`](quadruped-fox-lab/Open.html), and Google Colab T4 wildlife fine-tuning notebook ([`Quadruped-MANN-Wildlife-T4.ipynb`](quadruped-fox-lab/gpu/Quadruped-MANN-Wildlife-T4.ipynb)).

<!-- /TELEION_CAPSTONE_HERO -->

# Video Game Rendering Industry Lexicon & Dynamic Multi-Layer Harness Suite (2,918 Unique Terms)

A strictly deduplicated, zero-filler technical reference and executable AI/ML multi-layer harness engine covering **texture maps, PBR channels, surface indentations & microgeometry, procedural noise & erosion, real-time GPU compression, direct/global lighting & ray tracing, volumetric light/sky/clouds/water, post-processing/AA/upscaling/stylized VFX, GPU pipeline & culling, characters/foliage/physics, graphics APIs/tools/math/neural rendering, and high-craft VTuber / anime NPR-PBR hybrid digital humans** (with strict anti-robotic, anti-low-poly, high-fractal quality gates).

## Live Interactive Apps (GitHub Pages & Local Offline)
- **Live Portal:** [https://thataitechguy.github.io/game-rendering-lexicon/](https://thataitechguy.github.io/game-rendering-lexicon/) ([`index.html`](index.html))
- **Live WebGL2 Shader, Lighting, BG/FG Noise & Weighted Scoring Workbench:** [https://thataitechguy.github.io/game-rendering-lexicon/Workbench.html](https://thataitechguy.github.io/game-rendering-lexicon/Workbench.html) ([`Workbench.html`](Workbench.html)) — 5 continuous GLSL scenes (Real-Video 35mm Rain Highway, UE5.5 Basalt Canyon POM, UE5.5 Sunset Sky & FFT Ocean, Real-Video Fernwater Creek, High-Craft VTuber Portrait), 10 lighting rigs, RAW vs. stabilized BG/FG noise controls, and live 6-profile weighted allowance scoring
- **2,918-Term Offline Lexicon Explorer:** [https://thataitechguy.github.io/game-rendering-lexicon/Open.html](https://thataitechguy.github.io/game-rendering-lexicon/Open.html) ([`Open.html`](Open.html)) — instant multi-word search across all 11 domains & click-to-build prompt packs

## Core Systems, Variations & Reusable Agent Skills
- **[`variations/SHOWCASE_VARIATIONS_CATALOG.md`](variations/SHOWCASE_VARIATIONS_CATALOG.md)** & **[`harnesses/variation_matrix.py`](harnesses/variation_matrix.py)** — 7-Axis Composable Variation Matrix (`12 Worlds × 10 Real-World Cameras × 10 Lighting Rigs × 8 Noisy-BG Controls × 7 Noisy-FG Controls × 7 Style Tiers × 6 Scoring Profiles` = `2.82M+` combinations), 52 pre-verified showcase variations (`variations/showcase_variations_52.csv`), and custom JSON recipe support ([`variations/sample_custom_recipe.json`](variations/sample_custom_recipe.json))
- **[`neural_engine/fidelity_critic.py`](neural_engine/fidelity_critic.py)** — Unique 6-profile sample-weighted, allowance-aware 7-dimension critic (`unreal_engine_hyperreal`, `real_video_cinema`, `hyperreal_digital_human`, `high_craft_vtuber_anime`, `realtime_webgpu_interactive`, `creative_explorer_flexible`) with `PLATINUM_CRAFT` / `GOLD_PASS` / `SILVER_ALLOWED_WITHIN_TOLERANCE` grades + non-negotiable anti-slop hard rejections
- **[`neural_engine/adaptive_controller.py`](neural_engine/adaptive_controller.py)** & **[`neural_engine/neural_field_mlp.py`](neural_engine/neural_field_mlp.py)** — Pure-stdlib online SIREN surrogate MLP with stochastic sample-weight lenses, hot-insertable residual sublayers, weight-space blending, GLSL exports, and PyTorch/CUDA Colab trainer
- **[`engine/synonym_engine.py`](engine/synonym_engine.py)** & **[`engine/synonyms.json`](engine/synonyms.json)** — 239-cluster BM25 + multi-hop semantic synonym & style-transfer graph grounded in all 2,918 lexicon entries
- **[`harnesses/scene_composition_lighting.py`](harnesses/scene_composition_lighting.py)**, **[`harnesses/scope_harnesses.py`](harnesses/scope_harnesses.py)** & **[`harnesses/layer_graph.py`](harnesses/layer_graph.py)** — 11 insertable-layer harnesses, cross-scope `compose_scopes()`, 10 lighting rigs, 8 noisy-background controls, and 7 noisy-foreground controls
- **[`procedures/`](procedures/)** — 11 executable end-to-end production procedure books (`procedure_01.md` .. `procedure_11.md`)
- **[`prompts/prompt_studio.py`](prompts/prompt_studio.py)** — Dynamic multi-layer prompt & variation studio across 7 target engines (including dedicated `unreal_engine_5` and `real_video_camera_live_action` adapters)
- **[`.agents/skills/game-rendering-harnesses/SKILL.md`](.agents/skills/game-rendering-harnesses/SKILL.md)** & **[`docs/ARCHITECTURE_AND_SKILLS.md`](docs/ARCHITECTURE_AND_SKILLS.md)** — Auto-discoverable Antigravity / AI Agent skill & complete system architecture
- **[`GAME_RENDERING_MASTER_INDEX.md`](GAME_RENDERING_MASTER_INDEX.md)**, **[`game_rendering_lexicon.json`](game_rendering_lexicon.json)** & **[`game_rendering_lexicon.csv`](game_rendering_lexicon.csv)** — Complete machine- and human-readable datasets
- **[`tests/test_suite.py`](tests/test_suite.py)** — Automated 7-suite end-to-end verification

## Corpus Statistics
- **Unique Verified Techniques & Terms:** **2,918** (from 2,918 raw entries; 0 cross-domain duplicates merged cleanly)
- **Domains:** 11 · **Subcategories:** 56 · **Distinct Tags:** 3409

## All 11 Domain Reference Books (`domains/`)

| Domain | Name | Unique Terms | Reference Book |
|---|---|---:|---|
| `01` | **Texture Maps, PBR Channels, UV Parameterization & Material Authoring** | **278** | [`domains/01_texture_maps_pbr_channels_uv_parameterization_mate.md`](domains/01_texture_maps_pbr_channels_uv_parameterization_mate.md) |
| `02` | **Surface Indentations, Microgeometry, Displacement, Tessellation & Detail Geometry** | **256** | [`domains/02_surface_indentations_microgeometry_displacement_te.md`](domains/02_surface_indentations_microgeometry_displacement_te.md) |
| `03` | **Procedural Noise, Pattern Synthesis, Terrain, Erosion & PCG Algorithms** | **275** | [`domains/03_procedural_noise_pattern_synthesis_terrain_erosion.md`](domains/03_procedural_noise_pattern_synthesis_terrain_erosion.md) |
| `04` | **Real-Time Compression, Texture/Mesh/Animation/Audio Codecs & GPU Memory Formats** | **255** | [`domains/04_real_time_compression_texture_mesh_animation_audio.md`](domains/04_real_time_compression_texture_mesh_animation_audio.md) |
| `05` | **Direct Lighting, Global Illumination, Shadows, Ray Tracing & Reflection Techniques** | **273** | [`domains/05_direct_lighting_global_illumination_shadows_ray_tr.md`](domains/05_direct_lighting_global_illumination_shadows_ray_tr.md) |
| `06` | **Volumetric Lighting, Participating Media, Sky Maps, Clouds, Water & Atmospheric FX** | **258** | [`domains/06_volumetric_lighting_participating_media_sky_maps_c.md`](domains/06_volumetric_lighting_participating_media_sky_maps_c.md) |
| `07` | **Post-Processing, Anti-Aliasing, Upscaling, Color Grading, Camera Optics & Stylized VFX** | **282** | [`domains/07_post_processing_anti_aliasing_upscaling_color_grad.md`](domains/07_post_processing_anti_aliasing_upscaling_color_grad.md) |
| `08` | **GPU Pipeline, Shaders, Culling, LOD, Geometry Processing & Performance Engineering** | **252** | [`domains/08_gpu_pipeline_shaders_culling_lod_geometry_processi.md`](domains/08_gpu_pipeline_shaders_culling_lod_geometry_processi.md) |
| `09` | **Characters, Animation, Facial Rigs, Hair, Cloth, Foliage, Crowds & Physics Rendering** | **255** | [`domains/09_characters_animation_facial_rigs_hair_cloth_foliag.md`](domains/09_characters_animation_facial_rigs_hair_cloth_foliag.md) |
| `10` | **Graphics APIs, Engines, Authoring & Profiling Tools, Rendering Math & Neural/AI Rendering** | **284** | [`domains/10_graphics_apis_engines_authoring_profiling_tools_re.md`](domains/10_graphics_apis_engines_authoring_profiling_tools_re.md) |
| `11` | **High-Craft VTuber, Anime NPR/PBR Hybrid & Expressive Digital-Human Rendering** | **250** | [`domains/11_high_craft_vtuber_anime_npr_pbr_hybrid_expressive_.md`](domains/11_high_craft_vtuber_anime_npr_pbr_hybrid_expressive_.md) |

## Quick Start CLI (Zero External Dependencies)
```bash
git clone https://github.com/ThatAITechGuy/game-rendering-lexicon.git
cd game-rendering-lexicon

# 1. Search the 2,918-term lexicon or expand via the 239-cluster semantic synonym graph
python3 search.py --stats
python3 search.py --domain 06 "caustics"
PYTHONPATH=. python3 engine/synonym_engine.py "real video rain highway noisy background" --tier real_video_cinema

# 2. Synthesize custom weighted UE5 / Real-Video prompts + 12 Lighting/BG/FG variations
PYTHONPATH=. python3 prompts/prompt_studio.py \
  --idea "Real-video 35mm rainy mountain highway at twilight" \
  --scopes 06,07,02 --tier real_video_cinema --profile real_video_cinema \
  --lighting tokyo_neon_rain --bg-control noisy_bg_auto_stabilize --fg-control noisy_fg_auto_clamped \
  --sample-weights "lighting_atmosphere_optics=0.30,bg_fg_composition_optics=0.25" --variations 6 --lbf-variations 12

# 3. Run the 7-axis variation matrix or a custom JSON recipe
PYTHONPATH=. python3 harnesses/variation_matrix.py --list-axes
PYTHONPATH=. python3 harnesses/variation_matrix.py --recipe variations/sample_custom_recipe.json

# 4. Run full end-to-end automated verification
PYTHONPATH=. python3 tests/test_suite.py
```