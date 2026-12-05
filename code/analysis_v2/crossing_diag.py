# mid_det_frac and cold-start count from existing runway-sweep logs (read-only).
import re, glob, collections
R = "results_v2/grid"
PAY = re.compile(r"\[PAYOFF\] CID:(\d+).*?malicious=(YES|NO)")
HTD = re.compile(r"\[HTD\] CID:(\d+) handover.*?banStreak_at_crossing=(\d+)")
COLD = re.compile(r"\[NO-HANDOVER-COLDSTART\] CID:(\d+) .*?banStreak_at_crossing=(\d+)")
tot_cold = 0
print("tau mode  malicious_crossings  banStreak>=1  frac   cold_lines")
for tau in ["1.0", "1.1", "1.2", "1.3", "1.4", "1.5"]:
    for mode, rx in (("ON", HTD), ("OFF", COLD)):
        n = k = cold = 0
        for f in sorted(glob.glob(f"{R}/cross_tau{tau}_{mode}/{mode}_seed*_crossrel.log")):
            t = open(f, errors="replace").read()
            mal = {int(c) for c, m in PAY.findall(t) if m == "YES"}
            seen = {}
            for c, b in rx.findall(t):
                seen[int(c)] = int(b)  # last crossing per car
            if mode == "OFF":
                cold += len(set(int(c) for c, _ in rx.findall(t)))
            for c, b in seen.items():
                if c in mal:
                    n += 1; k += b >= 1
        tot_cold += cold
        print(tau, mode, n, k, round(k / n, 3) if n else None, cold if mode == "OFF" else "")
print("total distinct cold-start cars over all OFF cells:", tot_cold)
