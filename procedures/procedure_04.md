# Harness Procedure 04: Zero-Artifact Real-Time GPU Compression, Neural Texture & Streaming Harness

> **Style Tier:** `realtime_webgpu` · **Baseline Fidelity Score:** **`94.63/100`** (`PASSED=True`) · **Layers:** `8` (incl. hot-inserted sublayer)
>
> Rate-distortion optimal BC7/ASTC/RTXNTC texture encoding, Octahedral normal packing, meshoptimizer/Draco cluster codecs, and DirectStorage GPU decompression validated on high-frequency organic assets.

## 1. Multi-Layer Architecture Stack (Hot-Swappable & Insertable)

| Order | Layer ID | Stage | Title | Core Techniques | Shader / Engine Hooks |
|---:|---|---|---|---|---|
| 1 | `L01` | `GEOMETRY` | **Quantized Nanite/Meshlet & Cache-Optimal Geometry Streams** | Nanite Cluster Bitstream Delta Coding, meshoptimizer Vertex/Index Codecs, KHR_mesh_quantization, EXT_meshopt_compression, Tessellation Displacement Bounds, Post-Transform Forsyth Vertex Cache | `meshopt_encodeVertexBuffer` |
| 2 | `L02` | `MICRO_DETAIL` | **Precision Normal, fBm Micro-Detail & POM Height Packing** | BC5 ATI2 Normal XY, Precise Signed Octahedral Normal Encoding, Multi-Octave fBm & Blue Noise Dithered Quantization, POM Heightfield 16-Bit Packing, Morton Z-Order Swizzling | `octEncodePrecise, reconstructNormalZ` |
| 3 | `L03` | `MATERIAL` | **RDO Block, Universal KTX2 & OpenPBR Neural Texture Compression** | BC7 Modes 0-7 RDO, ASTC 4x4/6x6 HDR & 3D, Basis Universal UASTC + KTX2 Zstd, NVIDIA RTX Neural Texture Compression RTXNTC, OpenPBR Subsurface/Roughness Channel Packing, Toksvig Specular AA Mip Preservation | `ntcDecodeCoopVec, transcodeUASTC` |
| 4 | `L03B_CUSTOM` | `MATERIAL_SUBLAYER` | **Scope-04 High-Fractal Neural Residual Refinement** *(inserted)* | Scope-04 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend | `evalInsertedSublayer` |
| 5 | `L04` | `LIGHTING` | **Compressed HDR IBL, SH Lightmaps & Lumen/RT Quantized BVH** | BC6H Unsigned HDR IBL Env Maps, R9G9B9E5 Shared-Exponent Irradiance, SH L2 CoCg Lightmap Packing, 8-Bit Quantized BVH8 BLAS, ReSTIR / Lumen Surface Cache Compression | `unpackRGB9E5` |
| 6 | `L05` | `VOLUMETRICS` | **Sparse NanoVDB & FP16 Froxel Volumetric Compression** | NanoVDB Compressed Sparse Volumes, R11G11B10F Froxel Volumetric Packing, Hillaire Aerial Perspective LUT Compression | `nanovdbSample` |
| 7 | `L06` | `MOTION` | **ACL Secondary-Motion Animation & VAT Half-Float Streams** | Animation Compression Library ACL, Quaternion Smallest-Three Packing, Half-Float Cloth/Fluid VAT Compression, SpringBone Secondary Motion Preservation | `aclDecompressPose` |
| 8 | `L07` | `POSTFX` | **Bandwidth Compression, ACES/PBR Neutral & FLIP Error Auditing** | AMD DCC / ARM AFBC Lossless Framebuffer Compression, DirectStorage GDeflate Streaming, Khronos PBR Neutral / ACES 2.0 Master Validation, NVIDIA FLIP / SSIM Quality Audit | `computeFLIP` |

## 2. Executable 8-Step Harness Procedure

