# Setup, environment and reproducibility

## Environment used for every reported number
| Item | Value |
|---|---|
| Hardware | Apple Silicon Mac, 16 GB RAM (`hw.memsize` 17179869184), ~17 GB free disk |
| OS | macOS (Darwin 27.2.0) |
| Python | 3.13 (Anaconda) |
| Packages | `requirements.txt` (pydantic 2.14.2, jsonschema 4.25.0, pytest 7.4.4, requests 2.31.0). `hypothesis` is not installed, so the property tests use fixed-seed random sweeps. |
| Ollama | 0.40.16, `http://localhost:11434` only |
| Models | `qwen3.5:2b` (2.3B, Q8_0, 2.74 GB) and `gemma4:e2b` (5.1B total params, Q4_K_M, 7.16 GB). Both were already cached; **nothing was downloaded**. `src/evaluation/llm.py` refuses any other model name. |

## Tests
```bash
PYTHONPATH=src python -m pytest -v
```

`results/engine_test_results.json` holds the **actual** run: commit hash, per-test status and the
exact command. Raw stdout is in `results/engine_tests_stdout.txt` and the JUnit XML in
`results/engine_tests_junit.xml`.

## Datasets
`scripts/build_datasets.py` is deterministic. The fixed seeds are:

| Split | Seed |
|---|---|
| train_dev | 101 |
| train | 505 |
| dev | 202 |
| prompt_dev | 303 |
| hidden_test | 909 |
| Stage-0 subset sampling | 4242 |

`data/MANIFEST.json` records a SHA-256 digest per split. The regression test builds the same
split twice and requires byte-identical output.

## Stage-0 model benchmark (local, zero credits)
Start the model server, then run each benchmark script:

```bash
ollama serve
```

```bash
./scripts/run_stage0.sh
```

```bash
./scripts/run_stage0_v2.sh
```

```bash
PYTHONPATH=src python scripts/diagnose_stage0.py A0_rules_subset A3v2_gemma4_e2b
```

- Decoding: `temperature 0`, `seed 0`, `think:false`, `format:"json"`, `num_ctx 8192`, `num_predict 3072`.
- Every raw response is saved under `results/stage0/<arm>/raw/<id>.json`, including timing and token counts.
- Runs are resumable. Transport errors (server down, HTTP 500) are retried, never scored as model output.
- Prompt hashes are recorded in each `metrics.json` manifest:

  | Prompt set | Hash |
  |---|---|
  | A1 / A2 / A3 | `a0416c2e535e` |
  | A3v2 | `5a0e1fbd4cd1` |

- The Ollama server can stop (for example after sleep). Check it with `curl localhost:11434/api/version` before a run.

## Known non-determinism
- Ollama with `temperature 0` and a fixed seed was stable in spot checks, but bit-identical output
  across Ollama versions or hardware is **not guaranteed**. That is why the raw outputs are kept.
