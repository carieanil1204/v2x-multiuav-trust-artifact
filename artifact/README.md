# Artifact: updated evaluation (2026-11-25)

Reproduces every number in `paper/main.tex` from raw ns-3 logs. This folder supersedes `paper_artifact_v1.0` of the submitted version. Nothing here has been uploaded; the GitHub repository and the Zenodo deposit are still to be updated by the authors.

## Environment
- ns-3.41 with the NR module, built with the frozen simulator source `code/frozen_v2/sim/unified_v91_multiuav_handover_defense.cc`; binary SHA-256 prefix `da3f94e31ba1`, edge server prefix `1dfc4fe78462` (full hashes in `code/frozen_v2/HASHES.txt`; verify with `code/frozen_v2/verify_frozen.sh`).
- Python: the `ns3-env` conda environment (Python 3.10). The system Python 3.14 breaks the ns-3 Python wrapper.
- Cloud layer: Ollama `llama3:latest` runs but its numerical contribution to decisions is disabled (`DISABLE_LLM_DECISION=1`, `LEARNING_RATE=0`).

## One configuration
`code/frozen_v2/frozen.env` (sourced by every runner). Per-cell settings are dumped to `env.txt` inside each results directory. Settings that differ by design: background packet loss (1% in attack-rate, delta, runway and attack-variant cells where stated; 0% in scalability and the CUSUM ablation), the weakened-evidence CUSUM ablation (`VEREMI_MODE=shadow`, `VEREMI_GATE=0`), and the runway sweep runner (`scripts/run_crossing_relative_stress.sh`, 40 s, offset -1.5 s).

## Scoring
Ground truth = `[PAYOFF]` lines, deduplicated by vehicle id (the simulator prints each summary twice). The runway sweep scores the attackers listed in `[ATTACK-CROSSING-RELATIVE]` lines (5 per seed). `code/analysis_v2/score_dir.py` counts a directory of logs.

## Re-running
`code/runners/run_grid.sh` (all tables except attack variants) and `code/runners/run_attack_grid.sh` (attack variants and overlap guard) are resumable; the runners expect the project root `~/research/projects/v2x-multiuav-trust/` and write under `results_v2/`. The attack-variant grid took 4.8 h (240 runs at about 72 s each, one at a time).

## Known issues
- One run in about 500 terminated with SIGSEGV in the ns-3 NR library (runway sweep, tau 1.0, ON, seed 15) and was repeated.
- `build_inputs_v2.py` before 2026-11-25 omitted the proposed system's missed-vehicle list, which made the McNemar tests wrong; fixed.
- Absolute paths in some CSV/`env.txt` files refer to the machine that ran the experiments.

## Files
`EXPERIMENT_MANIFEST.csv` maps every paper table to its result files, raw logs and script. `SHA256SUMS` lists checksums of code, final CSVs and `paper/main.tex`.
