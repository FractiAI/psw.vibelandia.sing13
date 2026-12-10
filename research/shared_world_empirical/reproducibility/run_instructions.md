# Run instructions

## Deterministic fixtures

```bash
cd psw.vibelandia.sing13
node research/shared_world_empirical/harness/run_experiment.mjs
```

Verify tables against `processed_results/summary.json` and `processed_results/tasks.csv`.

Optional: `npm run research:shared-world-empirical`

## Live Groq LLM tool-selection

Requires `GROQ_API_KEY` in the environment (never commit the key).

```bash
# PowerShell
$env:GROQ_API_KEY = '…'
$env:GROQ_MODEL = 'openai/gpt-oss-20b'   # optional; this is the default
node research/shared_world_empirical/harness/run_groq_llm_eval.mjs
```

Outputs: `raw_results/groq-llm-latest.json`, `processed_results/groq-llm-summary.json`.  
Optional: `npm run research:shared-world-empirical:groq`
