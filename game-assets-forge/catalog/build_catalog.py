#!/usr/bin/env python3
"""Live-Verified Open 3D Game Asset & Clean Public-Domain Video Catalog Builder.

Queries and HTTP-200 verifies strictly family-safe, open-licensed 3D game assets
(Poly Haven CC0, Khronos glTF-Sample-Assets, NASA 3D Resources Public Domain,
Smithsonian Open Access CC0) and clean public-domain people/vehicle videos
(NASA Images & Video Library, Xiph.org Derf test media).

Pure Python standard library. Produces:
  - catalog/game_assets_and_clean_video_catalog.json
  - catalog/ASSET_AND_VIDEO_CATALOG.md
"""

from __future__ import annotations

import concurrent.futures
import datetime as dt
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
CATALOG_DIR = ROOT_DIR / "catalog"
USER_AGENT = "TeleionGameAssetsForge/1.0 (+https://github.com/TeleionLabs)"


def _http_verify(url: str, timeout: float = 15.0) -> dict[str, Any]:
    """Verify a URL is live (HTTP 200/206) and not a WAF rejection HTML page."""
    # Try Range GET first (works on GitHub raw, Poly Haven CDN, NASA S3, Xiph, SI S3)
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Range": "bytes=0-255",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status = int(resp.status)
            ctype = str(resp.headers.get("Content-Type", ""))
            clen_hdr = str(resp.headers.get("Content-Length", ""))
            crange = str(resp.headers.get("Content-Range", ""))
            sample = resp.read(256)
            total_bytes: int | None = None
            if "/" in crange:
                tail = crange.rsplit("/", 1)[-1].strip()
                if tail.isdigit():
                    total_bytes = int(tail)
            elif clen_hdr.isdigit():
                total_bytes = int(clen_hdr)
            sample_low = sample.lower()
            waf_blocked = (
                b"request rejected" in sample_low
                or b"access denied" in sample_low
                or b"cloudflare" in sample_low
            )
            ok = status in (200, 206) and not waf_blocked
            return {
                "verified": ok,
                "http_status": 200 if status == 206 else status,
                "raw_http_status": status,
                "content_type": ctype.split(";")[0].strip(),
                "content_length_bytes": total_bytes,
            }
    except urllib.error.HTTPError as exc:
        # Some servers reject Range requests with 416; retry with HEAD
        if exc.code in (405, 416):
            try:
                head_req = urllib.request.Request(
                    url, method="HEAD", headers={"User-Agent": USER_AGENT}
                )
                with urllib.request.urlopen(head_req, timeout=timeout) as resp:
                    clen = str(resp.headers.get("Content-Length", ""))
                    return {
                        "verified": int(resp.status) == 200,
                        "http_status": int(resp.status),
                        "raw_http_status": int(resp.status),
                        "content_type": str(resp.headers.get("Content-Type", "")).split(";")[0].strip(),
                        "content_length_bytes": int(clen) if clen.isdigit() else None,
                    }
            except Exception as exc2:
                return {
                    "verified": False,
                    "http_status": getattr(exc2, "code", 0),
                    "raw_http_status": getattr(exc2, "code", 0),
                    "content_type": "",
                    "content_length_bytes": None,
                    "error": str(exc2),
                }
        return {
            "verified": False,
            "http_status": int(exc.code),
            "raw_http_status": int(exc.code),
            "content_type": "",
            "content_length_bytes": None,
            "error": str(exc),
        }
    except Exception as exc:
        return {
            "verified": False,
            "http_status": 0,
            "raw_http_status": 0,
            "content_type": "",
            "content_length_bytes": None,
            "error": str(exc),
        }


