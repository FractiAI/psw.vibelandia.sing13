# FractiSI X-Ray Expedition · see inside GPT-2

Application companion suite. Not ENGINE_SHELF.

The current board asks whether FractiSI sees better inside GPT-2 than a flat reading of the same measurements. It uses official GPT-2 weights and running text from *Pride and Prejudice*. The score is the absolute change in the book’s next-token logit after one head is zeroed.

The earlier induction boards ranked attention on generated prompts. Those receipts stay beside the current report.

## Run

```bash
python research/synthobs-fractisi-xray-expedition/scripts/test_see_inside_board.py
python research/synthobs-fractisi-xray-expedition/scripts/run_see_inside_board.py
```

Requires `torch` + `transformers`. The source text is `data/source/pg1342.txt`.

## Receipts

- `data/see_inside_report.json` / `.md` — current causal board
- `data/sealed_see_inside_forecasts.json` — forecasts sealed before holdout measurement
- `data/pride_and_prejudice_windows.json` — the 48 windows used
- `data/real_xray_empirical_report.induction-v2.json` — repaired induction ranking
- `data/real_xray_empirical_report.2026-12-14.json` — first single-family induction receipt

→ ∞^∞
