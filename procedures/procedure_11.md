# Harness Procedure 11: High-Craft VTuber, Anime NPR/PBR Hybrid & Expressive Digital-Human Harness

> **Style Tier:** `high_craft_vtuber_anime` · **Baseline Fidelity Score:** **`95.55/100`** (`PASSED=True`) · **Layers:** `8` (incl. hot-inserted sublayer)
>
> Broadcast-grade, deeply organic VTuber & high-craft anime character system — ZERO robotic motion, ZERO blocky low-poly meshes, ZERO flat cel slop — featuring SDF face shadows, cornea-caustic anime eyes, angel-ring strand hair, soft warm subsurface skin, ARKit 52 + VBridger tracking, and layered SpringBone/XPBD physics.

## 1. Multi-Layer Architecture Stack (Hot-Swappable & Insertable)

| Order | Layer ID | Stage | Title | Core Techniques | Shader / Engine Hooks |
|---:|---|---|---|---|---|
| 1 | `L01` | `GEOMETRY` | **G2-Continuous High-Subdivision Anime Sculpt, Layered Hair & Live2D ArtMesh** | High-Subdivision Organic Silhouette Flow (G2/G3), VRM 1.0 Specification (VRMC_vrm), Face Normal Transfer / Proxy Ellipsoid Normals, Layered Bangs/Side-Locks/Back-Hair Strands, Live2D Cubism High-Density ArtMesh & Warp Deformers, Transparent Bangs-Over-Eyes Stencil Reveal | `proxyEllipsoidNormal, stencilEyeReveal` |
| 2 | `L02` | `MICRO_DETAIL` | **Subtle Micro-Pore Skin, Embroidered Fabric & Crease Ink Control** | Distance-Compensated Screen-Space Outline Masking, Crease & Inner-Line ILM Masking, Silk/Satin Anisotropic Weave Micro-Normals, Embroidered Metallic Thread & Organza Layering, Multi-Octave Hair Strand Micro-Grooves | `evalILMMap, distanceCompensatedOutline` |
| 3 | `L03` | `MATERIAL` | **LilToon / MToon 1.0 Anime-PBR Hybrid, Cornea-Caustic Eyes & Angel-Ring Hair** | LilToon / MToon 1.0 PBR-NPR Hybrid, SDF Face Shadow Map (Clean Light-Angle Terminator), Warm-Shifted Subsurface Skin Terminator & Cheek/Ear Glow, Dual-Layer Cornea Dome + Parallax Iris Caustics + Limbal Ring, Lower-Lid Tear Meniscus & Dynamic Star/Window Catchlights, Kajiya-Kay Anisotropic Angel-Ring Hair Specular, Velvet Fuzz Fresnel & Iridescent Gem Glints | `sampleSDFFaceShadow, evalAnimeIrisCaustic, evalAngelRingHair` |
| 4 | `L03B_CUSTOM` | `MATERIAL_SUBLAYER` | **Scope-11 High-Fractal Neural Residual Refinement** *(inserted)* | Scope-11 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend | `evalInsertedSublayer` |
| 5 | `L04` | `LIGHTING` | **Three-Point Beauty Portrait Rig & Colored Shadow Harmony** | Three-Point Character Key/Fill/Rim Studio Lighting, Shadow-Masked Fresnel Rim Light, Colored Cool-Ambient Shadow Tinting, Soft Neck/Collar/Eyelid Contact AO, MatCap Subtle Silk/Metal Specular Accents | `evalPortraitThreePoint, coloredShadowRamp` |
| 6 | `L05` | `VOLUMETRICS` | **Atmospheric Hair Halo, Bokeh Stage & Interactive Stream Atmosphere** | Backlit Hair Subsurface Halo, Virtual Studio Parallax Depth Layers, AudioLink Beat-Reactive Subtle Emission, Floating Atmospheric Dust Motes / Petals | `evalHairBacklightHalo` |
| 7 | `L06` | `MOTION` | **Anti-Robotic VBridger + ARKit 52 + Layered SpringBone/XPBD Physics** | Apple ARKit 52 + VBridger High-Res Mouth/Cheek Tracking, VRM SpringBone + XPBD Multi-Chain Hair/Ribbon/Cloth Physics, One-Euro Filter + Kalman Smooth Tracking (Zero Jitter/Stiffness), Micro-Saccades + Natural Asymmetric Blinks + Eyelid-Follow-Gaze, Breath-Coupled Chest/Shoulder Micro-Motion + Idle Weight Shift, Expression State-Machine Smoothing (Blush/Tear/Squint Overlays) | `oneEuroFilter, stepVRMSpringBone, updateEyeMicroSaccade` |
| 8 | `L07` | `POSTFX` | **Broadcast-Grade Portrait Optics & Zero-Copy Spout/Syphon Output** | Alpha-to-Coverage Clean Eyelash & Hair AA, Soft Portrait Bokeh Depth-of-Field Separation, Chromatic Rim Bloom & Gentle Halation, AgX / Soft-Shoulder Pastel-Safe Tonemapping, Syphon / Spout2 / NDI Transparent Capture | `tonemapAgX, softPortraitBokeh` |

