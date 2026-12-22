#!/usr/bin/env python3
"""Checks for the visibility board that do not load GPT-2."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

SCRIPT = Path(__file__).with_name("run_visibility_board.py")
SPEC = importlib.util.spec_from_file_location("visibility_board", SCRIPT)
board = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
sys.modules["visibility_board"] = board
SPEC.loader.exec_module(board)


def test_hidden_mask_is_half_and_stable():
    keys = [f"L{layer}H{head}" for layer in range(12) for head in range(12)]
    first = board.hidden_mask(keys, 7)
    second = board.hidden_mask(keys, 7)
    assert first == second
    assert len(first) == 72
    assert len(set(first)) == 72
    assert board.hidden_mask(keys, 8) != first


def test_shift_uses_later_windows():
    windows = []
    for index in range(40):
        family = "narration" if index % 2 == 0 else "dialogue"
        windows.append({"family": family, "offset": index * 32, "text": family, "tokenIds": [1, 2], "nTokens": 2})
    split = board.split_shift(windows, 4)
    assert all(row["offset"] < 20 * 32 for row in split["train"])
    assert all(row["offset"] >= 20 * 32 for row in split["hold"])
    assert len(split["train"]) == 8
    assert len(split["hold"]) == 8


def test_beats_requires_interval_above_zero():
    assert board.beats(0.2, 0.01) is True
    assert board.beats(0.2, -0.01) is False
    assert board.beats(0.0, 0.01) is False


if __name__ == "__main__":
    test_hidden_mask_is_half_and_stable()
    test_shift_uses_later_windows()
    test_beats_requires_interval_above_zero()
    print("visibility checks passed")
