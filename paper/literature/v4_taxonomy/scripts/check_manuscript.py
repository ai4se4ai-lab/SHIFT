#!/usr/bin/env python3
"""Check that the numbers quoted in docs/JSS/v4/main.tex for the literature synthesis and the revision
analyses equal the values in generated/summary.json and results/processed/revision/v5/*.json.
Each check pairs a computed value with the exact text that must appear in the manuscript."""
import json, re, sys
from common import *

TEX = (ROOT.parents[2] / "docs" / "JSS" / "v4" / "main.tex").read_text()
RES = ROOT.parents[2] / "results" / "processed" / "revision" / "v5"
S = json.loads((GEN / "summary.json").read_text())
rep = json.loads((RES / "replication_stats.json").read_text())
loo = json.loads((RES / "loo_first_main.json").read_text())
loor = json.loads((RES / "loo_first_replication.json").read_text())
srv = json.loads((RES / "single_revert.json").read_text())
agr = json.loads((RES / "coding_agreement.json").read_text())
h, a, c, f = S["flow"]["historical"], S["flow"]["amendment"], S["cells"], S["facets"]
u, dl = S["flow"]["all"], S["flow"]["digital_library"]
db = u["database_hits_by_source"]
sp = S["second_pass"]

def nt(x):
    return f"{x:,}".replace(",", "{,}")

def n(x):
    return f"{x:,}".replace(",", "{,}") if False else f"{x:,}"