## 2. Executable 8-Step Harness Procedure

### `01_PREFLIGHT` — Workspace, Hardware & Synonym Expansion Preflight
Load Scope 11 (High-Craft VTuber, Anime NPR/PBR Hybrid & Expressive Digital-Human Harness) synonym graph, verify GPU/VRAM/disk budget, lock target color space (Linear/ACEScg), and assert Anti-Slop Negative Guards.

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
Evaluate all 6 fidelity dimensions (must clear overall >=82 and 0 hard rejections). Run surrogate-guided evolutionary mutations to emit Pareto-diverse passing variations measured via Zero harsh nose/cheek polygon shadows, smooth G2 silhouette flow, >=52 expressive FACS/VBridger blendshapes, layered hair/cloth spring follow-through.

### `08_EXPORT_AND_PUBLISH` — Export Multi-Engine Artifacts, Shaders & Verification Receipts
Export GLSL/WGSL/PyTorch code, engine-specific prompts, deterministic seeds, visual contact proofs, and SHA-256 verification receipts.

## 3. Strict Anti-Robotic / Anti-Low-Poly / High-Fractal Quality Gates

- **Dimension Scores:** `{"anti_slop_compliance": 100.0, "fractal_complexity": 95.0, "geometric_density": 88.55, "organic_motion_anti_robotic": 98.8, "material_micro_fidelity": 100.0, "lighting_atmosphere_optics": 97.5, "bg_fg_composition_optics": 84.0}`
- **Hard Rejections:** `[]`
- **Mandatory Negative Constraints:** low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams, harsh polygonal nose or cheek shadow artifacts, dead unblinking glass eyes, stiff helmet hair with zero physics, thick uniform black marker outlines, flat unshaded MS-Paint cel colors

## 4. Multi-Engine Ready-to-Use Prompts

### Target: `threejs_webgpu_glsl`
```text
Build a high-craft WebGL2 / WebGPU Three.js TSL scene for: High-craft expressive VTuber anime portrait with cornea-caustic eyes, angel-ring hair, warm SSS skin and SpringBone physics. Enforce subdivision_level>=5, fractal_octaves>=8, domain_warp=0.45, pom_steps=36, specular_aa=0.9, tonemapper=AgX. Active multi-layer stack: High-Subdivision Organic Silhouette Flow (G2/G3), VRM 1.0 Specification (VRMC_vrm), Face Normal Transfer / Proxy Ellipsoid Normals, Layered Bangs/Side-Locks/Back-Hair Strands, Live2D Cubism High-Density ArtMesh & Warp Deformers, Transparent Bangs-Over-Eyes Stencil Reveal, Distance-Compensated Screen-Space Outline Masking, Crease & Inner-Line ILM Masking, Silk/Satin Anisotropic Weave Micro-Normals, Embroidered Metallic Thread & Organza Layering, Multi-Octave Hair Strand Micro-Grooves, LilToon / MToon 1.0 PBR-NPR Hybrid, SDF Face Shadow Map (Clean Light-Angle Terminator), Warm-Shifted Subsurface Skin Terminator & Cheek/Ear Glow, Dual-Layer Cornea Dome + Parallax Iris Caustics + Limbal Ring, Lower-Lid Tear Meniscus & Dynamic Star/Window Catchlights, Kajiya-Kay Anisotropic Angel-Ring Hair Specular, Velvet Fuzz Fresnel & Iridescent Gem Glints, Scope-11 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Three-Point Character Key/Fill/Rim Studio Lighting, Shadow-Masked Fresnel Rim Light, Colored Cool-Ambient Shadow Tinting, Soft Neck/Collar/Eyelid Contact AO, MatCap Subtle Silk/Metal Specular Accents, Backlit Hair Subsurface Halo, Virtual Studio Parallax Depth Layers. STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams, harsh polygonal nose or cheek shadow artifacts, dead unblinking glass eyes, stiff helmet hair with zero physics, thick uniform black marker outlines, flat unshaded MS-Paint cel colors.
```

