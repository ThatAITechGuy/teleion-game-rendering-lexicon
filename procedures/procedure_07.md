# Harness Procedure 07: Post-Processing, Temporal AA/Upscaling, Cinema Optics & High-Craft Stylized VFX Harness

> **Style Tier:** `real_video_cinema` · **Baseline Fidelity Score:** **`92.29/100`** (`PASSED=True`) · **Layers:** `8` (incl. hot-inserted sublayer)
>
> Artifact-free temporal reconstruction (TSR/DLSS 4/FSR 4), ACES 2.0/AgX color science, physical bokeh/motion blur, and rich high-craft painterly/comic NPR (NEVER flat cheap toon).

## 1. Multi-Layer Architecture Stack (Hot-Swappable & Insertable)

| Order | Layer ID | Stage | Title | Core Techniques | Shader / Engine Hooks |
|---:|---|---|---|---|---|
| 1 | `L01` | `GEOMETRY` | **Clean Velocity-Tracked & OIT-Ready Scene Passes** | Per-Object Dynamic Motion Vectors, Closest-Depth Velocity Dilation, Weighted Blended / Moment OIT, Reactive Transparency Mask | `dilateVelocity3x3` |
| 2 | `L02` | `MICRO_DETAIL` | **Analytical Edge Fidelity & Painterly Brush Micro-Texture** | Anisotropic Kuwahara Painterly Filter, Tonal Art Maps TAM Cross-Hatching, Blue-Noise Threshold Dithering, Watercolor Paper Granulation & Wet-Edge | `anisotropicKuwahara` |
| 3 | `L03` | `MATERIAL` | **Stylized Surface Response & MSDF Typography** | High-Craft Ramp + Subsurface Rim, Depth-Normal Discontinuity Ink Outlines, MTSDF Sharp Vector Typography, Iridescent Hologram & Dissolve Glow | `evalEdgeOutline, sampleMTSDF` |
| 4 | `L03B_CUSTOM` | `MATERIAL_SUBLAYER` | **Scope-07 High-Fractal Neural Residual Refinement** *(inserted)* | Scope-07 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend | `evalInsertedSublayer` |
| 5 | `L04` | `LIGHTING` | **HDR Physical Exposure & Purkinje Adaptation** | EV100 Physical Camera, Luminance Histogram Auto-Exposure, Purkinje Mesopic Night Shift, Karis Average Firefly Suppression | `karisAverage4` |
| 6 | `L05` | `VOLUMETRICS` | **GPU Curl Particles, Heat Haze & Soft Depth Particles** | GPU Compute Curl-Noise Particles, Soft Depth-Faded Particles, Screen-Space Heat Haze Refraction, Ribbon Beam Trails | `stepCurlParticles` |
| 7 | `L06` | `MOTION` | **McGuire Tile-Max Motion Blur & Optical Flow** | McGuire Tile-Max / Neighbor-Max Motion Blur, 180-Degree Cinema Shutter Angle, DLSS 4 / FSR 4 / XeSS 2 Temporal Reconstruction | `mcguireMotionBlur` |
| 8 | `L07` | `POSTFX` | **Anamorphic Bokeh, Halation, 3D LUT & ACES 2.0** | Cat's-Eye Anamorphic Scatter-as-Gather Bokeh DoF, FFT / Dual-Kawase Physical Bloom, Red-Fringe Film Halation, Tetrahedral 3D LUT Grading, ACES 2.0 / AgX Tonemapper, Scanned Film Grain | `tetrahedralLUT3D, applyHalation` |

## 2. Executable 8-Step Harness Procedure

### `01_PREFLIGHT` — Workspace, Hardware & Synonym Expansion Preflight
Load Scope 07 (Post-Processing, Temporal AA/Upscaling, Cinema Optics & High-Craft Stylized VFX Harness) synonym graph, verify GPU/VRAM/disk budget, lock target color space (Linear/ACEScg), and assert Anti-Slop Negative Guards.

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
Evaluate all 6 fidelity dimensions (must clear overall >=82 and 0 hard rejections). Run surrogate-guided evolutionary mutations to emit Pareto-diverse passing variations measured via Zero TAA ghosting on disocclusions, histogram luminance balance, clean sub-pixel edge AA.

