# Teleion Hyperreal 3D Game Asset Forge & Clean Public-Domain Media Lab

Family-safe, cinema-grade 3D hard-surface game asset forge, live-verified open asset & public-domain video registry, interactive WebGL2 PBR showroom, pure-stdlib glTF 2.0 + UE5.5 / Unity HDRP / Godot 4.x material exporter, and clean NASA public-domain Stereo 3D & 4-Look replacement showcase.

## Highlights

1. **Live-Verified Open 3D Game Asset & Family-Safe Public-Domain Video Registry (`catalog/`)**
   - **52 live HTTP-200 verified** assets and clean public-domain videos across 7 categories (`armor_and_tactical`, `cars_and_vehicles`, `aircraft_and_spacecraft`, `clothed_people_3d`, `architecture_and_props`, `clean_public_domain_video_people`, `clean_public_domain_video_vehicles`).
   - Curated from **Poly Haven (CC0)**, **Khronos glTF-Sample-Assets**, **NASA 3D Resources (US Gov PD)**, **Smithsonian Open Access (CC0)**, **NASA Images & Video Library (US Gov PD)**, and **Xiph.org Derf Test Media**.
   - Re-verify anytime via `python3 catalog/build_catalog.py`.

2. **Interactive Hyperreal WebGL2 PBR Showroom (`showroom/Open.html`)**
   - Offline-capable Three.js ES module showroom with **`THREE.ACESFilmicToneMapping`**, procedural **`PMREMGenerator` HDR IBL**, 512px procedural albedo/roughness/normal PBR maps, and **zero low-poly faceted primitives** (all curved surfaces `>= 24–48` segments with smooth normals).
   - 3 switchable multi-part hero game assets:
     - **M1-A4 Main Battle Tank** — sloped composite glacis hull, chamfered reactive-armor turret, 32-seg 120mm thermal-sleeved smoothbore barrel + bore evacuator, CITV thermal optics, 14 articulated 32-seg road wheels + continuous tracks.
     - **Apex GT3 Carbon Supercar** — sculpted spline-extruded aerodynamic chassis, tinted glass canopy, woven carbon-fiber splitter/diffuser/swan-neck rear wing, 32-seg alloy wheels + glowing carbon-ceramic brakes, embossed rear license plate.
     - **F-29 Supersonic Stealth Fighter Jet** — chined stealth fuselage, swept diamond-delta wings + canted twin vertical stabilizers, gold-tinted polycarbonate cockpit canopy, twin 32-seg titanium vectoring nozzles, tricycle landing gear.
   - Live PBR Debug Inspector (*Final ACES*, *PBR Albedo*, *World Normals*, *Roughness/Metalness*), 4 HDR Lighting Rigs (*Studio Softbox*, *Wet Tarmac Dusk*, *Desert Noon*, *Hangar Rim*), live triangle/vertex telemetry, and 1-click `.json` / `.usda` / `.tres` material export.

3. **Family-Safe Public-Domain Human/Aerospace Stereo 3D & 4-Look Proof (`tools/build_clean_stereo_proof.py`)**
   - Built from a compact (`7.35 MB`) 100% family-safe **US Government Public-Domain NASA Crew-4 Astronaut Training B-Roll** (`jsc2022m000091_Crew_4_Broll_4K_20220325`, gitignored in `fetched_clean_media/`).
   - Generates `outputs/clean_public_domain_stereo_proof.jpg` (`0.34 MiB`) showing the clean clothed astronaut frame, depth-gradient proxy, DIBR Stereo 3D Side-by-Side pair, and 4-Look ACES Filmic grade matrix — ready for public GitHub showcases.

4. **Pure-Stdlib glTF 2.0 & Multi-Engine Material Exporter (`engine/game_asset_exporter.py`)**
   - Exports spec-compliant `.gltf` (embedded base64 binary buffer, smooth analytical unit normals, UVs, uint32 indices, `KHR_materials_clearcoat`) + UE5.5 / Unity HDRP / Godot 4.x material manifests in `exports/` for all 3 hero assets.

## Quick Verification

```bash
# 1. Re-export all 3 glTF 2.0 game assets + UE5.5/Unity/Godot manifests
python3 engine/game_asset_exporter.py

# 2. Run full pure-stdlib unittest suite
python3 -m unittest -v tests/test_game_assets_forge.py

# 3. Open interactive showroom locally
python3 -m http.server 8080 --directory showroom
# Then visit http://127.0.0.1:8080/Open.html
```