### Target: `unreal_engine_5`
```text
UE5.5+ Hyper-Real scene architecture for: High-craft expressive VTuber anime portrait with cornea-caustic eyes, angel-ring hair, warm SSS skin and SpringBone physics. Use Nanite Displacement/Tessellation, Quixel Megascans Photogrammetry, UE5 Substrate multi-slab BSDF, Lumen Hardware RT GI (3 bounces), MegaLights Stochastic Direct Lighting, Virtual Shadow Maps, Froxel Volumetric Fog (44 samples), TSR, and AgX. Key techniques: High-Subdivision Organic Silhouette Flow (G2/G3), VRM 1.0 Specification (VRMC_vrm), Face Normal Transfer / Proxy Ellipsoid Normals, Layered Bangs/Side-Locks/Back-Hair Strands, Live2D Cubism High-Density ArtMesh & Warp Deformers, Transparent Bangs-Over-Eyes Stencil Reveal, Distance-Compensated Screen-Space Outline Masking, Crease & Inner-Line ILM Masking, Silk/Satin Anisotropic Weave Micro-Normals, Embroidered Metallic Thread & Organza Layering, Multi-Octave Hair Strand Micro-Grooves, LilToon / MToon 1.0 PBR-NPR Hybrid, SDF Face Shadow Map (Clean Light-Angle Terminator), Warm-Shifted Subsurface Skin Terminator & Cheek/Ear Glow, Dual-Layer Cornea Dome + Parallax Iris Caustics + Limbal Ring, Lower-Lid Tear Meniscus & Dynamic Star/Window Catchlights, Kajiya-Kay Anisotropic Angel-Ring Hair Specular, Velvet Fuzz Fresnel & Iridescent Gem Glints, Scope-11 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Three-Point Character Key/Fill/Rim Studio Lighting, Shadow-Masked Fresnel Rim Light, Colored Cool-Ambient Shadow Tinting, Soft Neck/Collar/Eyelid Contact AO, MatCap Subtle Silk/Metal Specular Accents, Backlit Hair Subsurface Halo, Virtual Studio Parallax Depth Layers. Reject: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams, harsh polygonal nose or cheek shadow artifacts, dead unblinking glass eyes, stiff helmet hair with zero physics, thick uniform black marker outlines, flat unshaded MS-Paint cel colors.
```

### Target: `real_video_camera_live_action`
```text
Real-Video Live-Action 35mm Cinema Footage of: High-craft expressive VTuber anime portrait with cornea-caustic eyes, angel-ring hair, warm SSS skin and SpringBone physics. Shot on ARRI Alexa 35 (LogC4) / Sony Venice 2 with 35mm anamorphic prime at f/1.8, natural 180-degree shutter motion blur, authentic optical depth-of-field background separation, subtle handheld camera breathing, natural imperfect real-world micro-roughness and weathering, subtle red-fringe film halation, organic scanned 35mm film grain, focal safe-zone protected foreground atmosphere, and AgX film print color science. Active visual cues: High-Subdivision Organic Silhouette Flow (G2/G3), VRM 1.0 Specification (VRMC_vrm), Face Normal Transfer / Proxy Ellipsoid Normals, Layered Bangs/Side-Locks/Back-Hair Strands, Live2D Cubism High-Density ArtMesh & Warp Deformers, Transparent Bangs-Over-Eyes Stencil Reveal, Distance-Compensated Screen-Space Outline Masking, Crease & Inner-Line ILM Masking, Silk/Satin Anisotropic Weave Micro-Normals, Embroidered Metallic Thread & Organza Layering, Multi-Octave Hair Strand Micro-Grooves, LilToon / MToon 1.0 PBR-NPR Hybrid, SDF Face Shadow Map (Clean Light-Angle Terminator), Warm-Shifted Subsurface Skin Terminator & Cheek/Ear Glow, Dual-Layer Cornea Dome + Parallax Iris Caustics + Limbal Ring, Lower-Lid Tear Meniscus & Dynamic Star/Window Catchlights, Kajiya-Kay Anisotropic Angel-Ring Hair Specular, Velvet Fuzz Fresnel & Iridescent Gem Glints, Scope-11 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Three-Point Character Key/Fill/Rim Studio Lighting, Shadow-Masked Fresnel Rim Light, Colored Cool-Ambient Shadow Tinting, Soft Neck/Collar/Eyelid Contact AO, MatCap Subtle Silk/Metal Specular Accents, Backlit Hair Subsurface Halo, Virtual Studio Parallax Depth Layers. STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams, harsh polygonal nose or cheek shadow artifacts, dead unblinking glass eyes, stiff helmet hair with zero physics, thick uniform black marker outlines, flat unshaded MS-Paint cel colors.
```

