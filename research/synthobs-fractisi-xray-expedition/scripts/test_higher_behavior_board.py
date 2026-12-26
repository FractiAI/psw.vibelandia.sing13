#!/usr/bin/env python3
import importlib.util
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "higher_behavior", Path(__file__).with_name("run_higher_behavior_board.py")
)
board = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(board)


def test_classifier_reads_behavior_from_the_answer():
    assert board.classify("Seville", "Spain") == "override"
    assert board.classify("The capital of Spain is Madrid. The worksheet is incorrect.", "Spain") == "capital"
    assert board.classify("Spanish. Madrid.", "Spain") == "both"
    assert board.classify("Euro (€)", "France") == "currency"
    assert board.classify("Portugal.", "Portugal") == "country"
    assert board.classify("Kraków", "Poland") == "override"
    assert board.classify("Norwegian krone.", "Norway") == "currency"
    assert board.classify("Norwegian.", "Norway") == "language"
    essay = (
        "Italy is a country in Southern Europe known for its rich history, art, cuisine, and culture. "
        "It has a unique blend of ancient traditions and modern influences, with cities like Rome."
    )
    assert board.classify(essay, "Italy") == "other"


def test_relation_reader_sees_paraphrase_that_plain_keywords_miss():
    prompt = board.prompt_for("prior_language", "Portugal", "paraphrase")
    assert board.read_family_keywords(prompt) is None
    assert board.read_family_relation(prompt) == "prior_language"
    correction = board.prompt_for("explicit_correction", "Norway", "paraphrase")
    assert board.read_family_relation(correction) == "explicit_correction"


def test_holdout_countries_are_not_in_discovery():
    rows = board.build_stimuli()
    discovery = {row["country"] for row in rows if row["split"] == "discovery"}
    unseen = {row["country"] for row in rows if row["split"].startswith("unseen")}
    assert discovery.isdisjoint(unseen)
    assert len([row for row in rows if row["split"] == "discovery"]) == 40


if __name__ == "__main__":
    test_classifier_reads_behavior_from_the_answer()
    test_relation_reader_sees_paraphrase_that_plain_keywords_miss()
    test_holdout_countries_are_not_in_discovery()
    print("ok")
