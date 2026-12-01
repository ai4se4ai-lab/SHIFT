#!/usr/bin/env python3
"""Stage 1: hits -> bibliographic records -> reports -> studies, with provenance.

Inputs (read-only): ../../slr/raw/*.jsonl (historical hits), ../../slr/records.jsonl,
../raw/*.jsonl (amendment searches and snowballing, written by search_v4.py),
../data/version_links.csv (manual report-to-study links with reasons).
Outputs: ../generated/hits.csv, ../generated/records_v4.jsonl, ../generated/dedup_audit.json
"""
import json, sys
from collections import Counter
from common import *

def main():
    hits, dd, audit = [], Deduper(), Counter()
    hist_ids = {r["id"] for r in rd_jsonl(SLR / "records.jsonl")}
    recs = {}
    # Historical stream, in the historical file order (sorted file names) so ids reproduce.
    for f in sorted((SLR / "raw").glob("*.jsonl")):
        for i, r in enumerate(rd_jsonl(f)):
            h = {"hit_id": f"H:{f.stem}:{i:04d}", "stream": "historical", "source": r.get("source"),
                 "query_id": r.get("query_id"), "title": (r.get("title") or "")[:200], "doi": r.get("doi"),
                 "record_id": "", "hit_status": ""}
            if not r.get("title"):
                h["hit_status"] = "skipped_no_title"; audit["hist_no_title"] += 1
            else:
                rid, new = dd.add(r)
                h["record_id"], h["hit_status"] = rid, "new_record" if new else "duplicate"
                audit["hist_new" if new else "hist_dup"] += 1
                rec = recs.setdefault(rid, {"id": rid, "title": r["title"], "year": r.get("year"), "doi": r.get("doi"),
                                            "venue": r.get("venue"), "authors": r.get("authors") or [],
                                            "abstract": r.get("abstract") or "", "sources": set(), "query_ids": set(),
                                            "streams": set(), "arxiv_id": r.get("arxiv_id"), "openalex_id": r.get("openalex_id"),
                                            "scopus_eid": r.get("scopus_eid")})
                rec["sources"].add(r["source"]); rec["query_ids"].add(r.get("query_id")); rec["streams"].add("historical")
                for k in ("abstract", "doi", "venue", "arxiv_id", "openalex_id", "scopus_eid"):
                    if not rec.get(k) and r.get(k):
                        rec[k] = r[k]
            hits.append(h)
    rebuilt = set(recs)
    audit["hist_records_rebuilt"] = len(rebuilt)
    audit["hist_records_stored"] = len(hist_ids)
    audit["hist_ids_identical"] = int(rebuilt == hist_ids)
    if rebuilt != hist_ids:
        print("WARNING: rebuilt ids differ", len(rebuilt - hist_ids), len(hist_ids - rebuilt), file=sys.stderr)
    # Amendment stream: database searches first, then snowballing.
    files = sorted(RAW.glob("*__N*.jsonl")) + sorted(RAW.glob("snowball_*.jsonl")) + sorted(RAW.glob("known__*.jsonl"))
    for f in files:
        stream = ("amendment_search" if "__N" in f.stem else "amendment_snowball" if f.stem.startswith("snowball")
                  else "amendment_citation")
        for i, r in enumerate(rd_jsonl(f)):
            h = {"hit_id": f"H:{f.stem}:{i:04d}", "stream": stream, "source": r.get("source") or "openalex",
                 "query_id": r.get("query_id"), "title": (r.get("title") or "")[:200], "doi": r.get("doi"),
                 "record_id": "", "hit_status": ""}
            if not r.get("title"):
                h["hit_status"] = "skipped_no_title"; audit[f"{stream}_no_title"] += 1
            else:
                rid, new = dd.add(r)
                prior = rid in recs
                h["record_id"] = rid
                h["hit_status"] = ("new_record" if new else ("known_historical" if "historical" in recs[rid]["streams"]
                                                             else "duplicate_within_amendment"))
                audit[f"{stream}_{h['hit_status']}"] += 1
                rec = recs.setdefault(rid, {"id": rid, "title": r["title"], "year": r.get("year"), "doi": r.get("doi"),
                                            "venue": r.get("venue"), "authors": r.get("authors") or [],
                                            "abstract": r.get("abstract") or "", "sources": set(), "query_ids": set(),
                                            "streams": set(), "arxiv_id": r.get("arxiv_id"), "openalex_id": r.get("openalex_id"),
                                            "scopus_eid": r.get("scopus_eid")})
                rec["sources"].add(r.get("source") or "openalex"); rec["query_ids"].add(r.get("query_id")); rec["streams"].add(stream)
                for k in ("abstract", "doi", "venue", "arxiv_id", "openalex_id", "scopus_eid"):
                    if not rec.get(k) and r.get(k):
                        rec[k] = r[k]
            hits.append(h)
    # Digital-library stream (30 November 2026): the same 13 queries run on IEEE Xplore and the ACM Digital Library.
    # IEEE hits come from the raw API pages; ACM hits are the exported entries, one hit per query that returned them.
    import re as _re
    LIT = ROOT.parent
    dl_hits = []
    for f in sorted((LIT / "ieee_xplore" / "raw").glob("*.jsonl")):
        for i, a in enumerate(rd_jsonl(f)):
            dl_hits.append((f"H:ieee__{f.stem}:{i:04d}", {
                "title": _re.sub(r"<[^>]+>", "", a.get("title") or ""), "doi": a.get("doi"), "year": a.get("publication_year"),
                "venue": a.get("publication_title"), "authors": [x["full_name"] for x in a.get("authors", {}).get("authors", [])],
                "abstract": a.get("abstract") or "", "source": "ieee_xplore", "query_id": f.stem}))
    for j, a in enumerate(rd_jsonl(LIT / "acm_dl" / "hits.jsonl")):
        for q in a.get("queries") or []:
            key = a.get("key") or ""
            dl_hits.append((f"H:acm__{q}:{j:04d}", {
                "title": a.get("title") or "", "doi": key if key.startswith("10.") else None, "year": a.get("year"),
                "venue": a.get("venue"), "authors": a.get("authors") or [], "abstract": a.get("abstract") or "",
                "source": "acm_dl", "query_id": q}))
    stream = "dl_search"
    for hid, r in dl_hits:
        h = {"hit_id": hid, "stream": stream, "source": r["source"], "query_id": r["query_id"], "title": r["title"][:200],
             "doi": r.get("doi"), "record_id": "", "hit_status": ""}
        if not r.get("title"):
            h["hit_status"] = "skipped_no_title"; audit[f"{stream}_no_title"] += 1
        else:
            rid, new = dd.add(r)
            h["record_id"] = rid
            h["hit_status"] = "new_record" if new else ("known_earlier" if stream not in recs[rid]["streams"] else "duplicate_within_dl")
            audit[f"{stream}_{h['hit_status']}"] += 1
            rec = recs.setdefault(rid, {"id": rid, "title": r["title"], "year": r.get("year"), "doi": r.get("doi"),
                                        "venue": r.get("venue"), "authors": r.get("authors") or [],
                                        "abstract": r.get("abstract") or "", "sources": set(), "query_ids": set(),
                                        "streams": set(), "arxiv_id": None, "openalex_id": None, "scopus_eid": None})
            rec["sources"].add(r["source"]); rec["query_ids"].add(r["query_id"]); rec["streams"].add(stream)
            for k in ("abstract", "doi", "venue"):
                if not rec.get(k) and r.get(k):
                    rec[k] = r[k]
        hits.append(h)
    out = []
    for r in recs.values():
        r = dict(r); r["sources"] = sorted(r["sources"]); r["query_ids"] = sorted(q for q in r["query_ids"] if q)
        r["streams"] = sorted(r["streams"]); r["first_stream"] = next(x for x in ("historical", "amendment_citation", "amendment_search", "amendment_snowball", "dl_search") if x in r["streams"])
        out.append(r)
    wr_csv(GEN / "hits.csv", hits)
    wr_jsonl(GEN / "records_v4.jsonl", sorted(out, key=lambda r: (r["first_stream"] != "historical", r["id"])))
    audit = dict(audit); audit["hits_total"] = len(hits); audit["records_total"] = len(out)
    audit["new_records_amendment"] = sum(1 for r in out if r["first_stream"] != "historical")
    (GEN / "dedup_audit.json").write_text(json.dumps(audit, indent=1))
    print(json.dumps(audit, indent=1))

if __name__ == "__main__":
    main()