### `01_PREFLIGHT` — Workspace, Hardware & Synonym Expansion Preflight
Load Scope 04 (Zero-Artifact Real-Time GPU Compression, Neural Texture & Streaming Harness) synonym graph, verify GPU/VRAM/disk budget, lock target color space (Linear/ACEScg), and assert Anti-Slop Negative Guards.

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
Evaluate all 6 fidelity dimensions (must clear overall >=82 and 0 hard rejections). Run surrogate-guided evolutionary mutations to emit Pareto-diverse passing variations measured via PSNR >= 42 dB / FLIP <= 0.04 vs uncompressed master, VRAM & disk bytes-per-texel budget.

### `08_EXPORT_AND_PUBLISH` — Export Multi-Engine Artifacts, Shaders & Verification Receipts
Export GLSL/WGSL/PyTorch code, engine-specific prompts, deterministic seeds, visual contact proofs, and SHA-256 verification receipts.

## 3. Strict Anti-Robotic / Anti-Low-Poly / High-Fractal Quality Gates

- **Dimension Scores:** `{"anti_slop_compliance": 100.0, "fractal_complexity": 96.67, "geometric_density": 98.8, "organic_motion_anti_robotic": 93.0, "material_micro_fidelity": 100.0, "lighting_atmosphere_optics": 100.0, "bg_fg_composition_optics": 68.0}`
- **Hard Rejections:** `[]`
- **Mandatory Negative Constraints:** low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams

## 4. Multi-Engine Ready-to-Use Prompts

