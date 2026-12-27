# Harness Procedure 05: Stochastic Direct Lighting, Global Illumination, Shadows & Ray Tracing Harness

> **Style Tier:** `unreal_engine_hyperreal` · **Baseline Fidelity Score:** **`86.9/100`** (`PASSED=True`) · **Layers:** `8` (incl. hot-inserted sublayer)
>
> Cinema-grade real-time light transport combining MegaLights/ReSTIR DI-GI-PT, Radiance Cascades, Virtual Shadow Maps, Hardware RT reflections, and NRD/SVGF denoising.

## 1. Multi-Layer Architecture Stack (Hot-Swappable & Insertable)

| Order | Layer ID | Stage | Title | Core Techniques | Shader / Engine Hooks |
|---:|---|---|---|---|---|
| 1 | `L01` | `GEOMETRY` | **Visibility-Buffer & TLAS/BLAS RT Acceleration** | Visibility Buffer V-Buffer, PLOC BVH Build, Shader Execution Reordering SER, Ray Cones Texture LOD | `traceRayInline, serReorder` |
| 2 | `L02` | `MICRO_DETAIL` | **Normal-Offset & Receiver-Plane Shadow Precision** | Receiver-Plane Depth Bias, Normal-Offset Shadow Bias, Screen-Space Contact Shadows, Micro-Geometry Self-Shadowing | `computeReceiverBias` |
| 3 | `L03` | `MATERIAL` | **Physically Conserved Multi-Lobe BSDF & SSS** | Cook-Torrance GGX VNDF, Burley Normalized Diffusion SSS, Random-Walk Subsurface Scattering, LTC Linearly Transformed Cosines Area Lights, IES Photometric Profiles | `evalLTCRect, sampleGGX_VNDF` |
| 4 | `L03B_CUSTOM` | `MATERIAL_SUBLAYER` | **Scope-05 High-Fractal Neural Residual Refinement** *(inserted)* | Scope-05 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend | `evalInsertedSublayer` |
| 5 | `L04` | `LIGHTING` | **MegaLights + ReSTIR GI/PT + Radiance Cascades + VSM** | MegaLights Stochastic Direct Lighting, ReSTIR DI / GI / PT, Radiance Cascades, Lumen Hardware RT + Surface Cache, Virtual Shadow Maps VSM, PCSS Soft Shadows, XeGTAO / Visibility Bitmask AO | `restirSpatialReuse, mergeRadianceCascade` |
| 6 | `L05` | `VOLUMETRICS` | **Shadowed Volumetric In-Scattering & Reflections** | Ray-Traced Reflections RTR, Hi-Z Stochastic SSR Fallback, Volumetric Shadow Maps, Neural Radiance Caching NRC | `traceHiZSSR, queryNRC` |
| 7 | `L06` | `MOTION` | **Dynamic Light & Emissive Propagation** | Dynamic TLAS Refit, Temporal Disocclusion Clamping | `refitTLAS` |
| 8 | `L07` | `POSTFX` | **Spatiotemporal Denoising & HDR Mastering** | NRD ReBLUR / ReLAX, SVGF Atrous Wavelet Filter, DLSS 3.5 Ray Reconstruction, ACES 2.0 Output Transform | `denoiseSVGF` |

## 2. Executable 8-Step Harness Procedure

### `01_PREFLIGHT` — Workspace, Hardware & Synonym Expansion Preflight
Load Scope 05 (Stochastic Direct Lighting, Global Illumination, Shadows & Ray Tracing Harness) synonym graph, verify GPU/VRAM/disk budget, lock target color space (Linear/ACEScg), and assert Anti-Slop Negative Guards.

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
Evaluate all 6 fidelity dimensions (must clear overall >=82 and 0 hard rejections). Run surrogate-guided evolutionary mutations to emit Pareto-diverse passing variations measured via Temporal denoising stability, shadow penumbra accuracy, energy conservation residual <1%.

### `08_EXPORT_AND_PUBLISH` — Export Multi-Engine Artifacts, Shaders & Verification Receipts
Export GLSL/WGSL/PyTorch code, engine-specific prompts, deterministic seeds, visual contact proofs, and SHA-256 verification receipts.

## 3. Strict Anti-Robotic / Anti-Low-Poly / High-Fractal Quality Gates

