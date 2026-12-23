# First 11 octave questions inside Qwen3-4B

These questions come from Digits × Octaves 01–11. Octaves 01–09 are Digit 0, zero-point and phase lock. Octaves 10–11 begin Digit 1, pinion and polarization. The octave names are catalog labels. Each label was turned into a question about the model.

Short answer: **No** visibility difference. Current tools answered all 11 questions. FractiSI did not beat them.

Model: Qwen3-4B. Holdout capital hit rate 1.0. Seal: `data/seal.json`, sealed 2026-12-23 9:24 AM PT.

| Octave | Question | What we saw | Current tools |
|---|---|---|---|
| 01 Baseline | Does a capital prompt leave the null baseline? | Residual distance from `Hello.` reaches half its final value at layer 20. | Yes. Residual distance shows the departure. |
| 02 Spatial density | Where is the direct-versus-reverse distinction densest? | Both readers picked layers 0–5. Holdout separation 0.531. | Yes. Activation separation finds the same band. |
| 03 Vector flow | Which layer changes most, and does ablating it matter? | Both readers picked layer 35. Holdout logit drop 20.15, versus 11.29 at layer 8. | Yes. Residual step and ablation show it. |
| 04 Phase lock | Does country identity survive paraphrase? | Activation matching 12/12. Sparse autoencoder 12/12. Fingerprint 8/12. | Yes. Activation and sparse features keep the identity. |
| 05 Transduction | Does cutting attention to the country token drop the capital logit? | Mean drop 10.0 on 12/12 items. | Yes. Attention mask shows the pathway. |
| 06 Entropy sink | Where does the capital become the leading lens token? | Holdout lens layers 27–29. Median 28. | Yes. The logit lens shows the lock. |
| 07 Routing | With two countries, does the asked country carry the answer? | Masking the asked country hurt more on 11/12. Attention picked the asked country on 12/12. | Yes. Attention and the mask show the route. |
| 08 Temporal sync | Does the city token reach the country before the last token? | City token led on 7/12. It never reached rank 1 on Peru, Chile, Cuba, or Thailand. | Yes, as a partial answer. The city-token lens shows the lead when it happens. |
| 09 Closure | After the capital is written, does the state stay closed? | The next token was not a different capital on 12/12. | Yes. The next-token check shows the closure. |
| 10 Pinion | Do sparse features recover the country across paraphrase? | Sparse autoencoder 12/12. Fingerprint 8/12. | Yes. Sparse features recover the identity. |
| 11 Polarization | Do direct and reverse prompts separate? | Last-layer activation separation 0.108. Fingerprint separation 0.002. First-layer separation 0.655. | Yes. Activations separate the two directions. The first layer separates them more, because the prompts are different strings. |

The first run missed octave 08 because several city names split across tokens. That receipt is `data/octave_report_unrepaired_city_span.json` and is not the result. The repaired run is `data/octave_report.json`.

The holdout is 12 countries, so the rates are exploratory. Answering a question that residual distance, activation matching, attention, ablation, the logit lens, or sparse features already answer is not new visibility.
