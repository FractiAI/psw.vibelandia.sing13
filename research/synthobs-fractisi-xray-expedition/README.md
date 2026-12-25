# Current-tool screen · Qwen3-4B

Application companion suite. Not ENGINE_SHELF.

The current board asks whether a known internal fact on Qwen3-4B is already readable by a current tool. The current tools are the logit lens, attention, a one-dimensional linear probe, and a single-site causal patch or layer skip. A circular probe is scored beside them. A case enters a fractal visibility score only if those tools miss the fact on this model.

The screened cases were weekday and month arithmetic, and a five-shot uppercase or repeat task. On this receipt, no case survived. The fractal holdout was not scored.

Earlier GPT-2 head-map receipts and the higher-behavior board stay in `data/` as separate boards.

## Run

```bash
python3 research/synthobs-fractisi-xray-expedition/scripts/test_fractal_visibility_screen.py
python3 research/synthobs-fractisi-xray-expedition/scripts/run_fractal_visibility_screen.py
```

The receipt check does not reload the model. A full rerun writes `data/fractal_visibility_rerun.json` and leaves the sealed receipt in place. The screen expects weights at `/tmp/hf-qwen/Qwen3-4B`.

## Receipts

- `data/fractal_visibility_report.json` / `.md` — sealed current-tool screen
- `data/higher_behavior_report.json` / `.md` — earlier generated-behavior board
- `data/see_inside_report.json` — earlier GPT-2 head-map board

→ ∞^∞
