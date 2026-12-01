#!/usr/bin/env python3
"""Stage 1b: screening decisions of the digital-library stream (IEEE Xplore and ACM Digital Library, 30 November 2026).

Maps the title-and-abstract decisions in ../../ieee_xplore/screening_new_records.csv, ../../acm_dl/screening_new_records.csv,
and ../data/dl_screening_supplement.csv to the record ids of generated/records_v4.jsonl, and records the full-text-stage
inclusion of the eligible records (decided on their abstracts). Output: ../data/decisions_dl.jsonl
"""
import csv, json
from common import *

def main():
    recs = [r for r in rd_jsonl(GEN / "records_v4.jsonl") if r["first_stream"] == "dl_search"]
    by_doi = {(r.get("doi") or "").lower(): r["id"] for r in recs}
    by_t = {norm_title(r["title"]): r["id"] for r in recs}
    rows = []
    for f in (ROOT.parent / "ieee_xplore" / "screening_new_records.csv", ROOT.parent / "acm_dl" / "screening_new_records.csv",
              DATA / "dl_screening_supplement.csv"):
        rows += [(f.parent.name, x) for x in csv.DictReader(open(f, newline=""))]
    out, seen = [], set()
    for src, x in rows:
        rid = by_doi.get(x["key"].lower()) or by_t.get(norm_title(x["title"]))
        if not rid or rid in seen:      # an ACM record that IEEE Xplore already returned is a duplicate in the unified flow
            continue
        seen.add(rid)
        dec = "include" if x["decision"] == "include" else "exclude"
        out.append({"id": rid, "stage": "title_abstract", "decision": dec, "criteria": [] if dec == "include" else [x["criterion"]],
                    "reason": x.get("reason", ""), "screener": "C", "utc": "2026-11-30", "source_file": src})
        if dec == "include":
            out.append({"id": rid, "stage": "full_text", "decision": "include", "criteria": [], "evidence_tier": "abstract-only",
                        "locator": "abstract (no full text in the exports)", "reason": "eligible under I1-I3", "screener": "C", "utc": "2026-11-30"})
    missing = [r["id"] for r in recs if r["id"] not in seen]
    if missing:
        raise SystemExit(f"digital-library records without a decision: {missing}")
    wr_jsonl(DATA / "decisions_dl.jsonl", out)
    print(len(seen), "records,", sum(d["decision"] == "include" for d in out if d["stage"] == "full_text"), "included")

if __name__ == "__main__":
    main()
