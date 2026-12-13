#!/usr/bin/env python3
"""Optional LeWorldModel bridge for FractiSI harness.

Default CI does NOT require this file to succeed.
Install lucas-maes/le-wm + deps, then:
  set LEWM_PYTHON=1
  node scripts/run_empirical_pipeline.mjs

Protocol: JSON on stdin → JSON on stdout.
Ops: ping | encode | predict | plan

Replace stub bodies with real LeWM encode/predict/CEM planning when checkpoints are local.
"""
from __future__ import annotations

import json
import sys


def main() -> None:
    req = json.load(sys.stdin)
    op = req.get("op")
    if op == "ping":
        json.dump({"ok": True, "engine": "lewm_bridge_stub", "note": "replace with real LeWM"}, sys.stdout)
        return
    # Stub echoes structured fields so the Node harness can detect bridge presence.
    if op == "encode":
        obs = req.get("obs") or {}
        json.dump({"ok": True, "latent": [0.0] * 16, "structured": obs, "method": "lewm_python_bridge"}, sys.stdout)
        return
    if op == "predict":
        structured = req.get("structured") or {}
        json.dump({"ok": True, "latent": [0.0] * 16, "structured": structured, "confidence": 0.5, "method": "lewm_python_bridge"}, sys.stdout)
        return
    if op == "plan":
        json.dump({"ok": True, "actions": [], "method": "lewm_python_bridge", "steps": 0}, sys.stdout)
        return
    json.dump({"ok": False, "error": f"unknown op {op}"}, sys.stdout)
    sys.exit(1)


if __name__ == "__main__":
    main()
