# v2x-multiuav-trust-artifact

## Versions

- **v2-corrected (this version, main branch).** Corrected code, paper source and result summaries. Every table in the paper was re-run from one frozen code base (hashes in `code/frozen_v2/HASHES.txt`). The list of corrections against the submitted version is in `docs/ERRATA_RESULTS_V2.md`.
- **v1-submitted (tag `v1-submitted`, also tags `multi-uav` and `v2x-multi-uav`).** The artifact as it was when the manuscript was first submitted to Scientific Reports. The editor and reviewers found inconsistencies between its methodology text, the archived code and the reported results. It is kept unchanged for transparency and should not be used to reproduce the corrected results.


Updated draft, code and results for "Mobility-Aware Multi-UAV Edge-Cloud Trust Management for Falsified Vehicular Beacon Detection under Handover and Packet Loss", rebuilt after the Scientific Reports rejection.

## Layout
| Folder | Contents |
|---|---|
| `paper/` | `main.tex` (UPDATED draft), `main.pdf` (compiled, 36 pp), `main.tex.orig` (submitted text, for diff), `figures/` (3 result figures rebuilt from the new CSVs), `references.bib`, class files |
| `code/frozen_v2/` | Frozen simulator source and binary, edge server, scripts, `frozen.env` (the single configuration), `HASHES.txt`, `verify_frozen.sh` |
| `code/runners/` | `run_grid.sh`, `run_attack_grid.sh`, scouting runners (resumable, strict completeness check) |
| `code/analysis_v2/` | scorer (`score_dir.py`), CI scripts (`ci_all.py`, `ci_attack.py`, `ci_cross.py`), input builder, baseline tools, figure script (`make_figs.py`), crossing diagnostics |
| `code/legacy_scripts/` | the old project `scripts/` (kept for reference; not used for the v2 results) |
| `results/final_csv/` | all final tables and CIs (`ci_all_cells.csv`, `ci_attack_variants.csv`, `ci_runway_n75*.csv`, `ci_paired_comparisons.csv`, `baseline_veremi/`) |
| `results/grid`, `grid_at`, `scout` | raw ns-3 logs, 15 seeds per cell, with `env.txt` per cell |
| `docs/` | `RESULTS_V2.md`, `ERRATA_RESULTS_V2.md` (read first), `PAPER_EDIT_LIST.md`, audit and re-run plan |

## Provenance and caveats
- All tables come from one frozen configuration (`code/frozen_v2/frozen.env`, hashes in `HASHES.txt`). Absolute paths inside some CSVs and `env.txt` files point to `~/research/projects/v2x-multiuav-trust/`, where the runs were executed; the scripts here are copies.
- Python for ns-3 is the `ns3-env` conda env (Python 3.10). The system Python 3.14 breaks the ns-3 wrapper.
- Figures were rebuilt only now, after all experiments (`code/analysis_v2/make_figs.py`, run with ns3-env).

## Done since the first draft
- Implemented decision rule documented and parameter table corrected (audit F8/F9); cause of the four missed attackers checked; automated number audit run; `artifact/` prepared (manifest, README, checksums).


## Open items and owners (2026-11-25, goal paused by the user)
Owner = authors (they will do these later):
- Update the GitHub repository and make the Zenodo deposit from `artifact/`, then replace the DOI placeholder in the Code availability statement.
- Supply the full editor email and any reviewer comments; map each sentence to the edits in `docs/PAPER_EDIT_LIST.md` and `docs/ERRATA_RESULTS_V2.md`.
- Citation-support check (read each cited paper at full text; DOIs already resolve to the cited titles).
- Authors' sign-off.

Undecided:
- Runway sweep, cold-start arm with CUSUM enabled. Option A: add one build flag (default off) that keeps CUSUM active in the cold-start branch, verify one cell reproduces the old binary with the flag off, re-run OFF at tau 1.0-1.5 (6 cells x 15 seeds = 90 runs, about 2 h), new binary hash. Option B: keep the disclosure and reword the claim to "continuity with CUSUM". Recommendation: A.

## Addendum 2026-11-25: cold start with CUSUM
Runway table has a third arm (cold start + CUSUM, 90 runs) from a second binary `unified_v91_cusumcold` (frozen source plus one default-off flag). Result identical to plain cold start; see `docs/ERRATA_RESULTS_V2.md` item 12.

## About this repository snapshot
- Contains code, paper source and PDF, docs, the artifact manifest and the summary CSVs (`results/final_csv/`).
- The raw simulator logs (about 550 MB, 869 files under `results/grid*`, `results/scout`) are not in git; they belong to the permanent archive (Zenodo deposit, DOI to be added). Paths in `artifact/EXPERIMENT_MANIFEST.csv` and `artifact/SHA256SUMS` that point to raw logs refer to that archive.
- `code/legacy_scripts/` (earlier exploration scripts with machine-specific paths) is not included.
- Licence: MIT (see LICENSE), as in the original artifact.