- **Dimension Scores:** `{"anti_slop_compliance": 100.0, "fractal_complexity": 82.38, "geometric_density": 79.72, "organic_motion_anti_robotic": 79.0, "material_micro_fidelity": 92.0, "lighting_atmosphere_optics": 100.0, "bg_fg_composition_optics": 68.0}`
- **Hard Rejections:** `[]`
- **Mandatory Negative Constraints:** low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams

## 4. Multi-Engine Ready-to-Use Prompts

### Target: `threejs_webgpu_glsl`
```text
Build a high-craft WebGL2 / WebGPU Three.js TSL scene for: Unreal Engine 5.5 MegaLights, Lumen RT, ReSTIR GI/PT and Radiance Cascades real-video cinema lighting. Enforce subdivision_level>=4, fractal_octaves>=7, domain_warp=0.42, pom_steps=44, specular_aa=0.92, tonemapper=ACES 2.0. Active multi-layer stack: Visibility Buffer V-Buffer, PLOC BVH Build, Shader Execution Reordering SER, Ray Cones Texture LOD, Receiver-Plane Depth Bias, Normal-Offset Shadow Bias, Screen-Space Contact Shadows, Micro-Geometry Self-Shadowing, Cook-Torrance GGX VNDF, Burley Normalized Diffusion SSS, Random-Walk Subsurface Scattering, LTC Linearly Transformed Cosines Area Lights, IES Photometric Profiles, Scope-05 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, MegaLights Stochastic Direct Lighting, ReSTIR DI / GI / PT, Radiance Cascades, Lumen Hardware RT + Surface Cache, Virtual Shadow Maps VSM, PCSS Soft Shadows, XeGTAO / Visibility Bitmask AO, Ray-Traced Reflections RTR, Hi-Z Stochastic SSR Fallback, Volumetric Shadow Maps, Neural Radiance Caching NRC, Dynamic TLAS Refit. STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `unreal_engine_5`
```text
UE5.5+ Hyper-Real scene architecture for: Unreal Engine 5.5 MegaLights, Lumen RT, ReSTIR GI/PT and Radiance Cascades real-video cinema lighting. Use Nanite Displacement/Tessellation, Quixel Megascans Photogrammetry, UE5 Substrate multi-slab BSDF, Lumen Hardware RT GI (4 bounces), MegaLights Stochastic Direct Lighting, Virtual Shadow Maps, Froxel Volumetric Fog (48 samples), TSR, and ACES 2.0. Key techniques: Visibility Buffer V-Buffer, PLOC BVH Build, Shader Execution Reordering SER, Ray Cones Texture LOD, Receiver-Plane Depth Bias, Normal-Offset Shadow Bias, Screen-Space Contact Shadows, Micro-Geometry Self-Shadowing, Cook-Torrance GGX VNDF, Burley Normalized Diffusion SSS, Random-Walk Subsurface Scattering, LTC Linearly Transformed Cosines Area Lights, IES Photometric Profiles, Scope-05 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, MegaLights Stochastic Direct Lighting, ReSTIR DI / GI / PT, Radiance Cascades, Lumen Hardware RT + Surface Cache, Virtual Shadow Maps VSM, PCSS Soft Shadows, XeGTAO / Visibility Bitmask AO, Ray-Traced Reflections RTR, Hi-Z Stochastic SSR Fallback, Volumetric Shadow Maps, Neural Radiance Caching NRC, Dynamic TLAS Refit. Reject: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `real_video_camera_live_action`
```text
Real-Video Live-Action 35mm Cinema Footage of: Unreal Engine 5.5 MegaLights, Lumen RT, ReSTIR GI/PT and Radiance Cascades real-video cinema lighting. Shot on ARRI Alexa 35 (LogC4) / Sony Venice 2 with 35mm anamorphic prime at f/1.8, natural 180-degree shutter motion blur, authentic optical depth-of-field background separation, subtle handheld camera breathing, natural imperfect real-world micro-roughness and weathering, subtle red-fringe film halation, organic scanned 35mm film grain, focal safe-zone protected foreground atmosphere, and ACES 2.0 film print color science. Active visual cues: Visibility Buffer V-Buffer, PLOC BVH Build, Shader Execution Reordering SER, Ray Cones Texture LOD, Receiver-Plane Depth Bias, Normal-Offset Shadow Bias, Screen-Space Contact Shadows, Micro-Geometry Self-Shadowing, Cook-Torrance GGX VNDF, Burley Normalized Diffusion SSS, Random-Walk Subsurface Scattering, LTC Linearly Transformed Cosines Area Lights, IES Photometric Profiles, Scope-05 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, MegaLights Stochastic Direct Lighting, ReSTIR DI / GI / PT, Radiance Cascades, Lumen Hardware RT + Surface Cache, Virtual Shadow Maps VSM, PCSS Soft Shadows, XeGTAO / Visibility Bitmask AO, Ray-Traced Reflections RTR, Hi-Z Stochastic SSR Fallback, Volumetric Shadow Maps, Neural Radiance Caching NRC, Dynamic TLAS Refit. STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `blender_cycles_eevee`
```text
Blender 4.x high-craft lookdev & Geometry Nodes setup for: Unreal Engine 5.5 MegaLights, Lumen RT, ReSTIR GI/PT and Radiance Cascades real-video cinema lighting. Use OpenSubdiv Catmull-Clark >= 4, OpenPBR / Principled BSDF v2 with 6 layered sub-nodes (SSS=0.45, anisotropic specular/sheen, micro-normal detail freq=16.0), Hair Curves / Cloth XPBD physics, and ACES 2.0 color management. Techniques: Visibility Buffer V-Buffer, PLOC BVH Build, Shader Execution Reordering SER, Ray Cones Texture LOD, Receiver-Plane Depth Bias, Normal-Offset Shadow Bias, Screen-Space Contact Shadows, Micro-Geometry Self-Shadowing, Cook-Torrance GGX VNDF, Burley Normalized Diffusion SSS, Random-Walk Subsurface Scattering, LTC Linearly Transformed Cosines Area Lights, IES Photometric Profiles, Scope-05 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, MegaLights Stochastic Direct Lighting, ReSTIR DI / GI / PT, Radiance Cascades, Lumen Hardware RT + Surface Cache, Virtual Shadow Maps VSM, PCSS Soft Shadows, XeGTAO / Visibility Bitmask AO, Ray-Traced Reflections RTR, Hi-Z Stochastic SSR Fallback, Volumetric Shadow Maps, Neural Radiance Caching NRC, Dynamic TLAS Refit. Avoid: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `vtuber_vrm_live2d`
```text
Broadcast-grade expressive VTuber / anime digital-human setup for: Unreal Engine 5.5 MegaLights, Lumen RT, ReSTIR GI/PT and Radiance Cascades real-video cinema lighting. Use VRM 1.0 + LilToon/MToon 1.0 PBR-NPR hybrid (or high-density Live2D Cubism ArtMesh + Warp Deformers), SDF Face Shadow Map + Proxy Ellipsoid Face Normals (zero harsh polygon nose shadows), Cornea-dome parallax iris caustics + tear meniscus + micro-saccades + asymmetric blinks, Kajiya-Kay anisotropic angel-ring strand hair with >= 2 SpringBone/XPBD physics chains, ARKit 52 + VBridger (0 blendshapes), One-Euro filter smoothing, three-point studio rim lighting, and Syphon/Spout2 alpha output. Additional layers: Temporal Disocclusion Clamping, NRD ReBLUR / ReLAX, SVGF Atrous Wavelet Filter, DLSS 3.5 Ray Reconstruction, ACES 2.0 Output Transform, ReSTIR DI / GI / PT Reservoir Resampling, Radiance Cascades 2D/3D GI, Nanite Virtualized Geometry, Virtual Shadow Maps (VSM) & PCSS, Shader Execution Reordering (SER) & BVH8, Nanite Displacement, UE5 Substrate Slab BSDF, NRD ReBLUR & DLSS 3.5 Ray Reconstruction, Lumen Hardware Ray Tracing, ReSTIR DI (Reservoir-Based Spatiotemporal Direct Illumination), Froxel Volumetric Fog, Lumen Hardware Ray Tracing GI, OpenPBR Surface, Quixel Megascans Photogrammetry, Reoriented Normal Mapping RNM, Temporal Super Resolution TSR, Toksvig Specular Anti-Aliasing, UE5 Substrate Multi-Slab BSDF, Unreal Engine 5.5 Nanite Displacement. STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `comfyui_controlnet_diffusion`
```text
POSITIVE: masterpiece high-craft cinematic rendering of Unreal Engine 5.5 MegaLights, Lumen RT, ReSTIR GI/PT and Radiance Cascades real-video cinema lighting, Visibility Buffer V-Buffer, PLOC BVH Build, Shader Execution Reordering SER, Ray Cones Texture LOD, Receiver-Plane Depth Bias, Normal-Offset Shadow Bias, Screen-Space Contact Shadows, Micro-Geometry Self-Shadowing, Cook-Torrance GGX VNDF, Burley Normalized Diffusion SSS, Random-Walk Subsurface Scattering, LTC Linearly Transformed Cosines Area Lights, IES Photometric Profiles, Scope-05 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, MegaLights Stochastic Direct Lighting, ReSTIR DI / GI / PT, Radiance Cascades, Lumen Hardware RT + Surface Cache, Virtual Shadow Maps VSM, PCSS Soft Shadows, XeGTAO / Visibility Bitmask AO, Ray-Traced Reflections RTR, Hi-Z Stochastic SSR Fallback, Volumetric Shadow Maps, Neural Radiance Caching NRC, Dynamic TLAS Refit, intricate multi-octave organic micro-detail, G2 continuous curved silhouettes, natural secondary motion, physically plausible lighting and ACES 2.0 filmic color science. [PIPELINE: DepthPro2 + Marigold Normal ControlNet + Depth-Anchored Temporal Continuity + StableMaterials PBR pass] | NEGATIVE: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams
```

### Target: `agent_code_harness_spec`
```json
{
  "objective": "Unreal Engine 5.5 MegaLights, Lumen RT, ReSTIR GI/PT and Radiance Cascades real-video cinema lighting",
  "harness_id": "HARNESS_05_unreal_engine_hyperreal",
  "scope_id": "05",
  "style_tier": "unreal_engine_hyperreal",
  "mandatory_fidelity_floors": {
    "min_overall_score": 82.0,
    "min_fractal_octaves": 7,
    "min_subdivision_level": 4,
    "zero_hard_rejections": true
  },
  "layers": [
    "L01:Visibility-Buffer & TLAS/BLAS RT Acceleration",
    "L02:Normal-Offset & Receiver-Plane Shadow Precision",
    "L03:Physically Conserved Multi-Lobe BSDF & SSS",
    "L03B_CUSTOM:Scope-05 High-Fractal Neural Residual Refinement",
    "L04:MegaLights + ReSTIR GI/PT + Radiance Cascades + VSM",
    "L05:Shadowed Volumetric In-Scattering & Reflections",
    "L06:Dynamic Light & Emissive Propagation",
    "L07:Spatiotemporal Denoising & HDR Mastering"
  ],
  "top_techniques": [
    "Visibility Buffer V-Buffer",
    "PLOC BVH Build",
    "Shader Execution Reordering SER",
    "Ray Cones Texture LOD",
    "Receiver-Plane Depth Bias",
    "Normal-Offset Shadow Bias",
    "Screen-Space Contact Shadows",
    "Micro-Geometry Self-Shadowing",
    "Cook-Torrance GGX VNDF",
    "Burley Normalized Diffusion SSS",
    "Random-Walk Subsurface Scattering",
    "LTC Linearly Transformed Cosines Area Lights",
    "IES Photometric Profiles",
    "Scope-05 High-Fractal Neural Residual Refinement",
    "SIREN Residual Micro-Adapter",
    "Weight-Space Style Blend",
    "MegaLights Stochastic Direct Lighting",
    "ReSTIR DI / GI / PT",
    "Radiance Cascades",
    "Lumen Hardware RT + Surface Cache",
    "Virtual Shadow Maps VSM",
    "PCSS Soft Shadows",
    "XeGTAO / Visibility Bitmask AO",
    "Ray-Traced Reflections RTR",
    "Hi-Z Stochastic SSR Fallback",
    "Volumetric Shadow Maps",
    "Neural Radiance Caching NRC",
    "Dynamic TLAS Refit",
    "Temporal Disocclusion Clamping",
    "NRD ReBLUR / ReLAX",
    "SVGF Atrous Wavelet Filter",
    "DLSS 3.5 Ray Reconstruction"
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

- **Surrogate MLP Params:** `1238` · **Evaluations:** `70` · **Pass Rate:** `100.0%` · **Distinct Weight Lenses:** `hyperreal_material_wet_glints, living_organic_motion_priority, moody_volumetric_atmosphere, realtime_60fps_clean_stability, ue5_nanite_microsculpt`

| Variation ID | Weight Lens | Profile | Grade | Score (Nov+) | Octaves | Subdiv | POM | Tonemapper |
|---|---|---|---|---:|---:|---:|---:|---|
| `VAR-05-01` | `moody_volumetric_atmosphere` | `creative_explorer_flexible` | `GOLD_PASS` | **91.91** (+5.77) | 7 | 5 | 81 | `ARRI LogC4 Film` |
| `VAR-05-02` | `hyperreal_material_wet_glints` | `unreal_engine_hyperreal` | `GOLD_PASS` | **90.73** (+2.0) | 8 | 4 | 43 | `GT7 Perceptual` |
| `VAR-05-03` | `realtime_60fps_clean_stability` | `realtime_webgpu_interactive` | `GOLD_PASS` | **88.72** (+3.32) | 8 | 4 | 53 | `AgX` |
| `VAR-05-04` | `living_organic_motion_priority` | `hyperreal_digital_human` | `GOLD_PASS` | **85.0** (+2.23) | 7 | 3 | 64 | `ARRI LogC4 Film` |
| `VAR-05-05` | `ue5_nanite_microsculpt` | `unreal_engine_hyperreal` | `GOLD_PASS` | **87.5** (+1.81) | 10 | 6 | 54 | `ARRI LogC4 Film` |

## 6. Dynamic Lighting Rig × Noisy Background Control × Noisy Foreground Control Variations

| Var ID | Score | Lighting Rig | Key Kelvin / Angle | Background Noise Control | Foreground Noise & Framing Control |
|---|---:|---|---|---|---|
| `LBF-10` | **93.6** | Tokyo Neon Rain Split-Color Night | `6500K` @ `24.0°/-54.9°` | Clean Hair-Strand Alpha Matting & Virtual Studio Plate Isolation | Architectural / Botanical Silhouette Edge Framing |
| `LBF-03` | **93.52** | Storm Front Overcast + Grazing Lightning Flash | `8600K` @ `19.0°/-79.8°` | Contact-Shadow & Colored Bounce Environmental Grounding | Noisy Foreground Stress-Test -> Safe-Zone + Alpha/Luma Auto-Clamping |
| `LBF-12` | **93.51** | Rembrandt Chiaroscuro Raking Sculpt | `3800K` @ `42.0°/34.0°` | Depth-Gated Anisotropic Kuwahara / Bilateral Background Calming | Low-Frequency Atmospheric Foreground Mist Wisps |
| `LBF-01` | **93.2** | Intimate Candlelit Amber & Deep Indigo Shadow | `2100K` @ `8.0°/44.5°` | Physical Shallow-DoF Optical Bokeh Separation | Clean Unobstructed Hero Optics |
| `LBF-02` | **93.02** | Rembrandt Chiaroscuro Raking Sculpt | `3800K` @ `42.0°/39.9°` | Noisy Background Stress-Test -> Karis + STBN + Bilateral De-Clutter | Low-Frequency Atmospheric Foreground Mist Wisps |
| `LBF-07` | **92.9** | Overcast Diffused Sky-Dome Softbox | `6200K` @ `68.0°/16.4°` | Depth-Gated Anisotropic Kuwahara / Bilateral Background Calming | Architectural / Botanical Silhouette Edge Framing |
| `LBF-09` | **92.73** | Studio Beauty Three-Point Portrait | `5200K` @ `32.0°/39.1°` | Aerial Perspective & Directional Froxel Depth Veil | Camera Lens / Window Glass Raindrop Refraction |
| `LBF-06` | **92.52** | Moonlit Mist & Bioluminescent Caustics | `7200K` @ `36.0°/-137.0°` | 2.5D Multi-Plane Depth-Parallax Stage Layering | Camera Lens / Window Glass Raindrop Refraction |
| `LBF-05` | **91.85** | Golden Hour Low-Sun Rim & God Rays | `3100K` @ `11.0°/149.1°` | Clean Hair-Strand Alpha Matting & Virtual Studio Plate Isolation | Soft Near-Field Bokeh Framing (Petals / Sparks / Rain) |
| `LBF-04` | **91.02** | Cyber Prism Thin-Film Spectral Studio | `5800K` @ `28.0°/48.7°` | Aerial Perspective & Directional Froxel Depth Veil | Audio/Beat-Reactive Soft Volumetric Motes & Depth Fade |
| `LBF-11` | **90.73** | Intimate Candlelit Amber & Deep Indigo Shadow | `2100K` @ `8.0°/13.6°` | 2.5D Multi-Plane Depth-Parallax Stage Layering | Clean Unobstructed Hero Optics |
| `LBF-08` | **90.13** | Sakura Spring Pastel Backlit Dream | `4600K` @ `22.0°/133.2°` | Chromatic & Value Hierarchy Subject Isolation | Soft Near-Field Bokeh Framing (Petals / Sparks / Rain) |