### Target: `threejs_webgpu_glsl`
```text
Build a high-craft WebGL2 / WebGPU Three.js TSL scene for: Zero-artifact BC7, ASTC, RTXNTC neural texture compression and UE5 Nanite meshlet streaming pipeline. Enforce subdivision_level>=4, fractal_octaves>=8, domain_warp=0.5, pom_steps=48, specular_aa=0.92, tonemapper=Khronos PBR Neutral. Active multi-layer stack: Nanite Cluster Bitstream Delta Coding, meshoptimizer Vertex/Index Codecs, KHR_mesh_quantization, EXT_meshopt_compression, Tessellation Displacement Bounds, Post-Transform Forsyth Vertex Cache, BC5 ATI2 Normal XY, Precise Signed Octahedral Normal Encoding, Multi-Octave fBm & Blue Noise Dithered Quantization, POM Heightfield 16-Bit Packing, Morton Z-Order Swizzling, BC7 Modes 0-7 RDO, ASTC 4x4/6x6 HDR & 3D, Basis Universal UASTC + KTX2 Zstd, NVIDIA RTX Neural Texture Compression RTXNTC, OpenPBR Subsurface/Roughness Channel Packing, Toksvig Specular AA Mip Preservation, Scope-04 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, BC6H Unsigned HDR IBL Env Maps, R9G9B9E5 Shared-Exponent Irradiance, SH L2 CoCg Lightmap Packing, 8-Bit Quantized BVH8 BLAS, ReSTIR / Lumen Surface Cache Compression, NanoVDB Compressed Sparse Volumes, R11G11B10F Froxel Volumetric Packing, Hillaire Aerial Perspective LUT Compression. STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `unreal_engine_5`
```text
UE5.5+ Hyper-Real scene architecture for: Zero-artifact BC7, ASTC, RTXNTC neural texture compression and UE5 Nanite meshlet streaming pipeline. Use Nanite Displacement/Tessellation, Quixel Megascans Photogrammetry, UE5 Substrate multi-slab BSDF, Lumen Hardware RT GI (3 bounces), MegaLights Stochastic Direct Lighting, Virtual Shadow Maps, Froxel Volumetric Fog (48 samples), TSR, and Khronos PBR Neutral. Key techniques: Nanite Cluster Bitstream Delta Coding, meshoptimizer Vertex/Index Codecs, KHR_mesh_quantization, EXT_meshopt_compression, Tessellation Displacement Bounds, Post-Transform Forsyth Vertex Cache, BC5 ATI2 Normal XY, Precise Signed Octahedral Normal Encoding, Multi-Octave fBm & Blue Noise Dithered Quantization, POM Heightfield 16-Bit Packing, Morton Z-Order Swizzling, BC7 Modes 0-7 RDO, ASTC 4x4/6x6 HDR & 3D, Basis Universal UASTC + KTX2 Zstd, NVIDIA RTX Neural Texture Compression RTXNTC, OpenPBR Subsurface/Roughness Channel Packing, Toksvig Specular AA Mip Preservation, Scope-04 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, BC6H Unsigned HDR IBL Env Maps, R9G9B9E5 Shared-Exponent Irradiance, SH L2 CoCg Lightmap Packing, 8-Bit Quantized BVH8 BLAS, ReSTIR / Lumen Surface Cache Compression, NanoVDB Compressed Sparse Volumes, R11G11B10F Froxel Volumetric Packing, Hillaire Aerial Perspective LUT Compression. Reject: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `real_video_camera_live_action`
```text
Real-Video Live-Action 35mm Cinema Footage of: Zero-artifact BC7, ASTC, RTXNTC neural texture compression and UE5 Nanite meshlet streaming pipeline. Shot on ARRI Alexa 35 (LogC4) / Sony Venice 2 with 35mm anamorphic prime at f/1.8, natural 180-degree shutter motion blur, authentic optical depth-of-field background separation, subtle handheld camera breathing, natural imperfect real-world micro-roughness and weathering, subtle red-fringe film halation, organic scanned 35mm film grain, focal safe-zone protected foreground atmosphere, and Khronos PBR Neutral film print color science. Active visual cues: Nanite Cluster Bitstream Delta Coding, meshoptimizer Vertex/Index Codecs, KHR_mesh_quantization, EXT_meshopt_compression, Tessellation Displacement Bounds, Post-Transform Forsyth Vertex Cache, BC5 ATI2 Normal XY, Precise Signed Octahedral Normal Encoding, Multi-Octave fBm & Blue Noise Dithered Quantization, POM Heightfield 16-Bit Packing, Morton Z-Order Swizzling, BC7 Modes 0-7 RDO, ASTC 4x4/6x6 HDR & 3D, Basis Universal UASTC + KTX2 Zstd, NVIDIA RTX Neural Texture Compression RTXNTC, OpenPBR Subsurface/Roughness Channel Packing, Toksvig Specular AA Mip Preservation, Scope-04 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, BC6H Unsigned HDR IBL Env Maps, R9G9B9E5 Shared-Exponent Irradiance, SH L2 CoCg Lightmap Packing, 8-Bit Quantized BVH8 BLAS, ReSTIR / Lumen Surface Cache Compression, NanoVDB Compressed Sparse Volumes, R11G11B10F Froxel Volumetric Packing, Hillaire Aerial Perspective LUT Compression. STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `blender_cycles_eevee`
```text
Blender 4.x high-craft lookdev & Geometry Nodes setup for: Zero-artifact BC7, ASTC, RTXNTC neural texture compression and UE5 Nanite meshlet streaming pipeline. Use OpenSubdiv Catmull-Clark >= 4, OpenPBR / Principled BSDF v2 with 6 layered sub-nodes (SSS=0.35, anisotropic specular/sheen, micro-normal detail freq=20.0), Hair Curves / Cloth XPBD physics, and Khronos PBR Neutral color management. Techniques: Nanite Cluster Bitstream Delta Coding, meshoptimizer Vertex/Index Codecs, KHR_mesh_quantization, EXT_meshopt_compression, Tessellation Displacement Bounds, Post-Transform Forsyth Vertex Cache, BC5 ATI2 Normal XY, Precise Signed Octahedral Normal Encoding, Multi-Octave fBm & Blue Noise Dithered Quantization, POM Heightfield 16-Bit Packing, Morton Z-Order Swizzling, BC7 Modes 0-7 RDO, ASTC 4x4/6x6 HDR & 3D, Basis Universal UASTC + KTX2 Zstd, NVIDIA RTX Neural Texture Compression RTXNTC, OpenPBR Subsurface/Roughness Channel Packing, Toksvig Specular AA Mip Preservation, Scope-04 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, BC6H Unsigned HDR IBL Env Maps, R9G9B9E5 Shared-Exponent Irradiance, SH L2 CoCg Lightmap Packing, 8-Bit Quantized BVH8 BLAS, ReSTIR / Lumen Surface Cache Compression, NanoVDB Compressed Sparse Volumes, R11G11B10F Froxel Volumetric Packing, Hillaire Aerial Perspective LUT Compression. Avoid: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `vtuber_vrm_live2d`
```text
Broadcast-grade expressive VTuber / anime digital-human setup for: Zero-artifact BC7, ASTC, RTXNTC neural texture compression and UE5 Nanite meshlet streaming pipeline. Use VRM 1.0 + LilToon/MToon 1.0 PBR-NPR hybrid (or high-density Live2D Cubism ArtMesh + Warp Deformers), SDF Face Shadow Map + Proxy Ellipsoid Face Normals (zero harsh polygon nose shadows), Cornea-dome parallax iris caustics + tear meniscus + micro-saccades + asymmetric blinks, Kajiya-Kay anisotropic angel-ring strand hair with >= 2 SpringBone/XPBD physics chains, ARKit 52 + VBridger (0 blendshapes), One-Euro filter smoothing, three-point studio rim lighting, and Syphon/Spout2 alpha output. Additional layers: Animation Compression Library ACL, Quaternion Smallest-Three Packing, Half-Float Cloth/Fluid VAT Compression, SpringBone Secondary Motion Preservation, AMD DCC / ARM AFBC Lossless Framebuffer Compression, DirectStorage GDeflate Streaming, Khronos PBR Neutral / ACES 2.0 Master Validation, NVIDIA FLIP / SSIM Quality Audit, BC7 Modes 0-7 RDO & ASTC HDR, NVIDIA RTX Neural Texture Compression (RTXNTC), meshoptimizer Quantized Meshlet Codecs, DirectStorage GDeflate GPU Decompression, Animation Compression Library (ACL), Rate-Distortion Optimization (RDO) for GPU Textures, Bindless Material Classification, KTX2 UASTC / BC7 RDO Compression, Karis Firefly Suppression, Khronos PBR Neutral Tonemapping, Mesh Shaders & Two-Phase Hi-Z Culling, Octahedral Precision Normal Packing, Parallax Occlusion Mapping POM, STBN Spatiotemporal Blue Noise, WebGPU Compute & Three.js TSL, UASTC HDR (4×4 and 6×6 Intermediate HDR). STRICTLY AVOID: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams.
```

