#!/usr/bin/env python3
"""Check the saved visibility-suite receipt. This test does not reload the model."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = json.loads((ROOT / "data" / "visibility_suite_report.json").read_text())
SEAL = json.loads((ROOT / "data" / "visibility_suite_seal.json").read_text())


def main():
    assert SEAL["sealedAt"] == "2026-12-22T19:05:17Z"
    assert SEAL["shortAnswerForecast"] == "No"
    assert REPORT["sealedAt"] == SEAL["sealedAt"]
    assert REPORT["shortAnswer"] == "No"
    assert REPORT["eligibleCases"] == []
    assert REPORT["fractalVisibilityScored"] is False
    assert REPORT["positiveControl"]["correct"] == 23
    assert REPORT["positiveControl"]["holdoutCorrect"] == 5
    assert REPORT["positiveControl"]["inputDayProbeHoldout"] == 1.0
    assert REPORT["positiveControl"]["inputDayLensBestHoldout"] == 1.0
    assert REPORT["positiveControl"]["finalLensMatchesAnsweredDayHoldout"] == 1.0
    assert REPORT["positiveControl"]["eligible"] is False
    assert REPORT["weekBoundary"]["capable"] is False
    assert REPORT["fewShot"]["holdoutCorrect"] == 8
    assert REPORT["fewShot"]["queryProbeHoldout"] == 1.0
    assert REPORT["hiddenRule"]["entered"] == "add-one-or-double"
    assert REPORT["hiddenRule"]["queryProbeHoldout"] == 1.0
    assert REPORT["hiddenRule"]["eligible"] is False
    assert REPORT["sameReferent"]["capable"] is False
    assert REPORT["upcomingCorrectness"]["currentToolsSeeFact"] is True
    assert REPORT["upcomingCorrectness"]["tools"]["lensBalanced"] >= 0.7
    assert REPORT["calibration"]["inputDayFractal"]["repeatingHoldout"] < 0.7
    assert REPORT["calibration"]["fewShotFractal"]["repeatingHoldout"] >= 0.7
    print("visibility suite receipt ok")


if __name__ == "__main__":
    main()