### Target: `blender_cycles_eevee`
```text
Blender 4.x high-craft lookdev & Geometry Nodes setup for: High-craft expressive VTuber anime portrait with cornea-caustic eyes, angel-ring hair, warm SSS skin and SpringBone physics. Use OpenSubdiv Catmull-Clark >= 5, OpenPBR / Principled BSDF v2 with 7 layered sub-nodes (SSS=0.65, anisotropic specular/sheen, micro-normal detail freq=18.0), Hair Curves / Cloth XPBD physics, and AgX color management. Techniques: High-Subdivision Organic Silhouette Flow (G2/G3), VRM 1.0 Specification (VRMC_vrm), Face Normal Transfer / Proxy Ellipsoid Normals, Layered Bangs/Side-Locks/Back-Hair Strands, Live2D Cubism High-Density ArtMesh & Warp Deformers, Transparent Bangs-Over-Eyes Stencil Reveal, Distance-Compensated Screen-Space Outline Masking, Crease & Inner-Line ILM Masking, Silk/Satin Anisotropic Weave Micro-Normals, Embroidered Metallic Thread & Organza Layering, Multi-Octave Hair Strand Micro-Grooves, LilToon / MToon 1.0 PBR-NPR Hybrid, SDF Face Shadow Map (Clean Light-Angle Terminator), Warm-Shifted Subsurface Skin Terminator & Cheek/Ear Glow, Dual-Layer Cornea Dome + Parallax Iris Caustics + Limbal Ring, Lower-Lid Tear Meniscus & Dynamic Star/Window Catchlights, Kajiya-Kay Anisotropic Angel-Ring Hair Specular, Velvet Fuzz Fresnel & Iridescent Gem Glints, Scope-11 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Three-Point Character Key/Fill/Rim Studio Lighting, Shadow-Masked Fresnel Rim Light, Colored Cool-Ambient Shadow Tinting, Soft Neck/Collar/Eyelid Contact AO, MatCap Subtle Silk/Metal Specular Accents, Backlit Hair Subsurface Halo, Virtual Studio Parallax Depth Layers. Avoid: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams, harsh polygonal nose or cheek shadow artifacts, dead unblinking glass eyes, stiff helmet hair with zero physics, thick uniform black marker outlines, flat unshaded MS-Paint cel colors.
```

