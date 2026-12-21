# FractiSI X-Ray Expedition · real GPT-2 board

Application companion suite (paper + ship-blog live in SING 13 / FractiSI). Not ENGINE_SHELF.

The current board trains on several induction families and seals a forecast for each holdout family before scoring. The 2026-12-14 single-family receipt is kept beside the current report because that earlier ranking could not differ from the flat mean.

## Run

```bash
python research/synthobs-fractisi-xray-expedition/scripts/test_forecast_arms.py
python research/synthobs-fractisi-xray-expedition/scripts/run_real_xray_board.py
```

Requires `torch` + `transformers`. Downloads `openai-community/gpt2` on first run.

## Receipts

- `data/sealed_forecasts.json` — sealed before holdout scoring and ablation
- `data/real_xray_empirical_report.json` / `.md` — current multi-family P1 / P2 / P3 / D0
- `data/real_xray_empirical_report.2026-12-14.json` — prior single-family receipt
- `data/sealed_forecasts.2026-12-14.json` — prior single-family seal

→ ∞^∞
