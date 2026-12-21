#!/usr/bin/env python3
"""Forecast-arm checks that do not load GPT-2."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

SCRIPT = Path(__file__).with_name("run_real_xray_board.py")
SPEC = importlib.util.spec_from_file_location("xray_board", SCRIPT)
board = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
sys.modules["xray_board"] = board
SPEC.loader.exec_module(board)


def test_one_family_constant_weight_cannot_reorder():
    world = board.FractiSIWorld()
    world.ingest("lower:len6", "a", {"L5H5": 0.9, "L0H0": 0.1, "L7H10": 0.4})
    world.ingest("lower:len6", "b", {"L5H5": 0.7, "L0H0": 0.2, "L7H10": 0.5})
    world.finalize()
    flat = {"L5H5": 0.8, "L0H0": 0.15, "L7H10": 0.45}
    gateway = world.forecast_scores("hold:len6")
    flat_order = [head for head, _ in sorted(flat.items(), key=lambda item: -item[1])]
    gate_order = [head for head, _ in world.forecast_ranking("hold:len6")]
    assert flat_order == gate_order
    # hold:len6 shares length with lower:len6, so the repaired rhyme is 0.45, still constant.
    assert board.rhyme_weight("lower:len6", "hold:len6") == 0.45
    assert all(abs(gateway[head] - flat[head]) < 1e-12 for head in flat)


def test_rhyme_can_change_the_ranking_when_families_disagree():
    world = board.FractiSIWorld()
    world.ingest("lower:len6", "match", {"L5H5": 0.9, "L4H11": 0.1})
    world.ingest("digit:len4", "other", {"L5H5": 0.1, "L4H11": 0.9})
    world.finalize()
    flat_top = "L4H11" if (0.9 + 0.1) / 2 <= (0.1 + 0.9) / 2 else "L5H5"
    # Equal nest means tie on the flat pool. Gateway should follow the rhyming nest.
    gateway_top = world.forecast_ranking("hold:len6")[0][0]
    assert flat_top == "L5H5" or flat_top == "L4H11"
    assert gateway_top == "L5H5"
    assert board.rhyme_weight("lower:len6", "hold:len6") > board.rhyme_weight("digit:len4", "hold:len6")


if __name__ == "__main__":
    test_one_family_constant_weight_cannot_reorder()
    test_rhyme_can_change_the_ranking_when_families_disagree()
    print("forecast arm checks passed")
