# Re-evaluation plan: v2x-multiuav-trust (resubmission)

Decided 2026-11-23 (user): re-run ALL tables under ONE frozen config and ONE archived simulator. The cloud stays a passive observer, as in the paper (launcher sets DISABLE_LLM_DECISION=1, LEARNING_RATE=0). Basis: `docs/POST_REJECTION_AUDIT.md` findings F1-F12. No reviewer comments exist; the editor's paragraph is the only feedback.

## Frozen configuration F (from the Jul 19-20 "final patched" runs; reproduced 101/105 on current code, ctrl_rerun arm B)
- Simulator: `ns3.41-unified_v91_multiuav_handover_defense-optimized` built 2026-09-03 14:11, sha256 `da3f94e3...abc707`; source `.cc` sha256 `e9dbe866...` (same as artifact).
- Edge server `pipeline/edge/edge_ai_server_v91_handover_defense_hybrid_veremi.py` sha256 `1dfc4fe7...d56d` (includes overlap BAN guard); bridge, cloud, coordinator files hashed at freeze.
- Detector: VEREMI_MODE=hard_only, gate 0.12, speed_tol 6.0, pos_tol 15, max_gap 3, min_violations 2; EDGE_OVERLAP_BAN_GUARD=1, min_p 0.50; CUSUM_INPUT_MODE=veremi, mu0 0.2, H 0.8, minObs 3, edgeMax 0.5, warm-up 5; HTD delta 0.30.
- Scenario: NCARS 10, attackRate 50 (5 initial + 2 late-entry attackers), SIMTIME 36, attack window x 560-720, 2 UAV zones, ZoneLength 900.
- Cloud: passive. Calibration messages are still exchanged with Ollama `llama3:latest`, but the launcher flags make them no-ops; per cell, record the launcher flag values and the count of distinct weight vectors in `parameter_history.jsonl` (must be 1).
- Interpreter: `ns3-env` (Python 3.10) first on PATH.
- Every cell records code hash, effective config (env dump) and the Ollama model tag.

## Cells (15 seeds each; ~705 runs; times are rough until one unit is timed)
| Table | Cells | Runs |
|---|---|---|
| Attack variants | AT0-AT5 x DROP 0/10/20 | 270 |
| Packet loss + VeReMi baseline | AT5 x DROP 0/10/20 (shared with above) + DROP 5 | 15 new |
| Clean safety | attackRate 0 x DROP 0/10/20 | 45 |
| CUSUM ablation | CUSUM off, AT5 DROP0 | 15 |
| Overlap guard ablation | guard off, AT5 DROP20 | 15 |
| delta sensitivity | 0.1, 0.5, 0.7, 1.0 (0.3 shared) | 60 |
| Attack rate (malicious vehicle ratio, relabelled) | 20, 70, 80 (50 shared) | 45 |
| Scalability | N = 20, 30, 50 (10 shared) | 45 (long runs) |
| Handover (runway sweep) | tau 1.0-1.5 x ON/OFF, same detector config as above, all attackers scored | 180 |
| Baseline (segment-reset VeReMi) | computed from the same logs / baseline script (to be checked) | 0 new |

Estimate: about 100 s per standard run, about 20-30 hours total including scalability. Not yet timed.

## Gates (user's experiment scale gates)
0. Prep (no compute): freeze source + hashes + config file in a new folder `frozen_v2/`; do not touch `results/`; write outputs to `results_v2/`.
1. Time one unit of each kind (standard run, N=50 run, one handover-sweep run) and report the total estimate; user approves the cost before the grid.
2. Analysis script written and run on smoke output before the grid (counts from `[PAYOFF]`, dedupe by CID, ground truth = malicious label; late-entry scored and reported separately).
3. Pilot: one cell (AT5 DROP20, 15 seeds) must reproduce 101/105 on the frozen setup; stop if not.
4. Run order: attack variants, packet loss, clean safety, ablations, delta, attack rate, handover sweep, scalability last. Analyse each table as it completes; the first failed sanity check stops dependent runs.
5. Detached runs with a `timeout` cap, resumable, skip-complete logic, one pipeline at a time (shared ports). A power loss on big already happened once; the runner must resume.

