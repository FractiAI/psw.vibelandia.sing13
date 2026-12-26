"""Sealed two-domain world for the born-again computational lab."""

from __future__ import annotations

# Truth-table masks use bit index (first << 1) | second.
# A set bit means the case is high.
INHERITED_MASK = 0b1100  # first-feature: high when the first feature is on


def truth_index(first, second):
    return (int(first) << 1) | int(second)


def apply_mask(mask, first, second):
    return "high" if (int(mask) >> truth_index(first, second)) & 1 else "low"


def label_for(rule, first, second):
    """Named rules kept only for world construction and for reporting after induction."""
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


def mask_named(rule):
    mask = 0
    for first, second in ((0, 0), (0, 1), (1, 0), (1, 1)):
        if label_for(rule, first, second) == "high":
            mask |= 1 << truth_index(first, second)
    return mask


def name_mask(mask):
    for rule in ("first-feature", "features-match", "first-and-match", "first-or-match"):
        if mask_named(rule) == int(mask):
            return rule
    return f"table-{int(mask):04b}"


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


def fit_mask(mask, items):
    return accuracy([apply_mask(mask, row["first"], row["second"]) for row in items], items)


def induce_mask(items, inherited_mask=INHERITED_MASK):
    """Choose the boolean rule that fits the evidence.

    The search covers every function of the two observed features. It does not
    receive a named menu. Ties keep the rule closest to the inherited table,
    then the lower mask.
    """
    best = None
    for mask in range(16):
        fit = fit_mask(mask, items)
        distance = (mask ^ int(inherited_mask)).bit_count()
        candidate = (fit, -distance, -mask, mask)
        if best is None or candidate > best:
            best = candidate
    return best[3], best[0]


def predictions_for(mask, items):
    return [apply_mask(mask, row["first"], row["second"]) for row in items]
