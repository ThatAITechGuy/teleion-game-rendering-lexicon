# Harness Procedure 01: PBR Multi-Layer Material, Texture Map & Virtual-Texturing Harness

> **Style Tier:** `unreal_engine_hyperreal` · **Baseline Fidelity Score:** **`90.06/100`** (`PASSED=True`) · **Layers:** `8` (incl. hot-inserted sublayer)
>
> High-craft multi-channel PBR material synthesis with zero visible tiling, micro-variation masks, OpenPBR/Substrate layering, and calibrated delighting.

## 1. Multi-Layer Architecture Stack (Hot-Swappable & Insertable)

| Order | Layer ID | Stage | Title | Core Techniques | Shader / Engine Hooks |
|---:|---|---|---|---|---|
| 1 | `L01` | `GEOMETRY` | **Calibrated High-Density Material Mesh & UDIM Layout** | UDIM Multi-Tile UV, MikkTSpace Tangent Basis, Texel Density Lock, OpenSubdiv Adaptive Patch | `mikktspace` |
| 2 | `L02` | `MICRO_DETAIL` | **Tiling-Eliminated Macro/Micro Surface Maps** | Stochastic Hex-Tiling, Histogram-Preserving Blending, Triplanar Mapping, Curvature & Cavity Masks, Edge-Wear & Dirt Grunge Masks | `hexTileSample, triplanarGrad` |
| 3 | `L03` | `MATERIAL` | **OpenPBR / UE5 Substrate Multi-Slab Material Stack** | OpenPBR Surface, UE5 Substrate Slab BSDF, Packed ORM/MRAO Maps, Bent Normal Map, Clearcoat & Iridescence Thin-Film, Toksvig Specular AA | `evalOpenPBR, toksvigRoughness` |
| 4 | `L03B_CUSTOM` | `MATERIAL_SUBLAYER` | **Scope-01 High-Fractal Neural Residual Refinement** *(inserted)* | Scope-01 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend | `evalInsertedSublayer` |
| 5 | `L04` | `LIGHTING` | **Calibrated HDR IBL & Multi-Bounce Lookdev Rig** | Split-Sum IBL, Multi-Scattering IBL Energy Compensation, Macbeth ColorChecker Calibration, Bent-Normal Specular Occlusion | `evalIBLMultiScatter` |
| 6 | `L05` | `VOLUMETRICS` | **Subtle Studio Air Depth & Wetness Porosity** | Porosity Roughness Darkening, Height-Lerp Puddle Blending, Aerial Perspective Micro-Haze | `applyPorosityWetness` |
| 7 | `L06` | `MOTION` | **Dynamic Environmental Surface Weathering** | Animated Rain-Streak Flowmap, Runtime Virtual Texturing RVT Blend | `sampleDualFlowmap` |
| 8 | `L07` | `POSTFX` | **Color-Managed Lookdev Optics** | ACEScg Working Space, Khronos PBR Neutral Tonemapper, Subtle Dual-Kawase Bloom, TAA / DLAA | `tonemapPBRNeutral` |

## 2. Executable 8-Step Harness Procedure

### `01_PREFLIGHT` — Workspace, Hardware & Synonym Expansion Preflight
Load Scope 01 (PBR Multi-Layer Material, Texture Map & Virtual-Texturing Harness) synonym graph, verify GPU/VRAM/disk budget, lock target color space (Linear/ACEScg), and assert Anti-Slop Negative Guards.

### `02_HIGH_DENSITY_GEOMETRY` — Establish High-Subdivision / Organic Silhouette Baseline
Reject coarse low-poly base primitives. Enforce Catmull-Clark/OpenSubdiv >=3, Nanite/Tessellation, MikkTSpace weighted normals, or high-density strand/ArtMesh silhouettes.

### `03_FRACTAL_AND_MICRO_DETAIL` — Stack Multi-Octave Fractal & Micro-Indentation Sublayers
Apply >=6-octave domain-warped fBm/Worley/erosion harmonics plus POM/Cone-Step/VDM micro-indentations and Reoriented Normal Mapping (RNM) micro-detail.

