#!/usr/bin/env python3
"""Check rule induction without loading the language model."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from world import INHERITED_MASK, build_world, fit_mask, induce_mask, mask_named, name_mask


def main():
    world = build_world()
    evidence = world["train"] + world["contradiction"]
    train_mask, train_fit = induce_mask(world["train"], INHERITED_MASK)
    assert train_fit == 1.0
    assert train_mask == INHERITED_MASK, name_mask(train_mask)

    revised, fit = induce_mask(evidence, INHERITED_MASK)
    assert fit == 1.0
    assert revised == mask_named("features-match"), name_mask(revised)
    assert fit_mask(INHERITED_MASK, evidence) == 0.5

    reversed_mask, _ = induce_mask(evidence + world["misleading"], INHERITED_MASK)
    assert reversed_mask == INHERITED_MASK, name_mask(reversed_mask)
    assert fit_mask(revised, world["negative"]) < 0.8
    print("induction checks passed")


if __name__ == "__main__":
    main()
