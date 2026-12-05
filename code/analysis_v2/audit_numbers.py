# Number audit: every number in the abstract, results, limitations and conclusion must appear in a result CSV / log summary (rounded) or be on a reviewed allow-list.
import re, csv, glob, sys
root = sys.argv[1]
tex = open(f"{root}/paper/main.tex", encoding="utf-8").read()
# --- numbers available in CSVs (as rounded strings at 0,1,2,3 decimals)
avail = set()
def add(v):
    try: x = float(v)
    except: return
    for d in (0, 1, 2, 3, 4, 5):
        avail.add(f"{x:.{d}f}")
    avail.add(f"{x:g}")
for f in glob.glob(f"{root}/results/final_csv/**/*.csv", recursive=True):
    for row in csv.reader(open(f, errors="replace")):
        for c in row:
            for tok in re.findall(r"\d+/\d+|-?\d+\.?\d*", c):
                if "/" in tok:
                    a, b = tok.split("/"); add(a); add(b)
                    if int(b): add(100 * int(a) / int(b))
                else: add(tok)
# extra: derived quantities computed in the text (documented)
derived = {
 "7.9":"upper95 0/45","11.6":"upper95 1/45","2.5":"upper95 0/150","20.4":"upper95 0/15","41.1":"AT1 wilson","59.9":"AT1 wilson",
 "2.3":"baseline FP wilson low","17.9":"baseline FP wilson high","0.00098":"sign test 11/0","0.0078":"mcnemar","0.00012":"mcnemar","0.25":"mcnemar",
 "13.33":"gain","13.3":"gain","24":"gain","48":"gain","37.3":"gain","48.0":"gain",
 "72":"mean wall","174":"mean wall","351":"mean wall","953":"mean wall","168":"min","182":"max","331":"min","403":"max","872":"min","1133":"max",
 "145":"cold-start cars per cell","37":"HTD crossing records","35":"banStreak>=1","73":"cold-start records",
 "5.0":"falsified emits/run","6.2":"falsified emits/run","7.5":"falsified emits/run","10.0":"falsified emits/run",
 "7":"attackers/seed","15":"seeds/obs","49":"min routed beacons detected","55":"max routed beacons detected",
}
for k in derived: avail.add(k)
# --- text scopes to audit
def scope(a, b):
    i = tex.index(a); j = tex.index(b, i); return tex[i:j]
parts = {
 "abstract": scope(r"\abstract{", r"\keywords"),
 "results": scope(r"\section{Experimental Results and Discussion}", r"\section{Limitations and Future Work}"),
 "limits+concl": scope(r"\section{Limitations and Future Work}", r"\backmatter"),
}
unmatched = []
for name, t in parts.items():
    t = re.sub(r"%.*", "", t)
    t = re.sub(r"\\(label|ref|cite|eqref)\{[^}]*\}", "", t)
    for m in re.finditer(r"(?<![\w.])(\d+(?:\.\d+)?)(?:\\?%)?", t):
        tok = m.group(1)
        if tok in avail: continue
        ctx = t[max(0, m.start() - 45): m.end() + 25].replace("\n", " ")
        unmatched.append((name, tok, ctx))
print("unmatched numbers:", len(unmatched))
for n, tok, ctx in unmatched: print(f"[{n}] {tok}  ...{ctx}...")
