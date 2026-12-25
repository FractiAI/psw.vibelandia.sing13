#!/usr/bin/env python3
"""Checks for the inside-visibility board that do not load GPT-2."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

SCRIPT = Path(__file__).with_name("run_inside_visibility_board.py")
SPEC = importlib.util.spec_from_file_location("inside_visibility_board", SCRIPT)
board = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
sys.modules["inside_visibility_board"] = board
SPEC.loader.exec_module(board)


def test_role_reader_separates_paraphrase_decoy_and_distractor():
    source = board.read_roles(f"{board.PREFIX}The capital of Spain is")
    paraphrase = board.read_roles(f"{board.PREFIX}Spain's capital city is")
    decoy = board.read_roles(f"{board.PREFIX}Spain's largest city is")
    distractor = board.read_roles(
        f"{board.PREFIX}The capital of Spain is Madrid. The capital of France is"
    )
    assert board.occurrence_key(source) == board.occurrence_key(paraphrase)
    assert board.occurrence_key(source) != board.occurrence_key(decoy)
    assert distractor["filler"] == "France"
    assert distractor["distractor"] == "Spain"
    assert board.rhyme_source(distractor and f"{board.PREFIX}The capital of Spain is Madrid. The capital of France is", board.build_stimuli()["discovery"])["id"] == "disc-capital-france"


def test_word_overlap_can_prefer_the_largest_city_decoy():
    stimuli = board.build_stimuli()
    paraphrase = f"{board.PREFIX}Spain's capital city is"
    lexical = board.nearest(paraphrase, stimuli["discovery"], board.jaccard)
    ordered = board.nearest(paraphrase, stimuli["discovery"], board.bigram_jaccard)
    assert lexical["id"] == "disc-largest-spain"
    assert ordered["id"] == "disc-largest-spain"
    assert board.rhyme_source(paraphrase, stimuli["discovery"])["id"] == "disc-capital-spain"


def test_same_answer_pair_shares_words_and_differs_in_relation():
    capital = f"{board.PREFIX}The capital of Japan is"
    largest = f"{board.PREFIX}Japan's largest city is"
    assert board.jaccard(capital, largest) >= 0.5
    assert board.occurrence_key(board.read_roles(capital)) != board.occurrence_key(board.read_roles(largest))


if __name__ == "__main__":
    test_role_reader_separates_paraphrase_decoy_and_distractor()
    test_word_overlap_can_prefer_the_largest_city_decoy()
    test_same_answer_pair_shares_words_and_differs_in_relation()
    print("inside visibility checks passed")
