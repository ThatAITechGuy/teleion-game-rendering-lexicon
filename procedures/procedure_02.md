# Harness Procedure 02: Deep Surface Indentations, Microgeometry, Displacement & Glint Harness

> **Style Tier:** `unreal_engine_hyperreal` · **Baseline Fidelity Score:** **`94.43/100`** (`PASSED=True`) · **Layers:** `8` (incl. hot-inserted sublayer)
>
> True geometric & parallax surface indentations (cracks, chisel marks, carved relief, micro-scratches, pores) with Hardware DMM/Tessellation, POM, and sparkling micro-glints.

## 1. Multi-Layer Architecture Stack (Hot-Swappable & Insertable)

| Order | Layer ID | Stage | Title | Core Techniques | Shader / Engine Hooks |
|---:|---|---|---|---|---|
| 1 | `L01` | `GEOMETRY` | **Adaptive Subdivision, Nanite Tessellation & Hardware DMM** | Nanite Displacement, Hardware Displaced Micro-Meshes DMM, Crack-Free Adaptive Tessellation, Opacity Micro-Maps OMM | `evalDMM, tessEdgeFactor` |
| 2 | `L02` | `MICRO_DETAIL` | **Deep Indentation POM, Cone-Step & Reoriented Micro-Normals** | Parallax Occlusion Mapping POM, Relaxed Cone Step Mapping RCSM, POM Soft Self-Shadowing, Pixel Depth Offset PDO, Vector Displacement Mapping VDM, Reoriented Normal Mapping RNM | `raymarchPOM, blendRNM` |
| 3 | `L03` | `MATERIAL` | **Microfacet Energy Compensation & Stochastic Glints** | Anisotropic GGX, Kulla-Conty Multiple-Scattering Microfacet, Chermain/Yan Specular Micro-Glints, Kaplanyan-Hill Geometric Specular AA, LEAN/LEADR Mapping, DBuffer Impact & Scratch Decals | `evalGlintBRDF, kullaContyComp` |
| 4 | `L03B_CUSTOM` | `MATERIAL_SUBLAYER` | **Scope-02 High-Fractal Neural Residual Refinement** *(inserted)* | Scope-02 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend | `evalInsertedSublayer` |
| 5 | `L04` | `LIGHTING` | **Raking Grazing Light & Contact Micro-Shadowing** | Screen-Space Contact Shadows, PCSS Variable Penumbra, Virtual Shadow Maps, GTAO Cavity Occlusion | `traceContactShadow` |
| 6 | `L05` | `VOLUMETRICS` | **Cavity Moisture & Fine Dust Scattering** | Height-Masked Cavity Wetness, Froxel Micro-Dust Scattering | `cavityDustScatter` |
| 7 | `L06` | `MOTION` | **Dynamic Indentation & Wear Response** | Runtime SDF Surface Carving, Deformable Footprint/Track Heightfield | `sdfCarveUpdate` |
| 8 | `L07` | `POSTFX` | **Crisp Anti-Aliased Micro-Detail Preservation** | Temporal Super Resolution TSR, Contrast Adaptive Sharpening RCAS, ACES 2.0 Tonemapper | `applyRCAS` |

## 2. Executable 8-Step Harness Procedure

### `01_PREFLIGHT` — Workspace, Hardware & Synonym Expansion Preflight
Load Scope 02 (Deep Surface Indentations, Microgeometry, Displacement & Glint Harness) synonym graph, verify GPU/VRAM/disk budget, lock target color space (Linear/ACEScg), and assert Anti-Slop Negative Guards.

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
Evaluate all 6 fidelity dimensions (must clear overall >=82 and 0 hard rejections). Run surrogate-guided evolutionary mutations to emit Pareto-diverse passing variations measured via POM silhouette error, normal-variance specular AA stability, displacement crack-free audit.

### `08_EXPORT_AND_PUBLISH` — Export Multi-Engine Artifacts, Shaders & Verification Receipts
Export GLSL/WGSL/PyTorch code, engine-specific prompts, deterministic seeds, visual contact proofs, and SHA-256 verification receipts.

## 3. Strict Anti-Robotic / Anti-Low-Poly / High-Fractal Quality Gates

