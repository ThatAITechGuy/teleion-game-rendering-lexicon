# Harness Procedure 10: Neural, Differentiable, Gaussian-Splatting & Multi-Engine Architecture Harness

> **Style Tier:** `offline_pathtraced` · **Baseline Fidelity Score:** **`86.24/100`** (`PASSED=True`) · **Layers:** `8` (incl. hot-inserted sublayer)
>
> Next-gen AI/ML hybrid rendering combining Cooperative-Vector Neural Shaders, SIREN/Hash-Grid fields, 3DGS/2DGS surface splats, differentiable inverse rendering, and TRELLIS/StableMaterials.

## 1. Multi-Layer Architecture Stack (Hot-Swappable & Insertable)

| Order | Layer ID | Stage | Title | Core Techniques | Shader / Engine Hooks |
|---:|---|---|---|---|---|
| 1 | `L01` | `GEOMETRY` | **2DGS/SuGaR Surface-Aligned Splats & Image-to-3D Meshes** | 2D Gaussian Splatting 2DGS, SuGaR Surface-Aligned Mesh Extraction, Mip-Splatting Anti-Aliased Splats, TRELLIS.2 / Hunyuan3D Structured Latent Meshes | `project2DGaussian, extractSuGaRMesh` |
| 2 | `L02` | `MICRO_DETAIL` | **Multiresolution Hash-Grid & SIREN Micro-Displacement** | Instant-NGP Multiresolution Hash Encoding, SIREN Periodic-Activation Neural Field, Marigold / DepthPro2 Surface Normals & Depth | `evalSIRENField, hashGridLookup` |
| 3 | `L03` | `MATERIAL` | **Cooperative-Vector Neural Appearance & Diffusion PBR** | Cooperative Vectors VK_NV_cooperative_vector / HLSL CoopVec, Neural Appearance Models NAM, StableMaterials / Chord Diffusion PBR Decomposition, Neural BRDF Weight-Space Blending | `evalNeuralBRDFCoopVec` |
| 4 | `L03B_CUSTOM` | `MATERIAL_SUBLAYER` | **Scope-10 High-Fractal Neural Residual Refinement** *(inserted)* | Scope-10 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend | `evalInsertedSublayer` |
| 5 | `L04` | `LIGHTING` | **Neural Radiance Caching & Differentiable Relighting** | Neural Radiance Caching NRC, DiffusionLight / IC-Light HDR Relighting, MIS + VNDF Differentiable Path Tracing (Mitsuba 3) | `queryNRC, misBalanceHeuristic` |
| 6 | `L05` | `VOLUMETRICS` | **4D Dynamic Neural Volumes & Stereo Disparity Depth** | 4D Dynamic Gaussian Splatting, RAFT Optical Flow Temporal Anchoring, Depth-Anchored Noise Continuity | `warpTemporalFeatures` |
| 7 | `L06` | `MOTION` | **Differentiable Optimization & Multi-Engine Parity** | nvdiffrast Differentiable Rasterization, Slang Automatic Differentiation, WebGPU / Three.js TSL / Vulkan Parity Verification | `slangBackwardPass` |
| 8 | `L07` | `POSTFX` | **Perceptual Metrics & GPU Frame-Capture Validation** | NVIDIA FLIP / LPIPS / SSIM / PSNR Automated Gate, RenderDoc / PIX / Metal Debugger Capture, ACES 2.0 / OpenColorIO OCIO | `computePerceptualSuite` |

## 2. Executable 8-Step Harness Procedure

### `01_PREFLIGHT` — Workspace, Hardware & Synonym Expansion Preflight
Load Scope 10 (Neural, Differentiable, Gaussian-Splatting & Multi-Engine Architecture Harness) synonym graph, verify GPU/VRAM/disk budget, lock target color space (Linear/ACEScg), and assert Anti-Slop Negative Guards.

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
Evaluate all 6 fidelity dimensions (must clear overall >=82 and 0 hard rejections). Run surrogate-guided evolutionary mutations to emit Pareto-diverse passing variations measured via PSNR >= 34 dB / SSIM >= 0.96 / LPIPS <= 0.06 on held-out novel views + WebGL/NumPy parity <1e-5.

