#!/usr/bin/env python3
"""Checks for the see-inside board that do not load GPT-2."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

SCRIPT = Path(__file__).with_name("run_see_inside_board.py")
SPEC = importlib.util.spec_from_file_location("see_inside_board", SCRIPT)
board = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
sys.modules["see_inside_board"] = board
SPEC.loader.exec_module(board)


def test_family_rule():
    assert board.window_family("It is a truth universally acknowledged.") == "narration"
    assert board.window_family("“Do not you want to know who has taken it?”") == "dialogue"
    assert board.rhyme_weight("dialogue", "dialogue") == 1.0
    assert board.rhyme_weight("narration", "dialogue") == 0.45


def test_one_family_cannot_reorder():
    world = board.FractiSIWorld()
    world.ingest("narration", "a", {"L5H5": 0.9, "L0H0": 0.1})
    world.ingest("narration", "b", {"L5H5": 0.7, "L0H0": 0.2})
    world.finalize()
    flat = {"L5H5": 0.8, "L0H0": 0.15}
    gateway = world.forecast_scores("narration")
    assert all(abs(gateway[head] - flat[head]) < 1e-12 for head in flat)


def test_rhyme_can_change_the_ranking_when_families_disagree():
    world = board.FractiSIWorld()
    world.ingest("dialogue", "match", {"L5H5": 0.9, "L4H11": 0.1})
    world.ingest("narration", "other", {"L5H5": 0.1, "L4H11": 0.9})
    world.finalize()
    gateway_top = world.forecast_ranking("dialogue")[0][0]
    assert gateway_top == "L5H5"
    flat_dialogue = (0.9 + 0.1) / 2
    flat_other = (0.1 + 0.9) / 2
    assert flat_dialogue == flat_other


def test_source_checksum():
    assert board.sha256_file(board.SOURCE) == board.SOURCE_SHA256


if __name__ == "__main__":
    test_family_rule()
    test_one_family_cannot_reorder()
    test_rhyme_can_change_the_ranking_when_families_disagree()
    test_source_checksum()
    print("see-inside checks passed")
