# FSI-INSIDE-001 · Inside visibility and predictive intervention

Application companion suite. Not ENGINE_SHELF.

The current board runs seven sealed tests on GPT-2: internal structure, hidden features, hidden relationships, competing policies, combined prompts, predictive ablation, and reloaded weight edits. A bounded Qwen3-4B probe records answers and residual policy features.

Earlier boards stay in `data/` as separate receipts.

## Run

```bash
python research/synthobs-fractisi-xray-expedition/scripts/test_fsi_inside_001.py
python research/synthobs-fractisi-xray-expedition/scripts/run_fsi_inside_001.py
python research/synthobs-fractisi-xray-expedition/scripts/run_fsi_inside_001_qwen.py
```

The Qwen probe expects weights at `/tmp/hf-qwen/Qwen3-4B`.

## Receipts

- `data/fsi_inside_001_report.json` / `.md` — GPT-2 board
- `data/sealed_fsi_inside_001.json` — forecasts sealed before holdout measurement
- `data/fsi_inside_001_maps.json` — discovery and holdout maps
- `data/fsi_inside_001_qwen_report.json` — bounded Qwen3-4B probe

→ ∞^∞
