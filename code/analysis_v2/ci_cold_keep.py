# Runway n=75 scoring incl. third arm: cold start + CUSUM kept (grid_cold/keepcusum_*). Run from project root.
import re, glob, random, math, csv
R = "results_v2"
MAL = re.compile(r"\[ATTACK-CROSSING-RELATIVE\] CID:(\d+)")
PAY = re.compile(r"\[PAYOFF\] CID:(\d+).*?demoted=(YES|NO)")
def per_seed(d):
    out = {}
    for f in sorted(glob.glob(f"{d}/OFF_seed*_crossrel.log")) + sorted(glob.glob(f"{d}/ON_seed*_crossrel.log")):
        s = int(re.search(r"seed(\d+)_", f).group(1)); t = open(f, errors="replace").read()
        mal = {int(c) for c in MAL.findall(t)}; dem = {}
        for c, x in PAY.findall(t): dem[int(c)] = x == "YES"
        out[s] = dict(n=len(mal), k=sum(dem.get(c, False) for c in mal), fp=sum(1 for c, x in dem.items() if c not in mal and x), hon=sum(1 for c in dem if c not in mal))
    return out
def wilson(k, n, z=1.96):
    p = k/n; d = 1+z*z/n; c = (p+z*z/(2*n))/d; h = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return 100*max(0, c-h), 100*min(1, c+h)
random.seed(1)
def boot(k, n, B=10000):
    idx = range(len(k)); v = []
    for _ in range(B):
        s = [random.choice(idx) for _ in idx]; v.append(100*sum(k[i] for i in s)/sum(n[i] for i in s))
    v.sort(); return v[int(.025*B)], v[int(.975*B)]
T = ["1.0","1.1","1.2","1.3","1.4","1.5"]
arms = {"ON": lambda t: f"{R}/grid/cross_tau{t}_ON", "COLD": lambda t: f"{R}/grid/cross_tau{t}_OFF", "COLD+CUSUM": lambda t: f"{R}/grid_cold/keepcusum_tau{t}_OFF"}
C = {}; rows = []
for t in T:
    for a, f in arms.items():
        ps = per_seed(f(t)); C[(t, a)] = ps
        K = sum(x["k"] for x in ps.values()); N = sum(x["n"] for x in ps.values()); lo, hi = wilson(K, N)
        bl, bh = boot([x["k"] for x in ps.values()], [x["n"] for x in ps.values()])
        FP = sum(x["fp"] for x in ps.values()); H = sum(x["hon"] for x in ps.values())
        rows.append(dict(tau=t, arm=a, seeds=len(ps), caught=f"{K}/{N}", DR=round(100*K/N,1), wilson_lo=round(lo,1), wilson_hi=round(hi,1), boot_lo=round(bl,1), boot_hi=round(bh,1), FP=f"{FP}/{H}"))
        print(rows[-1])
with open(f"{R}/final_csv/ci_runway_n75_3arm.csv","w",newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print("paired (pp) A-B, seed bootstrap, A>B/tie/B>A")
pr = []
for A, B in [("ON","COLD+CUSUM"),("COLD+CUSUM","COLD"),("ON","COLD")]:
    for t in T:
        a, b = C[(t,A)], C[(t,B)]; ks = sorted(set(a)&set(b)); d = [a[s]["k"]-b[s]["k"] for s in ks]; n = [a[s]["n"] for s in ks]
        lo, hi = boot(d, n)
        pr.append(dict(A=A, B=B, tau=t, diff_pp=round(100*sum(d)/sum(n),1), boot_lo=round(lo,1), boot_hi=round(hi,1), A_better=sum(x>0 for x in d), tie=sum(x==0 for x in d), B_better=sum(x<0 for x in d)))
        print(pr[-1])
with open(f"{R}/final_csv/ci_runway_n75_3arm_paired.csv","w",newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(pr[0])); w.writeheader(); w.writerows(pr)