### Target: `comfyui_controlnet_diffusion`
```text
POSITIVE: masterpiece high-craft cinematic rendering of Zero-artifact BC7, ASTC, RTXNTC neural texture compression and UE5 Nanite meshlet streaming pipeline, Nanite Cluster Bitstream Delta Coding, meshoptimizer Vertex/Index Codecs, KHR_mesh_quantization, EXT_meshopt_compression, Tessellation Displacement Bounds, Post-Transform Forsyth Vertex Cache, BC5 ATI2 Normal XY, Precise Signed Octahedral Normal Encoding, Multi-Octave fBm & Blue Noise Dithered Quantization, POM Heightfield 16-Bit Packing, Morton Z-Order Swizzling, BC7 Modes 0-7 RDO, ASTC 4x4/6x6 HDR & 3D, Basis Universal UASTC + KTX2 Zstd, NVIDIA RTX Neural Texture Compression RTXNTC, OpenPBR Subsurface/Roughness Channel Packing, Toksvig Specular AA Mip Preservation, Scope-04 High-Fractal Neural Residual Refinement, SIREN Residual Micro-Adapter, Weight-Space Style Blend, BC6H Unsigned HDR IBL Env Maps, R9G9B9E5 Shared-Exponent Irradiance, SH L2 CoCg Lightmap Packing, 8-Bit Quantized BVH8 BLAS, ReSTIR / Lumen Surface Cache Compression, NanoVDB Compressed Sparse Volumes, R11G11B10F Froxel Volumetric Packing, Hillaire Aerial Perspective LUT Compression, intricate multi-octave organic micro-detail, G2 continuous curved silhouettes, natural secondary motion, physically plausible lighting and Khronos PBR Neutral filmic color science. [PIPELINE: DepthPro2 + Marigold Normal ControlNet + Depth-Anchored Temporal Continuity + StableMaterials PBR pass] | NEGATIVE: low-poly, faceted blocky geometry, primitive cubes or spheres, robotic stiff pose, stiff linear joint keyframes, flat shaded plastic surfaces, single-octave smooth noise, low-fractal blobby terrain, uncanny dead stare, uniform roughness without micro-detail, harsh aliased edges, unblended UV seams
```