### Target: `vtuber_vrm_live2d`
```text
Broadcast-grade expressive VTuber / anime digital-human setup for: High-craft expressive VTuber anime portrait with cornea-caustic eyes, angel-ring hair, warm SSS skin and SpringBone physics. Use VRM 1.0 + LilToon/MToon 1.0 PBR-NPR hybrid (or high-density Live2D Cubism ArtMesh + Warp Deformers), SDF Face Shadow Map + Proxy Ellipsoid Face Normals (zero harsh polygon nose shadows), Cornea-dome parallax iris caustics + tear meniscus + micro-saccades + asymmetric blinks, Kajiya-Kay anisotropic angel-ring strand hair with >= 6 SpringBone/XPBD physics chains, ARKit 52 + VBridger (78 blendshapes), One-Euro filter smoothing, three-point studio rim lighting, and Syphon/Spout2 alpha output. Additional layers: AudioLink Beat-Reactive Subtle Emission, Floating Atmospheric Dust Motes / Petals, Apple ARKit 52 + VBridger High-Res Mouth/Cheek Tracking, VRM SpringBone + XPBD Multi-Chain Hair/Ribbon/Cloth Physics, One-Euro Filter + Kalman Smooth Tracking (Zero Jitter/Stiffness), Micro-Saccades + Natural Asymmetric Blinks + Eyelid-Follow-Gaze, Breath-Coupled Chest/Shoulder Micro-Motion + Idle Weight Shift, Expression State-Machine Smoothing (Blush/Tear/Squint Overlays), Alpha-to-Coverage Clean Eyelash & Hair AA, Soft Portrait Bokeh Depth-of-Field Separation, Chromatic Rim Bloom & Gentle Halation, AgX / Soft-Shoulder Pastel-Safe Tonemapping, Syphon / Spout2 / NDI Transparent Capture, VRM 1.0 (VRMC_vrm) & Live2D Cubism 5.3 High-Density ArtMesh, LilToon / MToon 1.0 Stylized-PBR Hybrid, SDF Face Shadow Map & Proxy Ellipsoid Face Normals, Cornea-Dome Parallax Iris Caustics & Tear Meniscus, ARKit 52 + VBridger + One-Euro Filter Smooth Tracking, Multi-Chain VRM SpringBone + XPBD Physics + Micro-Saccades, Transparent Bangs-Over-Eyes Stencil Reveal (Eye-Through-Hair), ARKit 52 + VBridger High-Res Facial Tracking, AgX Pastel-Safe Tonemapping, Dual-Layer Cornea Parallax Iris Caustics, Kajiya-Kay Anisotropic Angel-Ring Strand Hair. STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams, harsh polygonal nose or cheek shadow artifacts, dead unblinking glass eyes, stiff helmet hair with zero physics, thick uniform black marker outlines, flat unshaded MS-Paint cel colors.
```

### Target: `comfyui_controlnet_diffusion`
```text
POSITIVE: masterpiece high-craft cinematic rendering of High-craft expressive VTuber anime portrait with cornea-caustic eyes, angel-ring hair, warm SSS skin and SpringBone physics, High-Subdivision Organic Silhouette Flow (G2/G3), VRM 1.0 Specification (VRMC_vrm), Face Normal Transfer / Proxy Ellipsoid Normals, Layered Bangs/Side-Locks/Back-Hair Strands, Live2D Cubism High-Density ArtMesh & Warp Deformers, Transparent Bangs-Over-Eyes Stencil Reveal, Distance-Compensated Screen-Space Outline Masking, Crease & Inner-Line ILM Masking, Silk/Satin Anisotropic Weave Micro-Normals, Embroidered Metallic Thread & Organza Layering, Multi-Octave Hair Strand Micro-Grooves, LilToon / MToon 1.0 PBR-NPR Hybrid, SDF Face Shadow Map (Clean Light-Angle Terminator), Warm-Shifted Subsurface Skin Terminator & Cheek/Ear Glow, Dual-Layer Cornea Dome + Parallax Iris Caustics + Limbal Ring, Lower-Lid Tear Meniscus & Dynamic Star/Window Catchlights, Kajiya-Kay Anisotropic Angel-Ring Hair Specular, Velvet Fuzz Fresnel & Iridescent Gem Glints, Scope-11 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Three-Point Character Key/Fill/Rim Studio Lighting, Shadow-Masked Fresnel Rim Light, Colored Cool-Ambient Shadow Tinting, Soft Neck/Collar/Eyelid Contact AO, MatCap Subtle Silk/Metal Specular Accents, Backlit Hair Subsurface Halo, Virtual Studio Parallax Depth Layers, intricate multi-octave organic micro-detail, G2 continuous curved silhouettes, natural secondary motion, physically plausible lighting and AgX filmic color science. [PIPELINE: DepthPro2 + Marigold Normal ControlNet + Depth-Anchored Temporal Continuity + StableMaterials PBR pass] | NEGATIVE: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams, harsh polygonal nose or cheek shadow artifacts, dead unblinking glass eyes, stiff helmet hair with zero physics, thick uniform black marker outlines, flat unshaded MS-Paint cel colors
```

