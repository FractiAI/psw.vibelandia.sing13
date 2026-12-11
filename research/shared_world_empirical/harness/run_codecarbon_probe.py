#!/usr/bin/env python3
"""Wrap the Node fixture harness with CodeCarbon (process energy proxy)."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from codecarbon import EmissionsTracker

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "processed_results" / "codecarbon-probe.json"
NODE = ROOT / "harness" / "run_experiment.mjs"


def main() -> int:
    tracker = EmissionsTracker(
        project_name="fractisi-fwm-shared-world-empirical",
        output_dir=str(ROOT / "processed_results"),
        log_level="error",
        save_to_file=False,
        measure_power_secs=1,
    )
    tracker.start()
    proc = subprocess.run(
        ["node", str(NODE)],
        cwd=str(ROOT.parents[1]),
        capture_output=True,
        text=True,
    )
    emissions = tracker.stop()
    report = {
        "honesty": (
            "CodeCarbon process-energy proxy around Node fixture harness. "
            "Not MLCommons Power / facility water-cooling attestation. "
            "Host-local estimate only."
        ),
        "nodeExit": proc.returncode,
        "emissionsKgCO2eq": emissions,
        "codecarbonVersion": __import__("codecarbon").__version__,
        "command": "node research/shared_world_empirical/harness/run_experiment.mjs",
    }
    OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return proc.returncode


if __name__ == "__main__":
    sys.exit(main())