def _fetch_json(url: str, timeout: float = 15.0) -> Any:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def _build_candidate_entries() -> list[dict[str, Any]]:
    """Assemble curated, strictly family-safe 3D game asset & clean video entries."""
    entries: list[dict[str, Any]] = []

    # ------------------------------------------------------------------
    # 1. Poly Haven CC0 3D PBR Models (resolved live via api.polyhaven.com)
    # ------------------------------------------------------------------
    polyhaven_specs = [
        ("cannon_01", "armor_and_tactical", "Historical Rigged Field Cannon", "Rigged ordnance / armor yard hero prop with weathered iron & timber PBR maps"),
        ("ammo_box", "armor_and_tactical", "Military Ammunition Box", "Stamped olive-drab steel tactical crate for tank motor-pool dressing"),
        ("old_military_crate", "armor_and_tactical", "Weathered Military Supply Crate", "Heavy wood/steel reinforcement crate for armored depot scenes"),
        ("old_military_compressor", "armor_and_tactical", "Military Field Air Compressor", "Industrial diesel/pneumatic maintenance unit for armor bays"),
        ("metal_jerrycan_green", "armor_and_tactical", "Olive-Drab Steel Fuel Jerrycan", "Stamped tactical fuel canister with metallic edge wear"),
        ("covered_car", "cars_and_vehicles", "Tarped Street Vehicle", "Full-scale car silhouette under weathered fabric tarp for garage/alley scenes"),
        ("concrete_road_barrier", "cars_and_vehicles", "Jersey Concrete Track Barrier", "Motorsport & urban highway concrete barrier with tire scuff PBR"),
        ("rusted_wheel_rim_01", "cars_and_vehicles", "Weathered Steel Wheel Rim", "Automotive workshop and scrapyard wheel rim hero prop"),
        ("old_tyre", "cars_and_vehicles", "Worn Rubber Automotive Tire", "Sculpted tread automotive tire for pit-lane and circuit barriers"),
        ("modular_factory_facade", "architecture_and_props", "Modular Industrial Hangar Facade", "Brick/steel industrial hangar bay module for vehicle showrooms"),
        ("modular_fort_01", "architecture_and_props", "Modular Stone & Masonry Fort", "Fortified architectural wall module for tactical maps"),
        ("overhead_crane", "architecture_and_props", "Hangar Overhead Gantry Crane", "Heavy industrial gantry crane for tank/jet assembly bays"),
        ("portable_generator", "architecture_and_props", "Industrial Portable Generator", "Flight-line and motor-pool mobile ground power unit"),
        ("vintage_spacecraft_instrument", "aircraft_and_spacecraft", "Aerospace Telemetry Instrument", "Flight-deck/avionics calibrated instrument assembly"),
    ]
    for asset_id, category, title, notes in polyhaven_specs:
        try:
            files = _fetch_json(f"https://api.polyhaven.com/files/{asset_id}")
            gltf_info = files.get("gltf", {}).get("1k", {}).get("gltf", {})
            dl_url = gltf_info.get("url")
            if dl_url:
                entries.append({
                    "id": f"polyhaven_{asset_id}",
                    "title": title,
                    "media_kind": "3d_model",
                    "category": category,
                    "provider": "Poly Haven",
                    "license": "CC0 1.0 Public Domain",
                    "format": "glTF 2.0 (1K PBR)",
                    "url": dl_url,
                    "source_page": f"https://polyhaven.com/a/{asset_id}",
                    "content_safety": "FAMILY_SAFE_G",
                    "notes": notes,
                })
        except Exception as exc:
            print(f"[WARN] Poly Haven lookup skipped for {asset_id}: {exc}", file=sys.stderr)

    # ------------------------------------------------------------------
    # 2. Khronos glTF-Sample-Assets (Industry-Standard PBR Benchmark 3D Models)
    # ------------------------------------------------------------------
    khronos_base = "https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models"
    khronos_specs = [
        ("CarConcept", "glTF-Binary/CarConcept.glb", "cars_and_vehicles", "Khronos Concept Sports Car", "CC-BY 4.0", "Multi-material automotive body with clearcoat paint, glass canopy & alloy rims"),
        ("CesiumMilkTruck", "glTF-Binary/CesiumMilkTruck.glb", "cars_and_vehicles", "Cesium Articulated Delivery Truck", "CC-BY 4.0", "Animated wheeled utility vehicle with rotating axles"),
        ("ToyCar", "glTF-Binary/ToyCar.glb", "cars_and_vehicles", "Clearcoat & Sheen Reference Car", "CC0 1.0 Public Domain", "Khronos PBR clearcoat, transmission glass & metallic-roughness calibration vehicle"),
        ("ClearCoatCarPaint", "glTF-Binary/ClearCoatCarPaint.glb", "cars_and_vehicles", "Automotive Metallic Flake Clearcoat Reference", "CC-BY 4.0", "KHR_materials_clearcoat dual-lobe automotive paint reference"),
        ("CarbonFibre", "glTF-Binary/CarbonFibre.glb", "cars_and_vehicles", "Anisotropic Woven Carbon-Fiber Reference", "CC-BY 4.0", "KHR_materials_anisotropy woven motorsport carbon-fiber shader target"),
        ("FlightHelmet", "glTF/FlightHelmet.gltf", "aircraft_and_spacecraft", "Aviation Pilot Flight Helmet & Goggles", "Public Domain / Microsoft Open", "High-detail leather, brass, glass lens & cloth PBR pilot headgear"),
        ("DamagedHelmet", "glTF-Binary/DamagedHelmet.glb", "armor_and_tactical", "Battle-Worn Sci-Fi Armor Helmet", "CC-BY-NC 4.0 (Reference)", "Industry-standard PBR metallic-roughness, emissive & AO normal-map benchmark"),
        ("SciFiHelmet", "glTF/SciFiHelmet.gltf", "armor_and_tactical", "Tactical Composite Armored Helmet", "CC-BY 4.0", "Hard-surface smooth-normal composite armor shell"),
        ("CesiumMan", "glTF-Binary/CesiumMan.glb", "clothed_people_3d", "CesiumMan Clothed Rigged Pedestrian", "CC-BY 4.0", "Fully clothed animated skinned human character walk cycle"),
        ("RiggedFigure", "glTF-Binary/RiggedFigure.glb", "clothed_people_3d", "Khronos Rigged Articulated Humanoid", "CC-BY 4.0", "Clean articulated skeletal character rig for animation retargeting"),
        ("Lantern", "glTF-Binary/Lantern.glb", "architecture_and_props", "Weathered Metal & Glass Lantern", "Public Domain / Microsoft Open", "Hard-surface aged brass & emissive glass PBR reference"),
    ]
    for model_name, rel_file, category, title, lic, notes in khronos_specs:
        entries.append({
            "id": f"khronos_{model_name.lower()}",
            "title": title,
            "media_kind": "3d_model",
            "category": category,
            "provider": "Khronos glTF-Sample-Assets",
            "license": lic,
            "format": "GLB" if rel_file.endswith(".glb") else "glTF 2.0",
            "url": f"{khronos_base}/{model_name}/{rel_file}",
            "source_page": f"https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/{model_name}",
            "content_safety": "FAMILY_SAFE_G",
            "notes": notes,
        })

    # ------------------------------------------------------------------
    # 3. NASA 3D Resources (US Government Public Domain GLB Assets)
    # ------------------------------------------------------------------
    nasa3d_base = "https://raw.githubusercontent.com/nasa/NASA-3D-Resources/master/3D%20Models"
    nasa3d_specs = [
        ("Crawler/Crawler.glb", "armor_and_tactical", "NASA Crawler-Transporter Heavy Tracked Vehicle", "6,600-ton dual-track armored-class heavy crawler transporter"),
        ("Mars 2020 Perseverance Rover/Mars 2020 Perseverance Rover.glb", "cars_and_vehicles", "NASA Mars 2020 Perseverance Rover", "Six-wheel rocker-bogie planetary vehicle with articulated mast & arm"),
        ("Space Exploration Vehicle/Space Exploration Vehicle.glb", "cars_and_vehicles", "NASA Pressurized Space Exploration Vehicle", "Multi-wheel pressurized tactical lunar/Mars mobility rover"),
        ("X-57/X-57.glb", "aircraft_and_spacecraft", "NASA X-57 Maxwell Research Aircraft", "Distributed electric propulsion wing research airplane"),
        ("Space Shuttle (A)/Space Shuttle (A).glb", "aircraft_and_spacecraft", "NASA Space Shuttle Orbiter", "Delta-wing reusable orbital spacecraft with thermal tile silhouette"),
        ("Ingenuity Mars Helicopter/Ingenuity Mars Helicopter.glb", "aircraft_and_spacecraft", "NASA Ingenuity Mars Coaxial Helicopter", "Coaxial twin-rotor autonomous aerospace craft"),
        ("Apollo Lunar Module/Apollo Lunar Module.glb", "aircraft_and_spacecraft", "NASA Apollo Lunar Module", "Multi-foil metallic aerospace lander assembly"),
        ("Astronaut/Astronaut.glb", "clothed_people_3d", "NASA EVA Spacesuit Astronaut (Clothed 3D Human)", "100% family-safe clothed full-body EMU astronaut 3D character"),
        ("Z2 Spacesuit/Z2 Spacesuit.glb", "clothed_people_3d", "NASA Z-2 Planetary Exploration Spacesuit", "Next-generation hard-upper-torso clothed astronaut character"),
        ("International Space Station (ISS) (A)/International Space Station (ISS) (A).glb", "architecture_and_props", "International Space Station (Orbital Facility GLB)", "Large-scale modular aerospace station architecture"),
        ("Vehicle Assembly Building (VAB)/Vehicle Assembly Building (VAB).glb", "architecture_and_props", "NASA Vehicle Assembly Building (VAB)", "Monumental launch-complex hangar structure"),
    ]
    for rel_path, category, title, notes in nasa3d_specs:
        enc_path = "/".join(urllib.parse.quote(seg) for seg in rel_path.split("/"))
        slug = rel_path.split("/")[0].lower().replace(" ", "_").replace("(", "").replace(")", "").replace("-", "_")
        entries.append({
            "id": f"nasa3d_{slug}",
            "title": title,
            "media_kind": "3d_model",
            "category": category,
            "provider": "NASA 3D Resources",
            "license": "US Government Public Domain (NASA)",
            "format": "GLB",
            "url": f"{nasa3d_base}/{enc_path}",
            "source_page": f"https://github.com/nasa/NASA-3D-Resources/tree/master/3D%20Models/{urllib.parse.quote(rel_path.split('/')[0])}",
            "content_safety": "FAMILY_SAFE_G",
            "notes": notes,
        })

    # ------------------------------------------------------------------
    # 4. Smithsonian Open Access CC0 (Public AWS S3 + IDS Image Delivery + Voyager 3D)
    # ------------------------------------------------------------------
    smithsonian_specs = [
        (
            "si_nasm_wright_xr2120_engine",
            "Smithsonian NASM Wright XR-2120 Radial 12 Engine Cutaway (CC0)",
            "reference_image_cc0",
            "aircraft_and_spacecraft",
            "JPEG (IDS CC0 Delivery)",
            "https://ids.si.edu/ids/deliveryService?id=NASM-A19710896000-NASM2015-02510-000001",
            "https://smithsonian-open-access.s3-us-west-2.amazonaws.com/metadata/edan/nasm/index.txt",
            "Direct CC0 high-resolution Smithsonian National Air and Space Museum aircraft propulsion cutaway reference",
        ),
        (
            "si_openaccess_nasm_index",
            "Smithsonian Open Access NASM Aviation & Aerospace CC0 Catalog Index",
            "open_dataset_index",
            "aircraft_and_spacecraft",
            "NDJSON Index (AWS S3 Open Data)",
            "https://smithsonian-open-access.s3-us-west-2.amazonaws.com/metadata/edan/nasm/index.txt",
            "https://github.com/Smithsonian/OpenAccess",
            "Public S3 index of National Air and Space Museum CC0 aircraft, engines, spacesuits, and 3D records",
        ),
        (
            "si_dpo_voyager_3d_viewer",
            "Smithsonian DPO Voyager Open-Source 3D PBR Viewer",
            "3d_tooling",
            "architecture_and_props",
            "Apache-2.0 Source Repo",
            "https://raw.githubusercontent.com/Smithsonian/dpo-voyager/master/README.md",
            "https://github.com/Smithsonian/dpo-voyager",
            "Smithsonian Digitization Program Office 3D Voyager PBR viewer & asset schema specification",
        ),
    ]
    for sid, title, mkind, cat, fmt, url, page, notes in smithsonian_specs:
        entries.append({
            "id": sid,
            "title": title,
            "media_kind": mkind,
            "category": cat,
            "provider": "Smithsonian Open Access",
            "license": "CC0 1.0 Public Domain / Apache-2.0",
            "format": fmt,
            "url": url,
            "source_page": page,
            "content_safety": "FAMILY_SAFE_G",
            "notes": notes,
        })

    # ------------------------------------------------------------------
    # 5. Clean Family-Safe Public-Domain People & Vehicle Videos (NASA Images API)
    # ------------------------------------------------------------------
    nasa_videos = [
        (
            "nasa_vid_crew4_training_broll",
            "NASA Crew-4 Astronauts Full-Bleed B-Roll (Clothed Training & Suits)",
            "clean_public_domain_video_people",
            "https://images-assets.nasa.gov/video/jsc2022m000091_Crew_4_Broll_4K_20220325/jsc2022m000091_Crew_4_Broll_4K_20220325~preview.mp4",
            "https://images.nasa.gov/details/jsc2022m000091_Crew_4_Broll_4K_20220325",
            "100% family-safe, zero-text-overlay full-bleed 16:9 NASA Crew-4 astronaut B-roll — selected for local Stereo 3D & 4-Look replacement proof (7.35 MB)",
        ),
        (
            "nasa_vid_suiting_up_spacewalk",
            "NASA Astronauts Suiting Up for a Spacewalk (Clothed EVA Prep)",
            "clean_public_domain_video_people",
            "https://images-assets.nasa.gov/video/jsc2019m000990_Suiting_Up_for_a_Spacewalk_MP4/jsc2019m000990_Suiting_Up_for_a_Spacewalk_MP4~preview.mp4",
            "https://images.nasa.gov/details/jsc2019m000990_Suiting_Up_for_a_Spacewalk_MP4",
            "100% clothed NASA astronauts preparing EMU spacesuits inside ISS Quest Airlock (4.17 MB)",
        ),
        (
            "nasa_vid_crew8_commander",
            "NASA Crew-8 Commander Matthew Dominick Flight Profile",
            "clean_public_domain_video_people",
            "https://images-assets.nasa.gov/video/jsc2024m000075_Meet_Matthew_Dominick_Crew-8_Commander-SOCIAL/jsc2024m000075_Meet_Matthew_Dominick_Crew-8_Commander-SOCIAL~mobile.mp4",
            "https://images.nasa.gov/details/jsc2024m000075_Meet_Matthew_Dominick_Crew-8_Commander-SOCIAL",
            "Clothed NASA astronaut commander in flight suit and spacecraft simulator (6.47 MB)",
        ),
        (
            "nasa_vid_crew8_pilot",
            "NASA Crew-8 Pilot Mike Barratt Flight Training",
            "clean_public_domain_video_people",
            "https://images-assets.nasa.gov/video/jsc2024m000073_Meet_Mike_Barratt_Crew-8_Pilot-SOCIAL/jsc2024m000073_Meet_Mike_Barratt_Crew-8_Pilot-SOCIAL~mobile.mp4",
            "https://images.nasa.gov/details/jsc2024m000073_Meet_Mike_Barratt_Crew-8_Pilot-SOCIAL",
            "Clothed NASA astronaut pilot in clean mission training footage (7.21 MB)",
        ),
        (
            "nasa_vid_mission_control_flight_dir",
            "NASA Johnson Space Center Mission Control Flight Director",
            "clean_public_domain_video_people",
            "https://images-assets.nasa.gov/video/jsc2026m000935_GoFlightTJCreamer_SOCIAL/jsc2026m000935_GoFlightTJCreamer_SOCIAL~mobile.mp4",
            "https://images.nasa.gov/details/jsc2026m000935_GoFlightTJCreamer_SOCIAL",
            "Clothed NASA Mission Control operations personnel at telemetry consoles",
        ),
        (
            "nasa_vid_x59_taxi_tests",
            "NASA X-59 Quiet Supersonic Aircraft Taxi Tests",
            "clean_public_domain_video_vehicles",
            "https://images-assets.nasa.gov/video/AFRC_2025_14531_X59_Taxi_Broll/AFRC_2025_14531_X59_Taxi_Broll~mobile.mp4",
            "https://images.nasa.gov/details/AFRC_2025_14531_X59_Taxi_Broll",
            "Armstrong Flight Research Center X-59 supersonic demonstrator tarmac taxi B-roll (1.88 MB)",
        ),
        (
            "nasa_vid_x59_timelapse",
            "NASA X-59 Quiet Supersonic Technology Aircraft Assembly",
            "clean_public_domain_video_vehicles",
            "https://images-assets.nasa.gov/video/NHQ20210803ARMD/NHQ20210803ARMD~mobile.mp4",
            "https://images.nasa.gov/details/NHQ20210803ARMD",
            "Hangar assembly time-lapse of NASA X-59 experimental supersonic jet (2.30 MB)",
        ),
        (
            "nasa_vid_f15_supersonic_probes",
            "NASA F-15 Supersonic Shock-Sensing Probe Flight Research",
            "clean_public_domain_video_vehicles",
            "https://images-assets.nasa.gov/video/AFRC-2022-1370-1-SSP2_VF_4k-2/AFRC-2022-1370-1-SSP2_VF_4k-2~mobile.mp4",
            "https://images.nasa.gov/details/AFRC-2022-1370-1-SSP2_VF_4k-2",
            "NASA Armstrong F-15 fighter research jet flight footage for supersonic acoustics",
        ),
    ]
    for vid_id, title, cat, url, page, notes in nasa_videos:
        entries.append({
            "id": vid_id,
            "title": title,
            "media_kind": "video_mp4",
            "category": cat,
            "provider": "NASA Images & Video Library",
            "license": "US Government Public Domain (NASA)",
            "format": "MP4 (H.264)",
            "url": url,
            "source_page": page,
            "content_safety": "FAMILY_SAFE_G",
            "notes": notes,
        })

    # ------------------------------------------------------------------
    # 6. Xiph.org Derf Open Test Media (Clothed Pedestrians / Urban Traffic)
    # ------------------------------------------------------------------
    xiph_clips = [
        ("xiph_pedestrian_area", "Xiph Derf: Pedestrian Area (1080p25 Clothed Pedestrians)", "clean_public_domain_video_people", "pedestrian_area_1080p25.y4m", "Static-camera Munich public square with fully clothed walking pedestrians — standard CV/stereo/background benchmark"),
        ("xiph_crowd_run", "Xiph Derf: Crowd Run (1080p50 Clothed Park Runners)", "clean_public_domain_video_people", "crowd_run_1080p50.y4m", "High-motion clothed marathon runners across park path — multi-person motion tracking benchmark"),
        ("xiph_rush_hour", "Xiph Derf: Rush Hour (1080p25 Urban Vehicle Traffic)", "clean_public_domain_video_vehicles", "rush_hour_1080p25.y4m", "Dense real-world passenger cars & commuter traffic — automotive optical flow & segmentation benchmark"),
        ("xiph_park_joy", "Xiph Derf: Park Joy (1080p50 Clothed Runners & Trees)", "clean_public_domain_video_people", "park_joy_1080p50.y4m", "Panning camera following clothed runners past high-frequency foliage"),
        ("xiph_blue_sky", "Xiph Derf: Blue Sky (1080p25 Rotating Foliage & Sky)", "clean_public_domain_video_vehicles", "blue_sky_1080p25.y4m", "Outdoor high-contrast blue sky and canopy rotational camera motion test"),
    ]
    for cid, title, cat, fname, notes in xiph_clips:
        entries.append({
            "id": cid,
            "title": title,
            "media_kind": "video_y4m",
            "category": cat,
            "provider": "Xiph.org Derf Test Media",
            "license": "Open Research / SVT & TUM Public Test Sequence",
            "format": "Y4M (1080p Uncompressed 4:2:0)",
            "url": f"https://media.xiph.org/video/derf/y4m/{fname}",
            "source_page": "https://media.xiph.org/video/derf/",
            "content_safety": "FAMILY_SAFE_G",
            "notes": notes,
        })

    return entries