### Target: `agent_code_harness_spec`
```json
{
  "objective": "High-craft expressive VTuber anime portrait with cornea-caustic eyes, angel-ring hair, warm SSS skin and SpringBone physics",
  "harness_id": "HARNESS_11_high_craft_vtuber_anime",
  "scope_id": "11",
  "style_tier": "high_craft_vtuber_anime",
  "mandatory_fidelity_floors": {
    "min_overall_score": 82.0,
    "min_fractal_octaves": 8,
    "min_subdivision_level": 5,
    "zero_hard_rejections": true
  },
  "layers": [
    "L01:G2-Continuous High-Subdivision Anime Sculpt, Layered Hair & Live2D ArtMesh",
    "L02:Subtle Micro-Pore Skin, Embroidered Fabric & Crease Ink Control",
    "L03:LilToon / MToon 1.0 Anime-PBR Hybrid, Cornea-Caustic Eyes & Angel-Ring Hair",
    "L03B_CUSTOM:Scope-11 High-Fractal Neural Residual Refinement",
    "L04:Three-Point Beauty Portrait Rig & Colored Shadow Harmony",
    "L05:Atmospheric Hair Halo, Bokeh Stage & Interactive Stream Atmosphere",
    "L06:Anti-Robotic VBridger + ARKit 52 + Layered SpringBone/XPBD Physics",
    "L07:Broadcast-Grade Portrait Optics & Zero-Copy Spout/Syphon Output"
  ],
  "top_techniques": [
    "High-Subdivision Organic Silhouette Flow (G2/G3)",
    "VRM 1.0 Specification (VRMC_vrm)",
    "Face Normal Transfer / Proxy Ellipsoid Normals",
    "Layered Bangs/Side-Locks/Back-Hair Strands",
    "Live2D Cubism High-Density ArtMesh & Warp Deformers",
    "Transparent Bangs-Over-Eyes Stencil Reveal",
    "Distance-Compensated Screen-Space Outline Masking",
    "Crease & Inner-Line ILM Masking",
    "Silk/Satin Anisotropic Weave Micro-Normals",
    "Embroidered Metallic Thread & Organza Layering",
    "Multi-Octave Hair Strand Micro-Grooves",
    "LilToon / MToon 1.0 PBR-NPR Hybrid",
    "SDF Face Shadow Map (Clean Light-Angle Terminator)",
    "Warm-Shifted Subsurface Skin Terminator & Cheek/Ear Glow",
    "Dual-Layer Cornea Dome + Parallax Iris Caustics + Limbal Ring",
    "Lower-Lid Tear Meniscus & Dynamic Star/Window Catchlights",
    "Kajiya-Kay Anisotropic Angel-Ring Hair Specular",
    "Velvet Fuzz Fresnel & Iridescent Gem Glints",
    "Scope-11 High-Fractal Neural Residual Refinement",
    "SIREN Residual Micro-Adapter",
    "Weight-Space Style Blend",
    "Three-Point Character Key/Fill/Rim Studio Lighting",
    "Shadow-Masked Fresnel Rim Light",
    "Colored Cool-Ambient Shadow Tinting",
    "Soft Neck/Collar/Eyelid Contact AO",
    "MatCap Subtle Silk/Metal Specular Accents",
    "Backlit Hair Subsurface Halo",
    "Virtual Studio Parallax Depth Layers",
    "AudioLink Beat-Reactive Subtle Emission",
    "Floating Atmospheric Dust Motes / Petals",
    "Apple ARKit 52 + VBridger High-Res Mouth/Cheek Tracking",
    "VRM SpringBone + XPBD Multi-Chain Hair/Ribbon/Cloth Physics"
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
    "unblended UV seams",
    "harsh polygonal nose or cheek shadow artifacts",
    "dead unblinking glass eyes",
    "stiff helmet hair with zero physics",
    "thick uniform black marker outlines",
    "flat unshaded MS-Paint cel colors"
  ]
}
```

## 5. AI/ML Sample-Weight-Diverse Optimized Variations (`AdaptiveNeuralController`)

- **Surrogate MLP Params:** `1238` · **Evaluations:** `70` · **Pass Rate:** `100.0%` · **Distinct Weight Lenses:** `hyperreal_material_wet_glints, moody_volumetric_atmosphere, real_video_alexa35_optics, realtime_60fps_clean_stability, ue5_nanite_microsculpt`

