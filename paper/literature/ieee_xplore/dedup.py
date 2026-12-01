import json, re, csv, glob, pathlib
OUT = pathlib.Path(__file__).parent
norm = lambda t: re.sub(r"[^a-z0-9]", "", re.sub(r"<[^>]+>", "", (t or "")).lower())[:80]
ndoi = lambda d: (d or "").lower().strip()
recs = {}
for f in ["slr/records.jsonl", "v4_taxonomy/generated/records_v4.jsonl", "slr_scopus/records.jsonl"]:
    for l in open(OUT.parent / f):
        r = json.loads(l); recs[r["id"]] = r
regrep = set()
for r in csv.DictReader(open(OUT.parent / "v4_taxonomy/generated/study_register.csv")):
    regrep |= set(re.split(r"[;|]", r["reports"]))
rec_doi = {ndoi(r.get("doi")): k for k, r in recs.items() if r.get("doi")}
rec_title = {norm(r.get("title")): k for k, r in recs.items()}
hits = {}
for f in sorted(glob.glob(str(OUT / "raw/*.jsonl"))):
    q = pathlib.Path(f).stem
    for l in open(f):
        a = json.loads(l); k = a.get("doi") or a["article_number"]
        if k in hits: hits[k]["queries"].append(q); continue
        rid = rec_doi.get(ndoi(a.get("doi"))) or rec_title.get(norm(a.get("title")))
        hits[k] = {"key": k, "article_number": a.get("article_number"), "doi": a.get("doi"), "title": re.sub(r"<[^>]+>", "", a.get("title", "")),
                   "year": a.get("publication_year"), "venue": a.get("publication_title"), "content_type": a.get("content_type"),
                   "pages": f'{a.get("start_page","")}-{a.get("end_page","")}', "authors": [x["full_name"] for x in a.get("authors", {}).get("authors", [])],
                   "abstract": a.get("abstract", ""), "queries": [q], "in_records": rid, "in_register": bool(rid and rid in regrep)}
with open(OUT / "hits.jsonl", "w") as fh:
    for h in hits.values(): fh.write(json.dumps(h) + "\n")
H = list(hits.values())
print("unique", len(H), "already screened", sum(bool(h["in_records"]) for h in H), "in_register", sum(h["in_register"] for h in H), "NEW", sum(not h["in_records"] for h in H))
