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
for d in sorted(glob.glob(f"{R}/grid/*/"))+sorted(glob.glob(f"{R}/scout/pilot_*/"))+sorted(glob.glob(f"{R}/scout/weak_*/")):
    cells[os.path.basename(d.rstrip("/"))]=per_seed(d)
rows=[]
for name,ps in cells.items():
    k=sum(x[0] for x in ps.values()); n=sum(x[1] for x in ps.values()); fk=sum(x[2] for x in ps.values()); fn=sum(x[3] for x in ps.values())
    w=wilson(k,n); b=boot(ps) if n else (float("nan"),)*2; fw=wilson(fk,fn)
    rows.append(dict(cell=name,seeds=len(ps),caught=f"{k}/{n}",DR=round(100*k/n,2) if n else "",DR_wilson_lo=round(w[0],1),DR_wilson_hi=round(w[1],1),DR_seedboot_lo=round(b[0],1),DR_seedboot_hi=round(b[1],1),FP=f"{fk}/{fn}",FP_upper95=round(fw[1],1) if fn else ""))
def pair(a,b,label):
    ks=sorted(set(cells[a])&set(cells[b])); dif=[cells[a][s][0]-cells[b][s][0] for s in ks]; tot=sum(x[1] for x in (cells[a][s] for s in ks))
    m=100*sum(dif)/tot; v=[]
    for _ in range(10000):
        smp=[random.choice(dif) for _ in dif]; v.append(100*sum(smp)/tot)
    v.sort(); return dict(comparison=label,seeds=len(ks),diff_pp=round(m,1),boot_lo=round(v[int(.025*len(v))],1),boot_hi=round(v[int(.975*len(v))],1),seeds_a_better=sum(x>0 for x in dif),seeds_equal=sum(x==0 for x in dif),seeds_b_better=sum(x<0 for x in dif))
pairs=[pair("pilot_cusumON_loss0","pilot_cusumOFF_loss0","CUSUM ON-OFF final config loss0"),pair("pilot_cusumON_loss20","pilot_cusumOFF_loss20","CUSUM ON-OFF final config loss20"),pair("weak_shadow_cusumON","weak_shadow_cusumOFF","CUSUM ON-OFF weak evidence")]
for t in ["1.0","1.1","1.2","1.3","1.4","1.5"]: pairs.append(pair(f"cross_tau{t}_ON",f"cross_tau{t}_OFF",f"handover ON-OFF tau {t}"))
for fn_,rs in (("ci_all_cells.csv",rows),("ci_paired_comparisons.csv",pairs)):
    with open(f"{R}/final_csv/{fn_}","w",newline="") as fh:
        w=csv.DictWriter(fh,fieldnames=list(rs[0].keys())); w.writeheader(); w.writerows(rs)
for r in rows: print(r["cell"],r["caught"],r["DR"],f"W[{r['DR_wilson_lo']},{r['DR_wilson_hi']}] B[{r['DR_seedboot_lo']},{r['DR_seedboot_hi']}] FP {r['FP']} up{r['FP_upper95']}")
print()
for r in pairs: print(r)
