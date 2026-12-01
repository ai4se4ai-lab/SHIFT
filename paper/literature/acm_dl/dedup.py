"""Parse ACM DL BibTeX exports and match them to the mapping's screened records and the IEEE Xplore check."""
import json, re, csv, pathlib
OUT = pathlib.Path(__file__).parent
FILEMAP = {**{f"q{i}": f"Q{i}" for i in range(1, 9)}, "q9": "(empty export)", "q10": "N1", "q11": "N2", "q12": "N3", "q13": "N4", "q14": "N5"}
norm = lambda t: re.sub(r"[^a-z0-9]", "", re.sub(r"\\[a-z]+|[{}]", "", (t or "").lower()))[:80]
def parse(path):
    txt = open(path, encoding="utf-8").read()
    for m in re.finditer(r"@(\w+)\{([^,]+),(.*?)\n\}\s*(?=@|\Z)", txt, re.S):
        typ, key, body = m.groups(); e = {"type": typ, "key": key}
        for f in re.finditer(r"(\w+)\s*=\s*\{(.*?)\},?\s*\n(?=\s*\w+\s*=|\s*$)", body + "\n", re.S):
            e[f.group(1).lower()] = re.sub(r"\s+", " ", f.group(2)).strip()
        yield e
recs = {}
for f in ["slr/records.jsonl", "v4_taxonomy/generated/records_v4.jsonl", "slr_scopus/records.jsonl"]:
    for l in open(OUT.parent / f):
        r = json.loads(l); recs[r["id"]] = r
regrep = set()
for r in csv.DictReader(open(OUT.parent / "v4_taxonomy/generated/study_register.csv")):
    regrep |= set(re.split(r"[;|]", r["reports"]))
rec_doi = {(r.get("doi") or "").lower(): k for k, r in recs.items() if r.get("doi")}
rec_title = {norm(r.get("title")): k for k, r in recs.items()}
ieee = {json.loads(l)["key"].lower(): json.loads(l) for l in open(OUT.parent / "ieee_xplore/hits.jsonl")}
ieee_t = {norm(h["title"]): h for h in ieee.values()}
hits = {}
for f in sorted(OUT.glob("q*.bib"), key=lambda p: int(p.stem[1:])):
    q = FILEMAP[f.stem]
    for e in parse(f):
        k = (e.get("doi") or e["key"]).lower()
        if k in hits: hits[k]["queries"].append(q); continue
        rid = rec_doi.get(k) or rec_title.get(norm(e.get("title")))
        ih = ieee.get(k) or ieee_t.get(norm(e.get("title")))
        hits[k] = {"key": k, "title": e.get("title"), "year": e.get("year"), "venue": e.get("journal") or e.get("booktitle"),
                   "authors": e.get("author"), "pages": e.get("pages") or e.get("numpages"), "abstract": e.get("abstract", ""),
                   "keywords": e.get("keywords", ""), "queries": [q], "bibfile": f.name, "in_records": rid,
                   "in_register": bool(rid and rid in regrep), "ieee_new": bool(ih and not ih["in_records"])}
with open(OUT / "hits.jsonl", "w") as fh:
    for h in hits.values(): fh.write(json.dumps(h) + "\n")
H = list(hits.values())
from collections import Counter
print("files", Counter(h["bibfile"] for h in H))
print("unique", len(H), "already screened", sum(bool(h["in_records"]) for h in H), "in_register", sum(h["in_register"] for h in H),
      "NEW", sum(not h["in_records"] for h in H), "of which also new in IEEE check", sum(h["ieee_new"] and not h["in_records"] for h in H))
