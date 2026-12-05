# PAPER_EDIT_LIST: per-claim edits to `main.tex` (draft for user review, 2026-11-25)

Source of new numbers: `docs/RESULTS_V2.md` (sections 1-10). Manuscript: `paper_draft2/Scientific_Reports_Manuscript_FINAL.zip` -> `main.tex` (line numbers refer to it). No manuscript or artifact file has been edited yet.
Status key: **FALSE** = contradicted by the new run; **CHANGE** = number or wording must change; **ADD** = missing disclosure; **KEEP** = still true.

## A. Claims the new data contradict (must be rewritten, not just renumbered)
| # | Where (line) | Old claim | New fact | Edit |
|---|---|---|---|---|
| A1 | Abstract; 1033-1038; Table handover; 1063-1066 | Continuity ON is flat at 94.7-97.3% for all tau; OFF goes 0% to 97.3%; window about 500 ms; continuity "closes" it | ON rises 34.3 (tau 1.0-1.2), 43.8, 51.4, 69.5% (tau 1.5). OFF 0, 0, 0, 17.1, 34.3, 69.5%. Paired gain +34.3/+34.3/+34.3/+26.7/+17.1/0.0 pp. Both converge at 69.5% at tau 1.5. Scored on 7 attackers (105 decisions), not 5 (75) | Replace table, figure, text. Say HTD gives a head start of up to about 0.4 s of runway and no gain from 1.5 s. Do not say "closes the window" or "94.7-97.3%". Recompute figure `handover_continuity.pdf` |
| A2 | 1076-1099 (mid_det_frac 2.7% ON / 97.3% OFF, constant across tau) | Mechanism claim from a diagnostic | RECOMPUTED on new logs (`analysis_v2/crossing_diag.py`): fraction of attackers with banStreak>=1 at the crossing = 53.8% with continuity (35/65 records), 0% cold start (0/101), constant across all six tau. Constant-in-tau holds; the values and their direction do NOT match the old text. The ON and OFF record counts differ (65 vs 101), so the two fractions are not strictly like for like | Rewrite 1076-1099 with the new values and the caveat, or delete the paragraph. Do not keep 2.7%/97.3% |
| A3 | Abstract; 1156; 1389; 1411; CUSUM table (75/105 = 71.43%) | CUSUM lifts detection 71.43% to 96.19% (+24.8 pp) | In the final config CUSUM ON = OFF = 101/105 (0.0 pp, 15 of 15 seeds equal) at 0% and 20% loss. With weakened evidence: ON 91/105 (86.7%) vs OFF 77/105 (73.3%), +13.3 pp (seed bootstrap 9.5 to 17.1) | Rewrite as: CUSUM is a backup that matters when physical evidence is weak (+13.3 pp); adds nothing when evidence is strong. Remove "lifts 71.43 to 96.19". Remove CUSUM as an independent contribution claim in contributions item 3 and conclusion |
| A4 | Abstract; 1269; 1389; 1411 | 91.43% at 20% loss; +12.38 pp over baseline (79.05%) | Proposed 101/105 (96.19%) at every loss level 0-20%; baseline 98/105 (93.3), 93 (88.6), 87 (82.9) at 5/10/20%; gain +2.9/+7.6/+13.3 pp; McNemar p 0.016 / 0.0005 / 8e-6; baseline has 3/45 FP at 20% | Replace all numbers and the figure. The loss curve is flat (ceiling), so say "insensitive to loss in 0-20%", not "degrades gracefully". Re-derive Bonferroni sentence (1295): with new p-values 5%: 0.0156 (not below 0.0125 for 4 levels), 10%: 0.0005, 20%: 8e-6 |
| A5 | 1114-1118; delta table | delta=1.0 adds one false demotion (FPR 2.22%) | delta=1.0: 101/105, FP 0/45 | Remove the false-demotion sentence. Detection is flat for all delta (ceiling), keep that. Selected delta=0.3 stays |
| A6 | Attack-rate text (1255); attack model (~773, 859); Table attack-rate | "falsification probability" varied "while keeping the malicious vehicle ratio"; "varying it does not change the number of malicious vehicles" | CONFIRMED in source (`unified_v91_multiuav_handover_defense.cc:3539`): `nMalicious = round(nCars*attackRate/100)`, plus `ceil(0.25*nMalicious)` late-entry attackers (line 3643). The per-car `m_attackRate` is stored but never used, so there is NO per-beacon falsification probability. 20%: 43/45; 50%: 101/105; 70%: 130/135; 80%: 145/150; FP 0/105, 0/45, 0/15, 0/0 | Rewrite the definition (percentage of malicious vehicles), 1255, and the table header. Honest vehicles shrink at 70-80% so FP is unmeasurable there. The 1.11-point range text becomes 95.6-96.7 |
| A7 | 859 | "seven of ten cars malicious, 50% chance to send a beacon" | CONFIRMED false half: 50% of 10 cars = 5 malicious + 2 late-entry = 7 attackers, 3 honest (that part is right). The "50% chance to send a beacon" does not exist in the code | Delete the "50% chance to send" clause; fix 763-800 and the parameter table the same way |
| A8 | Abstract; 1195; 1198; 1398 | Timestamp-only falls from 92.38 to 49.52 at 20% loss; speed-only 82.86% at 20% loss | AT1: 93.3 / 78.1 / 50.5% (53/105, Wilson 41.1-59.9). AT3: 87.6 / 86.7 / 81.0% (92, 91, 85 of 105). AT0/2/4/5: 96.19% at all losses | Update numbers. KEEP the AT1 limitation, it is the real weak spot. Say AT0/2/4/5 identical = ceiling |

