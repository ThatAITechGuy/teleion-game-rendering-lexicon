# Harness Procedure 09: Digital Human, Strand Hair, XPBD Cloth, Foliage Wind & Physics Rendering Harness

> **Style Tier:** `unreal_engine_hyperreal` · **Baseline Fidelity Score:** **`94.42/100`** (`PASSED=True`) · **Layers:** `8` (incl. hot-inserted sublayer)
>
> Anti-robotic character & living-nature pipeline with Dual-Quaternion/Delta-Mush skinning, Motion Matching, FACS wrinkle maps, Marschner strand hair, XPBD cloth, and Pivot Painter wind.

## 1. Multi-Layer Architecture Stack (Hot-Swappable & Insertable)

| Order | Layer ID | Stage | Title | Core Techniques | Shader / Engine Hooks |
|---:|---|---|---|---|---|
| 1 | `L01` | `GEOMETRY` | **Organic High-Subdivision Anatomy, Strand Groom & Foliage Mesh** | Dual-Quaternion Skinning DQS, Delta Mush Smoothing, Pose-Space Deformation PSD + RBF Correctives, Strand-Based Hair Groom, GPU Instanced Grass Blades | `evalDQS, applyRBFCorrective` |
| 2 | `L02` | `MICRO_DETAIL` | **Dynamic Pore Micro-Normals, Wrinkle Tension & Bark Detail** | FACS Dynamic Wrinkle Maps, Micro-Normal Pore Maps, Blood-Flow Hemoglobin Flushing Maps, Anisotropic Fabric Knit/Weave Normals, Procedural Bark Blending | `blendWrinkleNormals` |
| 3 | `L03` | `MATERIAL` | **Dual-Lobe Skin SSS, Dual-Layer Eyes & Marschner Hair** | Dual-Lobe Skin Roughness + Random-Walk SSS, Peach-Fuzz Vellus Sheen, Dual-Layer Cornea Refraction Eye Shader, Tear-Line Meniscus & Limbus Darkening, Chiang / Marschner Hair R/TT/TRT Scattering, Two-Sided Backlit Foliage Transmission | `evalChiangHair, evalCorneaRefraction` |
| 4 | `L03B_CUSTOM` | `MATERIAL_SUBLAYER` | **Scope-09 High-Fractal Neural Residual Refinement** *(inserted)* | Scope-09 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend | `evalInsertedSublayer` |
| 5 | `L04` | `LIGHTING` | **Deep Opacity Hair Shadows & Portrait Studio GI** | Deep Opacity Maps Hair Self-Shadowing, Ear/Nose/Finger Thin-Region Translucency, Soft Contact Neck/Collar AO, Three-Point Key/Fill/Rim Studio Lighting | `sampleDeepOpacity` |
| 6 | `L05` | `VOLUMETRICS` | **Atmospheric Backlit Hair Halo & Deformable Snow/Mud** | Backlit Hair Rim Halo, Deformable Snow/Mud Render-Target Trails, Interactive Foliage Bend Fields | `updateFoliageBendField` |
| 7 | `L06` | `MOTION` | **Anti-Robotic Motion Matching, Inertialization & XPBD Physics** | Learned Motion Matching + Inertialization, Full-Body IK + Foot Locking + Stride Warping, XPBD Hair & Garment Cloth Simulation, Eye Micro-Saccades + Asymmetric Blinks + Breathing, Pivot Painter Multi-Frequency Wind | `stepXPBDCloth, inertializePose` |
| 8 | `L07` | `POSTFX` | **Portrait Cinema Optics & Clean Hair Alpha-to-Coverage** | Alpha-to-Coverage / Visibility-Buffer Hair AA, Shallow f/1.8 Portrait Bokeh DoF, AgX Filmic Skin-Tone Preservation | `tonemapAgX` |

## 2. Executable 8-Step Harness Procedure

