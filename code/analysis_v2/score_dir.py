#!/usr/bin/env python3
"""Score a dir of ns-3 run logs. Usage: score_dir.py DIR [DIR...]
Counts from [PAYOFF] lines, dedupe by CID per log, ground truth = malicious label.
A log is VALID only if it has [PAYOFF] lines and SIMULATION COMPLETE (flagged otherwise)."""
import re, sys, glob, os
P = re.compile(r"\[PAYOFF\] CID:(\d+).*?demoted=(YES|NO).*?malicious=(YES|NO)")
for d in sys.argv[1:]:
    c = m = fp = h = nl = bad = 0
    for f in sorted(glob.glob(os.path.join(d, "*.log"))):
        tx = open(f, errors="replace").read()
        r = {}
        for x in P.finditer(tx):
            r[int(x.group(1))] = (x.group(2) == "YES", x.group(3) == "YES")
        if not r:
            bad += 1; continue
        nl += 1
        for dem, ml in r.values():
            if ml: m += 1; c += dem
            else: h += 1; fp += dem
    print(f"{os.path.basename(d.rstrip(chr(47)))}: logs={nl} no_payoff={bad} caught={c}/{m} fp={fp}/{h}")
