#!/usr/bin/env python3
"""Search-validity check: recall of the canonical register against the in-window studies that the
v4 manuscript already cites as related work (a known-paper set, cf. hybrid search validation).
Reads ../../../../docs/JSS/v4/references.bib (read-only). Writes ../generated/known_paper_recall.csv."""
import re, difflib
from common import *

BIB = ROOT.parents[2] / "docs" / "JSS" / "v4" / "references.bib"
KNOWN = ["mathai2026trim", "luo2026refine", "chen2025patchpatterns", "ceka2025traceability", "nashid2026multihunk",
         "yang2026paft", "jiang2026runnable", "lin2026atomiccommitbench", "wang2026solved", "yu2025utboost",
         "li2018cslicer", "li2016definer", "herzig2013tangled", "barnett2015untangle", "dias2015untangling",
         "shen2021smartcommit", "li2022utango", "herbold2022tangling", "hashimoto2018patchextraction", "song2024c2d2",
         "yang2021purification", "kalhauge2019binary", "groce2016cause", "yu2012ddregression", "sukkerd2013regression",
         "ginelli2022removal", "ye2021rgt", "xiong2018patchcorrectness", "smith2015cure", "qi2015kali", "wang2019machine",
         "fry2012maintainability", "rondon2025google", "li2026aidev", "ogenrwot2026agentprs", "pham2026agentprs",
         "mechtaev2018testequiv", "wong2021varfix", "johnson2020causal", "baradaran2026prosecutor", "orlanski2026slopcodebench"]


def bib_titles():
    txt = BIB.read_text(); out = {}
    for m in re.finditer(r"@\w+\{([^,]+),(.*?)\n\}", txt, re.S):
        t = re.search(r"title\s*=\s*\{(.+?)\},?\s*\n", m.group(2), re.S)
        if t:
            out[m.group(1).strip()] = re.sub(r"[{}]", "", t.group(1))
    return out


def main():
    titles = bib_titles(); recs = rd_jsonl(GEN / "records_v4.jsonl")
    led = {r["record_id"]: r for r in rd_csv(GEN / "decision_ledger.csv")}
    idx = {norm_title(r["title"]): r["id"] for r in recs}
    rows = []
    for k in KNOWN:
        t = titles.get(k, ""); nt = norm_title(t)
        rid = idx.get(nt) or next((i for tt, i in idx.items() if difflib.SequenceMatcher(None, tt, nt).ratio() > 0.9), "")
        rows.append({"bib_key": k, "title": t[:120], "record_id": rid, "in_register": bool(rid),
                     "status": led[rid]["status"] if rid else "not retrieved by any search",
                     "primary_reason": led[rid]["primary_reason"] if rid else ""})
    wr_csv(GEN / "known_paper_recall.csv", rows)
    found = sum(r["in_register"] for r in rows); inc = sum(r["status"] == "included" for r in rows)
    print(f"known={len(rows)} in_register={found} included={inc}")
    for r in rows:
        if r["status"] != "included":
            print(r["bib_key"], "|", r["status"], r["primary_reason"], "|", r["title"][:70])


if __name__ == "__main__":
    main()
