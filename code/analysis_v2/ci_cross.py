# Runway sweep scored the way the submitted paper scored it: malicious set = [ATTACK-CROSSING-RELATIVE] setup lines (5 cars/seed), n=75/cell.
import re, glob, random, math, csv
R = "results_v2"
MAL = re.compile(r"\[ATTACK-CROSSING-RELATIVE\] CID:(\d+)")
PAY = re.compile(r"\[PAYOFF\] CID:(\d+).*?demoted=(YES|NO)")
HTD = re.compile(r"\[HTD\] CID:(\d+).*?banStreak_at_crossing=(\d+)")
CLD = re.compile(r"\[NO-HANDOVER-COLDSTART\] CID:(\d+).*?banStreak_at_crossing=(\d+)")
FP_PAY = re.compile(r"\[PAYOFF\] CID:(\d+).*?demoted=(YES|NO).*?malicious=(YES|NO)")

def per_seed(tau, mode):
    out = {}
    for f in sorted(glob.glob(f"{R}/grid/cross_tau{tau}_{mode}/{mode}_seed*_crossrel.log")):
        s = int(re.search(r"seed(\d+)_", f).group(1))
        t = open(f, errors="replace").read()
        mal = {int(c) for c in MAL.findall(t)}
        dem = {}
        for c, d in PAY.findall(t): dem[int(c)] = d == "YES"
        mid = {}
        for c, b in (HTD if mode == "ON" else CLD).findall(t): mid[int(c)] = int(b) >= 1
        honest_fp = sum(1 for c, d in dem.items() if c not in mal and d)
        out[s] = dict(n=len(mal), k=sum(dem.get(c, False) for c in mal),
                      mid=sum(mid.get(c, False) for c in mal), crossed=sum(c in mid for c in mal),
                      hon=sum(1 for c in dem if c not in mal), fp=honest_fp)
    return out

def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * max(0, c - h), 100 * min(1, c + h)

random.seed(1)
def boot(vals_k, vals_n, B=10000):
    idx = list(range(len(vals_k))); v = []
    for _ in range(B):
        s = [random.choice(idx) for _ in idx]
        v.append(100 * sum(vals_k[i] for i in s) / sum(vals_n[i] for i in s))
    v.sort(); return v[int(.025 * B)], v[int(.975 * B)]

rows = []; cache = {}
for tau in ["1.0", "1.1", "1.2", "1.3", "1.4", "1.5"]:
    for mode in ("ON", "OFF"):
        ps = per_seed(tau, mode); cache[(tau, mode)] = ps
        K = sum(x["k"] for x in ps.values()); N = sum(x["n"] for x in ps.values())
        lo, hi = wilson(K, N); bl, bh = boot([x["k"] for x in ps.values()], [x["n"] for x in ps.values()])
        mid = sum(x["mid"] for x in ps.values()); cr = sum(x["crossed"] for x in ps.values())
        FP = sum(x["fp"] for x in ps.values()); H = sum(x["hon"] for x in ps.values())
        rows.append(dict(tau=tau, mode=mode, seeds=len(ps), caught=f"{K}/{N}", DR=round(100 * K / N, 1), wilson_lo=round(lo, 1), wilson_hi=round(hi, 1),
                         boot_lo=round(bl, 1), boot_hi=round(bh, 1), mid_det=f"{mid}/{cr}", FP=f"{FP}/{H}"))
with open(f"{R}/final_csv/ci_runway_n75.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows: print(r)
print("paired ON-OFF (pp), seed bootstrap, seeds ON>OFF / tie / OFF>ON")
pr = []
for tau in ["1.0", "1.1", "1.2", "1.3", "1.4", "1.5"]:
    a, b = cache[(tau, "ON")], cache[(tau, "OFF")]; ks = sorted(set(a) & set(b))
    dif = [a[s]["k"] - b[s]["k"] for s in ks]; n = [a[s]["n"] for s in ks]
    m = 100 * sum(dif) / sum(n); lo, hi = boot(dif, n)
    pr.append(dict(tau=tau, diff_pp=round(m, 1), boot_lo=round(lo, 1), boot_hi=round(hi, 1), on_better=sum(x > 0 for x in dif), tie=sum(x == 0 for x in dif), off_better=sum(x < 0 for x in dif)))
    print(pr[-1])
with open(f"{R}/final_csv/ci_runway_n75_paired.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(pr[0])); w.writeheader(); w.writerows(pr)
