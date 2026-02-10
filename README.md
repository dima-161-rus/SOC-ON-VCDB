# Stage-1 VCDB Experiments

## Quick start

1) Prepare dataset

```bash
python -m data.prepare_vcdb --out data --limit 5000 --seed 42 --split 0.8 0.1 0.1
```

2) Run experiments (grid: model x prompt)

```bash
export VSELLM_API_KEY=YOUR_KEY
python -m exp.run --config configs/exp_stage1.yaml --data data/stage1_vcdb_test.jsonl --out runs/
```

3) Summarize runs

```bash
python -m exp.summarize --runs runs/* --out summary/summary.csv
```

## Outputs

Each run produces:

```
runs/<timestamp>__<name>/
  config.resolved.yaml
  models_snapshot.json
  predictions.jsonl
  metrics.json
  metrics.csv
  samples.md
  error_analysis.md
  logs.txt
```

## Notes

- Data prep downloads VCDB and writes `data/dataset_card.md`.
- Prompts live in `src/prompts/templates`.
- VseLLM is OpenAI-compatible; set `VSELLM_API_KEY` in your environment.
