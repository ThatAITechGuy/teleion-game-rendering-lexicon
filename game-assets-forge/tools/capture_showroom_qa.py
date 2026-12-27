#!/usr/bin/env python3
"""Headless Chrome 1280x720 Showroom Visual QA & Photoreal Setpoint Evaluator Runner.

Serves `showroom/` on an ephemeral localhost port, captures crisp 1280x720 WebGL2
screenshots for all 3 hero 3D game assets:
  - qa/qa_tank.png         (M1-A4 Main Battle Tank, Desert Noon rig)
  - qa/qa_supercar.png     (Apex GT3 Carbon Supercar, Wet Tarmac Dusk rig)
  - qa/qa_fighter_jet.png  (F-29 Supersonic Stealth Fighter Jet, Hangar Rim rig)
and runs the Teleion Photoreal Setpoint Evaluator on each frame, saving
`qa/showroom_qa_report.json`.
"""

from __future__ import annotations

import functools
import http.server
import importlib.util
import json
import shutil
import socketserver
import subprocess
import sys
import threading
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
SHOWROOM_DIR = ROOT_DIR / "showroom"
QA_DIR = ROOT_DIR / "qa"

CAPTURES = (
    {
        "asset": "tank",
        "rig": "desert",
        "filename": "qa_tank.png",
        "label": "M1-A4 Main Battle Tank (Desert Noon ACES)",
    },
    {
        "asset": "supercar",
        "rig": "tarmac",
        "filename": "qa_supercar.png",
        "label": "Apex GT3 Carbon Supercar (Wet Tarmac Dusk ACES)",
    },
    {
        "asset": "jet",
        "rig": "hangar",
        "filename": "qa_fighter_jet.png",
        "label": "F-29 Stealth Fighter Jet (Hangar Rim ACES)",
    },
)


def find_chrome_binary() -> str:
    candidates = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        shutil.which("google-chrome") or "",
        shutil.which("chromium") or "",
    ]
    for cand in candidates:
        if cand and Path(cand).exists():
            return cand
    raise FileNotFoundError("Google Chrome / Chromium binary not found for headless screenshot QA")


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return


def _load_photoreal_evaluator() -> Any | None:
    eval_path = ROOT_DIR.parent / "teleion-photoreal-lab" / "engine" / "photoreal_setpoint_evaluator.py"
    if not eval_path.exists():
        return None
    spec = importlib.util.spec_from_file_location("photoreal_setpoint_evaluator", eval_path)
    if spec is None or spec.loader is None:
        return None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def capture_all() -> dict[str, Any]:
    chrome = find_chrome_binary()
    QA_DIR.mkdir(parents=True, exist_ok=True)

    handler = functools.partial(_QuietHandler, directory=str(SHOWROOM_DIR))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()

    evaluator = _load_photoreal_evaluator()
    results: list[dict[str, Any]] = []

    try:
        for cap in CAPTURES:
            out_png = QA_DIR / cap["filename"]
            url = (
                f"http://127.0.0.1:{port}/Open.html"
                f"?asset={cap['asset']}&rig={cap['rig']}&mode=final&spin=0&hud=minimal"
            )
            cmd = [
                chrome,
                "--headless=new",
                "--disable-gpu-sandbox",
                "--ignore-gpu-blocklist",
                "--enable-webgl",
                "--use-gl=angle",
                "--window-size=1280,720",
                "--force-device-scale-factor=1",
                "--virtual-time-budget=4500",
                f"--screenshot={out_png}",
                url,
            ]
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60, check=False)
            if proc.returncode != 0 or not out_png.exists() or out_png.stat().st_size < 10_000:
                raise RuntimeError(
                    f"Headless Chrome failed for {cap['filename']} (rc={proc.returncode}): {proc.stderr[:400]}"
                )

            entry: dict[str, Any] = {
                "asset": cap["asset"],
                "rig": cap["rig"],
                "label": cap["label"],
                "relpath": f"qa/{cap['filename']}",
                "size_bytes": out_png.stat().st_size,
            }
            if evaluator is not None:
                ev = evaluator.evaluate_image(out_png, label=cap["label"])
                entry["photoreal_eval"] = {
                    "verdict": ev["verdict"],
                    "photoreal_score": ev["photoreal_score"],
                    "natural_spectral_slope": ev["natural_spectral_slope"],
                    "spectral_fit_r2": ev["spectral_fit_r2"],
                    "lowpoly_facet_risk": ev["lowpoly_facet_risk"],
                    "synthetic_fractal_risk": ev["synthetic_fractal_risk"],
                    "exposure_and_aces_score": ev["exposure_and_aces_score"],
                    "micro_detail_energy": ev["micro_detail_energy"],
                    "verdict_reasons": ev.get("verdict_reasons", []),
                }
            results.append(entry)
    finally:
        httpd.shutdown()
        httpd.server_close()

    report = {
        "schema": "teleion.showroom_qa_report.v1",
        "resolution": "1280x720",
        "captures_count": len(results),
        "all_photoreal_pass": all(
            r.get("photoreal_eval", {}).get("verdict", "").startswith("PASS")
            for r in results
        ) if evaluator is not None else None,
        "captures": results,
    }
    report_path = QA_DIR / "showroom_qa_report.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    rep = capture_all()
    print(json.dumps(rep, indent=2))
    if rep.get("all_photoreal_pass") is False:
        sys.exit(1)
