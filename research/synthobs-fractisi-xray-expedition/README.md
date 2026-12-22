# FractiSI X-Ray Expedition · inside visibility

Application companion suite. Not ENGINE_SHELF.

The current board runs six sealed tests of whether a role reading sees GPT-2 organization that word overlap, bigrams, attention, and a flat causal map miss. Forecasts are sealed before holdout causal maps are measured.

Earlier boards ranked attention, carried a causal map across later windows of one novel, or tested paraphrase transfer alone. Those receipts stay in `data/`.

## Run

```bash
python research/synthobs-fractisi-xray-expedition/scripts/test_inside_visibility_board.py
python research/synthobs-fractisi-xray-expedition/scripts/run_inside_visibility_board.py
```

Requires `torch` + `transformers`.

## Receipts

- `data/inside_visibility_report.json` / `.md` — current board
- `data/sealed_inside_visibility.json` — forecasts sealed before holdout measurement
- `data/inside_visibility_maps.json` — discovery, paraphrase, and distractor maps
- `data/rhyme_visibility_report.json` — earlier paraphrase board
- `data/visibility_report.json` — chapter-shift board
- `data/see_inside_report.json` — nearby-window causal board

→ ∞^∞
