# Rebuild the three result figures from the v2 CSVs (read-only on data). Run from the muti-uav-trust-udated root.
import csv, math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = "results/final_csv"; OUT = "paper/figures"
plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.alpha": 0.3})

def wil(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * max(0, c - h), 100 * min(1, c + h)

# 1) runway sweep (n=75)
rows = list(csv.DictReader(open(f"{R}/ci_runway_n75.csv")))
taus = sorted({float(r["tau"]) for r in rows})
fig, ax = plt.subplots(figsize=(4.2, 3.2))
for mode, lab, mk in (("ON", "Continuity on", "o-"), ("OFF", "Continuity off", "s--")):
    rr = {float(r["tau"]): r for r in rows if r["mode"] == mode}
    y = [float(rr[t]["DR"]) for t in taus]
    lo = [float(rr[t]["wilson_lo"]) for t in taus]; hi = [float(rr[t]["wilson_hi"]) for t in taus]
    ax.errorbar(taus, y, yerr=[[a - b for a, b in zip(y, lo)], [b - a for a, b in zip(y, hi)]], fmt=mk, capsize=2.5, label=lab)
ax.set_xlabel("Post-crossing runway $\\tau$ (s)"); ax.set_ylabel("Detection rate (%)"); ax.set_ylim(-3, 103); ax.legend(loc="upper left")
fig.tight_layout(); fig.savefig(f"{OUT}/handover_continuity.pdf"); plt.close(fig)

# 2) packet loss vs baseline
st = list(csv.DictReader(open(f"{R}/baseline_veremi/proposed_vs_best_clean_safe_segment_reset_statistical_tests.csv")))
loss = [int(r["condition"].replace("DROP", "")) for r in st]
fig, ax = plt.subplots(figsize=(4.2, 3.2))
for key, lab, mk in (("proposed", "Proposed", "o-"), ("segment_reset", "VeReMi segment-reset (K=2)", "s--")):
    y = [float(r[f"{key}_DR_percent"]) for r in st]
    lo = [float(r[f"{key}_DR_CI95_low"]) for r in st]; hi = [float(r[f"{key}_DR_CI95_high"]) for r in st]
    ax.errorbar(loss, y, yerr=[[a - b for a, b in zip(y, lo)], [b - a for a, b in zip(y, hi)]], fmt=mk, capsize=2.5, label=lab)
ax.set_xlabel("Packet loss (%)"); ax.set_ylabel("Detection rate (%)"); ax.set_ylim(60, 102); ax.set_xticks(loss); ax.legend(loc="lower left")
fig.tight_layout(); fig.savefig(f"{OUT}/packet_loss_baseline.pdf"); plt.close(fig)

# 3) scalability: DR (with Wilson) and mean wall-clock per run
cells = {r["cell"]: r for r in csv.DictReader(open(f"{R}/ci_all_cells.csv"))}
N = [10, 20, 30, 50]
dr = [96.19] + [float(cells[f"scal_N{n}"]["DR"]) for n in N[1:]]
lo = [90.6] + [float(cells[f"scal_N{n}"]["DR_wilson_lo"]) for n in N[1:]]
hi = [98.5] + [float(cells[f"scal_N{n}"]["DR_wilson_hi"]) for n in N[1:]]
rt = [72, 174, 351, 953]
fig, ax = plt.subplots(figsize=(4.2, 3.2))
ax.errorbar(N, dr, yerr=[[a - b for a, b in zip(dr, lo)], [b - a for a, b in zip(dr, hi)]], fmt="o-", capsize=2.5, color="C0", label="Detection rate")
ax.set_xlabel("Vehicles"); ax.set_ylabel("Detection rate (%)", color="C0"); ax.set_ylim(40, 102); ax.set_xticks(N)
ax2 = ax.twinx(); ax2.plot(N, rt, "s--", color="C3", label="Wall-clock per run"); ax2.set_ylabel("Wall-clock per run (s)", color="C3"); ax2.grid(False)
fig.tight_layout(); fig.savefig(f"{OUT}/scalability_runtime.pdf"); plt.close(fig)
print("figures ok")