### `04_NEURAL_AND_PBR_MATERIAL` — Bind Multi-Layer PBR / Anime-PBR / Neural Appearance Fields
Attach >=4 material sublayers (base, micro-roughness/cavity, SSS or anisotropic angel-ring/sheen, clearcoat/wetness) with Toksvig/Kaplanyan-Hill Specular AA or SIREN neural residuals.

### `05_LIGHTING_VOLUMETRICS_PHYSICS` — Integrate Multi-Bounce GI, Volumetrics & Secondary Organic Physics
Enable soft penumbra shadows, GI/IBL/sky atmosphere, froxel volumetrics, and secondary XPBD/SpringBone/wind/fluid motion so zero elements look frozen or robotic.

### `06_SUBLAYER_INSERTION` — Hot-Insert Custom Intermediate Refinement Sublayers
Use `RenderLayerGraph.insert_sublayer()` or `DynamicNeuralFieldMLP.insert_residual_sublayer()` to inject domain-specific corrective passes (e.g., cornea caustics, wet specular glints, edge curvature wear) without disturbing verified base layers.

### `07_CRITIC_AND_NEURAL_OPTIMIZATION` — Run FidelityCritic Gate & AdaptiveNeuralController Sweep
Evaluate all 6 fidelity dimensions (must clear overall >=82 and 0 hard rejections). Run surrogate-guided evolutionary mutations to emit Pareto-diverse passing variations measured via Delta-E CIE2000 albedo calibration, texel density uniformity, zero UV seam discontinuity.

### `08_EXPORT_AND_PUBLISH` — Export Multi-Engine Artifacts, Shaders & Verification Receipts
Export GLSL/WGSL/PyTorch code, engine-specific prompts, deterministic seeds, visual contact proofs, and SHA-256 verification receipts.

## 3. Strict Anti-Robotic / Anti-Low-Poly / High-Fractal Quality Gates

- **Dimension Scores:** `{"anti_slop_compliance": 100.0, "fractal_complexity": 86.0, "geometric_density": 93.4, "organic_motion_anti_robotic": 77.25, "material_micro_fidelity": 100.0, "lighting_atmosphere_optics": 92.5, "bg_fg_composition_optics": 68.0}`
- **Hard Rejections:** `[]`
- **Mandatory Negative Constraints:** low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams

## 4. Multi-Engine Ready-to-Use Prompts

