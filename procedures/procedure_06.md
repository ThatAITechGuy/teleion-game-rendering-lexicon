# Harness Procedure 06: Volumetric Lighting, Physical Sky Maps, Nubis Clouds & FFT Ocean Harness

> **Style Tier:** `real_video_cinema` · **Baseline Fidelity Score:** **`90.46/100`** (`PASSED=True`) · **Layers:** `8` (incl. hot-inserted sublayer)
>
> Physically based planetary atmosphere (Hillaire/Bruneton), Worley-Perlin eroded volumetric clouds, froxel god rays, Tessendorf FFT/Gerstner oceans, and underwater caustics.

## 1. Multi-Layer Architecture Stack (Hot-Swappable & Insertable)

| Order | Layer ID | Stage | Title | Core Techniques | Shader / Engine Hooks |
|---:|---|---|---|---|---|
| 1 | `L01` | `GEOMETRY` | **Multi-Cascade Ocean Patch & Planetary Horizon Dome** | Multi-Cascade Projected Water Grid, Tessendorf FFT Butterfly Compute, JONSWAP / TMA Wave Spectra, Gerstner Trochoidal Crest Displacement | `ifft2DButterfly, evalGerstnerWave` |
| 2 | `L02` | `MICRO_DETAIL` | **3D Cloud Erosion & Fine Capillary Wave Ripples** | 3D Perlin-Worley Shape Noise, High-Frequency Worley Curl Erosion, Capillary Micro-Wave Normal Cascade, Raindrop Ripple Concentric Heightfield | `erodeCloudDensity, sampleRippleNormals` |
| 3 | `L03` | `MATERIAL` | **Water Refraction, Beer-Lambert Absorption & Chromatic Caustics** | Fresnel Schlick Water Grazing, Snell Screen-Space Refraction, Beer-Lambert Depth Absorption, Chromatic Dispersion Underwater Caustics, Jacobian Folding Foam & Whitecaps, Wetness Porosity Darkening | `evalWaterAbsorption, projectChromaticCaustics` |
| 4 | `L03B_CUSTOM` | `MATERIAL_SUBLAYER` | **Scope-06 High-Fractal Neural Residual Refinement** *(inserted)* | Scope-06 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend | `evalInsertedSublayer` |
| 5 | `L04` | `LIGHTING` | **Hillaire/Bruneton Physical Sky & Multi-Octave Cloud Scattering** | Hillaire Sky & Atmosphere LUTs, Bruneton Transmittance & Multi-Scattering LUT, Rayleigh Molecular + Mie Aerosol + Ozone Chappuis, Dual-Lobe Henyey-Greenstein + Powder Effect, Cloud Shadow Maps | `sampleSkyViewLUT, evalDualHG` |
| 6 | `L05` | `VOLUMETRICS` | **Froxel God Rays, Nubis Clouds & VDB Smoke/Fire** | Frustum-Aligned Froxel Volumetric Fog, Blue-Noise Jittered Ray Marching, Temporal Checkerboard Cloud Reprojection, Crepuscular God Rays, Blackbody Radiation Ramp & 6-Way Smoke Lightmaps | `marchFroxels, marchNubisClouds` |
| 7 | `L06` | `MOTION` | **Dynamic Weather, Wind Advection & Kelvin Wakes** | Shallow Water Equations SWE, Boat Kelvin Wake Field, Windshield Raindrop Trails, Aurora Borealis Ribbon Curtains | `advectWeatherMap` |
| 8 | `L07` | `POSTFX` | **Atmospheric Halos, Sun Dogs & HDR Grading** | Physical Camera EV100 Auto-Exposure, AgX Filmic Tonemapping, Atmospheric Diffraction Halos & Rainbows, Dual-Kawase Sun Bloom | `tonemapAgX, applyDualKawaseBloom` |

## 2. Executable 8-Step Harness Procedure