- **Dimension Scores:** `{"anti_slop_compliance": 100.0, "fractal_complexity": 100.0, "geometric_density": 99.2, "organic_motion_anti_robotic": 78.5, "material_micro_fidelity": 97.14, "lighting_atmosphere_optics": 95.0, "bg_fg_composition_optics": 80.0}`
- **Hard Rejections:** `[]`
- **Mandatory Negative Constraints:** low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams

## 4. Multi-Engine Ready-to-Use Prompts

### Target: `threejs_webgpu_glsl`
```text
Build a high-craft WebGL2 / WebGPU Three.js TSL scene for: Unreal Engine 5.5 deep carved surface indentations, Nanite displacement, POM relief and real-world mineral glints. Enforce subdivision_level>=5, fractal_octaves>=9, domain_warp=0.62, pom_steps=64, specular_aa=0.95, tonemapper=ACES 2.0. Active multi-layer stack: Nanite Displacement, Hardware Displaced Micro-Meshes DMM, Crack-Free Adaptive Tessellation, Opacity Micro-Maps OMM, Parallax Occlusion Mapping POM, Relaxed Cone Step Mapping RCSM, POM Soft Self-Shadowing, Pixel Depth Offset PDO, Vector Displacement Mapping VDM, Reoriented Normal Mapping RNM, Anisotropic GGX, Kulla-Conty Multiple-Scattering Microfacet, Chermain/Yan Specular Micro-Glints, Kaplanyan-Hill Geometric Specular AA, LEAN/LEADR Mapping, DBuffer Impact & Scratch Decals, Scope-02 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Screen-Space Contact Shadows, PCSS Variable Penumbra, Virtual Shadow Maps, GTAO Cavity Occlusion, Height-Masked Cavity Wetness, Froxel Micro-Dust Scattering, Runtime SDF Surface Carving, Deformable Footprint/Track Heightfield, Temporal Super Resolution TSR. STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `unreal_engine_5`
```text
UE5.5+ Hyper-Real scene architecture for: Unreal Engine 5.5 deep carved surface indentations, Nanite displacement, POM relief and real-world mineral glints. Use Nanite Displacement/Tessellation, Quixel Megascans Photogrammetry, UE5 Substrate multi-slab BSDF, Lumen Hardware RT GI (3 bounces), MegaLights Stochastic Direct Lighting, Virtual Shadow Maps, Froxel Volumetric Fog (40 samples), TSR, and ACES 2.0. Key techniques: Nanite Displacement, Hardware Displaced Micro-Meshes DMM, Crack-Free Adaptive Tessellation, Opacity Micro-Maps OMM, Parallax Occlusion Mapping POM, Relaxed Cone Step Mapping RCSM, POM Soft Self-Shadowing, Pixel Depth Offset PDO, Vector Displacement Mapping VDM, Reoriented Normal Mapping RNM, Anisotropic GGX, Kulla-Conty Multiple-Scattering Microfacet, Chermain/Yan Specular Micro-Glints, Kaplanyan-Hill Geometric Specular AA, LEAN/LEADR Mapping, DBuffer Impact & Scratch Decals, Scope-02 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Screen-Space Contact Shadows, PCSS Variable Penumbra, Virtual Shadow Maps, GTAO Cavity Occlusion, Height-Masked Cavity Wetness, Froxel Micro-Dust Scattering, Runtime SDF Surface Carving, Deformable Footprint/Track Heightfield, Temporal Super Resolution TSR. Reject: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `real_video_camera_live_action`
```text
Real-Video Live-Action 35mm Cinema Footage of: Unreal Engine 5.5 deep carved surface indentations, Nanite displacement, POM relief and real-world mineral glints. Shot on ARRI Alexa 35 (LogC4) / Sony Venice 2 with 35mm anamorphic prime at f/1.8, natural 180-degree shutter motion blur, authentic optical depth-of-field background separation, subtle handheld camera breathing, natural imperfect real-world micro-roughness and weathering, subtle red-fringe film halation, organic scanned 35mm film grain, focal safe-zone protected foreground atmosphere, and ACES 2.0 film print color science. Active visual cues: Nanite Displacement, Hardware Displaced Micro-Meshes DMM, Crack-Free Adaptive Tessellation, Opacity Micro-Maps OMM, Parallax Occlusion Mapping POM, Relaxed Cone Step Mapping RCSM, POM Soft Self-Shadowing, Pixel Depth Offset PDO, Vector Displacement Mapping VDM, Reoriented Normal Mapping RNM, Anisotropic GGX, Kulla-Conty Multiple-Scattering Microfacet, Chermain/Yan Specular Micro-Glints, Kaplanyan-Hill Geometric Specular AA, LEAN/LEADR Mapping, DBuffer Impact & Scratch Decals, Scope-02 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Screen-Space Contact Shadows, PCSS Variable Penumbra, Virtual Shadow Maps, GTAO Cavity Occlusion, Height-Masked Cavity Wetness, Froxel Micro-Dust Scattering, Runtime SDF Surface Carving, Deformable Footprint/Track Heightfield, Temporal Super Resolution TSR. STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `blender_cycles_eevee`
```text
Blender 4.x high-craft lookdev & Geometry Nodes setup for: Unreal Engine 5.5 deep carved surface indentations, Nanite displacement, POM relief and real-world mineral glints. Use OpenSubdiv Catmull-Clark >= 5, OpenPBR / Principled BSDF v2 with 6 layered sub-nodes (SSS=0.3, anisotropic specular/sheen, micro-normal detail freq=24.0), Hair Curves / Cloth XPBD physics, and ACES 2.0 color management. Techniques: Nanite Displacement, Hardware Displaced Micro-Meshes DMM, Crack-Free Adaptive Tessellation, Opacity Micro-Maps OMM, Parallax Occlusion Mapping POM, Relaxed Cone Step Mapping RCSM, POM Soft Self-Shadowing, Pixel Depth Offset PDO, Vector Displacement Mapping VDM, Reoriented Normal Mapping RNM, Anisotropic GGX, Kulla-Conty Multiple-Scattering Microfacet, Chermain/Yan Specular Micro-Glints, Kaplanyan-Hill Geometric Specular AA, LEAN/LEADR Mapping, DBuffer Impact & Scratch Decals, Scope-02 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Screen-Space Contact Shadows, PCSS Variable Penumbra, Virtual Shadow Maps, GTAO Cavity Occlusion, Height-Masked Cavity Wetness, Froxel Micro-Dust Scattering, Runtime SDF Surface Carving, Deformable Footprint/Track Heightfield, Temporal Super Resolution TSR. Avoid: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `vtuber_vrm_live2d`
```text
Broadcast-grade expressive VTuber / anime digital-human setup for: Unreal Engine 5.5 deep carved surface indentations, Nanite displacement, POM relief and real-world mineral glints. Use VRM 1.0 + LilToon/MToon 1.0 PBR-NPR hybrid (or high-density Live2D Cubism ArtMesh + Warp Deformers), SDF Face Shadow Map + Proxy Ellipsoid Face Normals (zero harsh polygon nose shadows), Cornea-dome parallax iris caustics + tear meniscus + micro-saccades + asymmetric blinks, Kajiya-Kay anisotropic angel-ring strand hair with >= 2 SpringBone/XPBD physics chains, ARKit 52 + VBridger (0 blendshapes), One-Euro filter smoothing, three-point studio rim lighting, and Syphon/Spout2 alpha output. Additional layers: Contrast Adaptive Sharpening RCAS, ACES 2.0 Tonemapper, Parallax Occlusion Mapping (POM), Relaxed Cone Step Mapping (RCSM), Hardware Displaced Micro-Meshes (DMM), Vector Displacement Mapping (VDM), Pixel Depth Offset (PDO), Reoriented Normal Mapping (RNM), Chermain/Yan Stochastic Specular Glints, Relaxed Cone Step Mapping, Froxel Volumetric Fog, Lumen Hardware Ray Tracing GI, OpenPBR Surface, Quixel Megascans Photogrammetry, Toksvig Specular Anti-Aliasing, UE5 Substrate Multi-Slab BSDF, Unreal Engine 5.5 Nanite Displacement, Virtual Shadow Maps VSM, XeGTAO Bent-Normal Occlusion, Pixel Depth Offset, Procedural Grooves & Fluting Micro-Indentations, Skin Pore & Micro-Wrinkle Indentation Mapping, Hardware Displaced Micro-Meshes, Hybrid Parallax-Displacement Blending. STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `comfyui_controlnet_diffusion`
```text
POSITIVE: masterpiece high-craft cinematic rendering of Unreal Engine 5.5 deep carved surface indentations, Nanite displacement, POM relief and real-world mineral glints, Nanite Displacement, Hardware Displaced Micro-Meshes DMM, Crack-Free Adaptive Tessellation, Opacity Micro-Maps OMM, Parallax Occlusion Mapping POM, Relaxed Cone Step Mapping RCSM, POM Soft Self-Shadowing, Pixel Depth Offset PDO, Vector Displacement Mapping VDM, Reoriented Normal Mapping RNM, Anisotropic GGX, Kulla-Conty Multiple-Scattering Microfacet, Chermain/Yan Specular Micro-Glints, Kaplanyan-Hill Geometric Specular AA, LEAN/LEADR Mapping, DBuffer Impact & Scratch Decals, Scope-02 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Screen-Space Contact Shadows, PCSS Variable Penumbra, Virtual Shadow Maps, GTAO Cavity Occlusion, Height-Masked Cavity Wetness, Froxel Micro-Dust Scattering, Runtime SDF Surface Carving, Deformable Footprint/Track Heightfield, Temporal Super Resolution TSR, intricate multi-octave organic micro-detail, G2 continuous curved silhouettes, natural secondary motion, physically plausible lighting and ACES 2.0 filmic color science. [PIPELINE: DepthPro2 + Marigold Normal ControlNet + Depth-Anchored Temporal Continuity + StableMaterials PBR pass] | NEGATIVE: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams
```

### Target: `agent_code_harness_spec`
```json
{
  "objective": "Unreal Engine 5.5 deep carved surface indentations, Nanite displacement, POM relief and real-world mineral glints",
  "harness_id": "HARNESS_02_unreal_engine_hyperreal",
  "scope_id": "02",
  "style_tier": "unreal_engine_hyperreal",
  "mandatory_fidelity_floors": {
    "min_overall_score": 82.0,
    "min_fractal_octaves": 9,
    "min_subdivision_level": 5,
    "zero_hard_rejections": true
  },
  "layers": [
    "L01:Adaptive Subdivision, Nanite Tessellation & Hardware DMM",
    "L02:Deep Indentation POM, Cone-Step & Reoriented Micro-Normals",
    "L03:Microfacet Energy Compensation & Stochastic Glints",
    "L03B_CUSTOM:Scope-02 High-Fractal Neural Residual Refinement",
    "L04:Raking Grazing Light & Contact Micro-Shadowing",
    "L05:Cavity Moisture & Fine Dust Scattering",
    "L06:Dynamic Indentation & Wear Response",
    "L07:Crisp Anti-Aliased Micro-Detail Preservation"
  ],
  "top_techniques": [
    "Nanite Displacement",
    "Hardware Displaced Micro-Meshes DMM",
    "Crack-Free Adaptive Tessellation",
    "Opacity Micro-Maps OMM",
    "Parallax Occlusion Mapping POM",
    "Relaxed Cone Step Mapping RCSM",
    "POM Soft Self-Shadowing",
    "Pixel Depth Offset PDO",
    "Vector Displacement Mapping VDM",
    "Reoriented Normal Mapping RNM",
    "Anisotropic GGX",
    "Kulla-Conty Multiple-Scattering Microfacet",
    "Chermain/Yan Specular Micro-Glints",
    "Kaplanyan-Hill Geometric Specular AA",
    "LEAN/LEADR Mapping",
    "DBuffer Impact & Scratch Decals",
    "Scope-02 High-Fractal Neural Residual Refinement",
    "SIREN Residual Micro-Adapter",
    "Weight-Space Style Blend",
    "Screen-Space Contact Shadows",
    "PCSS Variable Penumbra",
    "Virtual Shadow Maps",
    "GTAO Cavity Occlusion",
    "Height-Masked Cavity Wetness",
    "Froxel Micro-Dust Scattering",
    "Runtime SDF Surface Carving",
    "Deformable Footprint/Track Heightfield",
    "Temporal Super Resolution TSR",
    "Contrast Adaptive Sharpening RCAS",
    "ACES 2.0 Tonemapper",
    "Parallax Occlusion Mapping (POM)",
    "Relaxed Cone Step Mapping (RCSM)"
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
| `VAR-02-01` | `ue5_nanite_microsculpt` | `unreal_engine_hyperreal` | `PLATINUM_CRAFT` | **99.25** (+2.28) | 9 | 4 | 96 | `GT7 Perceptual` |
| `VAR-02-02` | `moody_volumetric_atmosphere` | `creative_explorer_flexible` | `PLATINUM_CRAFT` | **98.66** (+7.5) | 11 | 6 | 39 | `Khronos PBR Neutral` |
| `VAR-02-03` | `realtime_60fps_clean_stability` | `realtime_webgpu_interactive` | `PLATINUM_CRAFT` | **95.97** (+4.14) | 11 | 6 | 96 | `AgX` |
| `VAR-02-04` | `hyperreal_material_wet_glints` | `unreal_engine_hyperreal` | `PLATINUM_CRAFT` | **95.83** (+3.03) | 9 | 5 | 28 | `AgX` |
| `VAR-02-05` | `baseline_default` | `unreal_engine_hyperreal` | `PLATINUM_CRAFT` | **96.63** (+2.2) | 9 | 5 | 64 | `ACES 2.0` |

## 6. Dynamic Lighting Rig × Noisy Background Control × Noisy Foreground Control Variations

| Var ID | Score | Lighting Rig | Key Kelvin / Angle | Background Noise Control | Foreground Noise & Framing Control |
|---|---:|---|---|---|---|
| `LBF-06` | **98.04** | Golden Hour Low-Sun Rim & God Rays | `3100K` @ `11.0°/139.3°` | 2.5D Multi-Plane Depth-Parallax Stage Layering | Camera Lens / Window Glass Raindrop Refraction |
| `LBF-11` | **98.04** | Intimate Candlelit Amber & Deep Indigo Shadow | `2100K` @ `8.0°/38.6°` | 2.5D Multi-Plane Depth-Parallax Stage Layering | Clean Unobstructed Hero Optics |
| `LBF-01` | **97.86** | Intimate Candlelit Amber & Deep Indigo Shadow | `2100K` @ `8.0°/16.9°` | Physical Shallow-DoF Optical Bokeh Separation | Clean Unobstructed Hero Optics |
| `LBF-09` | **97.81** | Sakura Spring Pastel Backlit Dream | `4600K` @ `22.0°/144.3°` | Aerial Perspective & Directional Froxel Depth Veil | Camera Lens / Window Glass Raindrop Refraction |
| `LBF-10` | **97.67** | Studio Beauty Three-Point Portrait | `5200K` @ `32.0°/54.9°` | Clean Hair-Strand Alpha Matting & Virtual Studio Plate Isolation | Architectural / Botanical Silhouette Edge Framing |
| `LBF-07` | **97.35** | Moonlit Mist & Bioluminescent Caustics | `7200K` @ `36.0°/-109.8°` | Depth-Gated Anisotropic Kuwahara / Bilateral Background Calming | Architectural / Botanical Silhouette Edge Framing |
| `LBF-03` | **97.34** | Storm Front Overcast + Grazing Lightning Flash | `8600K` @ `19.0°/-60.0°` | Contact-Shadow & Colored Bounce Environmental Grounding | Noisy Foreground Stress-Test -> Safe-Zone + Alpha/Luma Auto-Clamping |
| `LBF-08` | **97.12** | Overcast Diffused Sky-Dome Softbox | `6200K` @ `68.0°/13.3°` | Chromatic & Value Hierarchy Subject Isolation | Soft Near-Field Bokeh Framing (Petals / Sparks / Rain) |
| `LBF-02` | **96.98** | Rembrandt Chiaroscuro Raking Sculpt | `3800K` @ `42.0°/49.8°` | Noisy Background Stress-Test -> Karis + STBN + Bilateral De-Clutter | Low-Frequency Atmospheric Foreground Mist Wisps |
| `LBF-05` | **96.85** | Cyber Prism Thin-Film Spectral Studio | `5800K` @ `28.0°/64.6°` | Clean Hair-Strand Alpha Matting & Virtual Studio Plate Isolation | Soft Near-Field Bokeh Framing (Petals / Sparks / Rain) |
| `LBF-12` | **96.65** | Rembrandt Chiaroscuro Raking Sculpt | `3800K` @ `42.0°/48.5°` | Depth-Gated Anisotropic Kuwahara / Bilateral Background Calming | Low-Frequency Atmospheric Foreground Mist Wisps |
| `LBF-04` | **96.61** | Tokyo Neon Rain Split-Color Night | `6500K` @ `24.0°/-54.4°` | Aerial Perspective & Directional Froxel Depth Veil | Audio/Beat-Reactive Soft Volumetric Motes & Depth Fade |