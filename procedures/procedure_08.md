# Harness Procedure 08: GPU-Driven Rendering, Work Graphs, Hi-Z Culling & Performance Engineering Harness

> **Style Tier:** `realtime_webgpu` · **Baseline Fidelity Score:** **`95.65/100`** (`PASSED=True`) · **Layers:** `8` (incl. hot-inserted sublayer)
>
> Modern DX12/Vulkan/Metal/WebGPU GPU-driven architecture using Mesh Shaders, Work Graphs, Two-Phase Hi-Z Occlusion Culling, Bindless descriptors, and Render Graphs at cinema craft density.

## 1. Multi-Layer Architecture Stack (Hot-Swappable & Insertable)

| Order | Layer ID | Stage | Title | Core Techniques | Shader / Engine Hooks |
|---:|---|---|---|---|---|
| 1 | `L01` | `GEOMETRY` | **Nanite/Task/Mesh Shaders, Work Graphs & Cluster Culling** | Task & Mesh Shaders (64v/126t Meshlets), DX12 Work Graphs Tier 1.1 Mesh Nodes, Nanite Adaptive Tessellation & Displacement, Cluster Normal-Cone Backface Culling, Subpixel Triangle Culling | `meshShaderMain, cullMeshletCone` |
| 2 | `L02` | `MICRO_DETAIL` | **Reverse-Z Depth Prepass, STBN Blue Noise & Two-Phase Hi-Z Occlusion** | Reverse-Z Floating-Point Depth [1..0], Two-Phase Hi-Z Occlusion Culling, STBN Blue Noise & Multi-Octave fBm Procedural Amplification, Parallax Occlusion POM Detail Bounds, Masked Software Occlusion Culling MOC | `buildHiZPyramid, testHiZBounds` |
| 3 | `L03` | `MATERIAL` | **Bindless OpenPBR/Substrate Classification & Wave Intrinsics** | Bindless Descriptor Indexing, Tile-Based OpenPBR / Substrate Material Classification, WaveActiveBallot / WavePrefixSum Compaction, Toksvig Specular AA & Subsurface Tile Dispatch, FP16x2 Packed Shading | `WaveActiveBallot, classifyMaterialTile` |
| 4 | `L03B_CUSTOM` | `MATERIAL_SUBLAYER` | **Scope-08 High-Fractal Neural Residual Refinement** *(inserted)* | Scope-08 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend | `evalInsertedSublayer` |
| 5 | `L04` | `LIGHTING` | **Async Compute Clustered Light Culling, VSM & ReSTIR GI** | Clustered 3D Frustum Light Culling, Async Compute Queue Overlap (Lumen / ReSTIR / VSM), Render Graph Automatic Barrier Insertion, Transient Resource Heap Aliasing | `cullClusteredLights` |
| 6 | `L05` | `VOLUMETRICS` | **Content-Adaptive VRS & Async Froxel Volumetric Dispatch** | Variable Rate Shading VRS Tier 2, Async Compute Froxel Volumetric & Hillaire Sky Integration | `computeVRSImage` |
| 7 | `L06` | `MOTION` | **GPU Indirect Instancing, Wind/Cloth Compute & HLOD Streaming** | MultiDrawIndirect / ExecuteIndirect, GPU Compute Wind & XPBD Cloth Dispatch, World Partition HLOD Streaming, Dithered Blue-Noise LOD Transitions | `buildIndirectArgs` |
| 8 | `L07` | `POSTFX` | **PSO Prewarming, ACES 2.0 Frame Pacing & GPU Profiler Telemetry** | Graphics Pipeline Libraries GPL / PSO Prewarming, Flip-Model Swapchain + VRR + ACES 2.0 Output, Reflex 2 / Anti-Lag 2 Latency Queue, GPU Timestamp & Overdraw Heatmap Queries | `emitGPUTimestamp` |

## 2. Executable 8-Step Harness Procedure

### `01_PREFLIGHT` — Workspace, Hardware & Synonym Expansion Preflight
Load Scope 08 (GPU-Driven Rendering, Work Graphs, Hi-Z Culling & Performance Engineering Harness) synonym graph, verify GPU/VRAM/disk budget, lock target color space (Linear/ACEScg), and assert Anti-Slop Negative Guards.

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
Evaluate all 6 fidelity dimensions (must clear overall >=82 and 0 hard rejections). Run surrogate-guided evolutionary mutations to emit Pareto-diverse passing variations measured via GPU occupancy >=65%, quad overshading <1.4x, zero CPU draw-call bottleneck, zero PSO stutter.

