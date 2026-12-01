"""v5 revision (amendment A20): agreement between two independent coders of the removable-edit sample.

Inputs : results/processed/revision/manual_coding/codes.tsv          (coder A, v4)
         results/processed/revision/manual_coding/codes_coderB.tsv   (coder B, independent, blinded)
         results/processed/revision/manual_coding_sample.csv, v2_unit_structure.csv (strata, population)
Output : results/processed/revision/v5/coding_agreement.json
Cohen's kappa (unweighted) per field, with an item bootstrap interval (2,000 resamples, seed 2026);
kappa for the derived binary decisions used in the paper (behavioral value yes/no; redundant-or-leftover
yes/no); post-stratified headline shares under each coder; confusion matrices.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "analysis" / "revision"))
from manual_coding_analysis import MECH, VALUE, describe  # noqa: E402

P = ROOT / "results/processed/revision"
OUT = P / "v5"


def kappa(a: pd.Series, b: pd.Series) -> float:
    a, b = list(a), list(b)
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    cats = set(a) | set(b)
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def boot(a: pd.Series, b: pd.Series, rng, n=2000) -> list[float]:
    a, b = a.to_numpy(), b.to_numpy()
    ks = []
    for _ in range(n):
        ix = rng.integers(0, len(a), len(a))
        ks.append(kappa(pd.Series(a[ix]), pd.Series(b[ix])))
    return [float(np.percentile(ks, 2.5)), float(np.percentile(ks, 97.5))]


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    s = pd.read_csv(P / "manual_coding_sample.csv")
    s = s.drop(columns=[c for c in ("code_mechanism", "code_value_beyond_tests", "coder", "notes") if c in s])
    A = pd.read_csv(P / "manual_coding/codes.tsv", sep="\t")
    B = pd.read_csv(P / "manual_coding/codes_coderB.tsv", sep="\t")
    assert len(A) == len(B) == 152 and set(A["item"]) == set(B["item"])
    m = A.merge(B, on="item", suffixes=("_A", "_B"))
    rng = np.random.default_rng(2026)
    res: dict = {"items": len(m)}
    derived = {
        "behavioral_value": lambda v: v.isin(["PLAUSIBLE", "NEEDED"]),
        "no_behavioral_value": lambda v: v.isin(["NONE", "READABILITY"]),
        "redundant_or_leftover": None,
        "required_by_issue": lambda v: v == "NEEDED",
    }
    for col in ("code_mechanism", "code_value_beyond_tests"):
        a, b = m[col + "_A"], m[col + "_B"]
        res[col] = {"agreement": float((a == b).mean()), "kappa": kappa(a, b), "kappa_ci": boot(a, b, rng),
                    "confusion": pd.crosstab(a, b).to_dict()}
    va, vb = m.code_value_beyond_tests_A, m.code_value_beyond_tests_B
    ma, mb = m.code_mechanism_A, m.code_mechanism_B
    for name, f in derived.items():
        if f is None:
            a, b = ma.isin(["REDUNDANT", "LEFTOVER"]), mb.isin(["REDUNDANT", "LEFTOVER"])
        else:
            a, b = f(va), f(vb)
        res[name] = {"agreement": float((a == b).mean()), "kappa": kappa(a, b), "kappa_ci": boot(a, b, rng),
                     "A": int(a.sum()), "B": int(b.sum())}
    pop = pd.read_csv(P / "v2_unit_structure.csv")
    pop = pop[pop.removable]
    for coder, codes in (("A", A), ("B", B)):
        t = s.merge(codes, on="item")
        res[f"shares_{coder}"] = {"all": describe(t, pop), "agent": describe(t[t.agent], pop[pop.agent]),
                                  "reference": describe(t[~t.agent], pop[~pop.agent])}
        from scipy.stats import fisher_exact
        beh = t.code_value_beyond_tests.isin(["PLAUSIBLE", "NEEDED"])
        tab = [[int((beh & t.agent).sum()), int((~beh & t.agent).sum())],
               [int((beh & ~t.agent).sum()), int((~beh & ~t.agent).sum())]]
        res[f"agent_vs_reference_behavioral_value_{coder}"] = {"table": tab, "p_fisher": float(fisher_exact(tab)[1])}
    (OUT / "coding_agreement.json").write_text(json.dumps(res, indent=1))
    for k in ("code_mechanism", "code_value_beyond_tests", "behavioral_value", "redundant_or_leftover",
              "required_by_issue"):
        r = res[k]
        print(f"{k:26s} agree={r['agreement']:.3f} kappa={r['kappa']:.3f} CI={r['kappa_ci']}")
    for c in "AB":
        a = res[f"shares_{c}"]["all"]
        w = a["code_value_beyond_tests_weighted"]
        mw = a["code_mechanism_weighted"]
        print(c, "redundant+leftover", round(mw["REDUNDANT"] + mw["LEFTOVER"], 3), "cosmetic", round(mw["COSMETIC"], 3),
              "generalize", round(mw["GENERALIZE"], 3), "| none", round(w["NONE"], 3), "readab", round(w["READABILITY"], 3),
              "plaus", round(w["PLAUSIBLE"], 3), "needed", round(w["NEEDED"], 3),
              "| fisher", res[f"agent_vs_reference_behavioral_value_{c}"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
