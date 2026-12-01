#!/usr/bin/env python3
"""Stage 2: decision ledger, flow counts, study register, faceted coding, summaries, checks.

Run after build_register.py. Every number reported in the manuscript section on the review comes
from generated/summary.json, which this script writes together with the TeX macro fragment
generated/review_macros.tex. All inputs are listed in README.md.
"""
import json, math, random, re, sys
from collections import Counter, defaultdict
from common import *

PRECEDENCE = ["E5", "E4", "E3", "W", "I3", "I2", "E1", "I1", "E2"]   # primary exclusion reason
FIELDS_MULTI = ["theme", "unit_of_analysis", "evidence_source", "oracle", "output", "patch_source"]

PURPOSE = {  # facet "Decision supported" (multi-label)
    "reduction": "Change reduction and isolation", "untangling": "Decomposition by concern",
    "history-slicing": "Functional history slicing", "impact-analysis": "Impact estimation and fault attribution",
    "patch-correctness": "Whole-patch correctness assessment", "test-adequacy": "Test and oracle strengthening",
    "minimal-repair": "Concise patch generation or refinement", "apr-patch-study": "Characterization of generated patches",
    "agent-patch-study": "Characterization of generated patches"}
OTHER_PURPOSE = {"R046bde0a71": "Impact estimation and fault attribution", "R9b2c2c39b5": "Review support and governance of edits",
                 "R3a45daf224": "Concise patch generation or refinement", "Rdacd1f01ce": "Review support and governance of edits",
                 "Raf6d6061cf": "Review support and governance of edits", "R8388f29493": "Review support and governance of edits"}
GRAN = {"trajectory": "Trajectory", "commit": "Commit or changeset", "changeset": "Commit or changeset",
        "whole-patch": "Whole patch", "method-or-file": "File or method", "hunk": "Hunk or block",
        "change-element": "Change element or AST node", "ast-node": "Change element or AST node",
        "line-or-statement": "Line or statement"}
MECH = {"static-dependency": "Static dependency analysis", "dynamic-dependency": "Dynamic dependency or coverage",
        "counterfactual-execution": "Counterfactual execution", "test-execution": "Whole-variant test execution",
        "similarity-or-metrics": "Similarity or metrics", "learned-model": "Learned model", "llm-judgment": "LLM judgment",
        "human-annotation": "Human annotation", "formal-reasoning": "Formal reasoning"}
ORACLE = {"project-tests": "Project tests", "generated-tests": "Generated or augmented tests", "developer-patch": "Reference patch",
          "human-labels": "Human labels", "specification": "Specification or contract", "none": "No oracle"}
OUTPUT = {"patch-verdict": "Patch verdict", "measurement": "Measurement", "partition": "Partition", "slice": "Slice",
          "reduced-change": "Reduced change", "per-part-label": "Per-part label", "affected-set": "Affected set",
          "ranking": "Ranking", "refined-patch": "Refined patch"}
SUBJECT = {"human": "Human patches", "apr-tool": "APR-tool patches", "llm": "LLM patches", "coding-agent": "Coding-agent patches"}
GUAR = {"soundness-or-safety": "Soundness or safety", "1-minimality": "1-minimality",
        "minimality-under-assumption": "Minimality under an assumption"}


def split(v):
    return [x.strip() for x in str(v or "").split(";") if x.strip()]


def wilson(k, n, z=1.96):
    if n == 0:
        return (None, None)
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (round((c - h) / d, 3), round((c + h) / d, 3))


def kappa(a, b):
    n = len(a); po = sum(x == y for x, y in zip(a, b)) / n
    cats = set(a) | set(b); pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    return round(po, 3), (None if pe == 1 else round((po - pe) / (1 - pe), 3))