### Target: `threejs_webgpu_glsl`
```text
Build a high-craft WebGL2 / WebGPU Three.js TSL scene for: Unreal Engine 5.5 hyper-realistic multi-layer OpenPBR & Substrate photogrammetry materials with zero tiling seams. Enforce subdivision_level>=4, fractal_octaves>=8, domain_warp=0.48, pom_steps=48, specular_aa=0.9, tonemapper=Khronos PBR Neutral. Active multi-layer stack: UDIM Multi-Tile UV, MikkTSpace Tangent Basis, Texel Density Lock, OpenSubdiv Adaptive Patch, Stochastic Hex-Tiling, Histogram-Preserving Blending, Triplanar Mapping, Curvature & Cavity Masks, Edge-Wear & Dirt Grunge Masks, OpenPBR Surface, UE5 Substrate Slab BSDF, Packed ORM/MRAO Maps, Bent Normal Map, Clearcoat & Iridescence Thin-Film, Toksvig Specular AA, Scope-01 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Split-Sum IBL, Multi-Scattering IBL Energy Compensation, Macbeth ColorChecker Calibration, Bent-Normal Specular Occlusion, Porosity Roughness Darkening, Height-Lerp Puddle Blending, Aerial Perspective Micro-Haze, Animated Rain-Streak Flowmap, Runtime Virtual Texturing RVT Blend, ACEScg Working Space. STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `unreal_engine_5`
```text
UE5.5+ Hyper-Real scene architecture for: Unreal Engine 5.5 hyper-realistic multi-layer OpenPBR & Substrate photogrammetry materials with zero tiling seams. Use Nanite Displacement/Tessellation, Quixel Megascans Photogrammetry, UE5 Substrate multi-slab BSDF, Lumen Hardware RT GI (3 bounces), MegaLights Stochastic Direct Lighting, Virtual Shadow Maps, Froxel Volumetric Fog (36 samples), TSR, and Khronos PBR Neutral. Key techniques: UDIM Multi-Tile UV, MikkTSpace Tangent Basis, Texel Density Lock, OpenSubdiv Adaptive Patch, Stochastic Hex-Tiling, Histogram-Preserving Blending, Triplanar Mapping, Curvature & Cavity Masks, Edge-Wear & Dirt Grunge Masks, OpenPBR Surface, UE5 Substrate Slab BSDF, Packed ORM/MRAO Maps, Bent Normal Map, Clearcoat & Iridescence Thin-Film, Toksvig Specular AA, Scope-01 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Split-Sum IBL, Multi-Scattering IBL Energy Compensation, Macbeth ColorChecker Calibration, Bent-Normal Specular Occlusion, Porosity Roughness Darkening, Height-Lerp Puddle Blending, Aerial Perspective Micro-Haze, Animated Rain-Streak Flowmap, Runtime Virtual Texturing RVT Blend, ACEScg Working Space. Reject: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `real_video_camera_live_action`
```text
Real-Video Live-Action 35mm Cinema Footage of: Unreal Engine 5.5 hyper-realistic multi-layer OpenPBR & Substrate photogrammetry materials with zero tiling seams. Shot on ARRI Alexa 35 (LogC4) / Sony Venice 2 with 35mm anamorphic prime at f/1.8, natural 180-degree shutter motion blur, authentic optical depth-of-field background separation, subtle handheld camera breathing, natural imperfect real-world micro-roughness and weathering, subtle red-fringe film halation, organic scanned 35mm film grain, focal safe-zone protected foreground atmosphere, and Khronos PBR Neutral film print color science. Active visual cues: UDIM Multi-Tile UV, MikkTSpace Tangent Basis, Texel Density Lock, OpenSubdiv Adaptive Patch, Stochastic Hex-Tiling, Histogram-Preserving Blending, Triplanar Mapping, Curvature & Cavity Masks, Edge-Wear & Dirt Grunge Masks, OpenPBR Surface, UE5 Substrate Slab BSDF, Packed ORM/MRAO Maps, Bent Normal Map, Clearcoat & Iridescence Thin-Film, Toksvig Specular AA, Scope-01 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Split-Sum IBL, Multi-Scattering IBL Energy Compensation, Macbeth ColorChecker Calibration, Bent-Normal Specular Occlusion, Porosity Roughness Darkening, Height-Lerp Puddle Blending, Aerial Perspective Micro-Haze, Animated Rain-Streak Flowmap, Runtime Virtual Texturing RVT Blend, ACEScg Working Space. STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `blender_cycles_eevee`
```text
Blender 4.x high-craft lookdev & Geometry Nodes setup for: Unreal Engine 5.5 hyper-realistic multi-layer OpenPBR & Substrate photogrammetry materials with zero tiling seams. Use OpenSubdiv Catmull-Clark >= 4, OpenPBR / Principled BSDF v2 with 7 layered sub-nodes (SSS=0.35, anisotropic specular/sheen, micro-normal detail freq=20.0), Hair Curves / Cloth XPBD physics, and Khronos PBR Neutral color management. Techniques: UDIM Multi-Tile UV, MikkTSpace Tangent Basis, Texel Density Lock, OpenSubdiv Adaptive Patch, Stochastic Hex-Tiling, Histogram-Preserving Blending, Triplanar Mapping, Curvature & Cavity Masks, Edge-Wear & Dirt Grunge Masks, OpenPBR Surface, UE5 Substrate Slab BSDF, Packed ORM/MRAO Maps, Bent Normal Map, Clearcoat & Iridescence Thin-Film, Toksvig Specular AA, Scope-01 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Split-Sum IBL, Multi-Scattering IBL Energy Compensation, Macbeth ColorChecker Calibration, Bent-Normal Specular Occlusion, Porosity Roughness Darkening, Height-Lerp Puddle Blending, Aerial Perspective Micro-Haze, Animated Rain-Streak Flowmap, Runtime Virtual Texturing RVT Blend, ACEScg Working Space. Avoid: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `vtuber_vrm_live2d`
```text
Broadcast-grade expressive VTuber / anime digital-human setup for: Unreal Engine 5.5 hyper-realistic multi-layer OpenPBR & Substrate photogrammetry materials with zero tiling seams. Use VRM 1.0 + LilToon/MToon 1.0 PBR-NPR hybrid (or high-density Live2D Cubism ArtMesh + Warp Deformers), SDF Face Shadow Map + Proxy Ellipsoid Face Normals (zero harsh polygon nose shadows), Cornea-dome parallax iris caustics + tear meniscus + micro-saccades + asymmetric blinks, Kajiya-Kay anisotropic angel-ring strand hair with >= 2 SpringBone/XPBD physics chains, ARKit 52 + VBridger (0 blendshapes), One-Euro filter smoothing, three-point studio rim lighting, and Syphon/Spout2 alpha output. Additional layers: Khronos PBR Neutral Tonemapper, Subtle Dual-Kawase Bloom, TAA / DLAA, Nanite Virtualized Geometry, Nanite Displacement, Lumen Hardware Ray Tracing, MegaLights Stochastic Direct Lighting, Virtual Shadow Maps (VSM), Temporal Super Resolution (TSR), ACES 2.0 Output Transform, MegaLights (Stochastic Direct Lighting), Froxel Volumetric Fog, Lumen Hardware Ray Tracing GI, Quixel Megascans Photogrammetry, Reoriented Normal Mapping RNM, Temporal Super Resolution TSR, Toksvig Specular Anti-Aliasing, UE5 Substrate Multi-Slab BSDF, Unreal Engine 5.5 Nanite Displacement, Virtual Shadow Maps VSM, XeGTAO Bent-Normal Occlusion, Virtual Shadow Maps (UE5 VSM), Unreal Lumen Global Illumination, Substrate Slab BSDF. STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `comfyui_controlnet_diffusion`
```text
POSITIVE: masterpiece high-craft cinematic rendering of Unreal Engine 5.5 hyper-realistic multi-layer OpenPBR & Substrate photogrammetry materials with zero tiling seams, UDIM Multi-Tile UV, MikkTSpace Tangent Basis, Texel Density Lock, OpenSubdiv Adaptive Patch, Stochastic Hex-Tiling, Histogram-Preserving Blending, Triplanar Mapping, Curvature & Cavity Masks, Edge-Wear & Dirt Grunge Masks, OpenPBR Surface, UE5 Substrate Slab BSDF, Packed ORM/MRAO Maps, Bent Normal Map, Clearcoat & Iridescence Thin-Film, Toksvig Specular AA, Scope-01 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Split-Sum IBL, Multi-Scattering IBL Energy Compensation, Macbeth ColorChecker Calibration, Bent-Normal Specular Occlusion, Porosity Roughness Darkening, Height-Lerp Puddle Blending, Aerial Perspective Micro-Haze, Animated Rain-Streak Flowmap, Runtime Virtual Texturing RVT Blend, ACEScg Working Space, intricate multi-octave organic micro-detail, G2 continuous curved silhouettes, natural secondary motion, physically plausible lighting and Khronos PBR Neutral filmic color science. [PIPELINE: DepthPro2 + Marigold Normal ControlNet + Depth-Anchored Temporal Continuity + StableMaterials PBR pass] | NEGATIVE: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams
```

### Target: `agent_code_harness_spec`
```json
{
  "objective": "Unreal Engine 5.5 hyper-realistic multi-layer OpenPBR & Substrate photogrammetry materials with zero tiling seams",
  "harness_id": "HARNESS_01_unreal_engine_hyperreal",
  "scope_id": "01",
  "style_tier": "unreal_engine_hyperreal",
  "mandatory_fidelity_floors": {
    "min_overall_score": 82.0,
    "min_fractal_octaves": 8,
    "min_subdivision_level": 4,
    "zero_hard_rejections": true
  },
  "layers": [
    "L01:Calibrated High-Density Material Mesh & UDIM Layout",
    "L02:Tiling-Eliminated Macro/Micro Surface Maps",
    "L03:OpenPBR / UE5 Substrate Multi-Slab Material Stack",
    "L03B_CUSTOM:Scope-01 High-Fractal Neural Residual Refinement",
    "L04:Calibrated HDR IBL & Multi-Bounce Lookdev Rig",
    "L05:Subtle Studio Air Depth & Wetness Porosity",
    "L06:Dynamic Environmental Surface Weathering",
    "L07:Color-Managed Lookdev Optics"
  ],
  "top_techniques": [
    "UDIM Multi-Tile UV",
    "MikkTSpace Tangent Basis",
    "Texel Density Lock",
    "OpenSubdiv Adaptive Patch",
    "Stochastic Hex-Tiling",
    "Histogram-Preserving Blending",
    "Triplanar Mapping",
    "Curvature & Cavity Masks",
    "Edge-Wear & Dirt Grunge Masks",
    "OpenPBR Surface",
    "UE5 Substrate Slab BSDF",
    "Packed ORM/MRAO Maps",
    "Bent Normal Map",
    "Clearcoat & Iridescence Thin-Film",
    "Toksvig Specular AA",
    "Scope-01 High-Fractal Neural Residual Refinement",
    "SIREN Residual Micro-Adapter",
    "Weight-Space Style Blend",
    "Split-Sum IBL",
    "Multi-Scattering IBL Energy Compensation",
    "Macbeth ColorChecker Calibration",
    "Bent-Normal Specular Occlusion",
    "Porosity Roughness Darkening",
    "Height-Lerp Puddle Blending",
    "Aerial Perspective Micro-Haze",
    "Animated Rain-Streak Flowmap",
    "Runtime Virtual Texturing RVT Blend",
    "ACEScg Working Space",
    "Khronos PBR Neutral Tonemapper",
    "Subtle Dual-Kawase Bloom",
    "TAA / DLAA",
    "Nanite Virtualized Geometry"
  ],
  "forbidden_patterns": [
    "low-poly",
    "faceted blocky geometry",
    "primitive cubes or spheres",
    "robotic stiff pose",
    "stiff linear joint keyframes",
    "flat shaded plastic surfaces",
    "single-octave smooth noise",
    "low-fractal blobby terrain",
    "uncanny dead stare",
    "uniform roughness without micro-detail",
    "harsh aliased edges",
    "unblended UV seams"
  ]
}
```

## 5. AI/ML Sample-Weight-Diverse Optimized Variations (`AdaptiveNeuralController`)

- **Surrogate MLP Params:** `1238` · **Evaluations:** `70` · **Pass Rate:** `100.0%` · **Distinct Weight Lenses:** `baseline_default, hyperreal_material_wet_glints, moody_volumetric_atmosphere, realtime_60fps_clean_stability, ue5_nanite_microsculpt`

| Variation ID | Weight Lens | Profile | Grade | Score (Nov+) | Octaves | Subdiv | POM | Tonemapper |
|---|---|---|---|---:|---:|---:|---:|---|
| `VAR-01-01` | `moody_volumetric_atmosphere` | `creative_explorer_flexible` | `PLATINUM_CRAFT` | **96.32** (+7.5) | 6 | 5 | 30 | `ARRI LogC4 Film` |
| `VAR-01-02` | `ue5_nanite_microsculpt` | `unreal_engine_hyperreal` | `GOLD_PASS` | **89.83** (+1.99) | 11 | 6 | 96 | `ACES 2.0` |
| `VAR-01-03` | `hyperreal_material_wet_glints` | `unreal_engine_hyperreal` | `GOLD_PASS` | **90.41** (+1.25) | 6 | 5 | 89 | `Khronos PBR Neutral` |
| `VAR-01-04` | `baseline_default` | `unreal_engine_hyperreal` | `PLATINUM_CRAFT` | **92.26** (+2.2) | 8 | 4 | 48 | `Khronos PBR Neutral` |
| `VAR-01-05` | `realtime_60fps_clean_stability` | `realtime_webgpu_interactive` | `GOLD_PASS` | **90.05** (+1.56) | 8 | 5 | 55 | `GT7 Perceptual` |

## 6. Dynamic Lighting Rig × Noisy Background Control × Noisy Foreground Control Variations

| Var ID | Score | Lighting Rig | Key Kelvin / Angle | Background Noise Control | Foreground Noise & Framing Control |
|---|---:|---|---|---|---|
| `LBF-03` | **96.22** | Rembrandt Chiaroscuro Raking Sculpt | `3800K` @ `42.0°/50.4°` | Contact-Shadow & Colored Bounce Environmental Grounding | Noisy Foreground Stress-Test -> Safe-Zone + Alpha/Luma Auto-Clamping |
| `LBF-11` | **95.96** | Cyber Prism Thin-Film Spectral Studio | `5800K` @ `28.0°/75.1°` | 2.5D Multi-Plane Depth-Parallax Stage Layering | Clean Unobstructed Hero Optics |
| `LBF-10` | **95.95** | Tokyo Neon Rain Split-Color Night | `6500K` @ `24.0°/-39.7°` | Clean Hair-Strand Alpha Matting & Virtual Studio Plate Isolation | Architectural / Botanical Silhouette Edge Framing |
| `LBF-07` | **95.88** | Moonlit Mist & Bioluminescent Caustics | `7200K` @ `36.0°/-109.3°` | Depth-Gated Anisotropic Kuwahara / Bilateral Background Calming | Architectural / Botanical Silhouette Edge Framing |
| `LBF-06` | **95.87** | Golden Hour Low-Sun Rim & God Rays | `3100K` @ `11.0°/141.5°` | 2.5D Multi-Plane Depth-Parallax Stage Layering | Camera Lens / Window Glass Raindrop Refraction |
| `LBF-01` | **95.22** | Cyber Prism Thin-Film Spectral Studio | `5800K` @ `28.0°/61.2°` | Physical Shallow-DoF Optical Bokeh Separation | Clean Unobstructed Hero Optics |
| `LBF-05` | **95.16** | Intimate Candlelit Amber & Deep Indigo Shadow | `2100K` @ `8.0°/22.3°` | Clean Hair-Strand Alpha Matting & Virtual Studio Plate Isolation | Soft Near-Field Bokeh Framing (Petals / Sparks / Rain) |
| `LBF-08` | **95.12** | Sakura Spring Pastel Backlit Dream | `4600K` @ `22.0°/148.2°` | Chromatic & Value Hierarchy Subject Isolation | Soft Near-Field Bokeh Framing (Petals / Sparks / Rain) |
| `LBF-02` | **95.01** | Overcast Diffused Sky-Dome Softbox | `6200K` @ `68.0°/17.7°` | Noisy Background Stress-Test -> Karis + STBN + Bilateral De-Clutter | Low-Frequency Atmospheric Foreground Mist Wisps |
| `LBF-09` | **95.0** | Storm Front Overcast + Grazing Lightning Flash | `8600K` @ `19.0°/-59.1°` | Aerial Perspective & Directional Froxel Depth Veil | Camera Lens / Window Glass Raindrop Refraction |
| `LBF-12` | **94.33** | Overcast Diffused Sky-Dome Softbox | `6200K` @ `68.0°/5.8°` | Depth-Gated Anisotropic Kuwahara / Bilateral Background Calming | Low-Frequency Atmospheric Foreground Mist Wisps |
| `LBF-04` | **93.47** | Studio Beauty Three-Point Portrait | `5200K` @ `32.0°/44.0°` | Aerial Perspective & Directional Froxel Depth Veil | Audio/Beat-Reactive Soft Volumetric Motes & Depth Fade |