## B. Numbers to update (same claim, new value)
| # | Where | Old | New |
|---|---|---|---|
| B1 | Scalability table, 1301, 1396 | DR 96.19 / 83.08 / 72.28 / 52.29; runtime 86.73 / 218.53 / 438.60 / 1189.40 s | DR 96.19 / 83.08 / 72.28 / 51.88 (50 cars: 249/480, Wilson 47.4-56.3); FP 0/45, 0/105, 0/165, 0/270; mean wall-clock per run 72 / 174 / 351 / 953 s (range 50 cars: 872-1133 s). State: wall-clock simulation time on one idle workstation, not method overhead |
| B2 | 984-986 | Clean safety 0/150; rule of three | 0/150 at 1% loss (clean_loss1) holds; upper bound 2.5%; 0/45 per config bound 7.9%. Add Wilson bounds |
| B3 | Overlap guard table, 1353-1381 | Guard off 1 FP, guard on 0 | Reproduced: off 101/105, FP 1/45 (seed 13, upper 11.6%); on 101/105, FP 0/45. One event: say "suggestive, not significant", drop "eliminates" and "contributes independently" |
| B4 | 902, 965, 1108 (5-seed smoke tests, 37.14% vs 0%) | Diagnostic smoke test | Superseded by the 15-seed weakened-evidence test and the tau sweep. Delete the smoke-test paragraphs or replace by the weakened-evidence CUSUM result |
| B5 | 961 | 145 cold-start transitions in OFF logs | RECOMPUTED: 145 distinct cold-start cars in EACH OFF cell (15 seeds), identical for all six tau (`NO-HANDOVER-COLDSTART` lines). The old number reproduces | Keep 145 but say "per OFF configuration (15 seeds)" |
| B6 | All tables | Wilson CIs only for some | Add Wilson 95% and seed-cluster bootstrap CIs everywhere (`ci_all_cells.csv`, `ci_attack_variants.csv`, `ci_paired_comparisons.csv`) |
| B7 | Baseline table 1272 and Fig 1334(a) | Old K choice and values | New best clean-safe K=2, W=5; table from `baseline_veremi/`. Figures `packet_loss_baseline.pdf`, `scalability_runtime.pdf`, `handover_continuity.pdf` rebuilt last |