def main():
    checks = []
    def check(name, ok, detail=""):
        checks.append({"check": name, "ok": bool(ok), "detail": detail})

    recs = {r["id"]: r for r in rd_jsonl(GEN / "records_v4.jsonl")}
    # ---------------------------------------------------------------- decision ledger
    hist = defaultdict(list)
    for f, scr in (("decisions_A.jsonl", "A"), ("decisions_B.jsonl", "B"), ("decisions_final.jsonl", "final")):
        for d in rd_jsonl(SLR / "screen" / f):
            d.setdefault("screener", scr); hist[d["id"]].append(d)
    amend = defaultdict(list)
    for f in ("decisions_v4_title_abstract.jsonl", "decisions_v4_full_text.jsonl", "decisions_dl.jsonl"):
        for d in rd_jsonl(DATA / f):
            amend[d["id"]].append(d)

    def consolidate(ds, stage):
        dd = [x for x in ds if x.get("stage", "title_abstract") == stage]
        if not dd:
            return None
        fin = [x for x in dd if x["screener"] in ("final", "C")]
        if fin:
            return fin[-1]
        latest = {x["screener"]: x for x in dd}
        votes = {x["decision"] for x in latest.values()}
        return next(iter(latest.values())) if len(votes) == 1 else {"decision": "conflict"}

    def primary(crit):
        for c in PRECEDENCE:
            if c in crit:
                return c
        return crit[0] if crit else "unspecified"

    ledger = []
    for rid, r in recs.items():
        ds = hist.get(rid, []) + amend.get(rid, [])
        ft_hist = consolidate(hist.get(rid, []), "full_text")
        ta, ft = consolidate(ds, "title_abstract"), consolidate(ds, "full_text")
        row = {"record_id": rid, "stream": r["first_stream"], "title": r["title"][:160], "year": r.get("year"),
               "doi": r.get("doi"), "sources": r["sources"], "query_ids": r["query_ids"],
               "ta_A": next((x["decision"] for x in ds if x["screener"] == "A" and x.get("stage", "title_abstract") == "title_abstract"), ""),
               "ta_B": next((x["decision"] for x in ds if x["screener"] == "B" and x.get("stage", "title_abstract") == "title_abstract"), ""),
               "ta_final": (ta or {}).get("decision", "unscreened"), "ta_criteria": (ta or {}).get("criteria", []),
               "ft_A": next((x["decision"] for x in ds if x["screener"] == "A" and x.get("stage") == "full_text"), ""),
               "ft_B": next((x["decision"] for x in ds if x["screener"] == "B" and x.get("stage") == "full_text"), ""),
               "ft_final": (ft or {}).get("decision", ""), "ft_criteria": (ft or {}).get("criteria", []),
               "ft_text_unavailable_A": next((x.get("full_text_unavailable") for x in ds if x["screener"] == "A" and x.get("stage") == "full_text"), None),
               "evidence_tier": "", "status": "", "primary_reason": ""}
        if row["ta_final"] in ("exclude",):
            row["status"] = "excluded_ta"; row["primary_reason"] = primary(row["ta_criteria"])
        elif row["ta_final"] in ("include", "maybe"):
            if row["ft_final"] == "include":
                row["status"] = "included"
            elif row["ft_final"] == "exclude":
                row["status"] = "excluded_ft"; row["primary_reason"] = primary(row["ft_criteria"])
            elif row["ft_final"] == "not_retrieved":
                row["status"] = "not_retrieved"
            else:
                row["status"] = "awaiting_ft"
        else:
            row["status"] = row["ta_final"]
        row["ft_historical"] = (ft_hist or {}).get("decision", "")
        row["corrected"] = bool(r["first_stream"] == "historical" and ft and ft.get("screener") == "C")
        if r["first_stream"] == "historical":
            if row["corrected"]:
                row["evidence_tier"] = ft.get("evidence_tier", "")
            elif row["ft_final"]:
                row["evidence_tier"] = "abstract-only" if row["ft_text_unavailable_A"] else "historical-full-text"
        else:
            c = next((x for x in amend.get(rid, []) if x.get("stage") == "full_text"), None)
            row["evidence_tier"] = (c or {}).get("evidence_tier", "")
        ledger.append(row)
    wr_csv(GEN / "decision_ledger.csv", ledger)
    L = {x["record_id"]: x for x in ledger}

    # ---------------------------------------------------------------- flow counts per stream
    hits = rd_csv(GEN / "hits.csv")
    audit = json.loads((GEN / "dedup_audit.json").read_text())
    flow = {}
    def grp(st):
        return "historical" if st == "historical" else ("digital_library" if st == "dl_search" else "amendment")
    for stream in ("historical", "amendment", "digital_library", "all"):
        sl = [x for x in ledger if stream == "all" or grp(x["stream"]) == stream]
        hs = [h for h in hits if stream == "all" or grp(h["stream"]) == stream]
        st = Counter(x["status"] for x in sl)
        ft_assessed = [x for x in sl if x["status"] in ("included", "excluded_ft", "not_retrieved")]
        f = {"hits": len(hs), "hits_by_source": dict(Counter(h["source"] for h in hs)),
             "hits_no_title": sum(h["hit_status"] == "skipped_no_title" for h in hs),
             "hits_duplicate": sum(h["hit_status"] in ("duplicate", "duplicate_within_amendment", "duplicate_within_dl") for h in hs),
             "hits_known_from_historical": sum(h["hit_status"] in ("known_historical", "known_earlier") for h in hs),
             "records": len(sl), "screened_ta": sum(x["ta_final"] != "unscreened" for x in sl),
             "excluded_ta": st["excluded_ta"],
             "excluded_ta_primary": dict(Counter(x["primary_reason"] for x in sl if x["status"] == "excluded_ta")),
             "sought_ft": len(ft_assessed), "not_retrieved_undetermined": st["not_retrieved"],
             "decided_on_abstract": sum(x["evidence_tier"] == "abstract-only" for x in ft_assessed),
             "assessed_full_text": sum(x["evidence_tier"] in ("historical-full-text", "FT-verified") for x in ft_assessed),
             "excluded_ft": st["excluded_ft"],
             "excluded_ft_primary": dict(Counter(x["primary_reason"] for x in sl if x["status"] == "excluded_ft")),
             "excluded_ft_on_abstract": sum(x["status"] == "excluded_ft" and x["evidence_tier"] == "abstract-only" for x in sl),
             "included_reports": st["included"],
             "included_on_abstract": sum(x["status"] == "included" and x["evidence_tier"] == "abstract-only" for x in sl),
             "conflicts": st.get("conflict", 0),
             "corrections_ft_exclude_to_include": sum(x["corrected"] and x["ft_historical"] == "exclude" and x["status"] == "included" for x in sl),
             "included_reports_as_historically_decided": sum(x["status"] == "included" and not x["corrected"] for x in sl)
                 + sum(x["corrected"] and x["ft_historical"] == "include" for x in sl),
             "excluded_ft_as_historically_decided": st["excluded_ft"] + sum(x["corrected"] and x["ft_historical"] == "exclude" for x in sl)}
        f["snowball_hits"] = sum(h["stream"] == "amendment_snowball" for h in hs)
        f["search_hits"] = sum(h["stream"] == "amendment_search" for h in hs)
        f["citation_hits"] = sum(h["stream"] == "amendment_citation" for h in hs)
        f["snowball_backward_hits"] = sum(h["stream"] == "amendment_snowball" and "snowball_backward" in h["hit_id"] for h in hs)
        f["snowball_forward_hits"] = sum(h["stream"] == "amendment_snowball" and "snowball_forward" in h["hit_id"] for h in hs)
        f["database_hits_by_source"] = dict(Counter(h["source"] for h in hs if h["stream"] in ("historical", "amendment_search", "dl_search")))
        f["database_hits"] = sum(f["database_hits_by_source"].values())
        f["hits_removed_all_duplicates"] = f["hits_duplicate"] + f["hits_known_from_historical"]
        flow[stream] = f
        # conservation checks
        check(f"{stream}: hits = records + duplicates + no-title + known",
              f["hits"] == f["records"] + f["hits_duplicate"] + f["hits_no_title"] + f["hits_known_from_historical"],
              f"{f['hits']} vs {f['records']}+{f['hits_duplicate']}+{f['hits_no_title']}+{f['hits_known_from_historical']}")
        check(f"{stream}: records = excluded_ta + sought_ft", f["records"] == f["excluded_ta"] + f["sought_ft"])
        check(f"{stream}: sought = excluded_ft + included + not_retrieved",
              f["sought_ft"] == f["excluded_ft"] + f["included_reports"] + f["not_retrieved_undetermined"])
        check(f"{stream}: primary TA reasons sum", sum(f["excluded_ta_primary"].values()) == f["excluded_ta"])
        check(f"{stream}: primary FT reasons sum", sum(f["excluded_ft_primary"].values()) == f["excluded_ft"])
        check(f"{stream}: no unresolved conflicts", f["conflicts"] == 0)
    hstat = json.loads((SLR / "prisma.json").read_text())
    check("historical identified total matches stored PRISMA (2502)", flow["historical"]["hits"] == hstat["identified_total"])
    check("historical included reports (as historically decided) match stored PRISMA (167)",
          flow["historical"]["included_reports_as_historically_decided"] == hstat["included_total"])
    check("historical FT exclusions (as historically decided) match stored PRISMA (78)",
          flow["historical"]["excluded_ft_as_historically_decided"] == hstat["databases"]["excluded_full_text"])
    check("historical TA exclusions match stored PRISMA (1327)", flow["historical"]["excluded_ta"] == hstat["databases"]["excluded_title_abstract"])

    # ---------------------------------------------------------------- study register
    vl = {x["report_id"]: x for x in rd_csv(DATA / "version_links.csv")}
    inc_reports = [x["record_id"] for x in ledger if x["status"] == "included"]
    for rid in vl:
        check(f"version link target {rid} is an included report", rid in inc_reports)
    fam = defaultdict(list)
    for rid in inc_reports:
        fam[vl[rid]["study_key"] if rid in vl else rid].append(rid)
    studies = []
    for key, reps in fam.items():
        prim = next((r for r in reps if vl.get(r, {}).get("role") == "primary"), reps[0])
        tiers = {L[r]["evidence_tier"] for r in reps}
        tier = "FT-verified" if "FT-verified" in tiers else ("historical-full-text" if "historical-full-text" in tiers else "abstract-only")
        studies.append({"study_id": "S:" + prim, "study_key": key, "primary_report": prim, "reports": reps,
                        "n_reports": len(reps), "stream": L[prim]["stream"], "year": recs[prim].get("year"),
                        "title": recs[prim]["title"][:160], "evidence_tier": tier})
    # verification overrides the tier for verified studies
    ver = rd_csv(DATA / "verification.csv")
    verified = {v["record_id"] for v in ver if v["state"] != "I"}
    inaccessible = {v["record_id"] for v in ver if v["state"] == "I"}
    pre_tier = {s["study_id"]: s["evidence_tier"] for s in studies}  # tier of the historical extraction, before verification
    for s in studies:
        if s["primary_report"] in verified or any(r in verified for r in s["reports"]):
            s["evidence_tier"] = "FT-verified"
        s["ft_inaccessible_this_revision"] = s["primary_report"] in inaccessible
    studies.sort(key=lambda s: (s["stream"] != "historical", s["study_id"]))
    wr_csv(GEN / "study_register.csv", studies)
    check("study ids unique", len({s["study_id"] for s in studies}) == len(studies))
    check("every included report maps to exactly one study", sum(s["n_reports"] for s in studies) == len(inc_reports))

    # ---------------------------------------------------------------- faceted coding
    ext = {e["id"]: e for e in rd_jsonl(SLR / "extraction.jsonl")}
    ext.update({e["id"]: e for e in rd_jsonl(DATA / "extraction_v4_new.jsonl")})
    ext.update({e["id"]: e for e in rd_jsonl(DATA / "extraction_dl.jsonl")})
    check("every included report has an extraction row", all(r in ext for r in inc_reports),
          ",".join(r for r in inc_reports if r not in ext))
    check("every extraction row is an included report", all(e in inc_reports for e in ext),
          ",".join(e for e in ext if e not in inc_reports))
    vstate = defaultdict(dict)
    for v in ver:
        vstate[v["record_id"]][v["capability"]] = v["state"]
    matrix, corrections = [], []
    overrides = defaultdict(list)
    for ov in rd_csv(DATA / "coding_overrides.csv"):
        overrides[ov["study_id"]].append(ov)
    for s in studies:
        e = ext[s["primary_report"]]
        # the historical values follow the tier of the historical extraction; verification rows override them below
        abstract = pre_tier[s["study_id"]] == "abstract-only"
        themes = split(e["theme"])
        purpose = sorted({PURPOSE[t] for t in themes if t in PURPOSE} | ({OTHER_PURPOSE[s["primary_report"]]} if s["primary_report"] in OTHER_PURPOSE else set()))
        dep = e.get("handles_dependencies", "")
        dep_state = {"yes": "present", "partial": "partial", "no": "not reported" if abstract else "absent (historical full-text extraction)",
                     "not reported": "not reported"}.get(dep, "not reported")
        g = split(e.get("guarantee"))
        gs = [GUAR[x] for x in g if x in GUAR]
        guar_state = ("; ".join(gs) + (" [abstract-level, unverified]" if abstract else "")) if gs else ("not reported" if abstract else "none stated")
        sep = e.get("separates_goal_and_preservation", "")
        sep_state = "present" if sep == "yes" else ("not reported" if abstract or sep == "not reported" else "absent (historical full-text extraction)")
        vs = vstate.get(s["primary_report"], {})
        # Full-text verification overrides (recorded as corrections when they change a value).
        for cap, field, cur, mapping in (("K4", "dependency_treatment", dep_state, {"P": "present", "C": "partial", "A": "absent (verified)", "NR": "not reported"}),
                                         ("K5", "goal_preservation_separation", sep_state, {"P": "present", "C": "partial", "A": "absent (verified)", "NR": "not reported"})):
            if cap in vs:
                new = mapping[vs[cap]]
                if new.split(" ")[0] != cur.split(" ")[0]:
                    corrections.append({"study_id": s["study_id"], "field": field, "historical_value": cur, "verified_value": new})
                if cap == "K4": dep_state = new
                else: sep_state = new
        if "K8" in vs:
            newg = {"P": "; ".join(gs) if gs else "1-minimality (verified)", "A": "none stated (verified)", "NR": "not reported", "C": "conditional"}[vs["K8"]]
            if (newg.startswith("none") != guar_state.startswith("none")) or ("not reported" in guar_state and vs["K8"] != "NR"):
                corrections.append({"study_id": s["study_id"], "field": "guarantee", "historical_value": guar_state, "verified_value": newg})
            guar_state = newg
        mech = sorted({MECH[x] for x in split(e["evidence_source"]) if x in MECH})
        if vs.get("K2") == "A" and "Counterfactual execution" in mech:
            corrections.append({"study_id": s["study_id"], "field": "mechanism", "historical_value": "; ".join(mech), "verified_value": "removes Counterfactual execution (rule M1)"})
            mech = sorted(set(mech) - {"Counterfactual execution"})
        if vs.get("K2") == "P" and "Counterfactual execution" not in mech:
            corrections.append({"study_id": s["study_id"], "field": "mechanism", "historical_value": "; ".join(mech), "verified_value": "adds Counterfactual execution"})
            mech = sorted(set(mech) | {"Counterfactual execution"})
        for ov in overrides.get(s["study_id"], []):
            if ov["field"] == "mechanism" and ov["action"] == "remove" and ov["value"] in mech:
                corrections.append({"study_id": s["study_id"], "field": "mechanism", "historical_value": "; ".join(mech),
                                    "verified_value": f"removes {ov['value']} (rule {ov['rule']}, {ov['basis'][:60]})"})
                mech = sorted(set(mech) - {ov["value"]})
        row = {"study_id": s["study_id"], "study_key": s["study_key"], "year": s["year"], "stream": s["stream"],
               "evidence_tier": s["evidence_tier"], "title": s["title"],
               "decision_supported": purpose,
               "subject": sorted({SUBJECT[x] for x in split(e["patch_source"]) if x in SUBJECT}),
               "granularity": sorted({GRAN[x] for x in split(e["unit_of_analysis"]) if x in GRAN}),
               "mechanism": mech,
               "oracle": sorted({ORACLE[x] for x in split(e["oracle"]) if x in ORACLE}),
               "goal_preservation_separation": sep_state,
               "dependency_treatment": dep_state,
               "output": sorted({OUTPUT[x] for x in split(e["output"]) if x in OUTPUT}),
               # per-part output is not part of the verification rows, so its missing-data rule follows the historical extraction
               "per_part_output": "present" if e.get("per_part_explanation") == "yes" else ("not reported" if pre_tier[s["study_id"]] == "abstract-only" else "absent (historical full-text extraction)"),
               "guarantee": guar_state}
        for cap in ("K1", "K2", "K3", "K4", "K5", "K6", "K7", "K8", "K9", "K10", "K11", "K12", "K13"):
            row["cap_" + cap] = vs.get(cap, vs.get("ALL", ""))
        matrix.append(row)
    wr_csv(GEN / "coding_matrix.csv", matrix)
    wr_csv(GEN / "verification_corrections.csv", corrections, ["study_id", "field", "historical_value", "verified_value"])
    for m in matrix:
        for fct in ("decision_supported", "granularity", "mechanism", "subject"):
            if not m[fct]:
                check(f"{m['study_id']} has a value for {fct}", False)

    # ---------------------------------------------------------------- facet counts
    N = len(matrix)
    def count(fct, rows=matrix):
        c = Counter(v for m in rows for v in (m[fct] if isinstance(m[fct], list) else [m[fct]]))
        return dict(sorted(c.items(), key=lambda kv: -kv[1]))
    facets = {f: count(f) for f in ("decision_supported", "subject", "granularity", "mechanism", "oracle", "output",
                                     "dependency_treatment", "goal_preservation_separation", "per_part_output", "guarantee")}
    multi = {f: sum(len(m[f]) > 1 for m in matrix) for f in ("decision_supported", "granularity", "mechanism", "oracle", "output", "subject")}
    tier = Counter(m["evidence_tier"] for m in matrix)
    agent = [m for m in matrix if set(m["subject"]) & {"Coding-agent patches", "LLM patches"}]
    sub = [m for m in matrix if set(m["granularity"]) - {"Whole patch"}]
    cf = [m for m in matrix if "Counterfactual execution" in m["mechanism"]]
    cf_sub_agent = [m for m in cf if m in agent and m in sub]
    cells = {
        "agent_or_llm": len(agent), "sub_patch": len(sub), "agent_sub_patch": len([m for m in agent if m in sub]),
        "counterfactual": len(cf), "counterfactual_agent_sub_patch": len(cf_sub_agent),
        "counterfactual_agent_sub_patch_ids": [m["study_key"] for m in cf_sub_agent],
        "counterfactual_with_separation": len([m for m in cf if m["goal_preservation_separation"].startswith("present")]),
        "counterfactual_with_dependency_present": len([m for m in cf if m["dependency_treatment"] == "present"]),
        "counterfactual_with_dependency_present_agent": len([m for m in cf if m["dependency_treatment"] == "present" and m in agent]),
        "guarantee_stated": len([m for m in matrix if not (m["guarantee"].startswith("none") or m["guarantee"] == "not reported")]),
        "guarantee_stated_agent": len([m for m in agent if not (m["guarantee"].startswith("none") or m["guarantee"] == "not reported")]),
        "separation_present": len([m for m in matrix if m["goal_preservation_separation"].startswith("present")]),
        "per_part_present": len([m for m in matrix if m["per_part_output"] == "present"]),
        "contract_artifact": len([m for m in matrix if "Specification or contract" in m["oracle"] or m["cap_K12"] == "P"]),
    }
    years = Counter(int(m["year"]) for m in matrix if m["year"])
    # ---------------------------------------------------------------- validation of the taxonomy
    second = DATA / "second_pass_codes.csv"
    reliability = {}
    if second.exists():
        sp = rd_csv(second); mm = {m["study_id"]: m for m in matrix}
        def first_code(m):
            return m["decision_supported"][0] if m["decision_supported"] else ""
        pairs = {"decision_supported (any match)": [], "counterfactual execution": [], "per-part output": [], "agent or LLM subject": [], "dependency (present vs other)": []}
        for r in sp:
            m = mm.get(r["study_id"])
            if not m:
                check(f"second-pass id {r['study_id']} exists", False); continue
            pairs["decision_supported (any match)"].append(("match" if r["decision_supported"] in m["decision_supported"] else "nomatch", "match"))
            pairs["counterfactual execution"].append(("yes" if "Counterfactual execution" in m["mechanism"] else "no", r["counterfactual"]))
            pairs["per-part output"].append(("yes" if m["per_part_output"] == "present" else "no", r["per_part"]))
            pairs["agent or LLM subject"].append(("yes" if m in agent else "no", r["agent_or_llm"]))
            pairs["dependency (present vs other)"].append(("yes" if m["dependency_treatment"] == "present" else "no", r["dependency_present"]))
        for k, v in pairs.items():
            a = [x for x, _ in v]; b = [y for _, y in v]
            po, kp = kappa(a, b) if v else (None, None)
            reliability[k] = {"n": len(v), "agreement": po, "kappa": None if k.startswith("decision") else kp,
                              "agreement_wilson95": wilson(sum(x == y for x, y in v), len(v))}
    summary = {"cutoff": "2026-11-28", "flow": flow, "dedup_audit": audit, "studies": N,
               "studies_by_stream": dict(Counter(m["stream"] for m in matrix)),
               "reports_included": len(inc_reports), "version_families": sum(1 for s in studies if s["n_reports"] > 1),
               "evidence_tier": dict(tier), "facets": facets, "multi_label_studies": multi, "cells": cells,
               "years": dict(sorted(years.items())), "verification_corrections": len(corrections), "verification_changed_values": len([c for c in corrections if not c["historical_value"].startswith("not reported")]), "verification_filled_values": len([c for c in corrections if c["historical_value"].startswith("not reported")]),
               "verified_studies": len([s for s in studies if s["evidence_tier"] == "FT-verified"]),
               "corrected_studies": len({c["study_id"] for c in corrections}),
               "second_pass": reliability, "checks_failed": [c for c in checks if not c["ok"]]}
    (GEN / "summary.json").write_text(json.dumps(summary, indent=1))
    (GEN / "checks.json").write_text(json.dumps(checks, indent=1))
    # TeX macros (numbers only) for the manuscript
    def mac(name, val):
        return "\\newcommand{\\rv%s}{%s}\n" % (name, f"{val:,}" if isinstance(val, int) else val)
    h, a = flow["historical"], flow["amendment"]
    tex = "% generated by paper/literature/v4_taxonomy/scripts/build_all.py; do not edit\n"
    for k, v in (("HistHits", h["hits"]), ("HistNoTitle", h["hits_no_title"]), ("HistDup", h["hits_duplicate"]),
                 ("HistRecords", h["records"]), ("HistExclTA", h["excluded_ta"]), ("HistSought", h["sought_ft"]),
                 ("HistAbstract", h["decided_on_abstract"]), ("HistFT", h["assessed_full_text"]), ("HistExclFT", h["excluded_ft"]),
                 ("HistIncl", h["included_reports"]), ("HistInclOrig", h["included_reports_as_historically_decided"]), ("HistCorr", h["corrections_ft_exclude_to_include"]), ("HistExclFTOrig", h["excluded_ft_as_historically_decided"]), ("HistInclAbs", h["included_on_abstract"]),
                 ("AmHits", a["hits"]), ("AmSearchHits", a["search_hits"]), ("AmSnowHits", a["snowball_hits"]), ("AmCiteHits", a["citation_hits"]),
                 ("AmKnown", a["hits_known_from_historical"]), ("AmDup", a["hits_duplicate"]), ("AmRecords", a["records"]),
                 ("AmExclTA", a["excluded_ta"]), ("AmSought", a["sought_ft"]), ("AmNotRetr", a["not_retrieved_undetermined"]),
                 ("AmAbstract", a["decided_on_abstract"]), ("AmFT", a["assessed_full_text"]), ("AmIncl", a["included_reports"]),
                 ("Reports", len(inc_reports)), ("Studies", N), ("Families", summary["version_families"]),
                 ("Verified", summary["verified_studies"]), ("TierAbs", tier.get("abstract-only", 0)),
                 ("TierHistFT", tier.get("historical-full-text", 0)), ("TierFTV", tier.get("FT-verified", 0))):
        tex += mac(k, v)
    (GEN / "review_macros.tex").write_text(tex)
    failed = [c for c in checks if not c["ok"]]
    print(json.dumps({"studies": N, "flow_hist": h, "flow_amend": a, "tiers": dict(tier), "cells": cells,
                      "corrections": len(corrections), "checks": len(checks), "failed": failed}, indent=1))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
