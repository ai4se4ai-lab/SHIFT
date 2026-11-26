"""Unblind and summarise the manual coding sample (docs/protocol/manual-coding-codebook.md).

Inputs : results/processed/revision/manual_coding_sample.csv (blinded sample, seed 2026)
         results/processed/revision/manual_coding/codes.tsv   (codes, written before unblinding)
         results/processed/revision/v2_unit_structure.csv     (population of removable source units)
Outputs: results/processed/revision/manual_coding_sample.csv  (code columns filled in)
         results/processed/revision/manual_coding/summary.json
Estimates are post-stratified to the population of conclusive removable source units
(agent/reference x rule-based category); Wilson intervals are reported on unweighted counts.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
P = ROOT / "results/processed/revision"
MECH = ["REDUNDANT", "GENERALIZE", "DEFENSIVE", "MESSAGE", "COSMETIC", "LEFTOVER", "OTHER"]
VALUE = ["NONE", "READABILITY", "PLAUSIBLE", "NEEDED", "UNCLEAR"]


def wilson(k, n, z=1.959964):
    if n == 0:
        return [float("nan")] * 2
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [float(max(0, c - h)), float(min(1, c + h))]


def weighted_shares(s: pd.DataFrame, pop: pd.DataFrame, col: str, levels: list[str]) -> dict:
    """Post-stratified share of each level; strata = (agent, category)."""
    N = pop.groupby(["agent", "category"]).size()
    n = s.groupby(["agent", "category"]).size()
    w = (N / n).rename("w")
    t = s.join(w, on=["agent", "category"])
    tot = t.w.sum()
    return {lv: float(t.loc[t[col] == lv, "w"].sum() / tot) for lv in levels}


def describe(s: pd.DataFrame, pop: pd.DataFrame) -> dict:
    out = {"n": len(s)}
    for col, levels in (("code_mechanism", MECH), ("code_value_beyond_tests", VALUE)):
        counts = s[col].value_counts().reindex(levels, fill_value=0)
        out[col] = {lv: {"count": int(counts[lv]), "share": float(counts[lv] / len(s)),
                         "wilson": wilson(int(counts[lv]), len(s))} for lv in levels}
        out[col + "_weighted"] = weighted_shares(s, pop, col, levels)
    no_value = s.code_value_beyond_tests.isin(["NONE", "READABILITY"])
    out["no_behavioral_value"] = {"count": int(no_value.sum()), "share": float(no_value.mean()),
                                  "wilson": wilson(int(no_value.sum()), len(s)),
                                  "weighted": float(sum(weighted_shares(s, pop, "code_value_beyond_tests", VALUE)[k]
                                                        for k in ("NONE", "READABILITY")))}
    return out


def figure(res: dict) -> str:
    """Stacked bars of the weighted value distribution: all, agent, reference."""
    cols = [("NONE", "No value", "okverm"), ("READABILITY", "Readability only", "okorange!70"),
            ("PLAUSIBLE", "Plausible behavioral value", "okblue!45"), ("NEEDED", "Required by the issue", "okblue"),
            ("UNCLEAR", "Unclear", "okgrey!50")]
    rows = [("all", "All (152)"), ("agent", "Agent (100)"), ("reference", "Reference (52)")]
    plots = []
    for key, label, color in cols:
        co = " ".join(f"({100 * res[g]['code_value_beyond_tests_weighted'][key]:.2f},{i})"
                      for i, (g, _) in enumerate(rows, start=1))
        plots.append(rf"\addplot[fill={color},draw=white,line width=0.4pt] coordinates {{{co}}};")
        plots.append(rf"\addlegendentry{{{label}}}")
    ticks = ",".join(lab for _, lab in rows)
    return rf"""\begin{{tikzpicture}}
