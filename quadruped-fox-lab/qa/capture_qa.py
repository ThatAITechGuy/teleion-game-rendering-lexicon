#!/usr/bin/env python3
"""Headless Chrome Visual QA, Console-Error Audit, and Photorealism Verifier for Open.html."""

from __future__ import annotations

import functools
import http.server
import json
import os
import re
import shutil
import socketserver
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
QA_DIR = ROOT / "qa"

CHROME_CANDIDATES = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    shutil.which("google-chrome") or "",
    shutil.which("chromium") or "",
)


def find_chrome() -> str:
    for cand in CHROME_CANDIDATES:
        if cand and Path(cand).exists():
            return cand
    raise FileNotFoundError("Google Chrome / Chromium binary not found.")


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return


def start_local_server(directory: Path) -> tuple[socketserver.TCPServer, int]:
    handler = functools.partial(_QuietHandler, directory=str(directory))
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, port


def capture_shot(
    chrome: str,
    url: str,
    out_png: Path,
    *,
    width: int = 1280,
    height: int = 720,
    virtual_budget_ms: int = 3500,
) -> dict[str, Any]:
    """Capture a headless Chrome WebGL2 screenshot and verify DOM readiness + 0 JS errors."""
    base_flags = [
        chrome,
        "--headless=new",
        "--no-sandbox",
        "--disable-gpu-sandbox",
        "--enable-webgl",
        "--ignore-gpu-blocklist",
        f"--window-size={width},{height}",
        "--hide-scrollbars",
        f"--virtual-time-budget={virtual_budget_ms}",
    ]

    # 1. Capture high-res PNG screenshot
    shot_cmd = base_flags + [f"--screenshot={out_png}", url]
    shot_proc = subprocess.run(shot_cmd, capture_output=True, text=True, timeout=45)

    # 2. Dump DOM after WebGL2 render loop to verify __qaStatus & zero uncaught console errors
    dom_cmd = base_flags + ["--dump-dom", url]
    dom_proc = subprocess.run(dom_cmd, capture_output=True, text=True, timeout=45)

    dom_html = dom_proc.stdout
    m_status = re.search(r'id="qa-status"[^>]*>', dom_html)
    status_tag = m_status.group(0) if m_status else ""

    def _attr(name: str, default: str = "") -> str:
        m = re.search(rf'data-{name}="([^"]*)"', status_tag)
        return m.group(1) if m else default

    js_error_count = int(_attr("errors", "-1") or "-1")
    ready_flag = _attr("ready", "0") == "1"
    rendered_frames = int(_attr("frames", "0") or "0")
    active_gait = _attr("gait", "unknown")
    error_log = _attr("error-log", "")

    # Also inspect Chrome stderr for explicit JS console exceptions (CONSOLE "Uncaught" / "ERROR:CONSOLE")
    stderr_lines = (shot_proc.stderr + "\n" + dom_proc.stderr).splitlines()
    console_errors = [
        ln.strip()
        for ln in stderr_lines
        if ("CONSOLE" in ln and ("Error" in ln or "Uncaught" in ln or "TypeError" in ln or "ReferenceError" in ln))
        and "DEPRECATED" not in ln
    ]

    return {
        "url": url,
        "output": out_png.name,
        "exists": out_png.exists(),
        "bytes": out_png.stat().st_size if out_png.exists() else 0,
        "screenshot_exit_code": shot_proc.returncode,
        "dom_ready": ready_flag,
        "rendered_frames": rendered_frames,
        "active_gait": active_gait,
        "js_error_count": js_error_count,
        "js_error_log": error_log,
        "chrome_console_errors": console_errors,
    }


def main() -> int:
    chrome = find_chrome()
    QA_DIR.mkdir(parents=True, exist_ok=True)
    httpd, port = start_local_server(ROOT)

    try:
        shots = [
            (
                "trot",
                f"http://127.0.0.1:{port}/Open.html?qa=1&gait=trot&speed=0.56&slope=6&phase=0.22&hud=compact",
                QA_DIR / "qa_fox_trot.png",
            ),
            (
                "gallop",
                f"http://127.0.0.1:{port}/Open.html?qa=1&gait=gallop&speed=0.92&slope=-6&phase=0.18&hud=compact",
                QA_DIR / "qa_fox_gallop.png",
            ),
        ]

        results: dict[str, Any] = {"shots": {}}
        for name, url, out_png in shots:
            print(f"Capturing {name} -> {out_png.name} ...")
            res = capture_shot(chrome, url, out_png)
            results["shots"][name] = res
            print(
                f"  ready={res['dom_ready']} frames={res['rendered_frames']} "
                f"js_errors={res['js_error_count']} console_errors={len(res['chrome_console_errors'])} "
                f"size={res['bytes'] // 1024} KB"
            )
    finally:
        httpd.shutdown()
        httpd.server_close()

    # Optional photorealism evaluation if sibling teleion-photoreal-lab is present
    photoreal_script = ROOT.parent / "teleion-photoreal-lab" / "engine" / "photoreal_setpoint_evaluator.py"
    if photoreal_script.exists():
        results["photoreal_eval"] = {}
        for name in ("trot", "gallop"):
            png_path = QA_DIR / f"qa_fox_{name}.png"
            proc = subprocess.run(
                [sys.executable, str(photoreal_script), str(png_path), "--json", "--label", png_path.name],
                capture_output=True,
                text=True,
                timeout=30,
            )
            if proc.stdout.strip():
                ev = json.loads(proc.stdout)
                results["photoreal_eval"][name] = ev
                print(
                    f"  Photoreal [{name}]: {ev['verdict']} score={ev['photoreal_score']}/100 "
                    f"beta={ev['natural_spectral_slope']} lowpoly_risk={ev['lowpoly_facet_risk']} "
                    f"fractal_risk={ev['synthetic_fractal_risk']} aces={ev['exposure_and_aces_score']}"
                )

    # Optional antipattern gate evaluation if sibling teleion-creative-qa is present
    gate_script = ROOT.parent / "teleion-creative-qa" / "engine" / "antipattern_gate.py"
    if gate_script.exists():
        proc = subprocess.run(
            [sys.executable, str(gate_script), "--scan-code", str(ROOT)],
            capture_output=True,
            text=True,
            timeout=30,
        )
        results["antipattern_gate"] = {
            "exit_code": proc.returncode,
            "summary": proc.stdout.strip().splitlines()[-8:] if proc.stdout.strip() else [],
        }
        print(f"  Antipattern Gate exit_code={proc.returncode}")

    report_path = QA_DIR / "qa_report.json"
    report_path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {report_path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
