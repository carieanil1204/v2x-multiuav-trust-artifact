# Build artifact/ (manifest, README, checksums) inside muti-uav-trust-udated. Local only; nothing is uploaded.
import os, csv, hashlib, glob, shutil, sys
root = sys.argv[1]
A = f"{root}/artifact"; os.makedirs(A, exist_ok=True)

manifest = [
 # table label, paper table, result files, raw logs, runner / script
 ("tab:handover", "Runway sweep: continuity on / cold start / cold start + CUSUM (n=75/cell)", "results/final_csv/ci_runway_n75.csv; ci_runway_n75_paired.csv; ci_runway_n75_3arm.csv; ci_runway_n75_3arm_paired.csv", "results/grid/cross_tau{1.0..1.5}_{ON,OFF}/; results/grid_cold/keepcusum_tau{1.0..1.5}_OFF/ (cold start + CUSUM, binary unified_v91_cusumcold)", "code/runners/run_grid.sh (cross); code/runners/run_cold_keep.sh, run_crossing_cusumcold.sh; code/unified_v91_cusumcold.cc; code/analysis_v2/ci_cross.py, ci_cold_keep.py"),
 ("tab:htd", "Handover trust discount delta sensitivity", "results/final_csv/ci_all_cells.csv (delta_*)", "results/grid/delta_{0.1,0.3,0.5,0.7,1.0}/", "code/runners/run_grid.sh; code/analysis_v2/ci_all.py"),
 ("tab:cusum_ablation", "CUSUM on/off, final and weakened evidence", "results/final_csv/ci_all_cells.csv (pilot_cusum*, weak_shadow_*); ci_paired_comparisons.csv", "results/scout/{pilot_cusumON_loss0,pilot_cusumOFF_loss0,pilot_cusumON_loss20,pilot_cusumOFF_loss20,weak_shadow_cusumON,weak_shadow_cusumOFF}/", "code/runners/run_scout*.sh; code/analysis_v2/ci_all.py"),
 ("tab:attack_variant", "Attack variants AT0-AT5 x loss 0/10/20", "results/final_csv/ci_attack_variants.csv", "results/grid_at/at{0..4}_DROP{0,10,20}/; AT5 = results/scout/pilot_cusumON_loss{0,20}, results/grid/pl_DROP10", "code/runners/run_attack_grid.sh; code/analysis_v2/ci_attack.py"),
 ("tab:attack_rate", "Attacker percentage 20/50/70/80", "results/final_csv/ci_all_cells.csv (ar20, ar70, ar80; 50% = pilot_cusumON_loss0 at 1% loss: delta_0.3)", "results/grid/{ar20,ar70,ar80,delta_0.3}/", "code/runners/run_grid.sh; code/analysis_v2/ci_all.py"),
 ("tab:baseline_packetloss", "Proposed vs VeReMi segment-reset baseline (K=2,W=5)", "results/final_csv/baseline_veremi/proposed_vs_best_clean_safe_segment_reset_statistical_tests.csv; ..._veremi_packet_loss.csv", "results/scout/pilot_cusumON_loss{0,20}/, results/grid/pl_DROP{5,10}/", "code/analysis_v2/build_inputs_v2.py; code/analysis_v2/baseline_tools/*"),
 ("tab:scalability", "Scalability 10-50 vehicles, wall-clock per run", "results/final_csv/ci_all_cells.csv (scal_N*); runtimes from results/grid_run.log and grid_rerun_fix.log", "results/grid/scal_N{20,30,50}/", "code/runners/run_grid.sh"),
 ("tab:overlap_guard", "Overlap BAN guard on/off (AT5, 20% loss)", "results/final_csv/ci_attack_variants.csv (ovl_ON_DROP20, ovl_OFF_DROP20)", "results/scout/pilot_cusumON_loss20/, results/grid_at/ovl_OFF_DROP20/", "code/runners/run_attack_grid.sh"),
 ("sec:clean_safety", "Clean safety (all honest)", "results/final_csv/clean_cusum_safety_aggregate_summary.csv; ci_all_cells.csv (clean_loss1)", "results/grid/clean_loss1/", "code/runners/run_grid.sh"),
 ("figures", "handover_continuity, packet_loss_baseline, scalability_runtime", "results/final_csv/*", "-", "code/analysis_v2/make_figs.py (ns3-env Python)"),
]
with open(f"{A}/EXPERIMENT_MANIFEST.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["label", "content", "result_files", "raw_logs", "runner_or_script"]); w.writerows(manifest)

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
lines = []
for pat in ("code/frozen_v2/**/*", "code/runners/*", "code/*.cc", "code/analysis_v2/*.py", "code/analysis_v2/baseline_tools/*", "results/final_csv/**/*", "paper/main.tex"):
    for p in sorted(glob.glob(f"{root}/{pat}", recursive=True)):
        if os.path.isfile(p): lines.append(f"{sha(p)}  {os.path.relpath(p, root)}")
open(f"{A}/SHA256SUMS", "w").write("\n".join(lines) + "\n")

open(f"{A}/README.md", "w").write("""# Artifact: updated evaluation (2026-11-25)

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
""")
print("artifact ok", len(lines), "checksums")