\begin{{axis}}[xbar stacked,bar width=10pt,width=0.80\linewidth,height=44mm,xmin=0,xmax=100,
 ymin=0.4,ymax=3.6,y dir=reverse,ytick={{1,2,3}},yticklabels={{{ticks}}},
 xlabel={{Weighted share of removable source units (\%)}},tick label style={{font=\footnotesize}},
 label style={{font=\footnotesize}},xmajorgrids,grid style={{black!8}},
 legend cell align=left,legend style={{font=\scriptsize,at={{(0.5,1.04)}},anchor=south,legend columns=3,draw=none}}]
{chr(10).join(plots)}
\end{{axis}}
\end{{tikzpicture}}"""


def main() -> int:
    s = pd.read_csv(P / "manual_coding_sample.csv")
    c = pd.read_csv(P / "manual_coding/codes.tsv", sep="\t")
    assert len(c) == len(s) == c["item"].nunique()
    s = s.drop(columns=["code_mechanism", "code_value_beyond_tests", "coder", "notes"]).merge(c, on="item")
    s["coder"] = "ai-claude (codebook 2026-11-25, blinded)"
    s.to_csv(P / "manual_coding_sample.csv", index=False)
    pop = pd.read_csv(P / "v2_unit_structure.csv")
    pop = pop[pop.removable]
    res = {"population_units": len(pop), "all": describe(s, pop),
           "agent": describe(s[s.agent], pop[pop.agent]),
           "reference": describe(s[~s.agent], pop[~pop.agent]),
           "by_role": {r: describe(g, pop) for r, g in s.groupby("role")},
           "latent_failures": int(s.notes.str.startswith("LATENT").sum())}
    # agreement of codes with the rule-based categories (sanity check of the rules)
    res["rule_vs_code"] = pd.crosstab(s.category, s.code_mechanism).to_dict()
    res["mech_by_value"] = pd.crosstab(s.code_mechanism, s.code_value_beyond_tests).to_dict()
    # agent-reference difference in the share with behavioural value (PLAUSIBLE or NEEDED), Fisher exact
    from scipy.stats import fisher_exact
    beh = s.code_value_beyond_tests.isin(["PLAUSIBLE", "NEEDED"])
    tab = [[int((beh & s.agent).sum()), int((~beh & s.agent).sum())],
           [int((beh & ~s.agent).sum()), int((~beh & ~s.agent).sum())]]
    res["agent_vs_reference_behavioral_value"] = {"table": tab, "p_fisher": float(fisher_exact(tab)[1])}
    red = s.code_mechanism.isin(["REDUNDANT", "LEFTOVER"])
    tab = [[int((red & s.agent).sum()), int((~red & s.agent).sum())],
           [int((red & ~s.agent).sum()), int((~red & ~s.agent).sum())]]
    res["agent_vs_reference_redundant_or_leftover"] = {"table": tab, "p_fisher": float(fisher_exact(tab)[1])}
    (P / "manual_coding/summary.json").write_text(json.dumps(res, indent=1))
    fig = figure(res)
    (P / "figures_v4/fig_v4_coding.tex").write_text(fig + "\n")
    tex = ROOT / "docs/JSS/v4/main.tex"
    if "--inline" in __import__("sys").argv and tex.exists():
        import re
        t = tex.read_text()
        t, k = re.subn(r"(%<<GEN:fig_v4_coding>>\n).*?(%<<END:fig_v4_coding>>)",
                       lambda m: m.group(1) + fig + "\n" + m.group(2), t, flags=re.S)
        tex.write_text(t)
        print("fig_v4_coding:", "inlined" if k else "marker not found")
    for k in ("all", "agent", "reference"):
        r = res[k]
        print(k, r["n"], {m: round(v, 3) for m, v in r["code_mechanism_weighted"].items()})
        print("   value", {m: round(v, 3) for m, v in r["code_value_beyond_tests_weighted"].items()},
              "| unweighted", {m: v["count"] for m, v in r["code_value_beyond_tests"].items()})
    print("by role", {r: {m: v["count"] for m, v in d["code_value_beyond_tests"].items()} for r, d in res["by_role"].items()})
    print("fisher", res["agent_vs_reference_behavioral_value"], res["agent_vs_reference_redundant_or_leftover"])
    print("latent", res["latent_failures"])
    print(pd.crosstab(s.category, s.code_mechanism))
    print(pd.crosstab(s.code_mechanism, s.code_value_beyond_tests, margins=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