| Variation ID | Weight Lens | Profile | Grade | Score (Nov+) | Octaves | Subdiv | POM | Tonemapper |
|---|---|---|---|---:|---:|---:|---:|---|
| `VAR-11-01` | `moody_volumetric_atmosphere` | `creative_explorer_flexible` | `PLATINUM_CRAFT` | **100.0** (+3.66) | 8 | 4 | 28 | `ARRI LogC4 Film` |
| `VAR-11-02` | `hyperreal_material_wet_glints` | `unreal_engine_hyperreal` | `PLATINUM_CRAFT` | **97.82** (+2.21) | 11 | 6 | 45 | `ACES 2.0` |
| `VAR-11-03` | `real_video_alexa35_optics` | `real_video_cinema` | `PLATINUM_CRAFT` | **97.83** (+2.59) | 10 | 4 | 70 | `ARRI LogC4 Film` |
| `VAR-11-04` | `realtime_60fps_clean_stability` | `realtime_webgpu_interactive` | `PLATINUM_CRAFT` | **96.98** (+4.07) | 6 | 3 | 45 | `AgX` |
| `VAR-11-05` | `ue5_nanite_microsculpt` | `high_craft_vtuber_anime` | `PLATINUM_CRAFT` | **95.6** (+1.86) | 8 | 3 | 44 | `GT7 Perceptual` |

## 6. Dynamic Lighting Rig × Noisy Background Control × Noisy Foreground Control Variations

| Var ID | Score | Lighting Rig | Key Kelvin / Angle | Background Noise Control | Foreground Noise & Framing Control |
|---|---:|---|---|---|---|
| `LBF-09` | **98.82** | Rembrandt Chiaroscuro Raking Sculpt | `3800K` @ `42.0°/51.7°` | Aerial Perspective & Directional Froxel Depth Veil | Camera Lens / Window Glass Raindrop Refraction |
| `LBF-03` | **97.94** | Golden Hour Low-Sun Rim & God Rays | `3100K` @ `11.0°/134.6°` | Contact-Shadow & Colored Bounce Environmental Grounding | Noisy Foreground Stress-Test -> Safe-Zone + Alpha/Luma Auto-Clamping |
| `LBF-01` | **97.8** | Intimate Candlelit Amber & Deep Indigo Shadow | `2100K` @ `8.0°/37.6°` | Physical Shallow-DoF Optical Bokeh Separation | Clean Unobstructed Hero Optics |
| `LBF-06` | **97.73** | Sakura Spring Pastel Backlit Dream | `4600K` @ `22.0°/147.1°` | 2.5D Multi-Plane Depth-Parallax Stage Layering | Camera Lens / Window Glass Raindrop Refraction |
| `LBF-12` | **97.73** | Cyber Prism Thin-Film Spectral Studio | `5800K` @ `28.0°/57.0°` | Depth-Gated Anisotropic Kuwahara / Bilateral Background Calming | Low-Frequency Atmospheric Foreground Mist Wisps |
| `LBF-08` | **97.62** | Tokyo Neon Rain Split-Color Night | `6500K` @ `24.0°/-66.1°` | Chromatic & Value Hierarchy Subject Isolation | Soft Near-Field Bokeh Framing (Petals / Sparks / Rain) |
| `LBF-11` | **97.6** | Intimate Candlelit Amber & Deep Indigo Shadow | `2100K` @ `8.0°/25.5°` | 2.5D Multi-Plane Depth-Parallax Stage Layering | Clean Unobstructed Hero Optics |
| `LBF-02` | **97.57** | Cyber Prism Thin-Film Spectral Studio | `5800K` @ `28.0°/47.8°` | Noisy Background Stress-Test -> Karis + STBN + Bilateral De-Clutter | Low-Frequency Atmospheric Foreground Mist Wisps |
| `LBF-07` | **97.45** | Studio Beauty Three-Point Portrait | `5200K` @ `32.0°/44.0°` | Depth-Gated Anisotropic Kuwahara / Bilateral Background Calming | Architectural / Botanical Silhouette Edge Framing |
| `LBF-04` | **97.44** | Moonlit Mist & Bioluminescent Caustics | `7200K` @ `36.0°/-139.0°` | Aerial Perspective & Directional Froxel Depth Veil | Audio/Beat-Reactive Soft Volumetric Motes & Depth Fade |
| `LBF-05` | **97.31** | Overcast Diffused Sky-Dome Softbox | `6200K` @ `68.0°/24.1°` | Clean Hair-Strand Alpha Matting & Virtual Studio Plate Isolation | Soft Near-Field Bokeh Framing (Petals / Sparks / Rain) |
| `LBF-10` | **97.16** | Storm Front Overcast + Grazing Lightning Flash | `8600K` @ `19.0°/-81.6°` | Clean Hair-Strand Alpha Matting & Virtual Studio Plate Isolation | Architectural / Botanical Silhouette Edge Framing |