### `08_EXPORT_AND_PUBLISH` — Export Multi-Engine Artifacts, Shaders & Verification Receipts
Export GLSL/WGSL/PyTorch code, engine-specific prompts, deterministic seeds, visual contact proofs, and SHA-256 verification receipts.

## 3. Strict Anti-Robotic / Anti-Low-Poly / High-Fractal Quality Gates

- **Dimension Scores:** `{"anti_slop_compliance": 100.0, "fractal_complexity": 86.67, "geometric_density": 87.0, "organic_motion_anti_robotic": 86.5, "material_micro_fidelity": 87.0, "lighting_atmosphere_optics": 90.0, "bg_fg_composition_optics": 56.0}`
- **Hard Rejections:** `[]`
- **Mandatory Negative Constraints:** low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams

## 4. Multi-Engine Ready-to-Use Prompts

### Target: `threejs_webgpu_glsl`
```text
Build a high-craft WebGL2 / WebGPU Three.js TSL scene for: Cooperative-Vector neural shaders, 2DGS surface splatting and TRELLIS.2 differentiable real-video inverse rendering. Enforce subdivision_level>=4, fractal_octaves>=8, domain_warp=0.5, pom_steps=48, specular_aa=0.92, tonemapper=ACES 2.0. Active multi-layer stack: 2D Gaussian Splatting 2DGS, SuGaR Surface-Aligned Mesh Extraction, Mip-Splatting Anti-Aliased Splats, TRELLIS.2 / Hunyuan3D Structured Latent Meshes, Instant-NGP Multiresolution Hash Encoding, SIREN Periodic-Activation Neural Field, Marigold / DepthPro2 Surface Normals & Depth, Cooperative Vectors VK_NV_cooperative_vector / HLSL CoopVec, Neural Appearance Models NAM, StableMaterials / Chord Diffusion PBR Decomposition, Neural BRDF Weight-Space Blending, Scope-10 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Neural Radiance Caching NRC, DiffusionLight / IC-Light HDR Relighting, MIS + VNDF Differentiable Path Tracing (Mitsuba 3), 4D Dynamic Gaussian Splatting, RAFT Optical Flow Temporal Anchoring, Depth-Anchored Noise Continuity, nvdiffrast Differentiable Rasterization, Slang Automatic Differentiation, WebGPU / Three.js TSL / Vulkan Parity Verification, NVIDIA FLIP / LPIPS / SSIM / PSNR Automated Gate, RenderDoc / PIX / Metal Debugger Capture, ACES 2.0 / OpenColorIO OCIO, Cooperative Vectors (VK_NV_cooperative_vector / HLSL CoopVec), SIREN Periodic-Activation Neural Material Fields. STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `unreal_engine_5`
```text
UE5.5+ Hyper-Real scene architecture for: Cooperative-Vector neural shaders, 2DGS surface splatting and TRELLIS.2 differentiable real-video inverse rendering. Use Nanite Displacement/Tessellation, Quixel Megascans Photogrammetry, UE5 Substrate multi-slab BSDF, Lumen Hardware RT GI (3 bounces), MegaLights Stochastic Direct Lighting, Virtual Shadow Maps, Froxel Volumetric Fog (48 samples), TSR, and ACES 2.0. Key techniques: 2D Gaussian Splatting 2DGS, SuGaR Surface-Aligned Mesh Extraction, Mip-Splatting Anti-Aliased Splats, TRELLIS.2 / Hunyuan3D Structured Latent Meshes, Instant-NGP Multiresolution Hash Encoding, SIREN Periodic-Activation Neural Field, Marigold / DepthPro2 Surface Normals & Depth, Cooperative Vectors VK_NV_cooperative_vector / HLSL CoopVec, Neural Appearance Models NAM, StableMaterials / Chord Diffusion PBR Decomposition, Neural BRDF Weight-Space Blending, Scope-10 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Neural Radiance Caching NRC, DiffusionLight / IC-Light HDR Relighting, MIS + VNDF Differentiable Path Tracing (Mitsuba 3), 4D Dynamic Gaussian Splatting, RAFT Optical Flow Temporal Anchoring, Depth-Anchored Noise Continuity, nvdiffrast Differentiable Rasterization, Slang Automatic Differentiation, WebGPU / Three.js TSL / Vulkan Parity Verification, NVIDIA FLIP / LPIPS / SSIM / PSNR Automated Gate, RenderDoc / PIX / Metal Debugger Capture, ACES 2.0 / OpenColorIO OCIO, Cooperative Vectors (VK_NV_cooperative_vector / HLSL CoopVec), SIREN Periodic-Activation Neural Material Fields. Reject: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `real_video_camera_live_action`
```text
Real-Video Live-Action 35mm Cinema Footage of: Cooperative-Vector neural shaders, 2DGS surface splatting and TRELLIS.2 differentiable real-video inverse rendering. Shot on ARRI Alexa 35 (LogC4) / Sony Venice 2 with 35mm anamorphic prime at f/1.8, natural 180-degree shutter motion blur, authentic optical depth-of-field background separation, subtle handheld camera breathing, natural imperfect real-world micro-roughness and weathering, subtle red-fringe film halation, organic scanned 35mm film grain, focal safe-zone protected foreground atmosphere, and ACES 2.0 film print color science. Active visual cues: 2D Gaussian Splatting 2DGS, SuGaR Surface-Aligned Mesh Extraction, Mip-Splatting Anti-Aliased Splats, TRELLIS.2 / Hunyuan3D Structured Latent Meshes, Instant-NGP Multiresolution Hash Encoding, SIREN Periodic-Activation Neural Field, Marigold / DepthPro2 Surface Normals & Depth, Cooperative Vectors VK_NV_cooperative_vector / HLSL CoopVec, Neural Appearance Models NAM, StableMaterials / Chord Diffusion PBR Decomposition, Neural BRDF Weight-Space Blending, Scope-10 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Neural Radiance Caching NRC, DiffusionLight / IC-Light HDR Relighting, MIS + VNDF Differentiable Path Tracing (Mitsuba 3), 4D Dynamic Gaussian Splatting, RAFT Optical Flow Temporal Anchoring, Depth-Anchored Noise Continuity, nvdiffrast Differentiable Rasterization, Slang Automatic Differentiation, WebGPU / Three.js TSL / Vulkan Parity Verification, NVIDIA FLIP / LPIPS / SSIM / PSNR Automated Gate, RenderDoc / PIX / Metal Debugger Capture, ACES 2.0 / OpenColorIO OCIO, Cooperative Vectors (VK_NV_cooperative_vector / HLSL CoopVec), SIREN Periodic-Activation Neural Material Fields. STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `blender_cycles_eevee`
```text
Blender 4.x high-craft lookdev & Geometry Nodes setup for: Cooperative-Vector neural shaders, 2DGS surface splatting and TRELLIS.2 differentiable real-video inverse rendering. Use OpenSubdiv Catmull-Clark >= 4, OpenPBR / Principled BSDF v2 with 6 layered sub-nodes (SSS=0.4, anisotropic specular/sheen, micro-normal detail freq=22.0), Hair Curves / Cloth XPBD physics, and ACES 2.0 color management. Techniques: 2D Gaussian Splatting 2DGS, SuGaR Surface-Aligned Mesh Extraction, Mip-Splatting Anti-Aliased Splats, TRELLIS.2 / Hunyuan3D Structured Latent Meshes, Instant-NGP Multiresolution Hash Encoding, SIREN Periodic-Activation Neural Field, Marigold / DepthPro2 Surface Normals & Depth, Cooperative Vectors VK_NV_cooperative_vector / HLSL CoopVec, Neural Appearance Models NAM, StableMaterials / Chord Diffusion PBR Decomposition, Neural BRDF Weight-Space Blending, Scope-10 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Neural Radiance Caching NRC, DiffusionLight / IC-Light HDR Relighting, MIS + VNDF Differentiable Path Tracing (Mitsuba 3), 4D Dynamic Gaussian Splatting, RAFT Optical Flow Temporal Anchoring, Depth-Anchored Noise Continuity, nvdiffrast Differentiable Rasterization, Slang Automatic Differentiation, WebGPU / Three.js TSL / Vulkan Parity Verification, NVIDIA FLIP / LPIPS / SSIM / PSNR Automated Gate, RenderDoc / PIX / Metal Debugger Capture, ACES 2.0 / OpenColorIO OCIO, Cooperative Vectors (VK_NV_cooperative_vector / HLSL CoopVec), SIREN Periodic-Activation Neural Material Fields. Avoid: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `vtuber_vrm_live2d`
```text
Broadcast-grade expressive VTuber / anime digital-human setup for: Cooperative-Vector neural shaders, 2DGS surface splatting and TRELLIS.2 differentiable real-video inverse rendering. Use VRM 1.0 + LilToon/MToon 1.0 PBR-NPR hybrid (or high-density Live2D Cubism ArtMesh + Warp Deformers), SDF Face Shadow Map + Proxy Ellipsoid Face Normals (zero harsh polygon nose shadows), Cornea-dome parallax iris caustics + tear meniscus + micro-saccades + asymmetric blinks, Kajiya-Kay anisotropic angel-ring strand hair with >= 3 SpringBone/XPBD physics chains, ARKit 52 + VBridger (0 blendshapes), One-Euro filter smoothing, three-point studio rim lighting, and Syphon/Spout2 alpha output. Additional layers: Instant-NGP Multiresolution Hash-Grid Encoding, 2D Gaussian Splatting (2DGS) & SuGaR Mesh Extraction, Neural Radiance Caching (NRC) & Neural Appearance Models, Marigold / DepthPro2 + StableMaterials Diffusion PBR, nvdiffrast / Mitsuba 3 / Slang Differentiable Rendering, NVIDIA FLIP / LPIPS / SSIM Automated Perceptual Validation, Neural Shading & Cooperative Vectors, 2D Gaussian Splatting & SuGaR Mesh, ACEScg OpenColorIO Master, Chiang/Marschner Hair BSDF, Cooperative-Vector Neural Appearance Models, Multi-Importance Sampling MIS + VNDF, Physical Thin-Film Airy Interference, Random-Walk Subsurface Scattering, Spectral Unbiased Path Tracing, Instant-NGP, SuGaR, 3D Gaussian Splatting, Cooperative-Vector On-the-Fly Neural Inference, Mip-Splatting, BC7 Modes 0-7 RDO & ASTC HDR, MegaLights Stochastic Direct Lighting, Nanite Virtualized Geometry, MLP & SIREN Periodic Activations. STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `comfyui_controlnet_diffusion`
```text
POSITIVE: masterpiece high-craft cinematic rendering of Cooperative-Vector neural shaders, 2DGS surface splatting and TRELLIS.2 differentiable real-video inverse rendering, 2D Gaussian Splatting 2DGS, SuGaR Surface-Aligned Mesh Extraction, Mip-Splatting Anti-Aliased Splats, TRELLIS.2 / Hunyuan3D Structured Latent Meshes, Instant-NGP Multiresolution Hash Encoding, SIREN Periodic-Activation Neural Field, Marigold / DepthPro2 Surface Normals & Depth, Cooperative Vectors VK_NV_cooperative_vector / HLSL CoopVec, Neural Appearance Models NAM, StableMaterials / Chord Diffusion PBR Decomposition, Neural BRDF Weight-Space Blending, Scope-10 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Neural Radiance Caching NRC, DiffusionLight / IC-Light HDR Relighting, MIS + VNDF Differentiable Path Tracing (Mitsuba 3), 4D Dynamic Gaussian Splatting, RAFT Optical Flow Temporal Anchoring, Depth-Anchored Noise Continuity, nvdiffrast Differentiable Rasterization, Slang Automatic Differentiation, WebGPU / Three.js TSL / Vulkan Parity Verification, NVIDIA FLIP / LPIPS / SSIM / PSNR Automated Gate, RenderDoc / PIX / Metal Debugger Capture, ACES 2.0 / OpenColorIO OCIO, Cooperative Vectors (VK_NV_cooperative_vector / HLSL CoopVec), SIREN Periodic-Activation Neural Material Fields, intricate multi-octave organic micro-detail, G2 continuous curved silhouettes, natural secondary motion, physically plausible lighting and ACES 2.0 filmic color science. [PIPELINE: DepthPro2 + Marigold Normal ControlNet + Depth-Anchored Temporal Continuity + StableMaterials PBR pass] | NEGATIVE: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams
```

### Target: `agent_code_harness_spec`
```json
{
  "objective": "Cooperative-Vector neural shaders, 2DGS surface splatting and TRELLIS.2 differentiable real-video inverse rendering",
  "harness_id": "HARNESS_10_offline_pathtraced",
  "scope_id": "10",
  "style_tier": "offline_pathtraced",
  "mandatory_fidelity_floors": {
    "min_overall_score": 82.0,
    "min_fractal_octaves": 8,
    "min_subdivision_level": 4,
    "zero_hard_rejections": true
  },
  "layers": [
    "L01:2DGS/SuGaR Surface-Aligned Splats & Image-to-3D Meshes",
    "L02:Multiresolution Hash-Grid & SIREN Micro-Displacement",
    "L03:Cooperative-Vector Neural Appearance & Diffusion PBR",
    "L03B_CUSTOM:Scope-10 High-Fractal Neural Residual Refinement",
    "L04:Neural Radiance Caching & Differentiable Relighting",
    "L05:4D Dynamic Neural Volumes & Stereo Disparity Depth",
    "L06:Differentiable Optimization & Multi-Engine Parity",
    "L07:Perceptual Metrics & GPU Frame-Capture Validation"
  ],
  "top_techniques": [
    "2D Gaussian Splatting 2DGS",
    "SuGaR Surface-Aligned Mesh Extraction",
    "Mip-Splatting Anti-Aliased Splats",
    "TRELLIS.2 / Hunyuan3D Structured Latent Meshes",
    "Instant-NGP Multiresolution Hash Encoding",
    "SIREN Periodic-Activation Neural Field",
    "Marigold / DepthPro2 Surface Normals & Depth",
    "Cooperative Vectors VK_NV_cooperative_vector / HLSL CoopVec",
    "Neural Appearance Models NAM",
    "StableMaterials / Chord Diffusion PBR Decomposition",
    "Neural BRDF Weight-Space Blending",
    "Scope-10 High-Fractal Neural Residual Refinement",
    "SIREN Residual Micro-Adapter",
    "Weight-Space Style Blend",
    "Neural Radiance Caching NRC",
    "DiffusionLight / IC-Light HDR Relighting",
    "MIS + VNDF Differentiable Path Tracing (Mitsuba 3)",
    "4D Dynamic Gaussian Splatting",
    "RAFT Optical Flow Temporal Anchoring",
    "Depth-Anchored Noise Continuity",
    "nvdiffrast Differentiable Rasterization",
    "Slang Automatic Differentiation",
    "WebGPU / Three.js TSL / Vulkan Parity Verification",
    "NVIDIA FLIP / LPIPS / SSIM / PSNR Automated Gate",
    "RenderDoc / PIX / Metal Debugger Capture",
    "ACES 2.0 / OpenColorIO OCIO",
    "Cooperative Vectors (VK_NV_cooperative_vector / HLSL CoopVec)",
    "SIREN Periodic-Activation Neural Material Fields",
    "Instant-NGP Multiresolution Hash-Grid Encoding",
    "2D Gaussian Splatting (2DGS) & SuGaR Mesh Extraction",
    "Neural Radiance Caching (NRC) & Neural Appearance Models",
    "Marigold / DepthPro2 + StableMaterials Diffusion PBR"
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
| `VAR-10-01` | `moody_volumetric_atmosphere` | `creative_explorer_flexible` | `GOLD_PASS` | **91.51** (+3.97) | 7 | 5 | 36 | `Khronos PBR Neutral` |
| `VAR-10-02` | `realtime_60fps_clean_stability` | `realtime_webgpu_interactive` | `GOLD_PASS` | **87.5** (+3.07) | 11 | 4 | 87 | `ACES 2.0` |
| `VAR-10-03` | `ue5_nanite_microsculpt` | `unreal_engine_hyperreal` | `SILVER_ALLOWED_WITHIN_TOLERANCE` | **90.16** (+3.07) | 11 | 5 | 28 | `ARRI LogC4 Film` |
| `VAR-10-04` | `hyperreal_material_wet_glints` | `unreal_engine_hyperreal` | `SILVER_ALLOWED_WITHIN_TOLERANCE` | **88.29** (+1.97) | 9 | 5 | 82 | `ARRI LogC4 Film` |
| `VAR-10-05` | `baseline_default` | `unreal_engine_hyperreal` | `SILVER_ALLOWED_WITHIN_TOLERANCE` | **85.48** (+2.1) | 7 | 4 | 28 | `ACES 2.0` |

## 6. Dynamic Lighting Rig × Noisy Background Control × Noisy Foreground Control Variations

| Var ID | Score | Lighting Rig | Key Kelvin / Angle | Background Noise Control | Foreground Noise & Framing Control |
|---|---:|---|---|---|---|
| `LBF-07` | **95.58** | Rembrandt Chiaroscuro Raking Sculpt | `3800K` @ `42.0°/51.0°` | Depth-Gated Anisotropic Kuwahara / Bilateral Background Calming | Architectural / Botanical Silhouette Edge Framing |
| `LBF-11` | **95.47** | Cyber Prism Thin-Film Spectral Studio | `5800K` @ `28.0°/60.5°` | 2.5D Multi-Plane Depth-Parallax Stage Layering | Clean Unobstructed Hero Optics |
| `LBF-01` | **94.72** | Cyber Prism Thin-Film Spectral Studio | `5800K` @ `28.0°/67.9°` | Physical Shallow-DoF Optical Bokeh Separation | Clean Unobstructed Hero Optics |
| `LBF-02` | **94.34** | Tokyo Neon Rain Split-Color Night | `6500K` @ `24.0°/-66.8°` | Noisy Background Stress-Test -> Karis + STBN + Bilateral De-Clutter | Low-Frequency Atmospheric Foreground Mist Wisps |
| `LBF-10` | **94.18** | Studio Beauty Three-Point Portrait | `5200K` @ `32.0°/52.5°` | Clean Hair-Strand Alpha Matting & Virtual Studio Plate Isolation | Architectural / Botanical Silhouette Edge Framing |
| `LBF-06` | **93.43** | Overcast Diffused Sky-Dome Softbox | `6200K` @ `68.0°/26.4°` | 2.5D Multi-Plane Depth-Parallax Stage Layering | Camera Lens / Window Glass Raindrop Refraction |
| `LBF-09` | **93.43** | Storm Front Overcast + Grazing Lightning Flash | `8600K` @ `19.0°/-91.0°` | Aerial Perspective & Directional Froxel Depth Veil | Camera Lens / Window Glass Raindrop Refraction |
| `LBF-12` | **93.05** | Tokyo Neon Rain Split-Color Night | `6500K` @ `24.0°/-51.4°` | Depth-Gated Anisotropic Kuwahara / Bilateral Background Calming | Low-Frequency Atmospheric Foreground Mist Wisps |
| `LBF-04` | **92.97** | Golden Hour Low-Sun Rim & God Rays | `3100K` @ `11.0°/137.4°` | Aerial Perspective & Directional Froxel Depth Veil | Audio/Beat-Reactive Soft Volumetric Motes & Depth Fade |
| `LBF-05` | **92.73** | Moonlit Mist & Bioluminescent Caustics | `7200K` @ `36.0°/-111.1°` | Clean Hair-Strand Alpha Matting & Virtual Studio Plate Isolation | Soft Near-Field Bokeh Framing (Petals / Sparks / Rain) |
| `LBF-08` | **92.62** | Sakura Spring Pastel Backlit Dream | `4600K` @ `22.0°/123.8°` | Chromatic & Value Hierarchy Subject Isolation | Soft Near-Field Bokeh Framing (Petals / Sparks / Rain) |
| `LBF-03` | **92.32** | Intimate Candlelit Amber & Deep Indigo Shadow | `2100K` @ `8.0°/10.3°` | Contact-Shadow & Colored Bounce Environmental Grounding | Noisy Foreground Stress-Test -> Safe-Zone + Alpha/Luma Auto-Clamping |