### `08_EXPORT_AND_PUBLISH` — Export Multi-Engine Artifacts, Shaders & Verification Receipts
Export GLSL/WGSL/PyTorch code, engine-specific prompts, deterministic seeds, visual contact proofs, and SHA-256 verification receipts.

## 3. Strict Anti-Robotic / Anti-Low-Poly / High-Fractal Quality Gates

- **Dimension Scores:** `{"anti_slop_compliance": 100.0, "fractal_complexity": 91.67, "geometric_density": 80.55, "organic_motion_anti_robotic": 86.25, "material_micro_fidelity": 96.0, "lighting_atmosphere_optics": 100.0, "bg_fg_composition_optics": 89.0}`
- **Hard Rejections:** `[]`
- **Mandatory Negative Constraints:** low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams

## 4. Multi-Engine Ready-to-Use Prompts

### Target: `threejs_webgpu_glsl`
```text
Build a high-craft WebGL2 / WebGPU Three.js TSL scene for: Real-video ARRI Alexa 35 anamorphic cinema optics, ACES 2.0 / AgX color science, natural bokeh and noisy BG/FG separation. Enforce subdivision_level>=4, fractal_octaves>=8, domain_warp=0.5, pom_steps=36, specular_aa=0.92, tonemapper=ACES 2.0. Active multi-layer stack: Per-Object Dynamic Motion Vectors, Closest-Depth Velocity Dilation, Weighted Blended / Moment OIT, Reactive Transparency Mask, Anisotropic Kuwahara Painterly Filter, Tonal Art Maps TAM Cross-Hatching, Blue-Noise Threshold Dithering, Watercolor Paper Granulation & Wet-Edge, High-Craft Ramp + Subsurface Rim, Depth-Normal Discontinuity Ink Outlines, MTSDF Sharp Vector Typography, Iridescent Hologram & Dissolve Glow, Scope-07 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, EV100 Physical Camera, Luminance Histogram Auto-Exposure, Purkinje Mesopic Night Shift, Karis Average Firefly Suppression, GPU Compute Curl-Noise Particles, Soft Depth-Faded Particles, Screen-Space Heat Haze Refraction, Ribbon Beam Trails, McGuire Tile-Max / Neighbor-Max Motion Blur, 180-Degree Cinema Shutter Angle, DLSS 4 / FSR 4 / XeSS 2 Temporal Reconstruction, Cat's-Eye Anamorphic Scatter-as-Gather Bokeh DoF, FFT / Dual-Kawase Physical Bloom. STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `unreal_engine_5`
```text
UE5.5+ Hyper-Real scene architecture for: Real-video ARRI Alexa 35 anamorphic cinema optics, ACES 2.0 / AgX color science, natural bokeh and noisy BG/FG separation. Use Nanite Displacement/Tessellation, Quixel Megascans Photogrammetry, UE5 Substrate multi-slab BSDF, Lumen Hardware RT GI (3 bounces), MegaLights Stochastic Direct Lighting, Virtual Shadow Maps, Froxel Volumetric Fog (48 samples), TSR, and ACES 2.0. Key techniques: Per-Object Dynamic Motion Vectors, Closest-Depth Velocity Dilation, Weighted Blended / Moment OIT, Reactive Transparency Mask, Anisotropic Kuwahara Painterly Filter, Tonal Art Maps TAM Cross-Hatching, Blue-Noise Threshold Dithering, Watercolor Paper Granulation & Wet-Edge, High-Craft Ramp + Subsurface Rim, Depth-Normal Discontinuity Ink Outlines, MTSDF Sharp Vector Typography, Iridescent Hologram & Dissolve Glow, Scope-07 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, EV100 Physical Camera, Luminance Histogram Auto-Exposure, Purkinje Mesopic Night Shift, Karis Average Firefly Suppression, GPU Compute Curl-Noise Particles, Soft Depth-Faded Particles, Screen-Space Heat Haze Refraction, Ribbon Beam Trails, McGuire Tile-Max / Neighbor-Max Motion Blur, 180-Degree Cinema Shutter Angle, DLSS 4 / FSR 4 / XeSS 2 Temporal Reconstruction, Cat's-Eye Anamorphic Scatter-as-Gather Bokeh DoF, FFT / Dual-Kawase Physical Bloom. Reject: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `real_video_camera_live_action`
```text
Real-Video Live-Action 35mm Cinema Footage of: Real-video ARRI Alexa 35 anamorphic cinema optics, ACES 2.0 / AgX color science, natural bokeh and noisy BG/FG separation. Shot on ARRI Alexa 35 (LogC4) / Sony Venice 2 with 35mm anamorphic prime at f/1.8, natural 180-degree shutter motion blur, authentic optical depth-of-field background separation, subtle handheld camera breathing, natural imperfect real-world micro-roughness and weathering, subtle red-fringe film halation, organic scanned 35mm film grain, focal safe-zone protected foreground atmosphere, and ACES 2.0 film print color science. Active visual cues: Per-Object Dynamic Motion Vectors, Closest-Depth Velocity Dilation, Weighted Blended / Moment OIT, Reactive Transparency Mask, Anisotropic Kuwahara Painterly Filter, Tonal Art Maps TAM Cross-Hatching, Blue-Noise Threshold Dithering, Watercolor Paper Granulation & Wet-Edge, High-Craft Ramp + Subsurface Rim, Depth-Normal Discontinuity Ink Outlines, MTSDF Sharp Vector Typography, Iridescent Hologram & Dissolve Glow, Scope-07 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, EV100 Physical Camera, Luminance Histogram Auto-Exposure, Purkinje Mesopic Night Shift, Karis Average Firefly Suppression, GPU Compute Curl-Noise Particles, Soft Depth-Faded Particles, Screen-Space Heat Haze Refraction, Ribbon Beam Trails, McGuire Tile-Max / Neighbor-Max Motion Blur, 180-Degree Cinema Shutter Angle, DLSS 4 / FSR 4 / XeSS 2 Temporal Reconstruction, Cat's-Eye Anamorphic Scatter-as-Gather Bokeh DoF, FFT / Dual-Kawase Physical Bloom. STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `blender_cycles_eevee`
```text
Blender 4.x high-craft lookdev & Geometry Nodes setup for: Real-video ARRI Alexa 35 anamorphic cinema optics, ACES 2.0 / AgX color science, natural bokeh and noisy BG/FG separation. Use OpenSubdiv Catmull-Clark >= 4, OpenPBR / Principled BSDF v2 with 5 layered sub-nodes (SSS=0.35, anisotropic specular/sheen, micro-normal detail freq=18.0), Hair Curves / Cloth XPBD physics, and ACES 2.0 color management. Techniques: Per-Object Dynamic Motion Vectors, Closest-Depth Velocity Dilation, Weighted Blended / Moment OIT, Reactive Transparency Mask, Anisotropic Kuwahara Painterly Filter, Tonal Art Maps TAM Cross-Hatching, Blue-Noise Threshold Dithering, Watercolor Paper Granulation & Wet-Edge, High-Craft Ramp + Subsurface Rim, Depth-Normal Discontinuity Ink Outlines, MTSDF Sharp Vector Typography, Iridescent Hologram & Dissolve Glow, Scope-07 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, EV100 Physical Camera, Luminance Histogram Auto-Exposure, Purkinje Mesopic Night Shift, Karis Average Firefly Suppression, GPU Compute Curl-Noise Particles, Soft Depth-Faded Particles, Screen-Space Heat Haze Refraction, Ribbon Beam Trails, McGuire Tile-Max / Neighbor-Max Motion Blur, 180-Degree Cinema Shutter Angle, DLSS 4 / FSR 4 / XeSS 2 Temporal Reconstruction, Cat's-Eye Anamorphic Scatter-as-Gather Bokeh DoF, FFT / Dual-Kawase Physical Bloom. Avoid: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `vtuber_vrm_live2d`
```text
Broadcast-grade expressive VTuber / anime digital-human setup for: Real-video ARRI Alexa 35 anamorphic cinema optics, ACES 2.0 / AgX color science, natural bokeh and noisy BG/FG separation. Use VRM 1.0 + LilToon/MToon 1.0 PBR-NPR hybrid (or high-density Live2D Cubism ArtMesh + Warp Deformers), SDF Face Shadow Map + Proxy Ellipsoid Face Normals (zero harsh polygon nose shadows), Cornea-dome parallax iris caustics + tear meniscus + micro-saccades + asymmetric blinks, Kajiya-Kay anisotropic angel-ring strand hair with >= 3 SpringBone/XPBD physics chains, ARKit 52 + VBridger (0 blendshapes), One-Euro filter smoothing, three-point studio rim lighting, and Syphon/Spout2 alpha output. Additional layers: Red-Fringe Film Halation, Tetrahedral 3D LUT Grading, ACES 2.0 / AgX Tonemapper, Scanned Film Grain, 35mm Anamorphic Bokeh Depth of Field, EV100 Physical Camera Exposure, 180-Degree Shutter Motion Blur (McGuire Tile-Max), Scanned Organic Film Grain, Handheld Camera Micro-Breathing, Natural Imperfect Micro-Roughness, AgX / Kodak Print Film Emulation, Shutter Angle (180-Degree Rule), 35mm Anamorphic Cat's-Eye Bokeh DoF, ARRI Alexa 35 LogC4 Color Science, AgX / Kodak 2383 Print Film Emulation, Authentic Scanned 35mm Film Grain, Focal Safe-Zone Protected Foreground Rain/Mist, Hillaire Natural Sky & Atmospheric Veil, Imperfect Weathered Real-World Micro-Roughness, Natural 180-Degree Motion Blur, Physical EV100 Exposure Metering, Red-Fringe Optical Halation, Shallow-DoF Optical Background Separation, Subtle Handheld Camera Breathing. STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `comfyui_controlnet_diffusion`
```text
POSITIVE: masterpiece high-craft cinematic rendering of Real-video ARRI Alexa 35 anamorphic cinema optics, ACES 2.0 / AgX color science, natural bokeh and noisy BG/FG separation, Per-Object Dynamic Motion Vectors, Closest-Depth Velocity Dilation, Weighted Blended / Moment OIT, Reactive Transparency Mask, Anisotropic Kuwahara Painterly Filter, Tonal Art Maps TAM Cross-Hatching, Blue-Noise Threshold Dithering, Watercolor Paper Granulation & Wet-Edge, High-Craft Ramp + Subsurface Rim, Depth-Normal Discontinuity Ink Outlines, MTSDF Sharp Vector Typography, Iridescent Hologram & Dissolve Glow, Scope-07 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, EV100 Physical Camera, Luminance Histogram Auto-Exposure, Purkinje Mesopic Night Shift, Karis Average Firefly Suppression, GPU Compute Curl-Noise Particles, Soft Depth-Faded Particles, Screen-Space Heat Haze Refraction, Ribbon Beam Trails, McGuire Tile-Max / Neighbor-Max Motion Blur, 180-Degree Cinema Shutter Angle, DLSS 4 / FSR 4 / XeSS 2 Temporal Reconstruction, Cat's-Eye Anamorphic Scatter-as-Gather Bokeh DoF, FFT / Dual-Kawase Physical Bloom, intricate multi-octave organic micro-detail, G2 continuous curved silhouettes, natural secondary motion, physically plausible lighting and ACES 2.0 filmic color science. [PIPELINE: DepthPro2 + Marigold Normal ControlNet + Depth-Anchored Temporal Continuity + StableMaterials PBR pass] | NEGATIVE: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams
```

### Target: `agent_code_harness_spec`
```json
{
  "objective": "Real-video ARRI Alexa 35 anamorphic cinema optics, ACES 2.0 / AgX color science, natural bokeh and noisy BG/FG separation",
  "harness_id": "HARNESS_07_real_video_cinema",
  "scope_id": "07",
  "style_tier": "real_video_cinema",
  "mandatory_fidelity_floors": {
    "min_overall_score": 82.0,
    "min_fractal_octaves": 8,
    "min_subdivision_level": 4,
    "zero_hard_rejections": true
  },
  "layers": [
    "L01:Clean Velocity-Tracked & OIT-Ready Scene Passes",
    "L02:Analytical Edge Fidelity & Painterly Brush Micro-Texture",
    "L03:Stylized Surface Response & MSDF Typography",
    "L03B_CUSTOM:Scope-07 High-Fractal Neural Residual Refinement",
    "L04:HDR Physical Exposure & Purkinje Adaptation",
    "L05:GPU Curl Particles, Heat Haze & Soft Depth Particles",
    "L06:McGuire Tile-Max Motion Blur & Optical Flow",
    "L07:Anamorphic Bokeh, Halation, 3D LUT & ACES 2.0"
  ],
  "top_techniques": [
    "Per-Object Dynamic Motion Vectors",
    "Closest-Depth Velocity Dilation",
    "Weighted Blended / Moment OIT",
    "Reactive Transparency Mask",
    "Anisotropic Kuwahara Painterly Filter",
    "Tonal Art Maps TAM Cross-Hatching",
    "Blue-Noise Threshold Dithering",
    "Watercolor Paper Granulation & Wet-Edge",
    "High-Craft Ramp + Subsurface Rim",
    "Depth-Normal Discontinuity Ink Outlines",
    "MTSDF Sharp Vector Typography",
    "Iridescent Hologram & Dissolve Glow",
    "Scope-07 High-Fractal Neural Residual Refinement",
    "SIREN Residual Micro-Adapter",
    "Weight-Space Style Blend",
    "EV100 Physical Camera",
    "Luminance Histogram Auto-Exposure",
    "Purkinje Mesopic Night Shift",
    "Karis Average Firefly Suppression",
    "GPU Compute Curl-Noise Particles",
    "Soft Depth-Faded Particles",
    "Screen-Space Heat Haze Refraction",
    "Ribbon Beam Trails",
    "McGuire Tile-Max / Neighbor-Max Motion Blur",
    "180-Degree Cinema Shutter Angle",
    "DLSS 4 / FSR 4 / XeSS 2 Temporal Reconstruction",
    "Cat's-Eye Anamorphic Scatter-as-Gather Bokeh DoF",
    "FFT / Dual-Kawase Physical Bloom",
    "Red-Fringe Film Halation",
    "Tetrahedral 3D LUT Grading",
    "ACES 2.0 / AgX Tonemapper",
    "Scanned Film Grain"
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

- **Surrogate MLP Params:** `1238` · **Evaluations:** `70` · **Pass Rate:** `100.0%` · **Distinct Weight Lenses:** `baseline_default, hyperreal_material_wet_glints, moody_volumetric_atmosphere, real_video_alexa35_optics, realtime_60fps_clean_stability`

| Variation ID | Weight Lens | Profile | Grade | Score (Nov+) | Octaves | Subdiv | POM | Tonemapper |
|---|---|---|---|---:|---:|---:|---:|---|
| `VAR-07-01` | `moody_volumetric_atmosphere` | `creative_explorer_flexible` | `PLATINUM_CRAFT` | **100.0** (+7.5) | 11 | 3 | 36 | `Khronos PBR Neutral` |
| `VAR-07-02` | `real_video_alexa35_optics` | `real_video_cinema` | `PLATINUM_CRAFT` | **94.2** (+2.53) | 8 | 3 | 29 | `ARRI LogC4 Film` |
| `VAR-07-03` | `hyperreal_material_wet_glints` | `unreal_engine_hyperreal` | `GOLD_PASS` | **89.55** (+2.82) | 11 | 4 | 41 | `GT7 Perceptual` |
| `VAR-07-04` | `realtime_60fps_clean_stability` | `realtime_webgpu_interactive` | `PLATINUM_CRAFT` | **92.25** (+1.38) | 9 | 4 | 35 | `ARRI LogC4 Film` |
| `VAR-07-05` | `baseline_default` | `real_video_cinema` | `PLATINUM_CRAFT` | **95.04** (+2.75) | 8 | 4 | 36 | `ACES 2.0` |

## 6. Dynamic Lighting Rig × Noisy Background Control × Noisy Foreground Control Variations

| Var ID | Score | Lighting Rig | Key Kelvin / Angle | Background Noise Control | Foreground Noise & Framing Control |
|---|---:|---|---|---|---|
| `LBF-08` | **96.36** | Rembrandt Chiaroscuro Raking Sculpt | `3800K` @ `42.0°/47.5°` | Chromatic & Value Hierarchy Subject Isolation | Soft Near-Field Bokeh Framing (Petals / Sparks / Rain) |
| `LBF-11` | **95.93** | Cyber Prism Thin-Film Spectral Studio | `5800K` @ `28.0°/60.2°` | 2.5D Multi-Plane Depth-Parallax Stage Layering | Clean Unobstructed Hero Optics |
| `LBF-01` | **95.53** | Cyber Prism Thin-Film Spectral Studio | `5800K` @ `28.0°/55.6°` | Physical Shallow-DoF Optical Bokeh Separation | Clean Unobstructed Hero Optics |
| `LBF-07` | **95.39** | Overcast Diffused Sky-Dome Softbox | `6200K` @ `68.0°/4.2°` | Depth-Gated Anisotropic Kuwahara / Bilateral Background Calming | Architectural / Botanical Silhouette Edge Framing |
| `LBF-06` | **95.0** | Golden Hour Low-Sun Rim & God Rays | `3100K` @ `11.0°/135.5°` | 2.5D Multi-Plane Depth-Parallax Stage Layering | Camera Lens / Window Glass Raindrop Refraction |
| `LBF-02` | **94.87** | Moonlit Mist & Bioluminescent Caustics | `7200K` @ `36.0°/-128.9°` | Noisy Background Stress-Test -> Karis + STBN + Bilateral De-Clutter | Low-Frequency Atmospheric Foreground Mist Wisps |
| `LBF-10` | **94.84** | Studio Beauty Three-Point Portrait | `5200K` @ `32.0°/32.4°` | Clean Hair-Strand Alpha Matting & Virtual Studio Plate Isolation | Architectural / Botanical Silhouette Edge Framing |
| `LBF-04` | **94.63** | Tokyo Neon Rain Split-Color Night | `6500K` @ `24.0°/-50.7°` | Aerial Perspective & Directional Froxel Depth Veil | Audio/Beat-Reactive Soft Volumetric Motes & Depth Fade |
| `LBF-03` | **94.49** | Sakura Spring Pastel Backlit Dream | `4600K` @ `22.0°/135.7°` | Contact-Shadow & Colored Bounce Environmental Grounding | Noisy Foreground Stress-Test -> Safe-Zone + Alpha/Luma Auto-Clamping |
| `LBF-09` | **94.4** | Storm Front Overcast + Grazing Lightning Flash | `8600K` @ `19.0°/-60.5°` | Aerial Perspective & Directional Froxel Depth Veil | Camera Lens / Window Glass Raindrop Refraction |
| `LBF-12` | **94.1** | Moonlit Mist & Bioluminescent Caustics | `7200K` @ `36.0°/-111.2°` | Depth-Gated Anisotropic Kuwahara / Bilateral Background Calming | Low-Frequency Atmospheric Foreground Mist Wisps |
| `LBF-05` | **93.68** | Intimate Candlelit Amber & Deep Indigo Shadow | `2100K` @ `8.0°/38.5°` | Clean Hair-Strand Alpha Matting & Virtual Studio Plate Isolation | Soft Near-Field Bokeh Framing (Petals / Sparks / Rain) |