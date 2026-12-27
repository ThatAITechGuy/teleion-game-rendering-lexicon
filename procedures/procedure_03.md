# Harness Procedure 03: High-Fractal Procedural Noise, Geomorphology Erosion & PCG World Harness

> **Style Tier:** `unreal_engine_hyperreal` · **Baseline Fidelity Score:** **`91.89/100`** (`PASSED=True`) · **Layers:** `8` (incl. hot-inserted sublayer)
>
> Multi-octave domain-warped procedural terrain, hydraulic/thermal/aeolian erosion, STBN blue-noise sampling, and constraint-based WFC/SDF organic architecture.

## 1. Multi-Layer Architecture Stack (Hot-Swappable & Insertable)

| Order | Layer ID | Stage | Title | Core Techniques | Shader / Engine Hooks |
|---:|---|---|---|---|---|
| 1 | `L01` | `GEOMETRY` | **Continuous CDLOD / Dual-Contouring Voxel Overhang Terrain** | CDLOD Continuous Terrain, Dual Contouring QEF Sharp Ridges, Transvoxel Stitch Cells, SDF CSG Smooth-Min Overhangs | `evalTerrainSDF, dualContourQEF` |
| 2 | `L02` | `MICRO_DETAIL` | **10-Octave Domain-Warped Ridged & Eroded Noise Stack** | OpenSimplex2S Analytical Derivatives, Iq Multi-Level Domain Warping, Ridged Multifractal, Swiss & Jordan Turbulence, Worley Voronoi Crackle, Gabor & Phasor Anisotropic Noise, STBN Spatiotemporal Blue Noise | `fbmDerivWarp, voronoiCrackle` |
| 3 | `L03` | `MATERIAL` | **Geomorphometric Erosion & Whittaker Biome Splatting** | Hydraulic Pipe-Model Erosion, Thermal Talus-Angle Scree, Aeolian Wind Dunes, D-Infinity Flow Accumulation Maps, Slope/Curvature/TPI Biome Autotiling, Rock-Moss-Snow Height-Lerp | `simulatePipeErosion, biomeSplat` |
| 4 | `L03B_CUSTOM` | `MATERIAL_SUBLAYER` | **Scope-03 High-Fractal Neural Residual Refinement** *(inserted)* | Scope-03 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend | `evalInsertedSublayer` |
| 5 | `L04` | `LIGHTING` | **Horizon-Mapped Mountain Self-Shadowing & Sky Radiance** | Horizon Mapping, Cascaded Shadow Maps CSM, Lumen / DDGI Bounce Radiance, Snow Sparkle Micro-Glints | `evalHorizonShadow` |
| 6 | `L05` | `VOLUMETRICS` | **Alpine Valley Mist & Orographic Cloud Plumes** | Exponential Height Valley Fog, Hillaire Aerial Perspective LUT, Orographic Cloud Advection | `sampleAerialPerspective` |
| 7 | `L06` | `MOTION` | **Flowing River Networks & Wind-Swept Alpine Grass** | Dendritic River Flowmap, Wind-Advected Curl-Noise Pollen/Snow | `advectCurlParticles` |
| 8 | `L07` | `POSTFX` | **Wide-Landscape Cinema Optics** | AgX Tonemapper, Atmospheric Distance Contrast, Subtle Anamorphic Lens Flare | `tonemapAgX` |

## 2. Executable 8-Step Harness Procedure

### `01_PREFLIGHT` — Workspace, Hardware & Synonym Expansion Preflight
Load Scope 03 (High-Fractal Procedural Noise, Geomorphology Erosion & PCG World Harness) synonym graph, verify GPU/VRAM/disk budget, lock target color space (Linear/ACEScg), and assert Anti-Slop Negative Guards.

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
Evaluate all 6 fidelity dimensions (must clear overall >=82 and 0 hard rejections). Run surrogate-guided evolutionary mutations to emit Pareto-diverse passing variations measured via Power-spectral fractal slope (1/f^beta), watershed drainage continuity, zero grid-axis artifacts.

### `08_EXPORT_AND_PUBLISH` — Export Multi-Engine Artifacts, Shaders & Verification Receipts
Export GLSL/WGSL/PyTorch code, engine-specific prompts, deterministic seeds, visual contact proofs, and SHA-256 verification receipts.

## 3. Strict Anti-Robotic / Anti-Low-Poly / High-Fractal Quality Gates