### `08_EXPORT_AND_PUBLISH` — Export Multi-Engine Artifacts, Shaders & Verification Receipts
Export GLSL/WGSL/PyTorch code, engine-specific prompts, deterministic seeds, visual contact proofs, and SHA-256 verification receipts.

## 3. Strict Anti-Robotic / Anti-Low-Poly / High-Fractal Quality Gates

- **Dimension Scores:** `{"anti_slop_compliance": 100.0, "fractal_complexity": 96.67, "geometric_density": 98.8, "organic_motion_anti_robotic": 89.5, "material_micro_fidelity": 100.0, "lighting_atmosphere_optics": 100.0, "bg_fg_composition_optics": 80.0}`
- **Hard Rejections:** `[]`
- **Mandatory Negative Constraints:** low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams

## 4. Multi-Engine Ready-to-Use Prompts

### Target: `threejs_webgpu_glsl`
```text
Build a high-craft WebGL2 / WebGPU Three.js TSL scene for: GPU-driven Work Graphs, Mesh Shaders, Two-Phase Hi-Z culling and Bindless Render Graph for UE5/WebGPU. Enforce subdivision_level>=4, fractal_octaves>=8, domain_warp=0.5, pom_steps=48, specular_aa=0.92, tonemapper=ACES 2.0. Active multi-layer stack: Task & Mesh Shaders (64v/126t Meshlets), DX12 Work Graphs Tier 1.1 Mesh Nodes, Nanite Adaptive Tessellation & Displacement, Cluster Normal-Cone Backface Culling, Subpixel Triangle Culling, Reverse-Z Floating-Point Depth [1..0], Two-Phase Hi-Z Occlusion Culling, STBN Blue Noise & Multi-Octave fBm Procedural Amplification, Parallax Occlusion POM Detail Bounds, Masked Software Occlusion Culling MOC, Bindless Descriptor Indexing, Tile-Based OpenPBR / Substrate Material Classification, WaveActiveBallot / WavePrefixSum Compaction, Toksvig Specular AA & Subsurface Tile Dispatch, FP16x2 Packed Shading, Scope-08 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Clustered 3D Frustum Light Culling, Async Compute Queue Overlap (Lumen / ReSTIR / VSM), Render Graph Automatic Barrier Insertion, Transient Resource Heap Aliasing, Variable Rate Shading VRS Tier 2, Async Compute Froxel Volumetric & Hillaire Sky Integration, MultiDrawIndirect / ExecuteIndirect, GPU Compute Wind & XPBD Cloth Dispatch, World Partition HLOD Streaming, Dithered Blue-Noise LOD Transitions. STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `unreal_engine_5`
```text
UE5.5+ Hyper-Real scene architecture for: GPU-driven Work Graphs, Mesh Shaders, Two-Phase Hi-Z culling and Bindless Render Graph for UE5/WebGPU. Use Nanite Displacement/Tessellation, Quixel Megascans Photogrammetry, UE5 Substrate multi-slab BSDF, Lumen Hardware RT GI (3 bounces), MegaLights Stochastic Direct Lighting, Virtual Shadow Maps, Froxel Volumetric Fog (48 samples), TSR, and ACES 2.0. Key techniques: Task & Mesh Shaders (64v/126t Meshlets), DX12 Work Graphs Tier 1.1 Mesh Nodes, Nanite Adaptive Tessellation & Displacement, Cluster Normal-Cone Backface Culling, Subpixel Triangle Culling, Reverse-Z Floating-Point Depth [1..0], Two-Phase Hi-Z Occlusion Culling, STBN Blue Noise & Multi-Octave fBm Procedural Amplification, Parallax Occlusion POM Detail Bounds, Masked Software Occlusion Culling MOC, Bindless Descriptor Indexing, Tile-Based OpenPBR / Substrate Material Classification, WaveActiveBallot / WavePrefixSum Compaction, Toksvig Specular AA & Subsurface Tile Dispatch, FP16x2 Packed Shading, Scope-08 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Clustered 3D Frustum Light Culling, Async Compute Queue Overlap (Lumen / ReSTIR / VSM), Render Graph Automatic Barrier Insertion, Transient Resource Heap Aliasing, Variable Rate Shading VRS Tier 2, Async Compute Froxel Volumetric & Hillaire Sky Integration, MultiDrawIndirect / ExecuteIndirect, GPU Compute Wind & XPBD Cloth Dispatch, World Partition HLOD Streaming, Dithered Blue-Noise LOD Transitions. Reject: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `real_video_camera_live_action`
```text
Real-Video Live-Action 35mm Cinema Footage of: GPU-driven Work Graphs, Mesh Shaders, Two-Phase Hi-Z culling and Bindless Render Graph for UE5/WebGPU. Shot on ARRI Alexa 35 (LogC4) / Sony Venice 2 with 35mm anamorphic prime at f/1.8, natural 180-degree shutter motion blur, authentic optical depth-of-field background separation, subtle handheld camera breathing, natural imperfect real-world micro-roughness and weathering, subtle red-fringe film halation, organic scanned 35mm film grain, focal safe-zone protected foreground atmosphere, and ACES 2.0 film print color science. Active visual cues: Task & Mesh Shaders (64v/126t Meshlets), DX12 Work Graphs Tier 1.1 Mesh Nodes, Nanite Adaptive Tessellation & Displacement, Cluster Normal-Cone Backface Culling, Subpixel Triangle Culling, Reverse-Z Floating-Point Depth [1..0], Two-Phase Hi-Z Occlusion Culling, STBN Blue Noise & Multi-Octave fBm Procedural Amplification, Parallax Occlusion POM Detail Bounds, Masked Software Occlusion Culling MOC, Bindless Descriptor Indexing, Tile-Based OpenPBR / Substrate Material Classification, WaveActiveBallot / WavePrefixSum Compaction, Toksvig Specular AA & Subsurface Tile Dispatch, FP16x2 Packed Shading, Scope-08 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Clustered 3D Frustum Light Culling, Async Compute Queue Overlap (Lumen / ReSTIR / VSM), Render Graph Automatic Barrier Insertion, Transient Resource Heap Aliasing, Variable Rate Shading VRS Tier 2, Async Compute Froxel Volumetric & Hillaire Sky Integration, MultiDrawIndirect / ExecuteIndirect, GPU Compute Wind & XPBD Cloth Dispatch, World Partition HLOD Streaming, Dithered Blue-Noise LOD Transitions. STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `blender_cycles_eevee`
```text
Blender 4.x high-craft lookdev & Geometry Nodes setup for: GPU-driven Work Graphs, Mesh Shaders, Two-Phase Hi-Z culling and Bindless Render Graph for UE5/WebGPU. Use OpenSubdiv Catmull-Clark >= 4, OpenPBR / Principled BSDF v2 with 6 layered sub-nodes (SSS=0.35, anisotropic specular/sheen, micro-normal detail freq=20.0), Hair Curves / Cloth XPBD physics, and ACES 2.0 color management. Techniques: Task & Mesh Shaders (64v/126t Meshlets), DX12 Work Graphs Tier 1.1 Mesh Nodes, Nanite Adaptive Tessellation & Displacement, Cluster Normal-Cone Backface Culling, Subpixel Triangle Culling, Reverse-Z Floating-Point Depth [1..0], Two-Phase Hi-Z Occlusion Culling, STBN Blue Noise & Multi-Octave fBm Procedural Amplification, Parallax Occlusion POM Detail Bounds, Masked Software Occlusion Culling MOC, Bindless Descriptor Indexing, Tile-Based OpenPBR / Substrate Material Classification, WaveActiveBallot / WavePrefixSum Compaction, Toksvig Specular AA & Subsurface Tile Dispatch, FP16x2 Packed Shading, Scope-08 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Clustered 3D Frustum Light Culling, Async Compute Queue Overlap (Lumen / ReSTIR / VSM), Render Graph Automatic Barrier Insertion, Transient Resource Heap Aliasing, Variable Rate Shading VRS Tier 2, Async Compute Froxel Volumetric & Hillaire Sky Integration, MultiDrawIndirect / ExecuteIndirect, GPU Compute Wind & XPBD Cloth Dispatch, World Partition HLOD Streaming, Dithered Blue-Noise LOD Transitions. Avoid: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `vtuber_vrm_live2d`
```text
Broadcast-grade expressive VTuber / anime digital-human setup for: GPU-driven Work Graphs, Mesh Shaders, Two-Phase Hi-Z culling and Bindless Render Graph for UE5/WebGPU. Use VRM 1.0 + LilToon/MToon 1.0 PBR-NPR hybrid (or high-density Live2D Cubism ArtMesh + Warp Deformers), SDF Face Shadow Map + Proxy Ellipsoid Face Normals (zero harsh polygon nose shadows), Cornea-dome parallax iris caustics + tear meniscus + micro-saccades + asymmetric blinks, Kajiya-Kay anisotropic angel-ring strand hair with >= 2 SpringBone/XPBD physics chains, ARKit 52 + VBridger (0 blendshapes), One-Euro filter smoothing, three-point studio rim lighting, and Syphon/Spout2 alpha output. Additional layers: Graphics Pipeline Libraries GPL / PSO Prewarming, Flip-Model Swapchain + VRR + ACES 2.0 Output, Reflex 2 / Anti-Lag 2 Latency Queue, GPU Timestamp & Overdraw Heatmap Queries, Two-Phase Hi-Z Occlusion Culling & Reverse-Z, Bindless Descriptor Indexing & Wave Intrinsics, Tile-Based Material Classification, Variable Rate Shading (VRS Tier 2), Render Graph Automatic Barrier & Heap Aliasing, PSO Prewarming / Graphics Pipeline Libraries, Work Graph Mesh Nodes (Tier 1.1), Bindless Material Classification, KTX2 UASTC / BC7 RDO Compression, Karis Firefly Suppression, Khronos PBR Neutral Tonemapping, Mesh Shaders & Two-Phase Hi-Z Culling, Octahedral Precision Normal Packing, Parallax Occlusion Mapping POM, STBN Spatiotemporal Blue Noise, WebGPU Compute & Three.js TSL, Task / Amplification Shader (AS / TS), DirectX 12 Work Graphs, Compute Material Classification (Tile-Based Material Dispatch), Indirect Mesh-Shader Dispatch (DispatchMeshIndirect). STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `comfyui_controlnet_diffusion`
```text
POSITIVE: masterpiece high-craft cinematic rendering of GPU-driven Work Graphs, Mesh Shaders, Two-Phase Hi-Z culling and Bindless Render Graph for UE5/WebGPU, Task & Mesh Shaders (64v/126t Meshlets), DX12 Work Graphs Tier 1.1 Mesh Nodes, Nanite Adaptive Tessellation & Displacement, Cluster Normal-Cone Backface Culling, Subpixel Triangle Culling, Reverse-Z Floating-Point Depth [1..0], Two-Phase Hi-Z Occlusion Culling, STBN Blue Noise & Multi-Octave fBm Procedural Amplification, Parallax Occlusion POM Detail Bounds, Masked Software Occlusion Culling MOC, Bindless Descriptor Indexing, Tile-Based OpenPBR / Substrate Material Classification, WaveActiveBallot / WavePrefixSum Compaction, Toksvig Specular AA & Subsurface Tile Dispatch, FP16x2 Packed Shading, Scope-08 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, Clustered 3D Frustum Light Culling, Async Compute Queue Overlap (Lumen / ReSTIR / VSM), Render Graph Automatic Barrier Insertion, Transient Resource Heap Aliasing, Variable Rate Shading VRS Tier 2, Async Compute Froxel Volumetric & Hillaire Sky Integration, MultiDrawIndirect / ExecuteIndirect, GPU Compute Wind & XPBD Cloth Dispatch, World Partition HLOD Streaming, Dithered Blue-Noise LOD Transitions, intricate multi-octave organic micro-detail, G2 continuous curved silhouettes, natural secondary motion, physically plausible lighting and ACES 2.0 filmic color science. [PIPELINE: DepthPro2 + Marigold Normal ControlNet + Depth-Anchored Temporal Continuity + StableMaterials PBR pass] | NEGATIVE: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams
```

### Target: `agent_code_harness_spec`
```json
{
  "objective": "GPU-driven Work Graphs, Mesh Shaders, Two-Phase Hi-Z culling and Bindless Render Graph for UE5/WebGPU",
  "harness_id": "HARNESS_08_realtime_webgpu",
  "scope_id": "08",
  "style_tier": "realtime_webgpu",
  "mandatory_fidelity_floors": {
    "min_overall_score": 82.0,
    "min_fractal_octaves": 8,
    "min_subdivision_level": 4,
    "zero_hard_rejections": true
  },
  "layers": [
    "L01:Nanite/Task/Mesh Shaders, Work Graphs & Cluster Culling",
    "L02:Reverse-Z Depth Prepass, STBN Blue Noise & Two-Phase Hi-Z Occlusion",
    "L03:Bindless OpenPBR/Substrate Classification & Wave Intrinsics",
    "L03B_CUSTOM:Scope-08 High-Fractal Neural Residual Refinement",
    "L04:Async Compute Clustered Light Culling, VSM & ReSTIR GI",
    "L05:Content-Adaptive VRS & Async Froxel Volumetric Dispatch",
    "L06:GPU Indirect Instancing, Wind/Cloth Compute & HLOD Streaming",
    "L07:PSO Prewarming, ACES 2.0 Frame Pacing & GPU Profiler Telemetry"
  ],
  "top_techniques": [
    "Task & Mesh Shaders (64v/126t Meshlets)",
    "DX12 Work Graphs Tier 1.1 Mesh Nodes",
    "Nanite Adaptive Tessellation & Displacement",
    "Cluster Normal-Cone Backface Culling",
    "Subpixel Triangle Culling",
    "Reverse-Z Floating-Point Depth [1..0]",
    "Two-Phase Hi-Z Occlusion Culling",
    "STBN Blue Noise & Multi-Octave fBm Procedural Amplification",
    "Parallax Occlusion POM Detail Bounds",
    "Masked Software Occlusion Culling MOC",
    "Bindless Descriptor Indexing",
    "Tile-Based OpenPBR / Substrate Material Classification",
    "WaveActiveBallot / WavePrefixSum Compaction",
    "Toksvig Specular AA & Subsurface Tile Dispatch",
    "FP16x2 Packed Shading",
    "Scope-08 High-Fractal Neural Residual Refinement",
    "SIREN Residual Micro-Adapter",
    "Weight-Space Style Blend",
    "Clustered 3D Frustum Light Culling",
    "Async Compute Queue Overlap (Lumen / ReSTIR / VSM)",
    "Render Graph Automatic Barrier Insertion",
    "Transient Resource Heap Aliasing",
    "Variable Rate Shading VRS Tier 2",
    "Async Compute Froxel Volumetric & Hillaire Sky Integration",
    "MultiDrawIndirect / ExecuteIndirect",
    "GPU Compute Wind & XPBD Cloth Dispatch",
    "World Partition HLOD Streaming",
    "Dithered Blue-Noise LOD Transitions",
    "Graphics Pipeline Libraries GPL / PSO Prewarming",
    "Flip-Model Swapchain + VRR + ACES 2.0 Output",
    "Reflex 2 / Anti-Lag 2 Latency Queue",
    "GPU Timestamp & Overdraw Heatmap Queries"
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

- **Surrogate MLP Params:** `1238` · **Evaluations:** `70` · **Pass Rate:** `100.0%` · **Distinct Weight Lenses:** `living_organic_motion_priority, moody_volumetric_atmosphere, real_video_alexa35_optics, realtime_60fps_clean_stability, ue5_nanite_microsculpt`

| Variation ID | Weight Lens | Profile | Grade | Score (Nov+) | Octaves | Subdiv | POM | Tonemapper |
|---|---|---|---|---:|---:|---:|---:|---|
| `VAR-08-01` | `moody_volumetric_atmosphere` | `creative_explorer_flexible` | `PLATINUM_CRAFT` | **99.25** (+5.58) | 5 | 5 | 28 | `GT7 Perceptual` |
| `VAR-08-02` | `ue5_nanite_microsculpt` | `unreal_engine_hyperreal` | `PLATINUM_CRAFT` | **97.48** (+2.13) | 10 | 4 | 48 | `ARRI LogC4 Film` |
| `VAR-08-03` | `real_video_alexa35_optics` | `real_video_cinema` | `PLATINUM_CRAFT` | **92.71** (+2.37) | 5 | 4 | 42 | `ACES 2.0` |
| `VAR-08-04` | `realtime_60fps_clean_stability` | `realtime_webgpu_interactive` | `PLATINUM_CRAFT` | **93.79** (+1.37) | 7 | 4 | 28 | `ACES 2.0` |
| `VAR-08-05` | `living_organic_motion_priority` | `hyperreal_digital_human` | `PLATINUM_CRAFT` | **93.09** (+2.36) | 5 | 4 | 96 | `GT7 Perceptual` |

## 6. Dynamic Lighting Rig × Noisy Background Control × Noisy Foreground Control Variations

| Var ID | Score | Lighting Rig | Key Kelvin / Angle | Background Noise Control | Foreground Noise & Framing Control |
|---|---:|---|---|---|---|
| `LBF-06` | **98.44** | Rembrandt Chiaroscuro Raking Sculpt | `3800K` @ `42.0°/47.1°` | 2.5D Multi-Plane Depth-Parallax Stage Layering | Camera Lens / Window Glass Raindrop Refraction |
| `LBF-09` | **98.44** | Studio Beauty Three-Point Portrait | `5200K` @ `32.0°/42.2°` | Aerial Perspective & Directional Froxel Depth Veil | Camera Lens / Window Glass Raindrop Refraction |
| `LBF-10` | **97.98** | Tokyo Neon Rain Split-Color Night | `6500K` @ `24.0°/-43.3°` | Clean Hair-Strand Alpha Matting & Virtual Studio Plate Isolation | Architectural / Botanical Silhouette Edge Framing |
| `LBF-07` | **97.81** | Sakura Spring Pastel Backlit Dream | `4600K` @ `22.0°/152.8°` | Depth-Gated Anisotropic Kuwahara / Bilateral Background Calming | Architectural / Botanical Silhouette Edge Framing |
| `LBF-04` | **97.75** | Moonlit Mist & Bioluminescent Caustics | `7200K` @ `36.0°/-132.7°` | Aerial Perspective & Directional Froxel Depth Veil | Audio/Beat-Reactive Soft Volumetric Motes & Depth Fade |
| `LBF-03` | **97.44** | Golden Hour Low-Sun Rim & God Rays | `3100K` @ `11.0°/159.1°` | Contact-Shadow & Colored Bounce Environmental Grounding | Noisy Foreground Stress-Test -> Safe-Zone + Alpha/Luma Auto-Clamping |
| `LBF-12` | **97.28** | Cyber Prism Thin-Film Spectral Studio | `5800K` @ `28.0°/60.0°` | Depth-Gated Anisotropic Kuwahara / Bilateral Background Calming | Low-Frequency Atmospheric Foreground Mist Wisps |
| `LBF-05` | **97.06** | Overcast Diffused Sky-Dome Softbox | `6200K` @ `68.0°/1.0°` | Clean Hair-Strand Alpha Matting & Virtual Studio Plate Isolation | Soft Near-Field Bokeh Framing (Petals / Sparks / Rain) |
| `LBF-11` | **96.94** | Intimate Candlelit Amber & Deep Indigo Shadow | `2100K` @ `8.0°/31.5°` | 2.5D Multi-Plane Depth-Parallax Stage Layering | Clean Unobstructed Hero Optics |
| `LBF-01` | **96.9** | Intimate Candlelit Amber & Deep Indigo Shadow | `2100K` @ `8.0°/18.4°` | Physical Shallow-DoF Optical Bokeh Separation | Clean Unobstructed Hero Optics |
| `LBF-02` | **96.75** | Cyber Prism Thin-Film Spectral Studio | `5800K` @ `28.0°/67.8°` | Noisy Background Stress-Test -> Karis + STBN + Bilateral De-Clutter | Low-Frequency Atmospheric Foreground Mist Wisps |
| `LBF-08` | **96.73** | Storm Front Overcast + Grazing Lightning Flash | `8600K` @ `19.0°/-84.8°` | Chromatic & Value Hierarchy Subject Isolation | Soft Near-Field Bokeh Framing (Petals / Sparks / Rain) |