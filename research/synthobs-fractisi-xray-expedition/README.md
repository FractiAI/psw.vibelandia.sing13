# FractiSI X-Ray Expedition · visibility beyond today's attention view

Application companion suite. Not ENGINE_SHELF.

The current board asks where we can see GPT-2's causal head map beyond today's attention view. Training windows come from the opening of *Pride and Prejudice*. Holdout windows come from the second half. Forecasts and hidden-head masks are sealed before the later windows are measured.

Earlier boards ranked attention on generated prompts, or compared forecasts on nearby windows. Those receipts stay in `data/`.

## Run

```bash
python research/synthobs-fractisi-xray-expedition/scripts/test_visibility_board.py
python research/synthobs-fractisi-xray-expedition/scripts/run_visibility_board.py
```

Requires `torch` + `transformers`. The source text is `data/source/pg1342.txt`.

## Receipts

- `data/visibility_report.json` / `.md` — current board
- `data/sealed_visibility_forecasts.json` — forecasts and masks sealed before holdout measurement
- `data/visibility_maps.json` — later-window attention and causal maps
- `data/see_inside_report.json` — nearby-window causal board

→ ∞^∞