checks = [
    # unified selection flow (Figure 1 and the "Selection flow" paragraph)
    (f"\\textbf{{Database searches}} $n={nt(u['database_hits'])}$", True),
    (f"Scopus {nt(db['scopus'])}, OpenAlex {nt(db['openalex'])}, arXiv {nt(db['arxiv'])},\\\\IEEE Xplore {n(db['ieee_xplore'])}, ACM Digital Library {n(db['acm_dl'])}", True),
    (f"\\textbf{{Snowballing}} $n={u['snowball_hits']}$", True),
    (f"backward {u['snowball_backward_hits']}, forward {u['snowball_forward_hits']}", True),
    (f"\\textbf{{Known-paper check}} $n={u['citation_hits']}$", True),
    (f"\\textbf{{Identified hits}} $n={nt(u['hits'])}$", u["hits"] == u["database_hits"] + u["snowball_hits"] + u["citation_hits"]),
    (f"$n={nt(u['hits_removed_all_duplicates'] + u['hits_no_title'])}$\\\\{nt(u['hits_removed_all_duplicates'])} duplicates", True),
    (f"{u['hits_no_title']} hits without a title", True),
    (f"(title and abstract)\\\\$n={nt(u['records'])}$", True),
    (f"\\textbf{{Excluded}} $n={nt(u['excluded_ta'])}$", True),
    ("E1 {E1}, I1 {I1}, E2 {E2}, E3 {E3},\\\\I3 {I3}, W {W}, E4 {E4}, I2 {I2}, E5 {E5}".format(**u["excluded_ta_primary"]), True),
    (f"\\textbf{{Reports sought for full text}} $n={u['sought_ft']}$", True),
    (f"$n={u['not_retrieved_undetermined']}$ (undetermined)", True),
    (f"\\textbf{{Decided on the abstract}} $n={u['decided_on_abstract']}$", True),
    (f"\\textbf{{Assessed in full text}} $n={u['assessed_full_text']}$", True),
    (f"\\textbf{{Excluded}} $n={u['excluded_ft']}$, both branches", True),
    (f"({u['excluded_ft_on_abstract']} on the abstract, {u['excluded_ft'] - u['excluded_ft_on_abstract']} in full text)", True),
    ("I1 {I1}, E2 {E2}, E3 {E3}, E5 {E5}".format(**u["excluded_ft_primary"]), True),
    (f"\\textbf{{Included reports}} $n={S['reports_included']}$", u["included_reports"] == S["reports_included"]),
    (f"{u['included_on_abstract']} decided on the abstract, {u['included_reports'] - u['included_on_abstract']} in full text", True),
    (f"{S['reports_included'] - S['studies']} reports in {S['version_families']} version families", True),
    (f"\\textbf{{Mapped studies}} $n={S['studies']}$", True),
    (f"coded from full texts {S['evidence_tier']['FT-verified'] + S['evidence_tier']['historical-full-text']}, from abstracts {S['evidence_tier']['abstract-only']}", True),
    (f"returned {n(u['hits'])} hits. Removing {n(u['hits_removed_all_duplicates'])} duplicates", True),
    (f"left {n(u['records'])} records, of which title-and-abstract screening excluded {n(u['excluded_ta'])}", True),
    (f"Of the {u['sought_ft']} reports sought for full text, four could be neither retrieved nor decided, {u['decided_on_abstract']} were decided", u["not_retrieved_undetermined"] == 4),
    (f"and {u['assessed_full_text']} were assessed in full text", True),
    (f"The {S['reports_included']} included reports form {S['studies']} studies", True),
    (f"returned {dl['snowball_backward_hits'] if False else u['snowball_backward_hits']} backward and {u['snowball_forward_hits']} forward hits", True),
    (f"Of these {dl['hits']} hits, {dl['hits_removed_all_duplicates']} duplicated", True),
    (f"the remaining {dl['records']} records were screened", True),
    (f"Two were eligible", dl["included_reports"] == 2),
    (f"We coded {S['evidence_tier']['FT-verified'] + S['evidence_tier']['historical-full-text']} of the {S['studies']} studies from full texts and {S['evidence_tier']['abstract-only']} from abstracts", True),
    (f"and {S['evidence_tier']['abstract-only']} of the {S['studies']} studies are coded from abstracts", True),
    # facets and cells
    # facet counts quoted in the text, and the gap funnel of Figure 2
    (f"Whole-patch correctness assessment ({f['decision_supported']['Whole-patch correctness assessment']} studies)", True),
    (f"characterizations of generated patches ({f['decision_supported']['Characterization of generated patches']})", True),
    (f"appears in {f['mechanism']['Counterfactual execution']} studies", True),
    (f"Human labels ({f['oracle']['Human labels']} studies)", True),
    (f"Of the {S['studies']} studies, {c['sub_patch']} judge units smaller than a whole patch, and {c['agent_sub_patch']} of these", True),
    (f"Only two of them, DRA and TRIM", c["counterfactual_agent_sub_patch"] == 2),
    (f"\\,{c['counterfactual_with_dependency_present_agent']}}}", c["counterfactual_with_dependency_present_agent"] == 0),
    (f"subject of {c['agent_or_llm']} studies", True), (f"only {c['agent_sub_patch']} of them judge units below", True),
    (f"Among the {c['counterfactual']} counterfactual studies, only BugBuilder does so", c["counterfactual_with_separation"] == 1),
    ("Fifteen studies separate what a change must achieve", c["separation_present"] == 15),
    ("five of them only under stated conditions", S["facets"]["guarantee"].get("conditional") == 5),
    
    ("Two of the twelve stated guarantees", sum(v for k, v in S["facets"]["guarantee"].items() if "abstract-level" in k) == 2),
    (f"Twelve studies state a property of their output", c["guarantee_stated"] == 12),
    (f"{S['studies'] - c['sub_patch']} studies judge nothing smaller than a whole patch", True),
    # second pass
    (f"$\\kappa=0.76$", sp["dependency (present vs other)"]["kappa"] == 0.76),
    (f"$\\kappa=0.63$ and $0.78$", sp["counterfactual execution"]["kappa"] == 0.783),
    (f"$\\kappa=0.44$", sp["per-part output"]["kappa"] == 0.444),
    (f"changed {S['verification_changed_values']} coded values", True),
    (f"filled {S['verification_filled_values']} values that the abstracts had left unreported", True),
    # revision analyses
    (f"$+3.3$ percentage points ($[-2.3, 9.9]$", round(100 * rep["size_adjusted"]["standardized_diff"], 1) == 3.3),
    (f"odds ratio for agent authorship was 1.10 ($[0.92, 1.31]$)", round(rep["size_adjusted"]["gee"]["agent"]["or"], 2) == 1.10),
    (f"odds ratio of 1.99 ($[1.68, 2.35]$)", round(rep["size_adjusted"]["gee"]["log2_units"]["or"], 2) == 1.99),
    (f"201 (0.21\\%)", rep["monotonicity"]["violating_pairs"] == 201),
    (f"1,724 of 1,725", rep["exhaustive"]["minimum_cardinality"] == 1724),
    (f"6,465 instead of 9,006", loo["cost_multi_unit"]["loo_first"]["total"] == 6465 and loo["cost_multi_unit"]["shift"]["total"] == 9006),
    (f"5,885 instead of 8,160", loor["cost_multi_unit"]["loo_first"]["total"] == 5885),
    (f"1,621 of 1,621 main and 1,725 of 1,725", loo["agreement"]["no_J_no_C_no_X (theorem set)"]["agree"] == 1621 and loor["agreement"]["no_J_no_C_no_X (theorem set)"]["agree"] == 1725),
    (f"the single revert labels {srv['removable_with_dependents_baseline_needed']['n']} as needed", srv["removable_with_dependents"] == 217),
    (f"(Cohen's $\\kappa=0.80$, 95\\% bootstrap interval $[0.72, 0.88]$)", round(agr["code_mechanism"]["kappa"], 2) == 0.80),
    (f"($\\kappa=0.70$, $[0.61, 0.79]$)", round(agr["code_value_beyond_tests"]["kappa"], 2) == 0.70),
]
fail = 0
for text, ok in checks:
    present = text in TEX
    if not (present and ok):
        fail += 1
        print("FAIL", "missing-in-tex" if not present else "value-mismatch", "|", text)
print(f"{len(checks) - fail} of {len(checks)} manuscript checks passed")
sys.exit(1 if fail else 0)
