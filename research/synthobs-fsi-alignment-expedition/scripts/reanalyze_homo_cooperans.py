#!/usr/bin/env python3
"""Recompute Homo cooperans headline rates from the authors' cleaned public file.

Usage:
  python3 research/synthobs-fsi-alignment-expedition/scripts/reanalyze_homo_cooperans.py path/to/global_cooperation_data.csv

Does not estimate the information-treatment effect. Does not download data.
"""
import csv
import hashlib
import json
import sys
from collections import defaultdict


def num(value):
    return None if value in ("", ".") else float(value)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
    rows = list(csv.DictReader(open(path, newline="")))
    coop_n = coop_d = 0.0
    belief_n = belief_d = 0.0
    control_n = 0
    belief_count = 0
    country_coop = defaultdict(lambda: [0.0, 0.0])
    country_belief = defaultdict(lambda: [0.0, 0.0])
    for row in rows:
        if row["treatment"] != "0":
            continue
        weight = num(row["wgt_expctrl_pop15"])
        if weight is None:
            continue
        coop = num(row["coop"])
        if coop is not None:
            coop_n += coop * weight
            coop_d += weight
            control_n += 1
            country_coop[row["iso3"]][0] += coop * weight
            country_coop[row["iso3"]][1] += weight
        belief = num(row["coop_belief"])
        if belief is not None:
            belief_n += belief * weight
            belief_d += weight
            belief_count += 1
            country_belief[row["iso3"]][0] += belief * weight
            country_belief[row["iso3"]][1] += weight
    under = 0
    for iso, (total, weight) in country_coop.items():
        belief_total, belief_weight = country_belief[iso]
        if weight and belief_weight and (total / weight) > (belief_total / belief_weight):
            under += 1
    print(
        json.dumps(
            {
                "file": path,
                "sha256": digest,
                "n": len(rows),
                "countries": len({row["iso3"] for row in rows}),
                "controlN": control_n,
                "controlCooperation": coop_n / coop_d,
                "controlBeliefN": belief_count,
                "controlBelief": belief_n / belief_d,
                "countriesWhereCooperationExceedsMeanBelief": under,
                "weight": "wgt_expctrl_pop15",
                "treatmentReestimated": False,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
