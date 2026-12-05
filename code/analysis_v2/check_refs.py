# Check every cited bib entry against Crossref: DOI -> registered title; no DOI -> best title match. Sends only public titles/DOIs.
import re, json, urllib.request, urllib.parse, difflib, sys
root = sys.argv[1]
bib = open(f"{root}/paper/references.bib", encoding="utf-8").read()
tex = open(f"{root}/paper/main.tex", encoding="utf-8").read()
cited = set()
for m in re.finditer(r"\\cite[a-z]*\{([^}]*)\}", tex):
    cited.update(k.strip() for k in m.group(1).split(","))
entries = {}
for m in re.finditer(r"@(\w+)\{([^,]+),(.*?)\n\}", bib, re.S):
    body = m.group(3) + chr(10)
    def f(name):
        x = re.search(name + r"\s*=\s*[\{\"](.*?)[\}\"],?\s*\n", body, re.S | re.I)
        return re.sub(r"[{}\n]", " ", x.group(1)).strip() if x else ""
    entries[m.group(2).strip()] = dict(title=f("title"), doi=f("doi"), year=f("year"), author=f("author")[:50])
print("cited keys:", len(cited), "bib entries:", len(entries))
print("cited but not in bib:", sorted(cited - set(entries)))
print("in bib but not cited:", sorted(set(entries) - cited))
def get(url):
    r = urllib.request.Request(url, headers={"User-Agent": "reference-check/1.0"})
    return json.load(urllib.request.urlopen(r, timeout=30))
def norm(t): return re.sub(r"[^a-z0-9 ]", "", t.lower())
for k in sorted(cited & set(entries)):
    e = entries[k]; res = ""
    try:
        if e["doi"]:
            d = get("https://api.crossref.org/works/" + urllib.parse.quote(e["doi"].strip()))["message"]
            ct = (d.get("title") or [""])[0]; src = "DOI"
            yr = (d.get("issued", {}).get("date-parts") or [[None]])[0][0]
        else:
            q = get("https://api.crossref.org/works?rows=1&query.bibliographic=" + urllib.parse.quote(e["title"]))["message"]["items"]
            d = q[0] if q else {}; ct = (d.get("title") or [""])[0]; src = "SEARCH"; yr = (d.get("issued", {}).get("date-parts") or [[None]])[0][0]
        r = difflib.SequenceMatcher(None, norm(e["title"]), norm(ct)).ratio()
        flag = "OK " if r >= 0.85 else "CHECK"
        print(f"{flag} {k:28s} {src:6s} sim={r:.2f} bibyear={e['year']} crossrefyear={yr} doi={e['doi'] or d.get('DOI','')}")
        if r < 0.85: print(f"      bib:      {e['title'][:110]}\n      crossref: {ct[:110]}")
    except Exception as ex:
        print(f"ERR  {k:28s} {type(ex).__name__} {str(ex)[:80]} doi={e['doi']}")