### `01_PREFLIGHT` — Workspace, Hardware & Synonym Expansion Preflight
Load Scope 09 (Digital Human, Strand Hair, XPBD Cloth, Foliage Wind & Physics Rendering Harness) synonym graph, verify GPU/VRAM/disk budget, lock target color space (Linear/ACEScg), and assert Anti-Slop Negative Guards.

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
Evaluate all 6 fidelity dimensions (must clear overall >=82 and 0 hard rejections). Run surrogate-guided evolutionary mutations to emit Pareto-diverse passing variations measured via Zero candy-wrapper skinning collapse, continuous spring follow-through, FACS/wrinkle sync.

### `08_EXPORT_AND_PUBLISH` — Export Multi-Engine Artifacts, Shaders & Verification Receipts
Export GLSL/WGSL/PyTorch code, engine-specific prompts, deterministic seeds, visual contact proofs, and SHA-256 verification receipts.

## 3. Strict Anti-Robotic / Anti-Low-Poly / High-Fractal Quality Gates

- **Dimension Scores:** `{"anti_slop_compliance": 100.0, "fractal_complexity": 90.0, "geometric_density": 93.15, "organic_motion_anti_robotic": 98.2, "material_micro_fidelity": 100.0, "lighting_atmosphere_optics": 95.0, "bg_fg_composition_optics": 80.0}`
- **Hard Rejections:** `[]`
- **Mandatory Negative Constraints:** low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams

## 4. Multi-Engine Ready-to-Use Prompts

