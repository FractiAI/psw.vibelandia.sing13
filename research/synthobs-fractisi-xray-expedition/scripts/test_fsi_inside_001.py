#!/usr/bin/env python3
"""Checks for FSI-INSIDE-001 that do not load GPT-2."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

SCRIPT = Path(__file__).with_name("run_fsi_inside_001.py")
SPEC = importlib.util.spec_from_file_location("fsi_inside_001", SCRIPT)
board = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
sys.modules["fsi_inside_001"] = board
SPEC.loader.exec_module(board)


def test_roles_separate_policies_and_holdout_countries():
    forward = board.read_roles(f"{board.PREFIX}The capital of Spain is")
    reverse = board.read_roles(f"{board.PREFIX}Madrid is the capital of")
    para = board.read_roles(f"{board.PREFIX}Spain's capital city is")
    hold = board.read_roles(f"{board.PREFIX}The capital of Portugal is")
    assert forward["policy"] == "forward" and forward["country"] == "Spain"
    assert reverse["policy"] == "reverse" and reverse["country"] == "Spain"
    assert para["policy"] == "forward" and para["country"] == "Spain"
    assert hold["country"] == "Portugal"
    discovery = board.build_stimuli()["discovery"]
    assert board.rhyme_match(f"{board.PREFIX}Spain's capital city is", discovery)["id"] == "disc-fwd-spain"
    assert board.rhyme_match(f"{board.PREFIX}The capital of Portugal is", discovery) is None
    lexical = board.nearest(f"{board.PREFIX}Lisbon is the capital of", discovery)
    assert lexical["policy"] == "reverse"
    forward = board.nearest(f"{board.PREFIX}The capital of Portugal is", discovery)
    assert forward["policy"] == "forward"


def test_holdout_countries_are_absent_from_discovery():
    stimuli = board.build_stimuli()
    discovery_countries = {row["country"] for row in stimuli["discovery"]}
    holdout_countries = {row["country"] for row in stimuli["unseen"]}
    assert discovery_countries.isdisjoint(holdout_countries)
    assert len(stimuli["paraphrase"]) == 12
    assert len(stimuli["unseen"]) == 12


if __name__ == "__main__":
    test_roles_separate_policies_and_holdout_countries()
    test_holdout_countries_are_absent_from_discovery()
    print("fsi inside 001 checks passed")
