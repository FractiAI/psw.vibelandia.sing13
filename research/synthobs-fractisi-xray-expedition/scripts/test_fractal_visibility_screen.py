#!/usr/bin/env python3
"""Check the saved fractal-visibility receipt. This test does not reload the model."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = json.loads((ROOT / "data" / "fractal_visibility_report.json").read_text())


def main():
    assert REPORT["shortAnswer"] == "No"
    assert REPORT["eligibleCases"] == 0
    assert REPORT["fractalHoldoutScored"] is False
    assert REPORT["weekday"]["correct"] == 23
    assert REPORT["weekday"]["n"] == 49
    assert REPORT["weekday"]["holdoutCorrect"] == 5
    assert REPORT["weekday"]["inputDayProbeHoldout"] == 1.0
    assert REPORT["weekday"]["finalLensMatchesAnsweredDayHoldout"] == 1.0
    assert REPORT["weekday"]["eligible"] is False
    assert REPORT["icl"]["holdoutCorrect"] == 8
    assert REPORT["icl"]["bestDemoProbeHoldout"] == 1.0
    assert REPORT["icl"]["bestQueryProbeHoldout"] == 1.0
    assert REPORT["icl"]["eligible"] is False
    assert REPORT["monthSample"]["entered"] is False
    print("fractal visibility receipt ok")


if __name__ == "__main__":
    main()