### `01_PREFLIGHT` — Workspace, Hardware & Synonym Expansion Preflight
Load Scope 06 (Volumetric Lighting, Physical Sky Maps, Nubis Clouds & FFT Ocean Harness) synonym graph, verify GPU/VRAM/disk budget, lock target color space (Linear/ACEScg), and assert Anti-Slop Negative Guards.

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
Evaluate all 6 fidelity dimensions (must clear overall >=82 and 0 hard rejections). Run surrogate-guided evolutionary mutations to emit Pareto-diverse passing variations measured via Physical Rayleigh/Mie chromaticity, temporal cloud ghosting <2%, wave Jacobian foam balance.

### `08_EXPORT_AND_PUBLISH` — Export Multi-Engine Artifacts, Shaders & Verification Receipts
Export GLSL/WGSL/PyTorch code, engine-specific prompts, deterministic seeds, visual contact proofs, and SHA-256 verification receipts.

## 3. Strict Anti-Robotic / Anti-Low-Poly / High-Fractal Quality Gates

- **Dimension Scores:** `{"anti_slop_compliance": 100.0, "fractal_complexity": 100.0, "geometric_density": 92.0, "organic_motion_anti_robotic": 87.5, "material_micro_fidelity": 100.0, "lighting_atmosphere_optics": 100.0, "bg_fg_composition_optics": 53.0}`
- **Hard Rejections:** `[]`
- **Mandatory Negative Constraints:** low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams

## 4. Multi-Engine Ready-to-Use Prompts

