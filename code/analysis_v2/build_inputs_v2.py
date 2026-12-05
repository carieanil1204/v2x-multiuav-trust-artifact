# Build baseline-tool inputs from the NEW logs (results_v2). Writes only under results_v2/final_csv.
import re, csv, glob, os, statistics as st
R="results_v2"; B=f"{R}/final_csv"; os.makedirs(f"{B}/baseline_veremi",exist_ok=True)
P=re.compile(r"\[PAYOFF\] CID:(\d+).*?demoted=(YES|NO).*?malicious=(YES|NO)")
def score(f):
    tx=open(f,errors="replace").read(); r={}
    for m in P.finditer(tx): r[int(m.group(1))]=(m.group(2)=="YES",m.group(3)=="YES")
    ok="SIMULATION COMPLETE" in tx and len(r)>=10
    c=sum(d for d,m in r.values() if m); mal=sum(m for d,m in r.values())
    fp=sum(d for d,m in r.values() if not m); hon=sum(not m for d,m in r.values())
    miss=';'.join(str(k) for k,(d,m) in sorted(r.items()) if m and not d)
    fpl=';'.join(str(k) for k,(d,m) in sorted(r.items()) if d and not m)
    return ok,c,mal,fp,hon,miss,fpl
def pct(a,b): return round(100*a/b,2) if b else 0.0
CELLS={"DROP0":f"{R}/scout/pilot_cusumON_loss0","DROP5":f"{R}/grid/pl_DROP5","DROP10":f"{R}/grid/pl_DROP10","DROP20":f"{R}/scout/pilot_cusumON_loss20"}
raw=[];inp=[];agg=[]
for cond,d in CELLS.items():
    rows=[]
    for s in range(1,16):
        f=glob.glob(f"{d}/ON_seed{s}_x560_720_t36.log")[0]; ok,c,m,fp,h,miss,fpl=score(f); assert ok,f
        rows.append((s,c,m,fp,h)); path=os.path.abspath(f)
        raw.append(dict(experiment="packet_loss_robustness",condition=cond,seed=s,caught=c,malicious=m,DR_percent=pct(c,m),false_positive=fp,honest=h,FPR_percent=pct(fp,h),missed_ids=miss,false_positive_ids=fpl))
        inp.append(dict(condition=cond,drop_percent=int(cond[4:]),seed=s,proposed_caught=c,proposed_malicious=m,proposed_DR_percent=pct(c,m),proposed_false_positive=fp,proposed_honest=h,proposed_FPR_percent=pct(fp,h),log_path=path))
    C=sum(r[1] for r in rows);M=sum(r[2] for r in rows);F=sum(r[3] for r in rows);H=sum(r[4] for r in rows)
    drs=[pct(r[1],r[2]) for r in rows];frs=[pct(r[3],r[4]) for r in rows]
    agg.append(dict(experiment="packet_loss_robustness",condition=cond,valid_seeds=15,caught=f"{C}/{M}",pooled_DR_percent=pct(C,M),DR_mean_percent=round(st.mean(drs),2),DR_std=round(st.stdev(drs),2),false_positive=f"{F}/{H}",pooled_FPR_percent=pct(F,H),FPR_mean_percent=round(st.mean(frs),2),FPR_std=round(st.stdev(frs),2)))
def wr(p,rows):
    with open(p,"w",newline="") as fh:
        w=csv.DictWriter(fh,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
wr(f"{B}/packet_loss_robustness_per_seed_raw.csv",raw); wr(f"{B}/packet_loss_robustness_aggregate_summary.csv",agg)
wr(f"{B}/baseline_veremi/baseline_input_packet_loss_log_paths.csv",inp)
# clean safety
craw=[];fps=0;hon=0
for s in range(1,16):
    f=glob.glob(f"{R}/grid/clean_loss1/ON_seed{s}_x560_720_t36.log")[0]; ok,c,m,fp,h,_miss,_fpl=score(f); assert ok and m==0,f
    craw.append(dict(experiment="clean_cusum_safety",condition="CLEAN_HONEST",seed=s,honest=h,false_positive=fp,FPR_percent=pct(fp,h))); fps+=fp;hon+=h
wr(f"{B}/clean_cusum_safety_per_seed_raw.csv",craw)
wr(f"{B}/clean_cusum_safety_aggregate_summary.csv",[dict(experiment="clean_cusum_safety",condition="CLEAN_HONEST",valid_seeds=15,honest=hon,false_positive=f"{fps}/{hon}",overall_FPR_percent=pct(fps,hon),result="PASS" if fps==0 else "FAIL")])
for r in agg: print(r["condition"],r["caught"],r["false_positive"])
print("clean",fps,hon)
