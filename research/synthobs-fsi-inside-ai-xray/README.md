# FSI inside-AI organizational X-ray

This board asks whether a four-statement relation recurs across layer bands, and whether an organizational reader predicts that band better than activation matching or clustering.

Short answer: **No.** The organizational reader and activation matching predicted the same band. Holdout recurrence at that band was 0.952. After statement states were swapped across holdout cases, recurrence was 0.931, and the difference interval included zero. The fingerprint did not depend on which statements belonged to the same case.

## What ran

Qwen3-4B. Discovery 16 cases, holdout 24. Each case is four true city-country statements and no question. The fingerprint is the cosine relation among the four statement spans, inside six layer bands.

## Result

- Predicted band: organizational reader 19-24, activation matching 19-24, clustering 7-12
- Holdout relational recurrence: 0.952 at the shared band, 0.876 at the clustering band
- Organizational minus activation: 0
- Organizational minus shuffle: 0.020, interval includes zero

## Honesty

A high recurrence is not evidence that the network is fractal. This reader is a relation among statement means. It is not sparse-autoencoder features, persistent homology, or the unrun charter experiments on persistence, communication, and recombination. The holdout is small.

Receipt: `data/xray_report.json`.
