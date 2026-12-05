> **Read docs/ERRATA_RESULTS_V2.md first: sections 2, 6 and 8 below contain values corrected later.**

# RESULTS_V2: corrected results, one frozen configuration

Status: DRAFT for user review. Source: `results_v2/final_csv/`, `results_v2/GRID_SUMMARY.txt`, `ci_all_cells.csv`, `ci_paired_comparisons.csv`. Label for every number: **Observed** (our measurement, 15 seeds, scored from `[PAYOFF]` lines, deduped by CID).

## 0. What changed versus the submitted paper
- Every table now comes from one frozen config (`frozen_v2/frozen.env`, hashes in `frozen_v2/HASHES.txt`), one simulator binary, one edge server, one scorer. The old tables mixed configs (warm-up 0 vs 5, with and without overlap guard, different detector defaults).
- Background packet loss: 1% unless a cell states otherwise (old runner default, undisclosed). Scalability cells and CUSUM ablation use 0%.
- Attack rate = percentage of malicious vehicles (not a falsification probability at fixed ratio). 50% of 10 cars = 5 initial + 2 late-entry attackers (`ceil(0.25*nMalicious)`) + 3 honest.
- Cloud (Ollama llama3) is passive: `DISABLE_LLM_DECISION=1`, `LEARNING_RATE=0`. Calibrations are logged, never applied.
- Intermittent simulator segfault (NR library, SIGSEGV, one run in the grid, tau 1.0 ON seed 15). Rerun completed clean.

## 1. Main configuration (10 cars, 50% attackers, 15 seeds)
Detection 101/105 = 96.19% (Wilson 90.6 to 98.5; seed-bootstrap 92.4 to 99.0). False positives 0/45 honest (95% upper bound 7.9%).
Clean run (no attackers): 0/150 FP (upper bound 2.5%).
The 4 missed attackers are the same late-entry vehicles in every seed: they get 6 to 15 beacons in the attack zone versus about 67 for early attackers. Limited exposure, not a tuning gap.

## 2. Packet loss robustness
| Loss | Proposed DR | Baseline (VeReMi segment-reset, K=2, W=5) | Gain pp | McNemar p |
|---|---|---|---|---|
| 0% | 101/105 (96.19) | 101/105 (96.19) | 0.0 | 0.125 |
| 5% | 101/105 | 98/105 (93.33) | +2.86 | 0.0156 |
| 10% | 101/105 | 93/105 (88.57) | +7.62 | 0.0005 |
| 20% | 101/105 | 87/105 (82.86), FP 3/45 | +13.33 | 8e-06 |

Proposed curve is flat 0 to 20% loss, FP 0/45 at every level. Baseline degrades and at 20% adds 3 false positives. Baseline K chosen as best clean-safe of K=1,2,3 (K=2). Paired seeds at 20%: proposed better in 11, equal in 4, worse in 0 (sign test p=0.001).
Read: the baseline loses because it resets memory at every contiguous segment, so loss splits segments. The proposed trust state persists across gaps.

## 3. Attack rate (loss 1%)
| Attackers | Caught | DR | Wilson 95% | FP |
|---|---|---|---|---|
| 20% | 43/45 | 95.56 | 85.2 to 98.8 | 0/105 |
| 50% | 101/105 | 96.19 | 90.6 to 98.5 | 0/45 |
| 70% | 130/135 | 96.30 | 91.6 to 98.4 | 0/15 |
| 80% | 145/150 | 96.67 | 92.4 to 98.6 | 0/0 |
Detection holds across attack rates. At 70% and 80% there are too few honest vehicles to bound FP (0/15 gives upper bound 20.4%; 0/0 gives none).

## 4. Falsification strength delta (loss 1%)
delta 0.1, 0.3, 0.5, 0.7, 1.0: all 101/105, FP 0/45. Flat. This is a ceiling effect: physical-consistency evidence catches the attack at every strength tested. Report as "insensitive to delta in the tested range", not as a robustness win.

## 5. CUSUM
- Final config: ON and OFF identical (101/105) at loss 0% and 20%. Paired difference 0.0 pp (15 of 15 seeds equal). CUSUM adds nothing when physical evidence is strong.
- Weakened evidence (shadow test): ON 91/105 (86.67) vs OFF 77/105 (73.33). Paired +13.3 pp (seed-bootstrap 9.5 to 17.1), ON better in 12 seeds, equal 3, worse 0. FP 0/45 both.
- The old +25 pp CUSUM claim is not reproduced. Most likely cause (Inference, not proven): the old runs used weaker evidence settings.
- Detection delay: identical ON/OFF in the final config (proxy only; a timestamped analysis is still open).

