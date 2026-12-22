#!/usr/bin/env python3
"""Checks for the rhyme-visibility board that do not load GPT-2."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

SCRIPT = Path(__file__).with_name("run_rhyme_visibility_board.py")
SPEC = importlib.util.spec_from_file_location("rhyme_visibility_board", SCRIPT)
board = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
sys.modules["rhyme_visibility_board"] = board
SPEC.loader.exec_module(board)


def test_role_reader_matches_paraphrase_and_rejects_decoy():
    source = board.read_roles(f"{board.PREFIX}The capital of Spain is")
    paraphrase = board.read_roles(f"{board.PREFIX}Spain's capital city is")
    decoy = board.read_roles(f"{board.PREFIX}Spain's largest city is")
    assert board.occurrence_key(source) == board.occurrence_key(paraphrase)
    assert board.occurrence_key(source) != board.occurrence_key(decoy)


def test_role_swap_is_a_different_occurrence():
    left = board.read_roles("When Mary and John went to the store, John gave a drink to")
    right = board.read_roles("When John and Mary went to the store, Mary gave a drink to")
    assert left["filler"] == "John->Mary"
    assert right["filler"] == "Mary->John"
    assert board.occurrence_key(left) != board.occurrence_key(right)
    assert board.jaccard(
        "When Mary and John went to the store, John gave a drink to",
        "When John and Mary went to the store, Mary gave a drink to",
    ) >= 0.5


def test_lexical_neighbor_can_prefer_the_decoy():
    stimuli = board.build_stimuli()
    paraphrase = f"{board.PREFIX}Spain's capital city is"
    neighbor = board.lexical_neighbor(paraphrase, stimuli["discovery"])
    source = board.rhyme_source(paraphrase, stimuli["discovery"])
    assert source is not None and source["id"] == "disc-capital-spain"
    assert neighbor["id"] != source["id"]


def test_beats_requires_interval_above_zero():
    assert board.beats(0.2, 0.01) is True
    assert board.beats(0.2, -0.01) is False
    assert board.beats(0.0, 0.01) is False


if __name__ == "__main__":
    test_role_reader_matches_paraphrase_and_rejects_decoy()
    test_role_swap_is_a_different_occurrence()
    test_lexical_neighbor_can_prefer_the_decoy()
    test_beats_requires_interval_above_zero()
    print("rhyme visibility checks passed")