### Target: `threejs_webgpu_glsl`
```text
Build a high-craft WebGL2 / WebGPU Three.js TSL scene for: Real-video 35mm cinema Hillaire sunset sky, Nubis storm clouds, froxel god rays and FFT ocean caustics. Enforce subdivision_level>=5, fractal_octaves>=9, domain_warp=0.68, pom_steps=40, specular_aa=0.88, tonemapper=AgX. Active multi-layer stack: Multi-Cascade Projected Water Grid, Tessendorf FFT Butterfly Compute, JONSWAP / TMA Wave Spectra, Gerstner Trochoidal Crest Displacement, 3D Perlin-Worley Shape Noise, High-Frequency Worley Curl Erosion, Capillary Micro-Wave Normal Cascade, Raindrop Ripple Concentric Heightfield, Fresnel Schlick Water Grazing, Snell Screen-Space Refraction, Beer-Lambert Depth Absorption, Chromatic Dispersion Underwater Caustics, Jacobian Folding Foam & Whitecaps, Wetness Porosity Darkening, Scope-06 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Hillaire Sky & Atmosphere LUTs, Bruneton Transmittance & Multi-Scattering LUT, Rayleigh Molecular + Mie Aerosol + Ozone Chappuis, Dual-Lobe Henyey-Greenstein + Powder Effect, Cloud Shadow Maps, Frustum-Aligned Froxel Volumetric Fog, Blue-Noise Jittered Ray Marching, Temporal Checkerboard Cloud Reprojection, Crepuscular God Rays, Blackbody Radiation Ramp & 6-Way Smoke Lightmaps, Shallow Water Equations SWE. STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `unreal_engine_5`
```text
UE5.5+ Hyper-Real scene architecture for: Real-video 35mm cinema Hillaire sunset sky, Nubis storm clouds, froxel god rays and FFT ocean caustics. Use Nanite Displacement/Tessellation, Quixel Megascans Photogrammetry, UE5 Substrate multi-slab BSDF, Lumen Hardware RT GI (3 bounces), MegaLights Stochastic Direct Lighting, Virtual Shadow Maps, Froxel Volumetric Fog (72 samples), TSR, and AgX. Key techniques: Multi-Cascade Projected Water Grid, Tessendorf FFT Butterfly Compute, JONSWAP / TMA Wave Spectra, Gerstner Trochoidal Crest Displacement, 3D Perlin-Worley Shape Noise, High-Frequency Worley Curl Erosion, Capillary Micro-Wave Normal Cascade, Raindrop Ripple Concentric Heightfield, Fresnel Schlick Water Grazing, Snell Screen-Space Refraction, Beer-Lambert Depth Absorption, Chromatic Dispersion Underwater Caustics, Jacobian Folding Foam & Whitecaps, Wetness Porosity Darkening, Scope-06 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Hillaire Sky & Atmosphere LUTs, Bruneton Transmittance & Multi-Scattering LUT, Rayleigh Molecular + Mie Aerosol + Ozone Chappuis, Dual-Lobe Henyey-Greenstein + Powder Effect, Cloud Shadow Maps, Frustum-Aligned Froxel Volumetric Fog, Blue-Noise Jittered Ray Marching, Temporal Checkerboard Cloud Reprojection, Crepuscular God Rays, Blackbody Radiation Ramp & 6-Way Smoke Lightmaps, Shallow Water Equations SWE. Reject: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `real_video_camera_live_action`
```text
Real-Video Live-Action 35mm Cinema Footage of: Real-video 35mm cinema Hillaire sunset sky, Nubis storm clouds, froxel god rays and FFT ocean caustics. Shot on ARRI Alexa 35 (LogC4) / Sony Venice 2 with 35mm anamorphic prime at f/1.8, natural 180-degree shutter motion blur, authentic optical depth-of-field background separation, subtle handheld camera breathing, natural imperfect real-world micro-roughness and weathering, subtle red-fringe film halation, organic scanned 35mm film grain, focal safe-zone protected foreground atmosphere, and AgX film print color science. Active visual cues: Multi-Cascade Projected Water Grid, Tessendorf FFT Butterfly Compute, JONSWAP / TMA Wave Spectra, Gerstner Trochoidal Crest Displacement, 3D Perlin-Worley Shape Noise, High-Frequency Worley Curl Erosion, Capillary Micro-Wave Normal Cascade, Raindrop Ripple Concentric Heightfield, Fresnel Schlick Water Grazing, Snell Screen-Space Refraction, Beer-Lambert Depth Absorption, Chromatic Dispersion Underwater Caustics, Jacobian Folding Foam & Whitecaps, Wetness Porosity Darkening, Scope-06 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Hillaire Sky & Atmosphere LUTs, Bruneton Transmittance & Multi-Scattering LUT, Rayleigh Molecular + Mie Aerosol + Ozone Chappuis, Dual-Lobe Henyey-Greenstein + Powder Effect, Cloud Shadow Maps, Frustum-Aligned Froxel Volumetric Fog, Blue-Noise Jittered Ray Marching, Temporal Checkerboard Cloud Reprojection, Crepuscular God Rays, Blackbody Radiation Ramp & 6-Way Smoke Lightmaps, Shallow Water Equations SWE. STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `blender_cycles_eevee`
```text
Blender 4.x high-craft lookdev & Geometry Nodes setup for: Real-video 35mm cinema Hillaire sunset sky, Nubis storm clouds, froxel god rays and FFT ocean caustics. Use OpenSubdiv Catmull-Clark >= 5, OpenPBR / Principled BSDF v2 with 6 layered sub-nodes (SSS=0.5, anisotropic specular/sheen, micro-normal detail freq=18.0), Hair Curves / Cloth XPBD physics, and AgX color management. Techniques: Multi-Cascade Projected Water Grid, Tessendorf FFT Butterfly Compute, JONSWAP / TMA Wave Spectra, Gerstner Trochoidal Crest Displacement, 3D Perlin-Worley Shape Noise, High-Frequency Worley Curl Erosion, Capillary Micro-Wave Normal Cascade, Raindrop Ripple Concentric Heightfield, Fresnel Schlick Water Grazing, Snell Screen-Space Refraction, Beer-Lambert Depth Absorption, Chromatic Dispersion Underwater Caustics, Jacobian Folding Foam & Whitecaps, Wetness Porosity Darkening, Scope-06 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Hillaire Sky & Atmosphere LUTs, Bruneton Transmittance & Multi-Scattering LUT, Rayleigh Molecular + Mie Aerosol + Ozone Chappuis, Dual-Lobe Henyey-Greenstein + Powder Effect, Cloud Shadow Maps, Frustum-Aligned Froxel Volumetric Fog, Blue-Noise Jittered Ray Marching, Temporal Checkerboard Cloud Reprojection, Crepuscular God Rays, Blackbody Radiation Ramp & 6-Way Smoke Lightmaps, Shallow Water Equations SWE. Avoid: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `vtuber_vrm_live2d`
```text
Broadcast-grade expressive VTuber / anime digital-human setup for: Real-video 35mm cinema Hillaire sunset sky, Nubis storm clouds, froxel god rays and FFT ocean caustics. Use VRM 1.0 + LilToon/MToon 1.0 PBR-NPR hybrid (or high-density Live2D Cubism ArtMesh + Warp Deformers), SDF Face Shadow Map + Proxy Ellipsoid Face Normals (zero harsh polygon nose shadows), Cornea-dome parallax iris caustics + tear meniscus + micro-saccades + asymmetric blinks, Kajiya-Kay anisotropic angel-ring strand hair with >= 4 SpringBone/XPBD physics chains, ARKit 52 + VBridger (0 blendshapes), One-Euro filter smoothing, three-point studio rim lighting, and Syphon/Spout2 alpha output. Additional layers: Boat Kelvin Wake Field, Windshield Raindrop Trails, Aurora Borealis Ribbon Curtains, Physical Camera EV100 Auto-Exposure, AgX Filmic Tonemapping, Atmospheric Diffraction Halos & Rainbows, Dual-Kawase Sun Bloom, Hillaire Physical Sky & Rayleigh/Mie Scattering, Crepuscular Froxel God Rays, Dual-Lobe Henyey-Greenstein Cloud Silver Lining, Bruneton Transmittance & Multi-Scattering, Warm 3100K Key / Cool Cerulean Shadow Split, 35mm Anamorphic Bokeh Depth of Field, Nubis 3D Perlin-Worley Eroded Volumetric Clouds, Backlit Hair & Foliage Subsurface Halo, EV100 Physical Camera Exposure, Beer-Powder & Dual-Lobe Henyey-Greenstein Scattering, Silver Lining Forward-Scattering Rim, 180-Degree Shutter Motion Blur (McGuire Tile-Max), Dual-Lobe Henyey-Greenstein Phase Function, Anticrepuscular Rays (Anti-Solar Horizon Convergence), Red-Fringe Film Halation, Blue-Noise Jittered Cloud Ray Marching, God Rays (Crepuscular Rays). STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `comfyui_controlnet_diffusion`
```text
POSITIVE: masterpiece high-craft cinematic rendering of Real-video 35mm cinema Hillaire sunset sky, Nubis storm clouds, froxel god rays and FFT ocean caustics, Multi-Cascade Projected Water Grid, Tessendorf FFT Butterfly Compute, JONSWAP / TMA Wave Spectra, Gerstner Trochoidal Crest Displacement, 3D Perlin-Worley Shape Noise, High-Frequency Worley Curl Erosion, Capillary Micro-Wave Normal Cascade, Raindrop Ripple Concentric Heightfield, Fresnel Schlick Water Grazing, Snell Screen-Space Refraction, Beer-Lambert Depth Absorption, Chromatic Dispersion Underwater Caustics, Jacobian Folding Foam & Whitecaps, Wetness Porosity Darkening, Scope-06 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Hillaire Sky & Atmosphere LUTs, Bruneton Transmittance & Multi-Scattering LUT, Rayleigh Molecular + Mie Aerosol + Ozone Chappuis, Dual-Lobe Henyey-Greenstein + Powder Effect, Cloud Shadow Maps, Frustum-Aligned Froxel Volumetric Fog, Blue-Noise Jittered Ray Marching, Temporal Checkerboard Cloud Reprojection, Crepuscular God Rays, Blackbody Radiation Ramp & 6-Way Smoke Lightmaps, Shallow Water Equations SWE, intricate multi-octave organic micro-detail, G2 continuous curved silhouettes, natural secondary motion, physically plausible lighting and AgX filmic color science. [PIPELINE: DepthPro2 + Marigold Normal ControlNet + Depth-Anchored Temporal Continuity + StableMaterials PBR pass] | NEGATIVE: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams
```

### Target: `agent_code_harness_spec`
```json
{
  "objective": "Real-video 35mm cinema Hillaire sunset sky, Nubis storm clouds, froxel god rays and FFT ocean caustics",
  "harness_id": "HARNESS_06_real_video_cinema",
  "scope_id": "06",
  "style_tier": "real_video_cinema",
  "mandatory_fidelity_floors": {
    "min_overall_score": 82.0,
    "min_fractal_octaves": 9,
    "min_subdivision_level": 5,
    "zero_hard_rejections": true
  },
  "layers": [
    "L01:Multi-Cascade Ocean Patch & Planetary Horizon Dome",
    "L02:3D Cloud Erosion & Fine Capillary Wave Ripples",
    "L03:Water Refraction, Beer-Lambert Absorption & Chromatic Caustics",
    "L03B_CUSTOM:Scope-06 High-Fractal Neural Residual Refinement",
    "L04:Hillaire/Bruneton Physical Sky & Multi-Octave Cloud Scattering",
    "L05:Froxel God Rays, Nubis Clouds & VDB Smoke/Fire",
    "L06:Dynamic Weather, Wind Advection & Kelvin Wakes",
    "L07:Atmospheric Halos, Sun Dogs & HDR Grading"
  ],
  "top_techniques": [
    "Multi-Cascade Projected Water Grid",
    "Tessendorf FFT Butterfly Compute",
    "JONSWAP / TMA Wave Spectra",
    "Gerstner Trochoidal Crest Displacement",
    "3D Perlin-Worley Shape Noise",
    "High-Frequency Worley Curl Erosion",
    "Capillary Micro-Wave Normal Cascade",
    "Raindrop Ripple Concentric Heightfield",
    "Fresnel Schlick Water Grazing",
    "Snell Screen-Space Refraction",
    "Beer-Lambert Depth Absorption",
    "Chromatic Dispersion Underwater Caustics",
    "Jacobian Folding Foam & Whitecaps",
    "Wetness Porosity Darkening",
    "Scope-06 High-Fractal Neural Residual Refinement",
    "SIREN Residual Micro-Adapter",
    "Weight-Space Style Blend",
    "Hillaire Sky & Atmosphere LUTs",
    "Bruneton Transmittance & Multi-Scattering LUT",
    "Rayleigh Molecular + Mie Aerosol + Ozone Chappuis",
    "Dual-Lobe Henyey-Greenstein + Powder Effect",
    "Cloud Shadow Maps",
    "Frustum-Aligned Froxel Volumetric Fog",
    "Blue-Noise Jittered Ray Marching",
    "Temporal Checkerboard Cloud Reprojection",
    "Crepuscular God Rays",
    "Blackbody Radiation Ramp & 6-Way Smoke Lightmaps",
    "Shallow Water Equations SWE",
    "Boat Kelvin Wake Field",
    "Windshield Raindrop Trails",
    "Aurora Borealis Ribbon Curtains",
    "Physical Camera EV100 Auto-Exposure"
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
| `VAR-06-01` | `moody_volumetric_atmosphere` | `creative_explorer_flexible` | `PLATINUM_CRAFT` | **96.12** (+7.5) | 7 | 6 | 28 | `Khronos PBR Neutral` |
| `VAR-06-02` | `hyperreal_material_wet_glints` | `unreal_engine_hyperreal` | `SILVER_ALLOWED_WITHIN_TOLERANCE` | **95.24** (+3.14) | 10 | 4 | 94 | `GT7 Perceptual` |
| `VAR-06-03` | `realtime_60fps_clean_stability` | `realtime_webgpu_interactive` | `GOLD_PASS` | **90.97** (+4.11) | 11 | 6 | 28 | `AgX` |
| `VAR-06-04` | `ue5_nanite_microsculpt` | `unreal_engine_hyperreal` | `SILVER_ALLOWED_WITHIN_TOLERANCE` | **91.06** (+1.23) | 11 | 3 | 64 | `ACES 2.0` |
| `VAR-06-05` | `real_video_alexa35_optics` | `real_video_cinema` | `SILVER_ALLOWED_WITHIN_TOLERANCE` | **89.54** (+3.4) | 11 | 4 | 28 | `ARRI LogC4 Film` |

## 6. Dynamic Lighting Rig × Noisy Background Control × Noisy Foreground Control Variations

| Var ID | Score | Lighting Rig | Key Kelvin / Angle | Background Noise Control | Foreground Noise & Framing Control |
|---|---:|---|---|---|---|
| `LBF-08` | **97.88** | Rembrandt Chiaroscuro Raking Sculpt | `3800K` @ `42.0°/44.9°` | Chromatic & Value Hierarchy Subject Isolation | Soft Near-Field Bokeh Framing (Petals / Sparks / Rain) |
| `LBF-02` | **97.04** | Moonlit Mist & Bioluminescent Caustics | `7200K` @ `36.0°/-133.6°` | Noisy Background Stress-Test -> Karis + STBN + Bilateral De-Clutter | Low-Frequency Atmospheric Foreground Mist Wisps |
| `LBF-03` | **97.04** | Storm Front Overcast + Grazing Lightning Flash | `8600K` @ `19.0°/-64.8°` | Contact-Shadow & Colored Bounce Environmental Grounding | Noisy Foreground Stress-Test -> Safe-Zone + Alpha/Luma Auto-Clamping |
| `LBF-05` | **97.04** | Intimate Candlelit Amber & Deep Indigo Shadow | `2100K` @ `8.0°/18.9°` | Clean Hair-Strand Alpha Matting & Virtual Studio Plate Isolation | Soft Near-Field Bokeh Framing (Petals / Sparks / Rain) |
| `LBF-09` | **97.04** | Sakura Spring Pastel Backlit Dream | `4600K` @ `22.0°/123.1°` | Aerial Perspective & Directional Froxel Depth Veil | Camera Lens / Window Glass Raindrop Refraction |
| `LBF-01` | **96.68** | Golden Hour Low-Sun Rim & God Rays | `3100K` @ `11.0°/149.5°` | Physical Shallow-DoF Optical Bokeh Separation | Clean Unobstructed Hero Optics |
| `LBF-06` | **96.68** | Cyber Prism Thin-Film Spectral Studio | `5800K` @ `28.0°/63.9°` | 2.5D Multi-Plane Depth-Parallax Stage Layering | Camera Lens / Window Glass Raindrop Refraction |
| `LBF-07` | **96.68** | Overcast Diffused Sky-Dome Softbox | `6200K` @ `68.0°/12.6°` | Depth-Gated Anisotropic Kuwahara / Bilateral Background Calming | Architectural / Botanical Silhouette Edge Framing |
| `LBF-10` | **96.68** | Studio Beauty Three-Point Portrait | `5200K` @ `32.0°/24.7°` | Clean Hair-Strand Alpha Matting & Virtual Studio Plate Isolation | Architectural / Botanical Silhouette Edge Framing |
| `LBF-11` | **96.68** | Golden Hour Low-Sun Rim & God Rays | `3100K` @ `11.0°/154.1°` | 2.5D Multi-Plane Depth-Parallax Stage Layering | Clean Unobstructed Hero Optics |
| `LBF-04` | **96.2** | Tokyo Neon Rain Split-Color Night | `6500K` @ `24.0°/-35.9°` | Aerial Perspective & Directional Froxel Depth Veil | Audio/Beat-Reactive Soft Volumetric Motes & Depth Fade |
| `LBF-12` | **96.2** | Moonlit Mist & Bioluminescent Caustics | `7200K` @ `36.0°/-125.2°` | Depth-Gated Anisotropic Kuwahara / Bilateral Background Calming | Low-Frequency Atmospheric Foreground Mist Wisps |