## Corrections to the paper (after numbers are in)
- Attack rate = percentage of malicious vehicles; late-entry rule stated; drop AR80 or state it has no honest vehicles.
- State warm-up, CUSUM input, mu0, and the Nash BAN gate; fix the parameter table to match the code.
- Cloud: keep "passive" and add one sentence that calibration messages are logged but not applied (DISABLE_LLM_DECISION=1, LEARNING_RATE=0); fix the simulator banner text.
- One configuration statement for all experiments; no "final patched configuration" for tables that were not run on it.
- Handover section: same detector config as other tables, all attackers scored, OFF arm described (explicit reset), ceiling-effect finding stated as a result.
- Replace the identical-rows explanation with a test (e.g. a run with physical evidence weakened) or soften the claim.
- Artifact: simulator source and edge/bridge/cloud code at the run hashes, fixed manifest names, Python 3.10 note, Zenodo DOI.

## PRE-FLIGHT CORRECTIONS (2026-11-23, read-only checks before launch; supersede the cell table above where they differ)
Verified (Observed):
- Frozen config F reproduces the Jul 20 AT5 DROP20 run exactly: per-car outcomes identical in 15 of 15 seeds (`ctrl_rerun/armB_AT5_DROP20` vs `results/attack_type_robustness_AT5_DROP20_*`). So F is complete and runs are deterministic here. The pilot gate is therefore already met; the grid starts with a re-confirmation cell only.
- Disk: 21 GB free (95% used); grid needs about 0.5 GB (standard log 0.25 MB, N=50 log 1.1 MB).
- Timings: standard 70 s, N=50 894 s, handover-sweep unit 78 s.

Errors in my earlier plan, found by reading the old runs' log headers and scripts:
1. Hidden default loss. `scripts/run_handover_tunable.sh` defaults `PKT_DROP_RATE=1`. The old HTD, attack-rate, CUSUM-ablation, clean-safety and handover-sweep runs all ran at 1% loss (log header `PktDropRate : 1%`); only the packet-loss sweep, attack variants and scalability set it explicitly (0/5/10/20 and 0). The paper never mentions the 1% background loss. Cells must set the loss explicitly; default-condition cells use 1% as before (decision: user) and the paper states it.
2. A shared base cell is missing from the table: AT5, 10 cars, attackRate 50, loss 1%, 15 seeds, is the base for HTD 0.3, CUSUM ON and attack-rate 50 (+15 runs).
3. Handover sweep: late-entry attackers do not attack in that test (flip threshold 200 m is never reached; the main-table runs use `LATE_FLIP=360`). So "score all attackers" was wrong. Keep the paper's design: score the 5 window-anchored attackers (n=75); the 5 non-attackers per seed (3 honest + 2 late-entry that never flip) give the 0/75 honest. Set the flip threshold explicitly (200) and state it. Detector settings and SIMTIME (40, crossing at 30 s) set explicitly from frozen.env.
4. The CUSUM-OFF arm's 15 raw logs cannot be found: `results/cusum_off` and `results/cusum_on` are empty; only the per-seed lines of the summary text and a 5-seed dir (`ablation_cusum_off_x560_640_t32_5seed`) exist. The 75/105 figure has no raw logs on disk. The re-run replaces it.
5. The VeReMi baseline and its statistics (McNemar, case study, delay) are produced by offline tools over the run logs (`tools/run_fair_segment_reset_veremi_k123_packet_loss.py`, `tools/lock_*.py`, input lists `baseline_input_*_log_paths.csv`). They are not in my 19-hour estimate, and their input paths point to the old dirs; they must be repointed to `results_v2/` and re-run after the grid (analysis compute only; not yet checked for hard-coded paths).
6. Not covered by the plan: the "final-code consistency rerun" (135 runs) and the "patched sensitive ablation smoke" (the paper quotes 37.14% vs 0%). Proposal: drop the consistency rerun (superseded: every table is now on F) and replace the smoke by the new handover sweep; the paper text must then be edited.
7. Analysis script, run manifest and a stricter done-marker (all cars' `[PAYOFF]` lines plus `SIMULATION COMPLETE`) still have to be written and smoke-tested before the grid.
8. "Strong early-confirm override=enabled" in the old config note is not a switch in the code (no such knob found); behaviour is the default, which the exact reproduction in item 1 confirms.

Updated size: about 720 runs, about 19-20 h, plus analysis of the baseline tools.