- **Dimension Scores:** `{"anti_slop_compliance": 100.0, "fractal_complexity": 100.0, "geometric_density": 86.8, "organic_motion_anti_robotic": 85.5, "material_micro_fidelity": 87.0, "lighting_atmosphere_optics": 100.0, "bg_fg_composition_optics": 80.0}`
- **Hard Rejections:** `[]`
- **Mandatory Negative Constraints:** low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams

## 4. Multi-Engine Ready-to-Use Prompts

### Target: `threejs_webgpu_glsl`
```text
Build a high-craft WebGL2 / WebGPU Three.js TSL scene for: Hyper-realistic 10-octave domain-warped alpine canyon & fernwater creek with hydraulic erosion and river deltas. Enforce subdivision_level>=5, fractal_octaves>=10, domain_warp=0.78, pom_steps=48, specular_aa=0.85, tonemapper=AgX. Active multi-layer stack: CDLOD Continuous Terrain, Dual Contouring QEF Sharp Ridges, Transvoxel Stitch Cells, SDF CSG Smooth-Min Overhangs, OpenSimplex2S Analytical Derivatives, Iq Multi-Level Domain Warping, Ridged Multifractal, Swiss & Jordan Turbulence, Worley Voronoi Crackle, Gabor & Phasor Anisotropic Noise, STBN Spatiotemporal Blue Noise, Hydraulic Pipe-Model Erosion, Thermal Talus-Angle Scree, Aeolian Wind Dunes, D-Infinity Flow Accumulation Maps, Slope/Curvature/TPI Biome Autotiling, Rock-Moss-Snow Height-Lerp, Scope-03 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Horizon Mapping, Cascaded Shadow Maps CSM, Lumen / DDGI Bounce Radiance, Snow Sparkle Micro-Glints, Exponential Height Valley Fog, Hillaire Aerial Perspective LUT, Orographic Cloud Advection, Dendritic River Flowmap. STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `unreal_engine_5`
```text
UE5.5+ Hyper-Real scene architecture for: Hyper-realistic 10-octave domain-warped alpine canyon & fernwater creek with hydraulic erosion and river deltas. Use Nanite Displacement/Tessellation, Quixel Megascans Photogrammetry, UE5 Substrate multi-slab BSDF, Lumen Hardware RT GI (3 bounces), MegaLights Stochastic Direct Lighting, Virtual Shadow Maps, Froxel Volumetric Fog (48 samples), TSR, and AgX. Key techniques: CDLOD Continuous Terrain, Dual Contouring QEF Sharp Ridges, Transvoxel Stitch Cells, SDF CSG Smooth-Min Overhangs, OpenSimplex2S Analytical Derivatives, Iq Multi-Level Domain Warping, Ridged Multifractal, Swiss & Jordan Turbulence, Worley Voronoi Crackle, Gabor & Phasor Anisotropic Noise, STBN Spatiotemporal Blue Noise, Hydraulic Pipe-Model Erosion, Thermal Talus-Angle Scree, Aeolian Wind Dunes, D-Infinity Flow Accumulation Maps, Slope/Curvature/TPI Biome Autotiling, Rock-Moss-Snow Height-Lerp, Scope-03 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Horizon Mapping, Cascaded Shadow Maps CSM, Lumen / DDGI Bounce Radiance, Snow Sparkle Micro-Glints, Exponential Height Valley Fog, Hillaire Aerial Perspective LUT, Orographic Cloud Advection, Dendritic River Flowmap. Reject: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `real_video_camera_live_action`
```text
Real-Video Live-Action 35mm Cinema Footage of: Hyper-realistic 10-octave domain-warped alpine canyon & fernwater creek with hydraulic erosion and river deltas. Shot on ARRI Alexa 35 (LogC4) / Sony Venice 2 with 35mm anamorphic prime at f/1.8, natural 180-degree shutter motion blur, authentic optical depth-of-field background separation, subtle handheld camera breathing, natural imperfect real-world micro-roughness and weathering, subtle red-fringe film halation, organic scanned 35mm film grain, focal safe-zone protected foreground atmosphere, and AgX film print color science. Active visual cues: CDLOD Continuous Terrain, Dual Contouring QEF Sharp Ridges, Transvoxel Stitch Cells, SDF CSG Smooth-Min Overhangs, OpenSimplex2S Analytical Derivatives, Iq Multi-Level Domain Warping, Ridged Multifractal, Swiss & Jordan Turbulence, Worley Voronoi Crackle, Gabor & Phasor Anisotropic Noise, STBN Spatiotemporal Blue Noise, Hydraulic Pipe-Model Erosion, Thermal Talus-Angle Scree, Aeolian Wind Dunes, D-Infinity Flow Accumulation Maps, Slope/Curvature/TPI Biome Autotiling, Rock-Moss-Snow Height-Lerp, Scope-03 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Horizon Mapping, Cascaded Shadow Maps CSM, Lumen / DDGI Bounce Radiance, Snow Sparkle Micro-Glints, Exponential Height Valley Fog, Hillaire Aerial Perspective LUT, Orographic Cloud Advection, Dendritic River Flowmap. STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `blender_cycles_eevee`
```text
Blender 4.x high-craft lookdev & Geometry Nodes setup for: Hyper-realistic 10-octave domain-warped alpine canyon & fernwater creek with hydraulic erosion and river deltas. Use OpenSubdiv Catmull-Clark >= 5, OpenPBR / Principled BSDF v2 with 6 layered sub-nodes (SSS=0.28, anisotropic specular/sheen, micro-normal detail freq=22.0), Hair Curves / Cloth XPBD physics, and AgX color management. Techniques: CDLOD Continuous Terrain, Dual Contouring QEF Sharp Ridges, Transvoxel Stitch Cells, SDF CSG Smooth-Min Overhangs, OpenSimplex2S Analytical Derivatives, Iq Multi-Level Domain Warping, Ridged Multifractal, Swiss & Jordan Turbulence, Worley Voronoi Crackle, Gabor & Phasor Anisotropic Noise, STBN Spatiotemporal Blue Noise, Hydraulic Pipe-Model Erosion, Thermal Talus-Angle Scree, Aeolian Wind Dunes, D-Infinity Flow Accumulation Maps, Slope/Curvature/TPI Biome Autotiling, Rock-Moss-Snow Height-Lerp, Scope-03 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Horizon Mapping, Cascaded Shadow Maps CSM, Lumen / DDGI Bounce Radiance, Snow Sparkle Micro-Glints, Exponential Height Valley Fog, Hillaire Aerial Perspective LUT, Orographic Cloud Advection, Dendritic River Flowmap. Avoid: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `vtuber_vrm_live2d`
```text
Broadcast-grade expressive VTuber / anime digital-human setup for: Hyper-realistic 10-octave domain-warped alpine canyon & fernwater creek with hydraulic erosion and river deltas. Use VRM 1.0 + LilToon/MToon 1.0 PBR-NPR hybrid (or high-density Live2D Cubism ArtMesh + Warp Deformers), SDF Face Shadow Map + Proxy Ellipsoid Face Normals (zero harsh polygon nose shadows), Cornea-dome parallax iris caustics + tear meniscus + micro-saccades + asymmetric blinks, Kajiya-Kay anisotropic angel-ring strand hair with >= 3 SpringBone/XPBD physics chains, ARKit 52 + VBridger (0 blendshapes), One-Euro filter smoothing, three-point studio rim lighting, and Syphon/Spout2 alpha output. Additional layers: Wind-Advected Curl-Noise Pollen/Snow, AgX Tonemapper, Atmospheric Distance Contrast, Subtle Anamorphic Lens Flare, 10-Octave Domain-Warped fBm & Ridged Multifractal, Worley Voronoi Crackle & Gabor Anisotropic Noise, Tessendorf FFT JONSWAP/TMA Wave Spectra, Hydraulic Pipe-Model & Thermal Talus Erosion, Multi-Cascade Projected Ocean & Gerstner Crests, Beer-Lambert Depth Absorption & Snell Refraction, Dual Contouring QEF Overhang Terrain, Chromatic Dispersion Underwater Caustics, Whittaker Slope/Curvature Biome Splatting, Jacobian Folding Foam & Kelvin Wakes, Fractional Brownian Motion (fBm), Shallow Water Equations (SWE) & Dual Flowmaps, Froxel Volumetric Fog, Lumen Hardware Ray Tracing GI, OpenPBR Surface, Quixel Megascans Photogrammetry, Reoriented Normal Mapping RNM, Temporal Super Resolution TSR, Toksvig Specular Anti-Aliasing, UE5 Substrate Multi-Slab BSDF. STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `comfyui_controlnet_diffusion`
```text
POSITIVE: masterpiece high-craft cinematic rendering of Hyper-realistic 10-octave domain-warped alpine canyon & fernwater creek with hydraulic erosion and river deltas, CDLOD Continuous Terrain, Dual Contouring QEF Sharp Ridges, Transvoxel Stitch Cells, SDF CSG Smooth-Min Overhangs, OpenSimplex2S Analytical Derivatives, Iq Multi-Level Domain Warping, Ridged Multifractal, Swiss & Jordan Turbulence, Worley Voronoi Crackle, Gabor & Phasor Anisotropic Noise, STBN Spatiotemporal Blue Noise, Hydraulic Pipe-Model Erosion, Thermal Talus-Angle Scree, Aeolian Wind Dunes, D-Infinity Flow Accumulation Maps, Slope/Curvature/TPI Biome Autotiling, Rock-Moss-Snow Height-Lerp, Scope-03 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Horizon Mapping, Cascaded Shadow Maps CSM, Lumen / DDGI Bounce Radiance, Snow Sparkle Micro-Glints, Exponential Height Valley Fog, Hillaire Aerial Perspective LUT, Orographic Cloud Advection, Dendritic River Flowmap, intricate multi-octave organic micro-detail, G2 continuous curved silhouettes, natural secondary motion, physically plausible lighting and AgX filmic color science. [PIPELINE: DepthPro2 + Marigold Normal ControlNet + Depth-Anchored Temporal Continuity + StableMaterials PBR pass] | NEGATIVE: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams
```

### Target: `agent_code_harness_spec`
```json
{
  "objective": "Hyper-realistic 10-octave domain-warped alpine canyon & fernwater creek with hydraulic erosion and river deltas",
  "harness_id": "HARNESS_03_unreal_engine_hyperreal",
  "scope_id": "03",
  "style_tier": "unreal_engine_hyperreal",
  "mandatory_fidelity_floors": {
    "min_overall_score": 82.0,
    "min_fractal_octaves": 10,
    "min_subdivision_level": 5,
    "zero_hard_rejections": true
  },
  "layers": [
    "L01:Continuous CDLOD / Dual-Contouring Voxel Overhang Terrain",
    "L02:10-Octave Domain-Warped Ridged & Eroded Noise Stack",
    "L03:Geomorphometric Erosion & Whittaker Biome Splatting",
    "L03B_CUSTOM:Scope-03 High-Fractal Neural Residual Refinement",
    "L04:Horizon-Mapped Mountain Self-Shadowing & Sky Radiance",
    "L05:Alpine Valley Mist & Orographic Cloud Plumes",
    "L06:Flowing River Networks & Wind-Swept Alpine Grass",
    "L07:Wide-Landscape Cinema Optics"
  ],
  "top_techniques": [
    "CDLOD Continuous Terrain",
    "Dual Contouring QEF Sharp Ridges",
    "Transvoxel Stitch Cells",
    "SDF CSG Smooth-Min Overhangs",
    "OpenSimplex2S Analytical Derivatives",
    "Iq Multi-Level Domain Warping",
    "Ridged Multifractal",
    "Swiss & Jordan Turbulence",
    "Worley Voronoi Crackle",
    "Gabor & Phasor Anisotropic Noise",
    "STBN Spatiotemporal Blue Noise",
    "Hydraulic Pipe-Model Erosion",
    "Thermal Talus-Angle Scree",
    "Aeolian Wind Dunes",
    "D-Infinity Flow Accumulation Maps",
    "Slope/Curvature/TPI Biome Autotiling",
    "Rock-Moss-Snow Height-Lerp",
    "Scope-03 High-Fractal Neural Residual Refinement",
    "SIREN Residual Micro-Adapter",
    "Weight-Space Style Blend",
    "Horizon Mapping",
    "Cascaded Shadow Maps CSM",
    "Lumen / DDGI Bounce Radiance",
    "Snow Sparkle Micro-Glints",
    "Exponential Height Valley Fog",
    "Hillaire Aerial Perspective LUT",
    "Orographic Cloud Advection",
    "Dendritic River Flowmap",
    "Wind-Advected Curl-Noise Pollen/Snow",
    "AgX Tonemapper",
    "Atmospheric Distance Contrast",
    "Subtle Anamorphic Lens Flare"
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

- **Surrogate MLP Params:** `1238` · **Evaluations:** `70` · **Pass Rate:** `100.0%` · **Distinct Weight Lenses:** `hyperreal_material_wet_glints, moody_volumetric_atmosphere, real_video_alexa35_optics, realtime_60fps_clean_stability, ue5_nanite_microsculpt`

| Variation ID | Weight Lens | Profile | Grade | Score (Nov+) | Octaves | Subdiv | POM | Tonemapper |
|---|---|---|---|---:|---:|---:|---:|---|
| `VAR-03-01` | `moody_volumetric_atmosphere` | `creative_explorer_flexible` | `PLATINUM_CRAFT` | **100.0** (+6.39) | 10 | 4 | 92 | `ARRI LogC4 Film` |
| `VAR-03-02` | `realtime_60fps_clean_stability` | `realtime_webgpu_interactive` | `GOLD_PASS` | **91.86** (+1.15) | 7 | 4 | 54 | `AgX` |
| `VAR-03-03` | `ue5_nanite_microsculpt` | `unreal_engine_hyperreal` | `PLATINUM_CRAFT` | **92.56** (+2.3) | 10 | 5 | 34 | `ARRI LogC4 Film` |
| `VAR-03-04` | `hyperreal_material_wet_glints` | `unreal_engine_hyperreal` | `GOLD_PASS` | **91.49** (+2.26) | 9 | 6 | 65 | `GT7 Perceptual` |
| `VAR-03-05` | `real_video_alexa35_optics` | `real_video_cinema` | `PLATINUM_CRAFT` | **92.4** (+2.58) | 9 | 4 | 67 | `Khronos PBR Neutral` |

## 6. Dynamic Lighting Rig × Noisy Background Control × Noisy Foreground Control Variations

| Var ID | Score | Lighting Rig | Key Kelvin / Angle | Background Noise Control | Foreground Noise & Framing Control |
|---|---:|---|---|---|---|
| `LBF-01` | **96.39** | Golden Hour Low-Sun Rim & God Rays | `3100K` @ `11.0°/154.2°` | Physical Shallow-DoF Optical Bokeh Separation | Clean Unobstructed Hero Optics |
| `LBF-11` | **96.39** | Golden Hour Low-Sun Rim & God Rays | `3100K` @ `11.0°/129.8°` | 2.5D Multi-Plane Depth-Parallax Stage Layering | Clean Unobstructed Hero Optics |
| `LBF-07` | **96.03** | Rembrandt Chiaroscuro Raking Sculpt | `3800K` @ `42.0°/55.7°` | Depth-Gated Anisotropic Kuwahara / Bilateral Background Calming | Architectural / Botanical Silhouette Edge Framing |
| `LBF-09` | **96.03** | Studio Beauty Three-Point Portrait | `5200K` @ `32.0°/25.7°` | Aerial Perspective & Directional Froxel Depth Veil | Camera Lens / Window Glass Raindrop Refraction |
| `LBF-06` | **95.67** | Cyber Prism Thin-Film Spectral Studio | `5800K` @ `28.0°/46.3°` | 2.5D Multi-Plane Depth-Parallax Stage Layering | Camera Lens / Window Glass Raindrop Refraction |
| `LBF-08` | **95.67** | Sakura Spring Pastel Backlit Dream | `4600K` @ `22.0°/124.9°` | Chromatic & Value Hierarchy Subject Isolation | Soft Near-Field Bokeh Framing (Petals / Sparks / Rain) |
| `LBF-10` | **95.67** | Tokyo Neon Rain Split-Color Night | `6500K` @ `24.0°/-35.6°` | Clean Hair-Strand Alpha Matting & Virtual Studio Plate Isolation | Architectural / Botanical Silhouette Edge Framing |
| `LBF-02` | **95.31** | Moonlit Mist & Bioluminescent Caustics | `7200K` @ `36.0°/-121.3°` | Noisy Background Stress-Test -> Karis + STBN + Bilateral De-Clutter | Low-Frequency Atmospheric Foreground Mist Wisps |
| `LBF-03` | **95.31** | Overcast Diffused Sky-Dome Softbox | `6200K` @ `68.0°/7.5°` | Contact-Shadow & Colored Bounce Environmental Grounding | Noisy Foreground Stress-Test -> Safe-Zone + Alpha/Luma Auto-Clamping |
| `LBF-05` | **95.31** | Intimate Candlelit Amber & Deep Indigo Shadow | `2100K` @ `8.0°/45.1°` | Clean Hair-Strand Alpha Matting & Virtual Studio Plate Isolation | Soft Near-Field Bokeh Framing (Petals / Sparks / Rain) |
| `LBF-04` | **93.87** | Storm Front Overcast + Grazing Lightning Flash | `8600K` @ `19.0°/-73.8°` | Aerial Perspective & Directional Froxel Depth Veil | Audio/Beat-Reactive Soft Volumetric Motes & Depth Fade |
| `LBF-12` | **93.87** | Moonlit Mist & Bioluminescent Caustics | `7200K` @ `36.0°/-128.7°` | Depth-Gated Anisotropic Kuwahara / Bilateral Background Calming | Low-Frequency Atmospheric Foreground Mist Wisps |