# FSI-INSIDE-AI-001 · Pre-implementation report

Audited 22 December 2026. This report is Priority 1. It is not an experimental result.

## A. Repository audit

- `https://github.com/FractiAI/FractiSI-Multi-Agent` resolves to `FractiAI/FractiSI-Frontier-World-Model`.
- `https://github.com/FractiAI/FractiSI-Frontier-World-Model` holds the public Inside AI demo, the Frontier papers, and the GPT-2 rhyme paper whose short answer is No.
- `https://fractisi.vercel.app` currently asks “What happens inside today’s AI models?” The live page reports recorded Qwen3-0.6B traces: for “The capital of Italy is”, skipping layer 22 changed the top next token from Rome to Milan, and Rome’s probability fell from 36.0% to 7.9%. The page says these are saved measurements, not a live view into private reasoning, and that a change does not tell us where the model stores a fact. It also repeats the GPT-2 rhyme scores: role matching 12 of 12, word overlap 6 of 12, matched causal map 0.572, lexical decoy 0.655.
- SING 13, `psw.vibelandia.sing13`, holds the GPT-2 Neural X-Ray receipts under `research/synthobs-fractisi-xray-expedition/data/`.

## B. Existing capability inventory

- GPT-2 residual and attention-head measurement scripts: `run_real_xray_board.py`, `run_see_inside_board.py`, `run_rhyme_visibility_board.py`, `run_visibility_board.py`.
- Saved receipts for ranking, ablation, book-text causal maps, and paraphrase rhymes.
- Public Qwen3-0.6B logit-lens and single-layer skip traces.
- Local Qwen3-4B weights at `/tmp/hf-qwen/Qwen3-4B`, with `torch` and `transformers` available. Earlier screens used those weights. This filing did not rerun them.
- Sealed forecast files written before holdout scoring on the GPT-2 boards.

## C. Missing capability inventory

- TransformerLens is not installed.
- SAELens is not installed. No sparse-autoencoder feature dictionary was trained in this filing.
- Neuronpedia was not queried.
- Gemma weights were not present on this machine.
- CKA and persistent-homology baselines were not implemented here.
- The five-layer Inside AI engine in the charter is not built.
- Fractal X-Ray and Experiments 1–8 have no completed receipts.
- A results dashboard for this expedition does not exist yet.

Absence of a package on this machine is not evidence that the method cannot find an organizational pattern.

## D. Experimental dependency map

1. Historical receipt check before reusing 0.9628, 95.8%, 12.42, or 2.72.
2. Instrumentation and Fractal X-Ray before Experiment 1.
3. Experiment 1 structures before Experiment 2 communication maps.
4. A frozen prediction before Experiment 7 intervention.
5. Experiments 3, 4, and 5 after structures can be identified.
6. Experiment 6 after A and B can be told apart.
7. Experiment 8 after one model has a reproducible map.

## E. Proposed implementation architecture

Reuse the existing GPT-2 measurement scripts and the public Qwen demo. Do not rebuild those. Add a shared measurement record that both FractiSI and the baselines read. Build the five charter layers only as far as the next benchmark needs them. Test Boundary Node, Recursive Tree, Golden Spiral, and Honeycomb against ordinary clustering rather than assuming them.

## F. Compute and hardware requirements

This machine has 4 CPU threads. At audit time, `/proc/meminfo` reported MemTotal 16387308 kB and MemAvailable 10384628 kB. GPT-2 CPU runs already completed in earlier receipts. Qwen3-4B weights are on disk. A Qwen3-4B residual pass is possible and slow. SAE training, Gemma, TransformerLens-scale sweeps, and a second full architecture are outside this machine’s comfortable budget for one pass. Those steps need a larger machine or a staged subset, and the subset must be labeled exploratory.

## G. Immediate MVP plan

1. Keep the historical receipt check. Do not treat the first-board tie as a FractiSI win.
2. On one open model already available, capture the same activations for FractiSI and a flat or clustering baseline.
3. Run Fractal X-Ray with a shuffled-activation control and a frozen prediction about a held-out region.
4. Start Experiment 1 only after that benchmark has a receipt with controls and limitations.

## Historical receipt check

`scripts/verify_historical_receipts.py` reads saved receipts. It does not rerun GPT-2.

On `real_xray_empirical_report.2026-12-14.json`, seed 20261214, model `openai-community/gpt2`:

- Spearman flat 0.9628. Spearman gateway 0.9628. The rankings tied.
- Top-five overlap 1.0 for both arms.
- Holdout induction accuracy 0.9583.
- Ablation absolute change: top head `L5H5` 12.4241, bottom head `L4H11` 2.7153.
- Contested pair: `L5H5` 12.4241 versus `L7H10` 0.3365. The sealed winner matched the measured winner. The flat top list and the gateway top list were the same, so this confirmation is not a FractiSI-only prediction.

On `real_xray_empirical_report.induction-v2.json`: flat Spearman 0.9496, gateway Spearman 0.9448, `beatsFlat` false.

On `see_inside_report.json`: flat 0.8088, gateway 0.8085, `beatsFlat` false.

On `rhyme_visibility_report.json`: rhyme hits 12 of 12, lexical hits 6 of 12, rhyme forecast mean 0.5723, lexical mean 0.6551. The causal forecast did not beat the lexical decoy.

These numbers can be reread from the receipts. This filing did not independently rerun the GPT-2 boards.

## Status

Priority 1 is filed. No charter experiment is scientifically complete.