### Target: `agent_code_harness_spec`
```json
{
  "objective": "Zero-artifact BC7, ASTC, RTXNTC neural texture compression and UE5 Nanite meshlet streaming pipeline",
  "harness_id": "HARNESS_04_realtime_webgpu",
  "scope_id": "04",
  "style_tier": "realtime_webgpu",
  "mandatory_fidelity_floors": {
    "min_overall_score": 82.0,
    "min_fractal_octaves": 8,
    "min_subdivision_level": 4,
    "zero_hard_rejections": true
  },
  "layers": [
    "L01:Quantized Nanite/Meshlet & Cache-Optimal Geometry Streams",
    "L02:Precision Normal, fBm Micro-Detail & POM Height Packing",
    "L03:RDO Block, Universal KTX2 & OpenPBR Neural Texture Compression",
    "L03B_CUSTOM:Scope-04 High-Fractal Neural Residual Refinement",
    "L04:Compressed HDR IBL, SH Lightmaps & Lumen/RT Quantized BVH",
    "L05:Sparse NanoVDB & FP16 Froxel Volumetric Compression",
    "L06:ACL Secondary-Motion Animation & VAT Half-Float Streams",
    "L07:Bandwidth Compression, ACES/PBR Neutral & FLIP Error Auditing"
  ],
  "top_techniques": [
    "Nanite Cluster Bitstream Delta Coding",
    "meshoptimizer Vertex/Index Codecs",
    "KHR_mesh_quantization",
    "EXT_meshopt_compression",
    "Tessellation Displacement Bounds",
    "Post-Transform Forsyth Vertex Cache",
    "BC5 ATI2 Normal XY",
    "Precise Signed Octahedral Normal Encoding",
    "Multi-Octave fBm & Blue Noise Dithered Quantization",
    "POM Heightfield 16-Bit Packing",
    "Morton Z-Order Swizzling",
    "BC7 Modes 0-7 RDO",
    "ASTC 4x4/6x6 HDR & 3D",
    "Basis Universal UASTC + KTX2 Zstd",
    "NVIDIA RTX Neural Texture Compression RTXNTC",
    "OpenPBR Subsurface/Roughness Channel Packing",
    "Toksvig Specular AA Mip Preservation",
    "Scope-04 High-Fractal Neural Residual Refinement",
    "SIREN Residual Micro-Adapter",
    "Weight-Space Style Blend",
    "BC6H Unsigned HDR IBL Env Maps",
    "R9G9B9E5 Shared-Exponent Irradiance",
    "SH L2 CoCg Lightmap Packing",
    "8-Bit Quantized BVH8 BLAS",
    "ReSTIR / Lumen Surface Cache Compression",
    "NanoVDB Compressed Sparse Volumes",
    "R11G11B10F Froxel Volumetric Packing",
    "Hillaire Aerial Perspective LUT Compression",
    "Animation Compression Library ACL",
    "Quaternion Smallest-Three Packing",
    "Half-Float Cloth/Fluid VAT Compression",
    "SpringBone Secondary Motion Preservation"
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

- **Surrogate MLP Params:** `1238` · **Evaluations:** `70` · **Pass Rate:** `100.0%` · **Distinct Weight Lenses:** `hyperreal_material_wet_glints, living_organic_motion_priority, moody_volumetric_atmosphere, real_video_alexa35_optics, ue5_nanite_microsculpt`

| Variation ID | Weight Lens | Profile | Grade | Score (Nov+) | Octaves | Subdiv | POM | Tonemapper |
|---|---|---|---|---:|---:|---:|---:|---|
| `VAR-04-01` | `hyperreal_material_wet_glints` | `unreal_engine_hyperreal` | `PLATINUM_CRAFT` | **100.0** (+3.03) | 11 | 4 | 67 | `Khronos PBR Neutral` |
| `VAR-04-02` | `moody_volumetric_atmosphere` | `creative_explorer_flexible` | `PLATINUM_CRAFT` | **97.97** (+5.86) | 11 | 6 | 39 | `ARRI LogC4 Film` |
| `VAR-04-03` | `ue5_nanite_microsculpt` | `unreal_engine_hyperreal` | `PLATINUM_CRAFT` | **97.85** (+1.41) | 8 | 4 | 54 | `ACES 2.0` |
| `VAR-04-04` | `living_organic_motion_priority` | `hyperreal_digital_human` | `PLATINUM_CRAFT` | **96.11** (+2.55) | 10 | 4 | 33 | `ARRI LogC4 Film` |
| `VAR-04-05` | `real_video_alexa35_optics` | `real_video_cinema` | `PLATINUM_CRAFT` | **93.32** (+1.7) | 9 | 5 | 56 | `GT7 Perceptual` |

## 6. Dynamic Lighting Rig × Noisy Background Control × Noisy Foreground Control Variations

| Var ID | Score | Lighting Rig | Key Kelvin / Angle | Background Noise Control | Foreground Noise & Framing Control |
|---|---:|---|---|---|---|
| `LBF-05` | **98.97** | Overcast Diffused Sky-Dome Softbox | `6200K` @ `68.0°/30.0°` | Clean Hair-Strand Alpha Matting & Virtual Studio Plate Isolation | Soft Near-Field Bokeh Framing (Petals / Sparks / Rain) |
| `LBF-06` | **98.97** | Rembrandt Chiaroscuro Raking Sculpt | `3800K` @ `42.0°/62.5°` | 2.5D Multi-Plane Depth-Parallax Stage Layering | Camera Lens / Window Glass Raindrop Refraction |
| `LBF-08` | **98.97** | Storm Front Overcast + Grazing Lightning Flash | `8600K` @ `19.0°/-64.3°` | Chromatic & Value Hierarchy Subject Isolation | Soft Near-Field Bokeh Framing (Petals / Sparks / Rain) |
| `LBF-03` | **98.96** | Golden Hour Low-Sun Rim & God Rays | `3100K` @ `11.0°/134.1°` | Contact-Shadow & Colored Bounce Environmental Grounding | Noisy Foreground Stress-Test -> Safe-Zone + Alpha/Luma Auto-Clamping |
| `LBF-07` | **98.92** | Sakura Spring Pastel Backlit Dream | `4600K` @ `22.0°/122.0°` | Depth-Gated Anisotropic Kuwahara / Bilateral Background Calming | Architectural / Botanical Silhouette Edge Framing |
| `LBF-12` | **98.66** | Cyber Prism Thin-Film Spectral Studio | `5800K` @ `28.0°/77.7°` | Depth-Gated Anisotropic Kuwahara / Bilateral Background Calming | Low-Frequency Atmospheric Foreground Mist Wisps |
| `LBF-04` | **98.25** | Moonlit Mist & Bioluminescent Caustics | `7200K` @ `36.0°/-132.4°` | Aerial Perspective & Directional Froxel Depth Veil | Audio/Beat-Reactive Soft Volumetric Motes & Depth Fade |
| `LBF-01` | **98.19** | Intimate Candlelit Amber & Deep Indigo Shadow | `2100K` @ `8.0°/34.8°` | Physical Shallow-DoF Optical Bokeh Separation | Clean Unobstructed Hero Optics |
| `LBF-11` | **98.01** | Intimate Candlelit Amber & Deep Indigo Shadow | `2100K` @ `8.0°/33.2°` | 2.5D Multi-Plane Depth-Parallax Stage Layering | Clean Unobstructed Hero Optics |
| `LBF-02` | **97.76** | Cyber Prism Thin-Film Spectral Studio | `5800K` @ `28.0°/78.5°` | Noisy Background Stress-Test -> Karis + STBN + Bilateral De-Clutter | Low-Frequency Atmospheric Foreground Mist Wisps |
| `LBF-10` | **97.61** | Tokyo Neon Rain Split-Color Night | `6500K` @ `24.0°/-35.6°` | Clean Hair-Strand Alpha Matting & Virtual Studio Plate Isolation | Architectural / Botanical Silhouette Edge Framing |
| `LBF-09` | **97.15** | Studio Beauty Three-Point Portrait | `5200K` @ `32.0°/47.0°` | Aerial Perspective & Directional Froxel Depth Veil | Camera Lens / Window Glass Raindrop Refraction |