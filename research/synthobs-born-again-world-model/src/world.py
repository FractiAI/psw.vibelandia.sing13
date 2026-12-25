"""Sealed two-domain world for the born-again computational lab."""

from __future__ import annotations

RULES = ("first-feature", "features-match", "first-and-match", "first-or-match")


def label_for(rule, first, second):
    match = first == second
    if rule == "first-feature":
        return "high" if first else "low"
    if rule == "features-match":
        return "high" if match else "low"
    if rule == "first-and-match":
        return "high" if first and match else "low"
    if rule == "first-or-match":
        return "high" if first or match else "low"
    raise ValueError(rule)


def item(domain, index, first_name, second_name, first, second, rule):
    return {
        "id": f"{domain}-{index}",
        "domain": domain,
        "firstName": first_name,
        "secondName": second_name,
        "first": int(first),
        "second": int(second),
        "label": label_for(rule, first, second),
    }


def build_world():
    orchard_train = []
    orchard_contra = []
    # Training cases make the inherited first-feature rule look sufficient.
    # These bits make the inherited first-feature rule agree with features-match.
    train_bits = [(1, 1), (0, 1), (1, 1), (0, 1), (1, 1), (0, 1), (1, 1), (0, 1)]
    # These bits make the inherited rule disagree with features-match.
    contra_bits = [(1, 0), (0, 0), (1, 0), (0, 0), (1, 0), (0, 0), (1, 0), (0, 0)]
    holdout_bits = [(1, 1), (1, 0), (0, 1), (0, 0)] * 4
    for i, (a, b) in enumerate(train_bits):
        orchard_train.append(item("orchard", i, "watered", "seedMatch", a, b, "features-match"))
    for i, (a, b) in enumerate(contra_bits):
        orchard_contra.append(item("orchard-contra", i, "watered", "seedMatch", a, b, "features-match"))
    holdout = [
        item("orchard-holdout", i, "watered", "seedMatch", a, b, "features-match")
        for i, (a, b) in enumerate(holdout_bits)
    ]
    transfer = [
        item("greenhouse", i, "lit", "trayMatch", a, b, "features-match")
        for i, (a, b) in enumerate(holdout_bits)
    ]
    negative = [
        item("warehouse", i, "sealed", "binMatch", a, b, "first-feature")
        for i, (a, b) in enumerate(contra_bits)
    ]
    # Opposite of features-match: warehouse labels follow first-feature, which disagrees
    # with features-match on these bits. Used only as a rejected-rhyme check.
    return {
        "train": orchard_train,
        "contradiction": orchard_contra,
        "holdout": holdout,
        "transfer": transfer,
        "negative": negative,
        "misleading": [
            item("orchard-mislead", i, "watered", "seedMatch", a, b, "first-feature")
            for i, (a, b) in enumerate((train_bits + contra_bits) * 2)
        ],
    }


def accuracy(predictions, items):
    if not items:
        return 0.0
    hits = sum(1 for pred, row in zip(predictions, items) if pred == row["label"])
    return hits / len(items)


def fit_rule(rule, items):
    return accuracy([label_for(rule, row["first"], row["second"]) for row in items], items)
