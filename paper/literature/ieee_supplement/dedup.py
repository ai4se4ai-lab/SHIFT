import json, re, csv, glob, pathlib
OUT = pathlib.Path(__file__).parent
norm = lambda t: re.sub(r"[^a-z0-9]", "", (t or "").lower())[:80]
ndoi = lambda d: (d or "").lower().replace("https://doi.org/", "").strip()
recs = {}
for f in ["slr/records.jsonl", "v4_taxonomy/generated/records_v4.jsonl", "slr_scopus/records.jsonl"]:
    for l in open(OUT.parent / f):
        r = json.loads(l); recs[r["id"]] = r
reg = {r["study_key"] for r in csv.DictReader(open(OUT.parent / "v4_taxonomy/generated/study_register.csv"))}
regrep = set()
for r in csv.DictReader(open(OUT.parent / "v4_taxonomy/generated/study_register.csv")):
    regrep |= set(r["reports"].split(";")) | set(r["reports"].split("|"))
rec_doi = {ndoi(r.get("doi")): k for k, r in recs.items() if r.get("doi")}
rec_title = {norm(r.get("title")): k for k, r in recs.items()}
bib = open(OUT.parent.parent.parent / "docs/JSS/v4/references.bib").read().lower()
bib_t = {norm(t) for t in re.findall(r"title\s*=\s*[{\"]+(.+?)[}\"]+\s*,\s*\n", bib)}
hits = {}
for f in sorted(glob.glob(str(OUT / "raw/*.jsonl"))):
    q = pathlib.Path(f).stem
    for l in open(f):
        w = json.loads(l); k = w["id"]
        if k in hits: hits[k]["queries"].append(q); continue
        ab = ""
        if w.get("abstract_inverted_index"):
            pos = [(p, t) for t, ps in w["abstract_inverted_index"].items() for p in ps]; ab = " ".join(t for _, t in sorted(pos))
        d = ndoi(w.get("doi")); t = norm(w.get("title"))
        rid = rec_doi.get(d) or rec_title.get(t)
        hits[k] = {"openalex": k, "doi": d, "title": w.get("title"), "year": w.get("publication_year"),
                   "venue": ((w.get("primary_location") or {}).get("source") or {}).get("display_name"),
                   "type": w.get("type"), "cites": w.get("cited_by_count"), "queries": [q], "abstract": ab,
                   "in_records": rid, "in_register": bool(rid and rid in regrep), "in_bib": bool((d and d in bib) or t in bib_t)}
with open(OUT / "hits.jsonl", "w") as fh:
    for h in hits.values(): fh.write(json.dumps(h) + "\n")
H = list(hits.values())
print("unique", len(H), "in_records", sum(bool(h["in_records"]) for h in H), "in_register", sum(h["in_register"] for h in H), "in_bib", sum(h["in_bib"] for h in H))