## C. Disclosures to add (missing from the submitted paper)
| # | Add | Evidence |
|---|---|---|
| C1 | One frozen configuration for all tables: hard_only veremi, gate 0.12, speed_tol 6, pos_tol 15, max_gap 3, min_violations 2, overlap guard on (min p 0.50), CUSUM input veremi, H 0.8, min_obs 3, edge max 0.50, warm-up 5, HTD 0.30. Name warm-up (never stated before) | `frozen_v2/frozen.env`, `HASHES.txt` |
| C2 | Background packet loss: 1% in attack-rate, delta, runway and attack-variant (DROPx) cells where stated; 0% in scalability and CUSUM ablation; x% means total loss as set | `run_grid.sh`, `env.txt` per cell |
| C3 | Cloud (Ollama llama3) is passive in evaluation: `DISABLE_LLM_DECISION=1`, `LEARNING_RATE=0`; calibrations are logged but never applied. Rewrite 378-400 (Cloud Intelligence Layer) and abstract wording "edge-cloud" accordingly | frozen.env, edge server |
| C4 | Ground truth and scoring: `[PAYOFF]` lines, deduplicated by vehicle ID (the simulator prints each twice). | `analysis_v2/score_dir.py` |
| C5 | Runway sweep design: offset -1.5 s, window 2*tau, 40 s run, scored on all 7 attackers (105 per cell) | `run_grid.sh cross()` |
| C6 | The same 4 late-entry attackers are missed in every seed (6 to 15 beacons seen vs about 67): detection ceiling is 101/105 = 96.19%. Explains why many cells are identical | Observed, `RESULTS_V2.md` section 1 |
| C7 | Intermittent simulator segfault (ns-3 NR library, 1 of about 500 runs, tau 1.0 ON seed 15); rerun completed | `grid_rerun_fix.log` |
| C8 | Scenario limits: 10 cars, 3 honest vehicles, one road layout, two zones; FP upper bound 7.9% at 0/45; 0/15 and 0/0 at attack rate 70/80% | Limitations section 1391-1404 |
| C9 | Baseline selection: K in {1,2,3}, W=5, best clean-safe K=2; baseline FP 3/45 at 20% loss | `baseline_veremi/` |
| C10 | Statistics: Wilson, seed-cluster bootstrap (10,000), paired differences, exact McNemar; Holm or Bonferroni stated per family | `ci_all.py`, `ci_attack.py` |

## D. Wording to soften (claims the evidence cannot carry)
| # | Where | Edit |
|---|---|---|
| D1 | Contributions item 4 ("increased robustness without any false positive detections in all considered scenarios") | Say "no false positives observed in 45 honest decisions per configuration (upper bound 7.9%); delta=1.0 and guard-off results revised" |
| D2 | 1389 "each contribute independently" | Only HTD (short runway) and the loss advantage over baseline are supported; CUSUM and guard are not independently shown |
| D3 | 1004, 1195 "does not depend on a single attack signature" | Keep for AT0/2/4/5 (ceiling); AT1 and AT3 show dependence on evidence strength |
| D4 | 1411 conclusion "no false positives observed during all ns-3 simulations" | Guard-off arm has 1 FP; restate as per-configuration |
| D5 | 1306 "execution time ... reflecting added cost of processing" | Runtime grows with vehicle count in the simulator; do not attribute it to the method |

## E. Artifact (after the manuscript is reviewed)
Update `paper_artifact_v1.0/`: simulator source and hashes (da3f94e31ba1..., edge 1dfc4fe78462...), `frozen_v2/`, `results_v2/run_grid.sh`, `run_attack_grid.sh`, `analysis_v2/`, new logs and final CSVs; fix manifest names (singular `attack_variant_patched_final_*`, overlap CSVs path); Python 3.10 (ns3-env) note; replace "Zenodo DOI will be deposited" with a real DOI; table numbers to match the journal draft.

## F. Items settled on 2026-11-25 (no new runs)
1. ATTACK_RATE meaning: settled from source (A6, A7).
2. mid_det_frac and the 145 count: recomputed from the new logs (A2, B5).
3. tau 1.0-1.2 identical results: EXPLAINED (Observed). The attack emits the same number of falsified beacons per run at tau 1.0, 1.1 and 1.2 (5.0 per run each; 6.2 at 1.3, 7.5 at 1.4, 10.0 at 1.5), so the detector sees identical input and returns identical output. It is a beacon-discretisation step of the stress scenario, not a detector property. Add one sentence to the runway-sweep text and to the limits.
4. Reviewer comments were never seen; if the journal sends them later, re-check this list against them.

## Order of work
1. You review this list. 2. I edit `main.tex` (tables, text, abstract) in a copy, not in place. 3. Rebuild figures last. 4. Artifact update. 5. Independent number audit (every number traces to a CSV) before any submission.
