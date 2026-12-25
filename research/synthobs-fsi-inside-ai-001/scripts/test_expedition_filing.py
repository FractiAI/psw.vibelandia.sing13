#!/usr/bin/env python3
"""Check the filed expedition status against the saved historical receipt."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
check = json.loads((ROOT / "data" / "historical_receipt_check.json").read_text())
audit = json.loads((ROOT / "data" / "repository_audit.json").read_text())
configs = json.loads((ROOT / "configs" / "experiments.json").read_text())
paper = (ROOT.parents[1] / "docs" / "SYNTHOBS_FSI_INSIDE_AI_001_EGS_2026-12.md").read_text()
charter = (ROOT / "CHARTER.md").read_text()

assert check["firstBoard"]["spearmanGateway"] == 0.9628
assert check["firstBoard"]["spearmanFlat"] == 0.9628
assert check["firstBoard"]["gatewayEqualsFlat"] is True
assert check["firstBoard"]["flatTopEqualsGatewayTop"] is True
assert check["firstBoard"]["holdAccuracy"] == 0.9583
assert check["firstBoard"]["ablationTop"] == 12.4241
assert check["firstBoard"]["ablationBottom"] == 2.7153
assert check["laterInductionBoard"]["beatsFlat"] is False
assert check["seeInsideBookText"]["beatsFlat"] is False
assert check["seeInsideBookText"]["spearmanFlat"] == 0.8088
assert check["seeInsideBookText"]["spearmanGateway"] == 0.8085
assert check["rhymeVisibility"]["rhymeHits"] == 12
assert check["rhymeVisibility"]["lexicalHits"] == 6
assert check["rhymeVisibility"]["beatsBestBaseline"] is False
assert audit["measuredAnswer"] == "No"
assert configs["status"] == "not_run"
assert all(item["status"] == "not_run" for item in configs["experiments"])
assert len(configs["experiments"]) == 9
assert "**Short answer: No.**" in paper
assert "0.9628" in paper
assert "YES — as a testable research hypothesis, not yet an established result." in charter
assert "not yet an established result" in charter
print("expedition filing check passed")
