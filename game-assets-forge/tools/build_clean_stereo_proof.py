#!/usr/bin/env python3
"""Clean Family-Safe Public-Domain NASA Astronaut Stereo 3D & 4-Look Proof Builder.

Downloads ONE compact (<= 8 MB) 100% family-safe US Government Public-Domain NASA
video (astronauts suiting up for an EVA spacewalk, verified HTTP 200 from
images-assets.nasa.gov) into `fetched_clean_media/` (gitignored), extracts crisp
keyframes via ffmpeg, and builds a publication-ready composite proof sheet:
  - Panel 1: Clean Source Public-Domain Frame (clothed NASA astronauts)
  - Panel 2: Multi-Cue Depth-Gradient Proxy Map (perceptual slate-amber depth ramp)
  - Panel 3: DIBR Stereo 3D Side-by-Side (Left / Right Eye Parallax Pair)
  - Panel 4: 4-Look Photoreal Color-Grade Matrix (ACES Neutral, Orbital Cool,
             Kodak 2383 Warm Cinema, Archival Silver Monochrome)

Outputs:
  - outputs/clean_public_domain_stereo_proof.jpg (<= 1.2 MiB)
  - outputs/clean_stereo_proof_report.json
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT_DIR = Path(__file__).resolve().parent.parent
MEDIA_DIR = ROOT_DIR / "fetched_clean_media"
OUTPUTS_DIR = ROOT_DIR / "outputs"

NASA_SOURCE = {
    "nasa_id": "jsc2022m000091_Crew_4_Broll_4K_20220325",
    "title": "NASA Crew-4 Astronauts Training B-Roll (Clean 16:9 Public Domain)",
    "license": "US Government Public Domain (NASA)",
    "content_safety": "FAMILY_SAFE_G (100% clothed NASA Crew-4 astronauts in flight suits, zero text overlays)",
    "mp4_url": (
        "https://images-assets.nasa.gov/video/"
        "jsc2022m000091_Crew_4_Broll_4K_20220325/"
        "jsc2022m000091_Crew_4_Broll_4K_20220325~preview.mp4"
    ),
    "source_page": "https://images.nasa.gov/details/jsc2022m000091_Crew_4_Broll_4K_20220325",
    "local_filename": "nasa_crew4_broll_pd.mp4",
    "max_allowed_bytes": 8 * 1024 * 1024,
}


def download_clean_nasa_video() -> tuple[Path, dict[str, Any]]:
    """Download the verified compact (<= 8 MB) NASA public-domain MP4 if absent."""
    MEDIA_DIR.mkdir(parents=True, exist_ok=True)
    target = MEDIA_DIR / NASA_SOURCE["local_filename"]

    if not target.exists() or target.stat().st_size < 100_000:
        req = urllib.request.Request(
            NASA_SOURCE["mp4_url"],
            headers={"User-Agent": "TeleionGameAssetsForge/1.0"},
        )
        with urllib.request.urlopen(req, timeout=45) as resp:
            status = int(resp.status)
            if status != 200:
                raise RuntimeError(f"Expected HTTP 200 downloading NASA video, got {status}")
            data = resp.read()
        if len(data) > NASA_SOURCE["max_allowed_bytes"]:
            raise RuntimeError(
                f"Downloaded clip {len(data)} bytes exceeds 8 MB guardrail"
            )
        target.write_bytes(data)

    size_bytes = target.stat().st_size
    if size_bytes > NASA_SOURCE["max_allowed_bytes"]:
        raise RuntimeError(f"Local clip {size_bytes} bytes exceeds 8 MB limit")

    probe = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration,size,bit_rate:stream=codec_type,codec_name,width,height,r_frame_rate",
            "-of",
            "json",
            str(target),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    meta = json.loads(probe.stdout)
    vstream = next(
        (s for s in meta.get("streams", []) if s.get("codec_type") == "video"),
        {},
    )
    info = {
        "file_relpath": f"fetched_clean_media/{target.name}",
        "size_bytes": size_bytes,
        "size_mb": round(size_bytes / (1024 * 1024), 3),
        "duration_sec": round(float(meta.get("format", {}).get("duration", 0.0)), 2),
        "width": int(vstream.get("width", 0)),
        "height": int(vstream.get("height", 0)),
        "codec": str(vstream.get("codec_name", "")),
        "r_frame_rate": str(vstream.get("r_frame_rate", "")),
    }
    return target, info


def extract_best_frame(mp4_path: Path, duration_sec: float) -> tuple[Image.Image, float]:
    """Extract candidate frames across the middle of the clip and pick the sharpest hero frame."""
    # Sample 8 candidate timestamps avoiding intro/outro titles
    t_start = max(4.0, duration_sec * 0.14)
    t_end = max(t_start + 5.0, duration_sec * 0.82)
    timestamps = [
        round(t_start + (t_end - t_start) * (i / 7.0), 2) for i in range(8)
    ]

    best_img: Image.Image | None = None
    best_ts = timestamps[0]
    best_score = -1.0

    with tempfile.TemporaryDirectory(prefix="nasa_frames_") as tmp:
        tmp_dir = Path(tmp)
        for idx, ts in enumerate(timestamps):
            out_png = tmp_dir / f"cand_{idx:02d}.png"
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-v",
                    "error",
                    "-ss",
                    f"{ts:.2f}",
                    "-i",
                    str(mp4_path),
                    "-frames:v",
                    "1",
                    str(out_png),
                ],
                check=True,
            )
            if not out_png.exists():
                continue
            with Image.open(out_png) as im:
                rgb = im.convert("RGB")
                arr = np.asarray(rgb, dtype=np.float32) / 255.0
            luma = 0.2126 * arr[..., 0] + 0.7152 * arr[..., 1] + 0.0722 * arr[..., 2]
            mean_y = float(luma.mean())
            # Reject dark or washed-out transitions
            if mean_y < 0.16 or mean_y > 0.86:
                continue
            # Measure sharpness (gradient energy) + mid-frame subject detail + exposure balance
            gx = np.abs(luma[:, 1:] - luma[:, :-1]).mean()
            gy = np.abs(luma[1:, :] - luma[:-1, :]).mean()
            grad = float(gx + gy)
            h, w = luma.shape
            center = luma[h // 5 : 4 * h // 5, w // 5 : 4 * w // 5]
            center_std = float(center.std())
            # Prefer crisp mid-exposed frames with rich center subject texture
            exposure_bonus = 1.0 - abs(mean_y - 0.44)
            score = grad * 6.0 + center_std * 2.5 + exposure_bonus * 0.4
            if score > best_score:
                best_score = score
                best_ts = ts
                best_img = rgb.copy()

    if best_img is None:
        raise RuntimeError("Could not extract any valid video frame from NASA clip")
    return best_img, best_ts


def compute_depth_gradient_proxy(rgb_u8: np.ndarray) -> np.ndarray:
    """Compute a smooth, edge-aware monocular depth-gradient proxy in [0, 1].

    Combines:
      1. Focus/sharpness energy (high local gradient magnitude => closer foreground subject)
      2. Center-weighted subject prior (foreground astronauts centered in EVA prep bay)
      3. Ground-to-ceiling vertical depth ramp
      4. Multi-scale Gaussian smoothing to avoid noisy speckle disparities
    """
    arr = rgb_u8.astype(np.float32) / 255.0
    h, w, _ = arr.shape
    luma = 0.2126 * arr[..., 0] + 0.7152 * arr[..., 1] + 0.0722 * arr[..., 2]

    # Sobel edge/focus magnitude
    gx = np.zeros_like(luma)
    gy = np.zeros_like(luma)
    gx[:, 1:-1] = luma[:, 2:] - luma[:, :-2]
    gy[1:-1, :] = luma[2:, :] - luma[:-2, :]
    grad = np.sqrt(gx * gx + gy * gy)

    # Smooth focus map via PIL GaussianBlur
    grad_img = Image.fromarray(np.clip(grad * 420.0, 0, 255).astype(np.uint8), mode="L")
    focus_near = np.asarray(grad_img.filter(ImageFilter.GaussianBlur(radius=18)), dtype=np.float32) / 255.0

    # Local luminance contrast salience (bright EMU white suit / face stands out from bay background)
    luma_img = Image.fromarray(np.clip(luma * 255.0, 0, 255).astype(np.uint8), mode="L")
    luma_blur = np.asarray(luma_img.filter(ImageFilter.GaussianBlur(radius=24)), dtype=np.float32) / 255.0
    local_salience = np.clip((luma - luma_blur * 0.55) * 0.9 + 0.25, 0.0, 1.0)

    # Smooth geometric prior (bottom/center nearer than top corners)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    yn = yy / max(1.0, float(h - 1))
    xn = (xx / max(1.0, float(w - 1))) - 0.5
    center_blob = np.exp(-(xn * xn) / 0.14 - ((yn - 0.58) ** 2) / 0.26)
    ground_ramp = np.clip(0.18 + 0.52 * yn, 0.0, 1.0)

    depth_raw = 0.36 * focus_near + 0.22 * local_salience + 0.28 * center_blob + 0.14 * ground_ramp
    # Normalize robustly to [0.04, 0.98] and smooth softly
    p05, p95 = np.percentile(depth_raw, [5, 95])
    depth_norm = np.clip((depth_raw - p05) / max(1e-5, p95 - p05), 0.0, 1.0)
    d_pil = Image.fromarray((depth_norm * 255.0).astype(np.uint8), mode="L")
    depth_smooth = np.asarray(d_pil.filter(ImageFilter.GaussianBlur(radius=4)), dtype=np.float32) / 255.0
    return np.clip(depth_smooth, 0.0, 1.0)


def colorize_depth_photographic(depth: np.ndarray) -> np.ndarray:
    """Render depth map in a restrained scientific slate -> steel-teal -> warm-amber ramp (zero neon)."""
    stops_x = np.array([0.0, 0.25, 0.55, 0.82, 1.0], dtype=np.float32)
    stops_r = np.array([18.0, 34.0, 74.0, 186.0, 238.0], dtype=np.float32)
    stops_g = np.array([26.0, 62.0, 118.0, 152.0, 214.0], dtype=np.float32)
    stops_b = np.array([42.0, 92.0, 134.0, 108.0, 164.0], dtype=np.float32)
    r = np.interp(depth, stops_x, stops_r)
    g = np.interp(depth, stops_x, stops_g)
    b = np.interp(depth, stops_x, stops_b)
    return np.clip(np.stack([r, g, b], axis=-1), 0, 255).astype(np.uint8)


def dibr_stereo_pair(rgb_u8: np.ndarray, depth: np.ndarray, max_disp_px: float = 12.0) -> tuple[np.ndarray, np.ndarray, dict[str, float]]:
    """Generate Left and Right eye stereo views via depth-guided horizontal disparity warp."""
    h, w, _ = rgb_u8.shape
    src = rgb_u8.astype(np.float32)
    # Zero-parallax convergence plane at depth = 0.45
    disp = (depth - 0.45) * max_disp_px
    xx = np.arange(w, dtype=np.float32)[None, :]

    def _warp(shift: np.ndarray) -> np.ndarray:
        sample_x = np.clip(xx - shift, 0.0, float(w - 1))
        x0 = np.floor(sample_x).astype(np.int32)
        x1 = np.minimum(x0 + 1, w - 1)
        frac = (sample_x - x0)[..., None]
        rows = np.arange(h, dtype=np.int32)[:, None]
        out = src[rows, x0] * (1.0 - frac) + src[rows, x1] * frac
        return np.clip(out, 0, 255).astype(np.uint8)

    left = _warp(+0.5 * disp)
    right = _warp(-0.5 * disp)
    mean_abs_delta = float(np.abs(left.astype(np.float32) - right.astype(np.float32)).mean())
    metrics = {
        "max_disparity_px": float(max_disp_px),
        "convergence_depth": 0.45,
        "mean_lr_abs_diff_u8": round(mean_abs_delta, 3),
        "depth_min": round(float(depth.min()), 4),
        "depth_max": round(float(depth.max()), 4),
        "depth_mean": round(float(depth.mean()), 4),
    }
    return left, right, metrics


def _aces_filmic(x: np.ndarray) -> np.ndarray:
    a, b, c, d, e = 2.51, 0.03, 2.43, 0.59, 0.14
    return np.clip((x * (a * x + b)) / (x * (c * x + d) + e), 0.0, 1.0)


def apply_photoreal_looks(rgb_u8: np.ndarray) -> list[tuple[str, np.ndarray]]:
    """Apply 4 distinct photographic cinema grades with ACES Filmic roll-off."""
    srgb = np.clip(rgb_u8.astype(np.float32) / 255.0, 0.0, 1.0)
    lin = np.power(srgb, 2.2)

    def _finish(img_lin: np.ndarray) -> np.ndarray:
        mapped = _aces_filmic(np.maximum(img_lin, 0.0))
        out = np.power(np.clip(mapped, 0.0, 1.0), 1.0 / 2.2)
        return np.clip(out * 255.0, 0, 255).astype(np.uint8)

    # 1. ACES Neutral Broadcast (balanced exposure + mild highlight protection)
    l1 = _finish(lin * 1.18)

    # 2. Orbital Tungsten-Cool (ISS/spaceflight aerospace telemetry cool grade)
    cool_gain = np.array([0.92, 1.04, 1.24], dtype=np.float32)[None, None, :]
    l2 = _finish(lin * 1.16 * cool_gain + np.array([0.004, 0.008, 0.015], dtype=np.float32))

    # 3. Kodak 2383 Warm 35mm Cinema (warm highlights, gentle teal-slate shadows)
    warm_gain = np.array([1.22, 1.07, 0.90], dtype=np.float32)[None, None, :]
    shadow_lift = np.array([0.006, 0.012, 0.018], dtype=np.float32)[None, None, :]
    l3 = _finish(lin * 1.15 * warm_gain + shadow_lift)

    # 4. Archival Silver Monochrome (Hasselblad lunar-mission panchromatic contrast)
    gray = 0.26 * lin[..., 0] + 0.62 * lin[..., 1] + 0.12 * lin[..., 2]
    silver = np.stack([gray * 1.03, gray * 1.01, gray * 0.96], axis=-1)
    l4 = _finish(np.power(np.clip(silver * 1.22, 0.0, 4.0), 1.06))

    return [
        ("LOOK 01 · ACES NEUTRAL BROADCAST", l1),
        ("LOOK 02 · ORBITAL COOL TELEMETRY", l2),
        ("LOOK 03 · 35MM KODAK 2383 WARM", l3),
        ("LOOK 04 · ARCHIVAL SILVER MONO", l4),
    ]


def _load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/Library/Fonts/Arial.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def _fit_panel(arr_u8: np.ndarray, target_w: int, target_h: int) -> Image.Image:
    im = Image.fromarray(arr_u8, mode="RGB")
    src_w, src_h = im.size
    scale = max(target_w / src_w, target_h / src_h)
    nw = max(1, int(round(src_w * scale)))
    nh = max(1, int(round(src_h * scale)))
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - target_w) // 2
    top = (nh - target_h) // 2
    return im.crop((left, top, left + target_w, top + target_h))


def _draw_badge(draw: ImageDraw.ImageDraw, x: int, y: int, text: str, font: Any, bg: tuple[int, int, int], fg: tuple[int, int, int]) -> None:
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    pad_x, pad_y = 10, 5
    draw.rounded_rectangle([x, y, x + tw + 2 * pad_x, y + th + 2 * pad_y], radius=6, fill=bg)
    draw.text((x + pad_x, y + pad_y - 1), text, font=font, fill=fg)


def build_proof_sheet() -> dict[str, Any]:
    """Run the full end-to-end download -> extract -> DIBR stereo -> 4-look composite pipeline."""
    mp4_path, clip_info = download_clean_nasa_video()
    hero_img, hero_ts = extract_best_frame(mp4_path, clip_info["duration_sec"])
    hero_u8 = np.asarray(hero_img, dtype=np.uint8)

    depth = compute_depth_gradient_proxy(hero_u8)
    depth_rgb = colorize_depth_photographic(depth)
    left_eye, right_eye, stereo_metrics = dibr_stereo_pair(hero_u8, depth, max_disp_px=12.0)
    looks = apply_photoreal_looks(hero_u8)

    # Build clean 1920x1240 composite sheet (<= 1.2 MiB JPEG)
    canvas_w, canvas_h = 1920, 1240
    canvas = Image.new("RGB", (canvas_w, canvas_h), (14, 18, 26))
    draw = ImageDraw.Draw(canvas)

    f_title = _load_font(26, bold=True)
    f_sub = _load_font(15, bold=False)
    f_label = _load_font(14, bold=True)
    f_small = _load_font(12, bold=True)

    # Header bar
    draw.rectangle([0, 0, canvas_w, 86], fill=(18, 24, 35))
    draw.line([0, 86, canvas_w, 86], fill=(52, 70, 96), width=2)
    draw.text(
        (28, 16),
        "FAMILY-SAFE PUBLIC-DOMAIN HUMAN / AEROSPACE STEREO 3D & 4-LOOK PROOF",
        font=f_title,
        fill=(242, 246, 252),
    )
    draw.text(
        (28, 52),
        (
            f"Source: NASA Public Domain ({NASA_SOURCE['nasa_id']}) · Frame t={hero_ts:.2f}s · "
            f"{clip_info['width']}x{clip_info['height']} · Clip {clip_info['size_mb']:.2f} MB · "
            "100% Clothed NASA Crew-4 B-Roll (Clean Replacement for Neural-Scene-Lab Public Showcase)"
        ),
        font=f_sub,
        fill=(158, 178, 204),
    )
    _draw_badge(draw, canvas_w - 290, 24, "100% FAMILY-SAFE · US GOV PD", f_label, (20, 88, 62), (225, 252, 240))

    # Row 1 (y=106..470): Source Hero Frame (604x340) + Depth Proxy (604x340) + Stereo SBS Pair (604x340)
    pad = 24
    gap = 18
    p_w = (canvas_w - 2 * pad - 2 * gap) // 3  # 612
    p_h = 344
    y_r1 = 106

    # Panel 1: Source
    im_src = _fit_panel(hero_u8, p_w, p_h)
    canvas.paste(im_src, (pad, y_r1))
    draw.rectangle([pad, y_r1, pad + p_w, y_r1 + p_h], outline=(68, 92, 126), width=2)
    _draw_badge(draw, pad + 10, y_r1 + 10, "1. CLEAN NASA SOURCE FRAME", f_small, (12, 18, 28), (240, 246, 255))

    # Panel 2: Depth-Gradient Proxy
    x2 = pad + p_w + gap
    im_dep = _fit_panel(depth_rgb, p_w, p_h)
    canvas.paste(im_dep, (x2, y_r1))
    draw.rectangle([x2, y_r1, x2 + p_w, y_r1 + p_h], outline=(68, 92, 126), width=2)
    _draw_badge(draw, x2 + 10, y_r1 + 10, "2. DEPTH-GRADIENT PROXY (NEAR=AMBER, FAR=SLATE)", f_small, (12, 18, 28), (248, 224, 172))

    # Panel 3: DIBR Stereo 3D Side-by-Side (Left | Right)
    x3 = pad + 2 * (p_w + gap)
    half_w = p_w // 2
    im_l = _fit_panel(left_eye, half_w, p_h)
    im_r = _fit_panel(right_eye, p_w - half_w, p_h)
    canvas.paste(im_l, (x3, y_r1))
    canvas.paste(im_r, (x3 + half_w, y_r1))
    draw.line([x3 + half_w, y_r1, x3 + half_w, y_r1 + p_h], fill=(224, 236, 250), width=2)
    draw.rectangle([x3, y_r1, x3 + p_w, y_r1 + p_h], outline=(68, 92, 126), width=2)
    _draw_badge(
        draw,
        x3 + 10,
        y_r1 + 10,
        f"3. DIBR STEREO 3D SBS (L | R · DISP={stereo_metrics['max_disparity_px']:.0f}PX)",
        f_small,
        (12, 18, 28),
        (154, 224, 252),
    )

    # Row 2 & Row 3: 4-Look Photoreal Grade Matrix (2x2 large panels for clear visual inspection)
    y_sec = y_r1 + p_h + 22
    draw.text(
        (pad, y_sec),
        "4-LOOK PHOTOREAL ACES COLOR-GRADE MATRIX (READY FOR NEURAL-SCENE-LAB PUBLIC SHOWCASE)",
        font=f_label,
        fill=(182, 204, 232),
    )
    y_grid = y_sec + 26
    g_w = (canvas_w - 2 * pad - gap) // 2  # 927
    g_h = 336
    for idx, (look_label, look_arr) in enumerate(looks):
        col = idx % 2
        row = idx // 2
        gx = pad + col * (g_w + gap)
        gy = y_grid + row * (g_h + gap)
        im_look = _fit_panel(look_arr, g_w, g_h)
        canvas.paste(im_look, (gx, gy))
        draw.rectangle([gx, gy, gx + g_w, gy + g_h], outline=(62, 82, 112), width=2)
        _draw_badge(draw, gx + 12, gy + 12, look_label, f_small, (12, 18, 28), (242, 246, 252))

    # Footer telemetry strip
    y_foot = canvas_h - 38
    draw.rectangle([0, y_foot, canvas_w, canvas_h], fill=(18, 24, 35))
    draw.text(
        (pad, y_foot + 10),
        (
            f"Telemetry: Mean L/R Disparity Delta = {stereo_metrics['mean_lr_abs_diff_u8']:.2f} u8 · "
            f"Depth Range = [{stereo_metrics['depth_min']:.2f}, {stereo_metrics['depth_max']:.2f}] · "
            "Tone Mapping = ACES Filmic ODT · Audio = None (Zero TTS) · Public GitHub Safe"
        ),
        font=f_small,
        fill=(146, 168, 196),
    )

    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    out_jpg = OUTPUTS_DIR / "clean_public_domain_stereo_proof.jpg"
    # Save <= 1.2 MiB JPEG
    quality = 90
    while quality >= 72:
        canvas.save(out_jpg, format="JPEG", quality=quality, optimize=True, progressive=True)
        if out_jpg.stat().st_size <= int(1.2 * 1024 * 1024):
            break
        quality -= 4

    out_bytes = out_jpg.stat().st_size
    report = {
        "source": {
            "nasa_id": NASA_SOURCE["nasa_id"],
            "title": NASA_SOURCE["title"],
            "license": NASA_SOURCE["license"],
            "content_safety": NASA_SOURCE["content_safety"],
            "mp4_url": NASA_SOURCE["mp4_url"],
            "source_page": NASA_SOURCE["source_page"],
        },
        "downloaded_clip": clip_info,
        "extracted_frame_sec": hero_ts,
        "stereo_metrics": stereo_metrics,
        "looks_rendered": [lbl for lbl, _ in looks],
        "proof_image": {
            "relpath": "outputs/clean_public_domain_stereo_proof.jpg",
            "width": canvas_w,
            "height": canvas_h,
            "size_bytes": out_bytes,
            "size_mib": round(out_bytes / (1024 * 1024), 3),
            "jpeg_quality": quality,
            "within_1_2_mib_budget": out_bytes <= int(1.2 * 1024 * 1024),
        },
    }
    report_path = OUTPUTS_DIR / "clean_stereo_proof_report.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    rep = build_proof_sheet()
    print(json.dumps(rep, indent=2))