## 6. Handover trust discounting (HTD), crossing runway tau
| tau (s) | ON | OFF | Paired diff pp (bootstrap) |
|---|---|---|---|
| 1.0 | 36/105 (34.3) | 0/105 | +34.3 (29.5 to 40.0) |
| 1.1 | 36/105 | 0/105 | +34.3 (29.5 to 40.0) |
| 1.2 | 36/105 | 0/105 | +34.3 (29.5 to 39.0) |
| 1.3 | 46/105 (43.8) | 18/105 (17.1) | +26.7 (21.9 to 32.4) |
| 1.4 | 54/105 (51.4) | 36/105 (34.3) | +17.1 (12.4 to 22.9) |
| 1.5 | 73/105 (69.5) | 73/105 | 0.0 |
FP 0/45 in every cell. HTD matters only at short exposure windows (tau at most 1.4 s); at 1.5 s the two arms are the same. Tau 1.0 to 1.2 give identical results (step behaviour); cause uninvestigated, must be stated as open.

## 7. Scalability (loss 0%)
| Cars | Caught | DR | Wilson 95% | FP |
|---|---|---|---|---|
| 10 | 101/105 | 96.19 | 90.6 to 98.5 | 0/45 |
| 20 | 162/195 | 83.08 | 77.2 to 87.7 | 0/105 |
| 30 | 206/285 | 72.28 | 66.8 to 77.2 | 0/165 |
| 50 | 249/480 | 51.88 | 47.4 to 56.3 | 0/270 |
Detection falls as the scenario grows while FP stays 0. State as a limit of the method at this beacon exposure, not a strength.

## 8. Limits to state in the paper
- Small scenario: 10 cars, 3 honest vehicles, one road layout. FP bound 7.9% at 0/45.
- 4 late-entry attackers never caught (exposure).
- CUSUM adds 0 in the final config.
- Scalability drops with car count.
- Delta and loss curves are flat (ceiling), so they show insensitivity, not a mechanism.
- Intermittent simulator segfault (1 run).
- Attack-variant and overlap-guard tables: re-run done (section 10).
- Reviewer comments never seen.

## 9. Not yet done
Timestamped detection-delay analysis; tau 1.0 to 1.2 step cause; weakened-evidence ablation at 20% loss (about 40 min).

## 10. Attack variants and overlap guard (re-run 2026-11-25, same frozen config, 15 seeds)
Source: `results_v2/grid_at/`, `results_v2/final_csv/ci_attack_variants.csv`. AT5 cells reuse the frozen pilot cells (same config). All 240 runs complete. FP is 0/45 in every attack-variant cell.

| Attack | Loss 0% | Loss 10% | Loss 20% | Old locked (0/10/20) |
|---|---|---|---|---|
| AT0 composite | 101/105 (96.2) | 101/105 | 101/105 | same |
| AT1 timestamp only | 98/105 (93.3) | 82/105 (78.1) | 53/105 (50.5; Wilson 41.1 to 59.9) | 97 / 84 / 52 |
| AT2 GPS only | 101/105 | 101/105 | 101/105 | same |
| AT3 speed only | 92/105 (87.6) | 91/105 (86.7) | 85/105 (81.0) | 92 / 91 / 87 |
| AT4 stealthy | 101/105 | 101/105 | 101/105 | same |
| AT5 adaptive | 101/105 | 101/105 | 101/105 | same |

- AT0, AT2, AT4, AT5 are identical at every loss level (ceiling: same 4 late-entry attackers always missed). AT1 and AT3 are the real stress cases.
- AT1 (timestamp-only) degrades with loss: 93.3 to 50.5 percent. This is the honest weak spot: with only timestamp falsified, physical-consistency evidence is weak and loss removes beacons. State it in the paper.
- Re-run differs from the old locked values by 1 to 2 attackers in AT1 and AT3 (e.g. AT1 loss 10: 82 vs 84; AT3 loss 20: 85 vs 87). Within seed-to-seed variation; use the new numbers.
- Overlap guard, AT5 loss 20%: guard ON 101/105, FP 0/45 (upper 7.9%); guard OFF 101/105, FP 1/45 (seed 13; upper 11.6%). Same as old table. Single false demotion, so the guard effect is suggestive, not significant (one event).
