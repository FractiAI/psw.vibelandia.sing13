# Higher-behavior board · Qwen3-4B

Application companion suite. Not ENGINE_SHELF.

The current board asks whether FractiSI can predict the behavior Qwen3-4B actually performs: corrections, worksheet conflicts, language and currency switches, prior tasks, and rules. Labels come from the generated answer.

Earlier GPT-2 head-map receipts stay in `data/` as separate mechanical boards.

## Run

```bash
python research/synthobs-fractisi-xray-expedition/scripts/test_higher_behavior_board.py
python research/synthobs-fractisi-xray-expedition/scripts/run_higher_behavior_board.py
```

The board expects weights at `/tmp/hf-qwen/Qwen3-4B`.

## Receipts

- `data/higher_behavior_report.json` / `.md` — generated-behavior board
- `data/sealed_higher_behavior.json` — behavior forecasts sealed before holdout generation

→ ∞^∞