def build_and_verify_catalog() -> dict[str, Any]:
    """Verify every candidate URL live via HTTP and emit JSON + Markdown catalog."""
    candidates = _build_candidate_entries()
    verified_entries: list[dict[str, Any]] = []
    failed_entries: list[dict[str, Any]] = []

    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
        future_map = {
            pool.submit(_http_verify, entry["url"]): entry for entry in candidates
        }
        for fut in concurrent.futures.as_completed(future_map):
            entry = dict(future_map[fut])
            res = fut.result()
            entry.update(res)
            if res["verified"]:
                verified_entries.append(entry)
            else:
                failed_entries.append(entry)

    # Sort deterministically by category then id
    verified_entries.sort(key=lambda e: (e["category"], e["provider"], e["id"]))

    by_category: dict[str, int] = {}
    by_provider: dict[str, int] = {}
    by_media_kind: dict[str, int] = {}
    for e in verified_entries:
        by_category[e["category"]] = by_category.get(e["category"], 0) + 1
        by_provider[e["provider"]] = by_provider.get(e["provider"], 0) + 1
        by_media_kind[e["media_kind"]] = by_media_kind.get(e["media_kind"], 0) + 1

    now_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    payload: dict[str, Any] = {
        "schema_version": "1.0.0",
        "title": "Teleion Hyperreal 3D Game Assets & Family-Safe Public-Domain Video Registry",
        "verified_utc": now_utc,
        "content_safety_policy": "100% Family-Safe Public-Domain / CC0 / CC-BY Open Media Only (zero suggestive or NSFW content)",
        "summary": {
            "total_candidates": len(candidates),
            "verified_http_200_count": len(verified_entries),
            "failed_count": len(failed_entries),
            "counts_by_category": dict(sorted(by_category.items())),
            "counts_by_provider": dict(sorted(by_provider.items())),
            "counts_by_media_kind": dict(sorted(by_media_kind.items())),
        },
        "entries": verified_entries,
        "failed_entries": failed_entries,
    }

    CATALOG_DIR.mkdir(parents=True, exist_ok=True)
    json_path = CATALOG_DIR / "game_assets_and_clean_video_catalog.json"
    json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    md_path = CATALOG_DIR / "ASSET_AND_VIDEO_CATALOG.md"
    md_path.write_text(_render_markdown(payload), encoding="utf-8")
    return payload