### Target: `threejs_webgpu_glsl`
```text
Build a high-craft WebGL2 / WebGPU Three.js TSL scene for: Hyper-realistic MetaHuman / live-action digital human with FACS wrinkles, Marschner strand hair, XPBD cloth and foliage wind. Enforce subdivision_level>=4, fractal_octaves>=8, domain_warp=0.45, pom_steps=36, specular_aa=0.9, tonemapper=AgX. Active multi-layer stack: Dual-Quaternion Skinning DQS, Delta Mush Smoothing, Pose-Space Deformation PSD + RBF Correctives, Strand-Based Hair Groom, GPU Instanced Grass Blades, FACS Dynamic Wrinkle Maps, Micro-Normal Pore Maps, Blood-Flow Hemoglobin Flushing Maps, Anisotropic Fabric Knit/Weave Normals, Procedural Bark Blending, Dual-Lobe Skin Roughness + Random-Walk SSS, Peach-Fuzz Vellus Sheen, Dual-Layer Cornea Refraction Eye Shader, Tear-Line Meniscus & Limbus Darkening, Chiang / Marschner Hair R/TT/TRT Scattering, Two-Sided Backlit Foliage Transmission, Scope-09 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Deep Opacity Maps Hair Self-Shadowing, Ear/Nose/Finger Thin-Region Translucency, Soft Contact Neck/Collar AO, Three-Point Key/Fill/Rim Studio Lighting, Backlit Hair Rim Halo, Deformable Snow/Mud Render-Target Trails, Interactive Foliage Bend Fields, Learned Motion Matching + Inertialization, Full-Body IK + Foot Locking + Stride Warping. STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `unreal_engine_5`
```text
UE5.5+ Hyper-Real scene architecture for: Hyper-realistic MetaHuman / live-action digital human with FACS wrinkles, Marschner strand hair, XPBD cloth and foliage wind. Use Nanite Displacement/Tessellation, Quixel Megascans Photogrammetry, UE5 Substrate multi-slab BSDF, Lumen Hardware RT GI (3 bounces), MegaLights Stochastic Direct Lighting, Virtual Shadow Maps, Froxel Volumetric Fog (40 samples), TSR, and AgX. Key techniques: Dual-Quaternion Skinning DQS, Delta Mush Smoothing, Pose-Space Deformation PSD + RBF Correctives, Strand-Based Hair Groom, GPU Instanced Grass Blades, FACS Dynamic Wrinkle Maps, Micro-Normal Pore Maps, Blood-Flow Hemoglobin Flushing Maps, Anisotropic Fabric Knit/Weave Normals, Procedural Bark Blending, Dual-Lobe Skin Roughness + Random-Walk SSS, Peach-Fuzz Vellus Sheen, Dual-Layer Cornea Refraction Eye Shader, Tear-Line Meniscus & Limbus Darkening, Chiang / Marschner Hair R/TT/TRT Scattering, Two-Sided Backlit Foliage Transmission, Scope-09 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Deep Opacity Maps Hair Self-Shadowing, Ear/Nose/Finger Thin-Region Translucency, Soft Contact Neck/Collar AO, Three-Point Key/Fill/Rim Studio Lighting, Backlit Hair Rim Halo, Deformable Snow/Mud Render-Target Trails, Interactive Foliage Bend Fields, Learned Motion Matching + Inertialization, Full-Body IK + Foot Locking + Stride Warping. Reject: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `real_video_camera_live_action`
```text
Real-Video Live-Action 35mm Cinema Footage of: Hyper-realistic MetaHuman / live-action digital human with FACS wrinkles, Marschner strand hair, XPBD cloth and foliage wind. Shot on ARRI Alexa 35 (LogC4) / Sony Venice 2 with 35mm anamorphic prime at f/1.8, natural 180-degree shutter motion blur, authentic optical depth-of-field background separation, subtle handheld camera breathing, natural imperfect real-world micro-roughness and weathering, subtle red-fringe film halation, organic scanned 35mm film grain, focal safe-zone protected foreground atmosphere, and AgX film print color science. Active visual cues: Dual-Quaternion Skinning DQS, Delta Mush Smoothing, Pose-Space Deformation PSD + RBF Correctives, Strand-Based Hair Groom, GPU Instanced Grass Blades, FACS Dynamic Wrinkle Maps, Micro-Normal Pore Maps, Blood-Flow Hemoglobin Flushing Maps, Anisotropic Fabric Knit/Weave Normals, Procedural Bark Blending, Dual-Lobe Skin Roughness + Random-Walk SSS, Peach-Fuzz Vellus Sheen, Dual-Layer Cornea Refraction Eye Shader, Tear-Line Meniscus & Limbus Darkening, Chiang / Marschner Hair R/TT/TRT Scattering, Two-Sided Backlit Foliage Transmission, Scope-09 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Deep Opacity Maps Hair Self-Shadowing, Ear/Nose/Finger Thin-Region Translucency, Soft Contact Neck/Collar AO, Three-Point Key/Fill/Rim Studio Lighting, Backlit Hair Rim Halo, Deformable Snow/Mud Render-Target Trails, Interactive Foliage Bend Fields, Learned Motion Matching + Inertialization, Full-Body IK + Foot Locking + Stride Warping. STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `blender_cycles_eevee`
```text
Blender 4.x high-craft lookdev & Geometry Nodes setup for: Hyper-realistic MetaHuman / live-action digital human with FACS wrinkles, Marschner strand hair, XPBD cloth and foliage wind. Use OpenSubdiv Catmull-Clark >= 4, OpenPBR / Principled BSDF v2 with 7 layered sub-nodes (SSS=0.62, anisotropic specular/sheen, micro-normal detail freq=20.0), Hair Curves / Cloth XPBD physics, and AgX color management. Techniques: Dual-Quaternion Skinning DQS, Delta Mush Smoothing, Pose-Space Deformation PSD + RBF Correctives, Strand-Based Hair Groom, GPU Instanced Grass Blades, FACS Dynamic Wrinkle Maps, Micro-Normal Pore Maps, Blood-Flow Hemoglobin Flushing Maps, Anisotropic Fabric Knit/Weave Normals, Procedural Bark Blending, Dual-Lobe Skin Roughness + Random-Walk SSS, Peach-Fuzz Vellus Sheen, Dual-Layer Cornea Refraction Eye Shader, Tear-Line Meniscus & Limbus Darkening, Chiang / Marschner Hair R/TT/TRT Scattering, Two-Sided Backlit Foliage Transmission, Scope-09 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Deep Opacity Maps Hair Self-Shadowing, Ear/Nose/Finger Thin-Region Translucency, Soft Contact Neck/Collar AO, Three-Point Key/Fill/Rim Studio Lighting, Backlit Hair Rim Halo, Deformable Snow/Mud Render-Target Trails, Interactive Foliage Bend Fields, Learned Motion Matching + Inertialization, Full-Body IK + Foot Locking + Stride Warping. Avoid: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `vtuber_vrm_live2d`
```text
Broadcast-grade expressive VTuber / anime digital-human setup for: Hyper-realistic MetaHuman / live-action digital human with FACS wrinkles, Marschner strand hair, XPBD cloth and foliage wind. Use VRM 1.0 + LilToon/MToon 1.0 PBR-NPR hybrid (or high-density Live2D Cubism ArtMesh + Warp Deformers), SDF Face Shadow Map + Proxy Ellipsoid Face Normals (zero harsh polygon nose shadows), Cornea-dome parallax iris caustics + tear meniscus + micro-saccades + asymmetric blinks, Kajiya-Kay anisotropic angel-ring strand hair with >= 6 SpringBone/XPBD physics chains, ARKit 52 + VBridger (72 blendshapes), One-Euro filter smoothing, three-point studio rim lighting, and Syphon/Spout2 alpha output. Additional layers: XPBD Hair & Garment Cloth Simulation, Eye Micro-Saccades + Asymmetric Blinks + Breathing, Pivot Painter Multi-Frequency Wind, Alpha-to-Coverage / Visibility-Buffer Hair AA, Shallow f/1.8 Portrait Bokeh DoF, AgX Filmic Skin-Tone Preservation, Dual-Quaternion Skinning (DQS) & Delta Mush, Pose-Space Deformation (PSD) + RBF Correctives, FACS Dynamic Wrinkle & Hemoglobin Flushing Maps, Dual-Layer Cornea Refraction + Tear Meniscus, Chiang / Marschner Strand Hair Scattering, XPBD Hair/Cloth Physics & Pivot Painter Foliage Wind, Blood-Flow & Hemoglobin Flushing Maps, Froxel Volumetric Fog, Lumen Hardware Ray Tracing GI, OpenPBR Surface, Quixel Megascans Photogrammetry, Reoriented Normal Mapping RNM, Temporal Super Resolution TSR, Toksvig Specular Anti-Aliasing, UE5 Substrate Multi-Slab BSDF, Unreal Engine 5.5 Nanite Displacement, Virtual Shadow Maps VSM, XeGTAO Bent-Normal Occlusion. STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `comfyui_controlnet_diffusion`
```text
POSITIVE: masterpiece high-craft cinematic rendering of Hyper-realistic MetaHuman / live-action digital human with FACS wrinkles, Marschner strand hair, XPBD cloth and foliage wind, Dual-Quaternion Skinning DQS, Delta Mush Smoothing, Pose-Space Deformation PSD + RBF Correctives, Strand-Based Hair Groom, GPU Instanced Grass Blades, FACS Dynamic Wrinkle Maps, Micro-Normal Pore Maps, Blood-Flow Hemoglobin Flushing Maps, Anisotropic Fabric Knit/Weave Normals, Procedural Bark Blending, Dual-Lobe Skin Roughness + Random-Walk SSS, Peach-Fuzz Vellus Sheen, Dual-Layer Cornea Refraction Eye Shader, Tear-Line Meniscus & Limbus Darkening, Chiang / Marschner Hair R/TT/TRT Scattering, Two-Sided Backlit Foliage Transmission, Scope-09 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Deep Opacity Maps Hair Self-Shadowing, Ear/Nose/Finger Thin-Region Translucency, Soft Contact Neck/Collar AO, Three-Point Key/Fill/Rim Studio Lighting, Backlit Hair Rim Halo, Deformable Snow/Mud Render-Target Trails, Interactive Foliage Bend Fields, Learned Motion Matching + Inertialization, Full-Body IK + Foot Locking + Stride Warping, intricate multi-octave organic micro-detail, G2 continuous curved silhouettes, natural secondary motion, physically plausible lighting and AgX filmic color science. [PIPELINE: DepthPro2 + Marigold Normal ControlNet + Depth-Anchored Temporal Continuity + StableMaterials PBR pass] | NEGATIVE: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams
```

### Target: `agent_code_harness_spec`
```json
{
  "objective": "Hyper-realistic MetaHuman / live-action digital human with FACS wrinkles, Marschner strand hair, XPBD cloth and foliage wind",
  "harness_id": "HARNESS_09_unreal_engine_hyperreal",
  "scope_id": "09",
  "style_tier": "unreal_engine_hyperreal",
  "mandatory_fidelity_floors": {
    "min_overall_score": 82.0,
    "min_fractal_octaves": 8,
    "min_subdivision_level": 4,
    "zero_hard_rejections": true
  },
  "layers": [
    "L01:Organic High-Subdivision Anatomy, Strand Groom & Foliage Mesh",
    "L02:Dynamic Pore Micro-Normals, Wrinkle Tension & Bark Detail",
    "L03:Dual-Lobe Skin SSS, Dual-Layer Eyes & Marschner Hair",
    "L03B_CUSTOM:Scope-09 High-Fractal Neural Residual Refinement",
    "L04:Deep Opacity Hair Shadows & Portrait Studio GI",
    "L05:Atmospheric Backlit Hair Halo & Deformable Snow/Mud",
    "L06:Anti-Robotic Motion Matching, Inertialization & XPBD Physics",
    "L07:Portrait Cinema Optics & Clean Hair Alpha-to-Coverage"
  ],
  "top_techniques": [
    "Dual-Quaternion Skinning DQS",
    "Delta Mush Smoothing",
    "Pose-Space Deformation PSD + RBF Correctives",
    "Strand-Based Hair Groom",
    "GPU Instanced Grass Blades",
    "FACS Dynamic Wrinkle Maps",
    "Micro-Normal Pore Maps",
    "Blood-Flow Hemoglobin Flushing Maps",
    "Anisotropic Fabric Knit/Weave Normals",
    "Procedural Bark Blending",
    "Dual-Lobe Skin Roughness + Random-Walk SSS",
    "Peach-Fuzz Vellus Sheen",
    "Dual-Layer Cornea Refraction Eye Shader",
    "Tear-Line Meniscus & Limbus Darkening",
    "Chiang / Marschner Hair R/TT/TRT Scattering",
    "Two-Sided Backlit Foliage Transmission",
    "Scope-09 High-Fractal Neural Residual Refinement",
    "SIREN Residual Micro-Adapter",
    "Weight-Space Style Blend",
    "Deep Opacity Maps Hair Self-Shadowing",
    "Ear/Nose/Finger Thin-Region Translucency",
    "Soft Contact Neck/Collar AO",
    "Three-Point Key/Fill/Rim Studio Lighting",
    "Backlit Hair Rim Halo",
    "Deformable Snow/Mud Render-Target Trails",
    "Interactive Foliage Bend Fields",
    "Learned Motion Matching + Inertialization",
    "Full-Body IK + Foot Locking + Stride Warping",
    "XPBD Hair & Garment Cloth Simulation",
    "Eye Micro-Saccades + Asymmetric Blinks + Breathing",
    "Pivot Painter Multi-Frequency Wind",
    "Alpha-to-Coverage / Visibility-Buffer Hair AA"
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

- **Surrogate MLP Params:** `1238` · **Evaluations:** `70` · **Pass Rate:** `100.0%` · **Distinct Weight Lenses:** `hyperreal_material_wet_glints, living_organic_motion_priority, moody_volumetric_atmosphere, real_video_alexa35_optics, realtime_60fps_clean_stability`

| Variation ID | Weight Lens | Profile | Grade | Score (Nov+) | Octaves | Subdiv | POM | Tonemapper |
|---|---|---|---|---:|---:|---:|---:|---|
| `VAR-09-01` | `moody_volumetric_atmosphere` | `creative_explorer_flexible` | `PLATINUM_CRAFT` | **98.71** (+6.48) | 8 | 5 | 37 | `Khronos PBR Neutral` |
| `VAR-09-02` | `living_organic_motion_priority` | `hyperreal_digital_human` | `PLATINUM_CRAFT` | **97.28** (+2.06) | 9 | 6 | 30 | `GT7 Perceptual` |
| `VAR-09-03` | `hyperreal_material_wet_glints` | `unreal_engine_hyperreal` | `PLATINUM_CRAFT` | **95.9** (+1.77) | 11 | 4 | 30 | `AgX` |
| `VAR-09-04` | `realtime_60fps_clean_stability` | `realtime_webgpu_interactive` | `PLATINUM_CRAFT` | **96.23** (+2.25) | 8 | 5 | 42 | `AgX` |
| `VAR-09-05` | `real_video_alexa35_optics` | `real_video_cinema` | `PLATINUM_CRAFT` | **96.76** (+3.59) | 10 | 4 | 34 | `ARRI LogC4 Film` |

## 6. Dynamic Lighting Rig × Noisy Background Control × Noisy Foreground Control Variations

| Var ID | Score | Lighting Rig | Key Kelvin / Angle | Background Noise Control | Foreground Noise & Framing Control |
|---|---:|---|---|---|---|
| `LBF-04` | **98.21** | Rembrandt Chiaroscuro Raking Sculpt | `3800K` @ `42.0°/57.8°` | Aerial Perspective & Directional Froxel Depth Veil | Audio/Beat-Reactive Soft Volumetric Motes & Depth Fade |
| `LBF-03` | **98.03** | Overcast Diffused Sky-Dome Softbox | `6200K` @ `68.0°/-0.6°` | Contact-Shadow & Colored Bounce Environmental Grounding | Noisy Foreground Stress-Test -> Safe-Zone + Alpha/Luma Auto-Clamping |
| `LBF-01` | **97.67** | Intimate Candlelit Amber & Deep Indigo Shadow | `2100K` @ `8.0°/44.0°` | Physical Shallow-DoF Optical Bokeh Separation | Clean Unobstructed Hero Optics |
| `LBF-07` | **97.52** | Cyber Prism Thin-Film Spectral Studio | `5800K` @ `28.0°/56.6°` | Depth-Gated Anisotropic Kuwahara / Bilateral Background Calming | Architectural / Botanical Silhouette Edge Framing |
| `LBF-10` | **97.14** | Tokyo Neon Rain Split-Color Night | `6500K` @ `24.0°/-35.8°` | Clean Hair-Strand Alpha Matting & Virtual Studio Plate Isolation | Architectural / Botanical Silhouette Edge Framing |
| `LBF-02` | **97.03** | Golden Hour Low-Sun Rim & God Rays | `3100K` @ `11.0°/145.0°` | Noisy Background Stress-Test -> Karis + STBN + Bilateral De-Clutter | Low-Frequency Atmospheric Foreground Mist Wisps |
| `LBF-12` | **96.93** | Golden Hour Low-Sun Rim & God Rays | `3100K` @ `11.0°/141.5°` | Depth-Gated Anisotropic Kuwahara / Bilateral Background Calming | Low-Frequency Atmospheric Foreground Mist Wisps |
| `LBF-09` | **96.78** | Storm Front Overcast + Grazing Lightning Flash | `8600K` @ `19.0°/-78.3°` | Aerial Perspective & Directional Froxel Depth Veil | Camera Lens / Window Glass Raindrop Refraction |
| `LBF-05` | **96.73** | Sakura Spring Pastel Backlit Dream | `4600K` @ `22.0°/141.5°` | Clean Hair-Strand Alpha Matting & Virtual Studio Plate Isolation | Soft Near-Field Bokeh Framing (Petals / Sparks / Rain) |
| `LBF-08` | **96.68** | Moonlit Mist & Bioluminescent Caustics | `7200K` @ `36.0°/-113.6°` | Chromatic & Value Hierarchy Subject Isolation | Soft Near-Field Bokeh Framing (Petals / Sparks / Rain) |
| `LBF-11` | **96.58** | Intimate Candlelit Amber & Deep Indigo Shadow | `2100K` @ `8.0°/17.9°` | 2.5D Multi-Plane Depth-Parallax Stage Layering | Clean Unobstructed Hero Optics |
| `LBF-06` | **95.99** | Studio Beauty Three-Point Portrait | `5200K` @ `32.0°/26.5°` | 2.5D Multi-Plane Depth-Parallax Stage Layering | Camera Lens / Window Glass Raindrop Refraction |