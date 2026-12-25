#!/usr/bin/env python3
"""Re-read historical GPT-2 receipts. Does not rerun the model."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
XRAY = ROOT / "research" / "synthobs-fractisi-xray-expedition" / "data"
OUT = Path(__file__).resolve().parents[1] / "data" / "historical_receipt_check.json"

first = json.loads((XRAY / "real_xray_empirical_report.2026-12-14.json").read_text())
later = json.loads((XRAY / "real_xray_empirical_report.induction-v2.json").read_text())
see = json.loads((XRAY / "see_inside_report.json").read_text())
rhyme = json.loads((XRAY / "rhyme_visibility_report.json").read_text())

check = {
    "schema": "fsi-inside-ai-001-historical-check/v1",
    "note": "These values are read from saved receipts. This script does not rerun GPT-2.",
    "firstBoard": {
        "receipt": "research/synthobs-fractisi-xray-expedition/data/real_xray_empirical_report.2026-12-14.json",
        "seed": first["seed"],
        "modelId": first["modelId"],
        "spearmanGateway": first["P1"]["spearmanGateway"],
        "spearmanFlat": first["P1"]["spearmanFlat"],
        "topFiveOverlap": first["P1"]["gatewayTopOverlap"],
        "flatTopOverlap": first["P1"]["flatTopOverlap"],
        "holdAccuracy": first["D0"]["holdAccuracy"],
        "ablationTopHead": first["P2"]["topHead"],
        "ablationBottomHead": first["P2"]["bottomHead"],
        "ablationTop": first["P2"]["absDeltaTop"],
        "ablationBottom": first["P2"]["absDeltaBottom"],
        "contested": first["P3"]["contested"],
        "contestedPredictedWinner": first["P3"]["predictedWinner"],
        "contestedMeasuredWinner": first["P3"]["measuredWinner"],
        "contestedTop": first["P3"]["absDeltaA"],
        "contestedOther": first["P3"]["absDeltaB"],
        "flatTop": first["P1"]["flatTop"],
        "gatewayTop": first["P1"]["gatewayTop"],
        "gatewayEqualsFlat": first["P1"]["spearmanGateway"] == first["P1"]["spearmanFlat"],
        "flatTopEqualsGatewayTop": first["P1"]["flatTop"] == first["P1"]["gatewayTop"],
        "reuseRule": "The ranking numbers are present. FractiSI and the flat forecast tied, so this board is not evidence that FractiSI saw farther.",
    },
    "laterInductionBoard": {
        "receipt": "research/synthobs-fractisi-xray-expedition/data/real_xray_empirical_report.induction-v2.json",
        "spearmanFlat": later["P1"]["spearmanFlat"],
        "spearmanGateway": later["P1"]["spearmanGateway"],
        "beatsFlat": later["P1"]["beatsFlat"],
    },
    "seeInsideBookText": {
        "receipt": "research/synthobs-fractisi-xray-expedition/data/see_inside_report.json",
        "question": see["question"],
        "spearmanFlat": see["comparison"]["spearmanFlat"],
        "spearmanGateway": see["comparison"]["spearmanGateway"],
        "beatsFlat": see["comparison"]["beatsFlat"],
    },
    "rhymeVisibility": {
        "receipt": "research/synthobs-fractisi-xray-expedition/data/rhyme_visibility_report.json",
        "question": rhyme["question"],
        "rhymeHits": rhyme["recognition"]["rhymeHits"],
        "lexicalHits": rhyme["recognition"]["lexicalHits"],
        "n": rhyme["recognition"]["n"],
        "rhymeMean": rhyme["transfer"]["means"]["rhyme"],
        "lexicalMean": rhyme["transfer"]["means"]["lexical"],
        "flatMean": rhyme["transfer"]["means"]["flat"],
        "beatsBestBaseline": rhyme["transfer"]["rhymeMinusBestBaseline"]["beats"],
    },
}

OUT.write_text(json.dumps(check, indent=2) + "\n")
print(json.dumps(check, indent=2))
