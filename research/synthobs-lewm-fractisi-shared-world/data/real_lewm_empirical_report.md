# Real LeWM × FractiSI empirical report

**Mode:** real LeWM weights (`quentinll/lewm-pusht`) · device `cpu`  
**ENGINE_SHELF:** none  
**Frames:** live_gym_pusht/PushT-v0 · real_pixels=True

## Headlines (means)

| Metric | A | B | C |
|--------|--:|--:|--:|
| Predict ops | 36.00 | 36.00 | 24.00 |
| Reused | 0.00 | 0.00 | 12.00 |
| Pred L2 (vs next emb) | 2.0729 | 2.0729 | 2.0729 |
| Safety denies | 0.00 | 0.00 | 1.00 |
| Latency ms | 5789.7 | 5637.4 | 5495.9 |

## Checkpoint load

- missing_keys: 0 · unexpected_keys: 0
- weights: `C:\Users\info\OneDrive\Desktop\psw.vibelandia.sing13\research\synthobs-lewm-fractisi-shared-world\.stable-wm\hf_pusht\weights.pt`

## Reproduce

```bash
set STABLEWM_HOME=.../.stable-wm
python adapters/python/real_lewm_experiment.py
```

→ ∞^∞
