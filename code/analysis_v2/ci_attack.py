# Wilson + seed-cluster bootstrap CIs for every grid cell; paired seed-bootstrap for ON-vs-OFF comparisons. Reads logs only.
import re, glob, os, random, math, csv
R="results_v2"; P=re.compile(r"\[PAYOFF\] CID:(\d+).*?demoted=(YES|NO).*?malicious=(YES|NO)")
def per_seed(d):
    out={}
    for f in sorted(glob.glob(d+"/*.log")):
        s=int(re.search(r"seed(\d+)_",f).group(1)); r={}
        for m in P.finditer(open(f,errors="replace").read()): r[int(m.group(1))]=(m.group(2)=="YES",m.group(3)=="YES")
        out[s]=(sum(d_ for d_,m in r.values() if m),sum(m for d_,m in r.values()),sum(d_ for d_,m in r.values() if not m),sum(not m for d_,m in r.values()))
    return out
def wilson(k,n,z=1.96):
    if n==0: return (float("nan"),float("nan"))
    p=k/n; den=1+z*z/n; c=(p+z*z/(2*n))/den; h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return (100*max(0,c-h),100*min(1,c+h))
random.seed(1)
def boot(ps,B=10000):
    ss=list(ps.values()); v=[]
    for _ in range(B):
        smp=[random.choice(ss) for _ in ss]; k=sum(x[0] for x in smp); n=sum(x[1] for x in smp)
        if n: v.append(100*k/n)
    v.sort(); return v[int(.025*len(v))],v[int(.975*len(v))]

cells={}
for d in sorted(glob.glob(f"{R}/grid_at/*/")): cells[os.path.basename(d.rstrip("/"))]=per_seed(d)
for a in ("0","20"): cells["at5_DROP"+a]=per_seed(f"{R}/scout/pilot_cusumON_loss{a}")
cells["at5_DROP10"]=per_seed(f"{R}/grid/pl_DROP10")
cells["ovl_ON_DROP20"]=per_seed(f"{R}/scout/pilot_cusumON_loss20")
rows=[]
for name,ps in sorted(cells.items()):
    k=sum(x[0] for x in ps.values()); n=sum(x[1] for x in ps.values()); fk=sum(x[2] for x in ps.values()); fn=sum(x[3] for x in ps.values())
    w=wilson(k,n); b=boot(ps); fw=wilson(fk,fn)
    rows.append(dict(cell=name,seeds=len(ps),caught=f"{k}/{n}",DR=round(100*k/n,2),DR_wilson_lo=round(w[0],1),DR_wilson_hi=round(w[1],1),DR_seedboot_lo=round(b[0],1),DR_seedboot_hi=round(b[1],1),FP=f"{fk}/{fn}",FP_upper95=round(fw[1],1)))
with open(f"{R}/final_csv/ci_attack_variants.csv","w",newline="") as fh:
    w=csv.DictWriter(fh,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
for r in rows: print(r["cell"],r["caught"],r["DR"],r["DR_wilson_lo"],r["DR_wilson_hi"],"FP",r["FP"],r["FP_upper95"])
# guard OFF vs ON: seeds with a false demotion
for nm in ("ovl_OFF_DROP20","ovl_ON_DROP20"): print(nm,"seeds with FP:",[s for s,x in cells[nm].items() if x[2]>0])
