# Visibility suite · Qwen3-4B

Application companion suite. Not ENGINE_SHELF.

This suite asks whether FractiSI can see a known internal fact that today's tools miss on the same weights. Today's tools include the logit lens, a tuned lens, attention, a linear probe, a concatenation probe, a circular probe, a small MLP probe, and single-site or joint patching. A case enters a fractal visibility score only after the capability gate and the readout screen.

Calibration scores the fractal reader on facts a probe already recovered. Calibration cannot produce a visibility Yes.

## Run

```bash
python3 research/synthobs-fractisi-visibility-suite/scripts/test_visibility_suite.py
python3 research/synthobs-fractisi-visibility-suite/scripts/run_visibility_suite.py
```

The receipt check does not reload the model. The screen expects weights at `/tmp/hf-qwen/Qwen3-4B`.

## Receipts

- `data/visibility_suite_seal.json` — forecasts and win rule, sealed before holdout scoring
- `data/visibility_suite_report.json` — measured suite receipt

→ ∞^∞