def _fmt_size(nbytes: int | None) -> str:
    if nbytes is None:
        return "streamed"
    if nbytes >= 1024 * 1024 * 1024:
        return f"{nbytes / (1024 ** 3):.2f} GB"
    if nbytes >= 1024 * 1024:
        return f"{nbytes / (1024 ** 2):.2f} MB"
    if nbytes >= 1024:
        return f"{nbytes / 1024:.1f} KB"
    return f"{nbytes} B"


def _render_markdown(payload: dict[str, Any]) -> str:
    s = payload["summary"]
    lines: list[str] = [
        "# Open 3D Game Assets & Family-Safe Public-Domain Video Catalog",
        "",
        f"- **Verified UTC:** `{payload['verified_utc']}`",
        f"- **Live HTTP-200 Verified Assets:** **{s['verified_http_200_count']}** (out of {s['total_candidates']} checked)",
        f"- **Content Safety Policy:** {payload['content_safety_policy']}",
        "",
        "## Summary by Category",
        "",
        "| Category | Verified HTTP-200 Count |",
        "| --- | ---: |",
    ]
    for cat, cnt in s["counts_by_category"].items():
        lines.append(f"| `{cat}` | {cnt} |")

    lines.extend([
        "",
        "## Summary by Provider",
        "",
        "| Provider | Verified HTTP-200 Count |",
        "| --- | ---: |",
    ])
    for prov, cnt in s["counts_by_provider"].items():
        lines.append(f"| {prov} | {cnt} |")

    cat_titles = {
        "armor_and_tactical": "1. Tanks, Heavy Tracked Machinery & Tactical Armor Assets",
        "cars_and_vehicles": "2. Cars, Rovers, Wheels & Motorsport Tarmac Assets",
        "aircraft_and_spacecraft": "3. Aircraft, Supersonic Jets, Rotorcraft & Spacecraft Assets",
        "clothed_people_3d": "4. Clothed Public 3D Characters & EVA Astronauts",
        "architecture_and_props": "5. Hangar, Fort, Industrial & Environment Props",
        "clean_public_domain_video_people": "6. Clean Family-Safe Public-Domain People & Astronaut Videos",
        "clean_public_domain_video_vehicles": "7. Clean Family-Safe Public-Domain Aircraft & Vehicle Videos",
    }

    grouped: dict[str, list[dict[str, Any]]] = {}
    for e in payload["entries"]:
        grouped.setdefault(e["category"], []).append(e)

    for cat_key, heading in cat_titles.items():
        items = grouped.get(cat_key, [])
        if not items:
            continue
        lines.extend([
            "",
            f"## {heading}",
            "",
            "| Asset / Clip | Provider | License | Format | Size | HTTP | Direct Link |",
            "| --- | --- | --- | --- | ---: | :---: | --- |",
        ])
        for it in items:
            lines.append(
                f"| **{it['title']}** — {it['notes']} | {it['provider']} | {it['license']} | "
                f"`{it['format']}` | {_fmt_size(it.get('content_length_bytes'))} | "
                f"`{it['http_status']}` | [Direct]({it['url']}) · [Source]({it['source_page']}) |"
            )

    lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    result = build_and_verify_catalog()
    s = result["summary"]
    print(
        f"Catalog verified: {s['verified_http_200_count']}/{s['total_candidates']} HTTP-200 "
        f"(failed={s['failed_count']})"
    )
    for k, v in s["counts_by_category"].items():
        print(f"  {k}: {v}")
    if result["failed_entries"]:
        print("Failed entries:")
        for f in result["failed_entries"]:
            print(f"  - {f['id']}: HTTP {f['http_status']} {f.get('error', '')}")
