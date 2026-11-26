"""Revision v4 analyses, tables, and pgfplots figures (no new executions).

Reads the recorded execution campaign and the processed tables and writes
  results/processed/revision/v4/v4_stats.json      every number quoted in the v4 manuscript
  results/processed/revision/v4/*.csv               supporting tables
  results/processed/revision/figures_v4/<name>.tex  pgfplots figures
With --inline, each figure is copied into docs/JSS/v4/main.tex between
    %<<GEN:name>>  ...  %<<END:name>>
so that the manuscript directory remains a two-file deliverable.

Analyses
  M  Monotonicity audit. For every analysed patch, all executed configurations that are closed
     under the recorded requires relation and have a conclusive outcome are compared pairwise.
     A violation is a pair S < S' (strict inclusion) with S valid and S' not valid. The approach
     section proves that a C role implies at least one such violation; this audit measures how
     often the monotonicity assumption fails at all.
  R  Roles, removability and witness compression by system.
  S  Removable share of conclusive source units by patch size (agent vs reference),
     instance-cluster bootstrap (10,000 resamples, seed 2026).
  V  Per-patch removable fraction for multi-unit patches (violin plot).
  J  Precision/recall plane for location rules and LLM judges, with F1 isolines.
  I  Injection detection per operator with Wilson intervals.
  E  Reduction work per strategy by patch size, and core executions by size (violin plot).
  F  RQ1 per-system effects as violins.
"""
from __future__ import annotations

import collections
import glob
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
P = ROOT / "results/processed"
OUT = P / "revision/v4"
FIG = P / "revision/figures_v4"
TEX = ROOT / "docs/JSS/v4/main.tex"
RECORDS = ROOT / "results/raw/shift/main/records"
B, SEED = 10_000, 2026

SHORT = {
    "20260217_mini-v2.0.0_claude-4-6-opus": "Claude 4.6 Opus",
    "20260217_mini-v2.0.0_gpt-5-2-high": "GPT-5.2 high",
    "20260217_mini-v2.0.0_gemini-3-pro-high": "Gemini 3 Pro high",
    "20260217_mini-v2.0.0_kimi-k2-5-high": "Kimi K2.5 high",
    "20260217_mini-v2.0.0_deepseek-3-2-high": "DeepSeek V3.2 high",
    "20260217_mini-v2.0.0_gpt-5-mini": "GPT-5 mini",
    "20250803_mini-v1.0.0_qwen2-5-coder-32b-instruct": "Qwen2.5-Coder 32B",
    "20250720_mini-v0.0.0-gpt-4o-2024-11-20": "GPT-4o",
    "gold": "Reference",
}
REMOVABLE = {"U", "C"}


# ----------------------------------------------------------------------------- helpers
def close(s, req):
    out, st = set(s), list(s)
    while st:
        for y in req.get(st.pop(), ()):
            if y not in out:
                out.add(y)
                st.append(y)
    return frozenset(out)


def wilson(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return float(c - h), float(c + h)


def boot_ratio(num: np.ndarray, den: np.ndarray, rng) -> tuple[float, float, float]:
    """Ratio of sums with instance-cluster percentile interval (rows are instances)."""
    idx = rng.integers(0, len(num), size=(B, len(num)))
    with np.errstate(invalid="ignore", divide="ignore"):
        r = num[idx].sum(1) / den[idx].sum(1)
    lo, hi = np.nanpercentile(r, [2.5, 97.5])
    return float(num.sum() / den.sum()), float(lo), float(hi)


def kde_outline(vals, lo, hi, half_width, n=60, bw=None):
    """(grid, half-widths) of a violin; density scaled to the given maximum half-width."""
    v = np.asarray(vals, float)
    if len(v) < 3 or np.std(v) == 0:
        return None
    k = stats.gaussian_kde(v, bw_method=bw)
    a, b = max(lo, v.min()), min(hi, v.max())
    g = np.linspace(a, b, n)
    d = k(g)
    return g, d / d.max() * half_width


def violin_path(pos, grid, hw, color, horizontal=False, opacity=0.35):
    if horizontal:   # values on x, category on y
        up = [f"(axis cs:{x:.4f},{pos - w:.4f})" for x, w in zip(grid, hw)]
        dn = [f"(axis cs:{x:.4f},{pos + w:.4f})" for x, w in zip(grid[::-1], hw[::-1])]
    else:            # category on x, values on y
        up = [f"(axis cs:{pos - w:.4f},{y:.4f})" for y, w in zip(grid, hw)]
        dn = [f"(axis cs:{pos + w:.4f},{y:.4f})" for y, w in zip(grid[::-1], hw[::-1])]
    pts = " -- ".join(up + dn)
    return (rf"\fill[{color},fill opacity={opacity}] {pts} -- cycle;" "\n"
            rf"\draw[{color},line width=0.4pt] {pts} -- cycle;")


def records():
    for f in sorted(glob.glob(str(RECORDS / "*.json"))):
        d = json.loads(Path(f).read_text())
        if d["status"] == "ok":
            yield d


# ----------------------------------------------------------------------------- M: monotonicity
def monotonicity() -> tuple[dict, pd.DataFrame]:
    rows = []
    for d in records():
        req = {k: set(v) for k, v in d["requires"].items()}
        seen = collections.defaultdict(set)
        nonclosed = 0
        for r in d["runs"]:
            c = frozenset(r["cfg"])
            if close(c, req) != c:
                nonclosed += 1
                continue
            if r["outcome"] == "error":
                continue
            seen[c].add(r["outcome"] == "valid")
        cf = {c: next(iter(v)) for c, v in seen.items() if len(v) == 1}
        items = list(cf.items())
        pairs = viol = 0
        for a, va in items:
            for b, vb in items:
                if a < b:
                    pairs += 1
                    viol += int(va and not vb)
        labels = d["labels"].values()
        ex = (d.get("ablations") or {}).get("exhaustive") or {}
        minima = ex.get("minima")
        rows.append({"record": f"{d['patch_label']}__{d['instance_id']}", "label": d["patch_label"],
                     "n_units": len(d["units"]), "closed_cfgs": len(cf), "pairs": pairs, "violations": viol,
                     "has_C": any(x == "C" for x in labels), "has_J": any(x == "J" for x in labels),
                     "n_minima": len(minima) if minima is not None else np.nan,
                     "has_requires": any(len(v) for v in d["requires"].values())})
    m = pd.DataFrame(rows)
    m.to_csv(OUT / "monotonicity_audit.csv", index=False)
    viol = m[m.violations > 0]
    multi = m[m.n_units >= 2]
    ex = m.dropna(subset=["n_minima"])
    res = {
        "patches": len(m), "closed_conclusive_cfgs": int(m.closed_cfgs.sum()),
        "comparable_pairs": int(m.pairs.sum()), "violating_pairs": int(m.violations.sum()),
        "violating_pair_rate": float(m.violations.sum() / m.pairs.sum()),
        "patches_with_violation": len(viol), "patches_with_C": int(m.has_C.sum()),
        "C_patches_with_violation": int((m.has_C & (m.violations > 0)).sum()),
        "violation_patches_without_C": int(((m.violations > 0) & ~m.has_C).sum()),
        "violation_patches_reference": int((viol.label == "gold").sum()),
        "multi_unit_patches": len(multi),
        "multi_unit_monotone_share": float((multi.violations == 0).mean()),
        "monotone_share_all": float((m.violations == 0).mean()),
        "violation_patch_units_median": float(viol.n_units.median()),
        "multi_unit_units_median": float(multi.n_units.median()),
        "violating_pairs_top_patch": int(viol.violations.max()),
        "exhaustive_patches": len(ex),
        "exhaustive_multi_minima": int((ex.n_minima > 1).sum()),
        "J_patches": int(m.has_J.sum()),
        "J_patches_exhaustive": int((ex.has_J).sum()),
        "J_patches_exhaustive_multi_minima": int((ex.has_J & (ex.n_minima > 1)).sum()),
        "violation_rate_with_requires": float((m[m.has_requires].violations > 0).mean()),
        "violation_rate_without_requires": float((m[~m.has_requires & (m.n_units >= 2)].violations > 0).mean()),
    }
    return res, m


# ----------------------------------------------------------------------------- R: roles by system
def roles(units: pd.DataFrame, patches: pd.DataFrame) -> tuple[list[dict], pd.DataFrame]:
    rng = np.random.default_rng(SEED)
    rows = []
    for lab, name in SHORT.items():
        u = units[units.label == lab]
        p = patches[(patches.label == lab) & (patches.status == "ok")]
        conc = u[u.shift_label != "X"]
        src = conc[conc.kind == "source"]
        g = src.assign(rem=src.shift_label.isin(REMOVABLE)).groupby("instance_id").rem.agg(["sum", "size"])
        est, lo, hi = boot_ratio(g["sum"].to_numpy(float), g["size"].to_numpy(float), rng)
        anyrem = conc.assign(rem=conc.shift_label.isin(REMOVABLE)).groupby("instance_id").rem.any()
        multi = p[p.n_units >= 2]
        rows.append({
            "system": name, "patches": len(p), "units": len(u), "median_units": float(p.n_units.median()),
            "N": int((u.shift_label == "N").sum()), "J": int((u.shift_label == "J").sum()),
            "C": int((u.shift_label == "C").sum()), "U": int((u.shift_label == "U").sum()),
            "X": int((u.shift_label == "X").sum()),
            "src_conclusive": len(src), "src_removable": int(src.shift_label.isin(REMOVABLE).sum()),
            "src_share": est, "src_lo": lo, "src_hi": hi,
            "patches_any_removable": float(anyrem.mean()),
            "multi_patches": len(multi),
            "compression_multi": float((1 - multi.minimal_size / multi.n_units).mean()) if len(multi) else np.nan,
        })
    t = pd.DataFrame(rows)
    t.to_csv(OUT / "roles_by_system.csv", index=False)
    return rows, t


# ----------------------------------------------------------------------------- S: removability by size
SIZE_BINS = [(1, 1, "1"), (2, 2, "2"), (3, 4, "3--4"), (5, 8, "5--8"), (9, 10_000, "$\\geq$9")]


def by_size(units: pd.DataFrame) -> pd.DataFrame:
    rng = np.random.default_rng(SEED)
    u = units[(units.shift_label != "X") & (units.kind == "source")].copy()
    u["rem"] = u.shift_label.isin(REMOVABLE)
    u["agent"] = u.label != "gold"
    rows = []
    for lo_, hi_, name in SIZE_BINS:
        for agent in (True, False):
            s = u[(u.n_units_patch >= lo_) & (u.n_units_patch <= hi_) & (u.agent == agent)]
            g = s.groupby("instance_id").rem.agg(["sum", "size"])
            est, lo, hi = boot_ratio(g["sum"].to_numpy(float), g["size"].to_numpy(float), rng)
            rows.append({"bin": name, "agent": agent, "units": len(s), "instances": len(g),
                         "share": est, "lo": lo, "hi": hi})
    t = pd.DataFrame(rows)
    t.to_csv(OUT / "removable_by_size.csv", index=False)
    return t


def size_adjusted(units: pd.DataFrame) -> dict:
    """Post hoc: agent-reference difference in removability adjusted for patch size.

    (a) Direct standardisation over the four multi-unit size strata, weighting each stratum by its
        share of all multi-unit conclusive source units; joint instance-cluster bootstrap.
    (b) Logistic GEE (exchangeable, clustered by instance) of unit removability on an agent indicator
        and log2(units per patch), multi-unit patches only.
    """
    u = units[(units.shift_label != "X") & (units.kind == "source") & (units.n_units_patch >= 2)].copy()
    u["rem"] = u.shift_label.isin(REMOVABLE).astype(float)
    u["agent"] = (u.label != "gold").astype(float)
    edges = [(2, 2), (3, 4), (5, 8), (9, 10_000)]
    u["bin"] = 0
    for k, (lo, hi) in enumerate(edges):
        u.loc[(u.n_units_patch >= lo) & (u.n_units_patch <= hi), "bin"] = k
    w = u.groupby("bin").size().reindex(range(len(edges)), fill_value=0).to_numpy(float)
    w = w / w.sum()
    inst = sorted(u.instance_id.unique())
    ix = {k: i for i, k in enumerate(inst)}
    # per instance x group x bin counts: num, den
    arr = np.zeros((len(inst), 2, len(edges), 2))
    for (iid, ag, b), g in u.groupby(["instance_id", "agent", "bin"]):
        arr[ix[iid], int(ag), b, 0] = g.rem.sum()
        arr[ix[iid], int(ag), b, 1] = len(g)

    def est(a):
        s = a.sum(0)
        with np.errstate(invalid="ignore", divide="ignore"):
            r = s[..., 0] / s[..., 1]
        return float(np.nansum(w * (r[1] - r[0]))), r

    e, rates = est(arr)
    rng = np.random.default_rng(SEED)
    bs = []
    for _ in range(B):
        bs.append(est(arr[rng.integers(0, len(inst), len(inst))])[0])
    lo, hi = np.percentile(bs, [2.5, 97.5])
    out = {"standardized_diff": e, "ci": [float(lo), float(hi)], "weights": w.tolist(),
           "p_boot": float(min(1.0, 2 * min(np.mean(np.array(bs) <= 0), np.mean(np.array(bs) >= 0)))),
           "units": len(u), "instances": len(inst)}
    try:
        import statsmodels.api as sm
        X = pd.DataFrame({"const": 1.0, "agent": u.agent, "log2_units": np.log2(u.n_units_patch)})
        codes = u.instance_id.astype("category").cat.codes
        mod = sm.GEE(u.rem, X, groups=codes, family=sm.families.Binomial(),
                     cov_struct=sm.cov_struct.Exchangeable()).fit()
        ci = mod.conf_int()
        out["gee"] = {k: {"or": float(np.exp(mod.params[k])), "lo": float(np.exp(ci.loc[k, 0])),
                          "hi": float(np.exp(ci.loc[k, 1])), "p": float(mod.pvalues[k])} for k in ("agent", "log2_units")}
    except Exception as exc:  # pragma: no cover
        out["gee_error"] = repr(exc)
    return out


def fig_size(t: pd.DataFrame) -> str:
    t = t[t.bin != "1"].reset_index(drop=True)

    def series(agent, dx):
        s = t[t.agent == agent].reset_index(drop=True)
        pts = " ".join(f"({i + 1 + dx:.2f},{100 * r.share:.2f}) +- (0,0)" for i, r in s.iterrows())
        bars = "\n".join(
            rf"\draw[{'okblue' if agent else 'okverm'},line width=0.6pt] (axis cs:{i + 1 + dx:.2f},{100 * r.lo:.2f}) -- (axis cs:{i + 1 + dx:.2f},{100 * r.hi:.2f});"
            for i, r in s.iterrows())
        return pts, bars
    pa, ba = series(True, -0.07)
    pr, br = series(False, 0.07)
    na = t[t.agent].units.tolist()
    nr = t[~t.agent].units.tolist()
    labels = ",".join(f"{{{b[2]}\\\\[-1pt]{{\\tiny {a} / {r}}}}}" for b, a, r in zip(SIZE_BINS[1:], na, nr))
    return rf"""\begin{{tikzpicture}}
\begin{{axis}}[width=0.80\linewidth,height=56mm,xmin=0.5,xmax=4.5,ymin=0,ymax=80,
 xtick={{1,2,3,4}},xticklabels={{{labels}}},xticklabel style={{align=center,font=\footnotesize}},
 ylabel={{Removable source units (\%)}},xlabel={{Edit units per patch (units: agent / reference)}},
 tick label style={{font=\footnotesize}},label style={{font=\footnotesize}},ymajorgrids,grid style={{black!8}},
 legend cell align=left,legend style={{font=\scriptsize,at={{(0.03,0.97)}},anchor=north west,draw=none,fill=white,fill opacity=0.8,text opacity=1}}]
\addplot[okblue,densely dotted,line width=1.1pt,mark=*,mark size=1.9pt,mark options={{solid}}] coordinates {{{pa.replace(' +- (0,0)', '')}}};
\addlegendentry{{Agent patches}}
\addplot[okverm,densely dotted,line width=1.1pt,mark=square*,mark size=1.8pt,mark options={{solid}}] coordinates {{{pr.replace(' +- (0,0)', '')}}};
\addlegendentry{{Reference patches}}
{ba}
{br}
\end{{axis}}
\end{{tikzpicture}}"""


# ----------------------------------------------------------------------------- V: per-patch violins
def fig_violin_patches(units: pd.DataFrame, patches: pd.DataFrame) -> tuple[str, dict]:
    conc = units[units.shift_label != "X"].copy()
    conc["rem"] = conc.shift_label.isin(REMOVABLE)
    frac = conc.groupby(["label", "instance_id"]).agg(rem=("rem", "mean"), n=("rem", "size")).reset_index()
    frac = frac[frac.n >= 2]
    order = list(SHORT)
    parts, ticks, summ = [], [], {}
    for i, lab in enumerate(order, start=1):
        v = frac[frac.label == lab].rem.to_numpy() * 100
        col = "okverm" if lab == "gold" else "okblue"
        o = kde_outline(v, 0, 100, 0.40, bw=0.35)
        if o is not None:
            parts.append(violin_path(i, o[0], o[1], col))
        q1, med, q3 = np.percentile(v, [25, 50, 75])
        parts.append(rf"\draw[black,line width=1.6pt] (axis cs:{i},{q1:.2f}) -- (axis cs:{i},{q3:.2f});")
        parts.append(rf"\fill[white,draw=black] (axis cs:{i},{med:.2f}) circle (1.5pt);")
        parts.append(rf"\node[font=\scriptsize,anchor=south] at (axis cs:{i},101) {{$n={len(v)}$}};")
        ticks.append(SHORT[lab])
        summ[SHORT[lab]] = {"n": int(len(v)), "median": float(med), "q1": float(q1), "q3": float(q3),
                            "share_zero": float((v == 0).mean()), "mean": float(v.mean())}
    body = "\n".join(parts)
    return rf"""\begin{{tikzpicture}}
\begin{{axis}}[width=\linewidth,height=58mm,xmin=0.4,xmax={len(order)}.6,ymin=-4,ymax=112,
 xtick={{{",".join(str(i) for i in range(1, len(order) + 1))}}},xticklabels={{{",".join(ticks)}}},
 xticklabel style={{rotate=30,anchor=north east,font=\scriptsize}},yticklabel style={{font=\footnotesize}},
 ytick={{0,25,50,75,100}},ylabel={{Removable units per patch (\%)}},label style={{font=\footnotesize}},
 ymajorgrids,grid style={{black!8}},clip=false]
{body}
\end{{axis}}
\end{{tikzpicture}}""", summ


# ----------------------------------------------------------------------------- J: PR plane
def fig_pr() -> tuple[str, list[dict]]:
    px = pd.read_csv(P / "rq234/rq2_proxies.csv").set_index("proxy")
    lj = pd.read_csv(P / "revision/local_judges.csv")
    pts = [("Reference-file", px.loc["p_gold_file"], "rule"), ("Issue-mention", px.loc["p_issue"], "rule"),
           ("Import-proximity", px.loc["p_dep1"], "rule")]
    names = {"gemma2:9b": "Gemma 2 9B", "llama3.1:8b": "Llama 3.1 8B", "mistral-small:24b": "Mistral Small 24B",
             "phi4:14b": "Phi-4 14B", "qwen2.5-coder:7b": "Qwen2.5-Coder 7B", "devstral:24b": "Devstral 24B",
             "gpt-oss:20b": "GPT-OSS 20B", "qwen3-coder:30b": "Qwen3-Coder 30B"}
    out = []
    for name, r, kind in pts:
        out.append({"name": name, "kind": kind, "p": r.unneeded_precision, "r": r.unneeded_recall})
    for _, r in lj[lj.variant == "vote"].iterrows():
        out.append({"name": names[r.model], "kind": "judge" if r.source == "hpc" else "judge1",
                    "p": r.precision, "r": r.recall})
    xmax, ymin = 0.8, 0.25
    iso = []
    for f in (0.2, 0.3, 0.4, 0.5, 0.6, 0.7):
        rr = np.linspace(f / (2 - f) + 1e-4, xmax, 80)
        pp = f * rr / (2 * rr - f)
        c = " ".join(f"({x:.4f},{y:.4f})" for x, y in zip(rr, pp) if ymin <= y <= 1)
        iso.append(rf"\addplot[black!40,dotted,line width=0.8pt,forget plot] coordinates {{{c}}};")
        p_end = f * xmax / (2 * xmax - f)
        if p_end >= ymin:             # label where the isoline leaves through the right edge
            iso.append(rf"\node[font=\tiny,black!60,anchor=west] at (axis cs:{xmax},{p_end:.4f}) {{$F_1{{=}}{f}$}};")
        else:                          # otherwise where it leaves through the bottom edge
            r_b = f * ymin / (2 * ymin - f)
            iso.append(rf"\node[font=\tiny,black!60,anchor=south west] at (axis cs:{r_b:.4f},{ymin}) {{$F_1{{=}}{f}$}};")
    style = {"rule": ("okverm", "square*"), "judge": ("okblue", "*"), "judge1": ("okorange", "triangle*")}
    marks = []
    for kind, leg in (("rule", "Location rule"), ("judge", "LLM judge, 3 seeds"), ("judge1", "LLM judge, 1 seed")):
        c, m = style[kind]
        co = " ".join(f"({o['r']:.3f},{o['p']:.3f})" for o in out if o["kind"] == kind)
        marks.append(rf"\addplot[only marks,mark={m},mark size=2.1pt,{c}] coordinates {{{co}}};")
        marks.append(rf"\addlegendentry{{{leg}}}")
    # the high-precision cluster is labelled in a column with leader lines; other points directly
    cluster = sorted([o for o in out if o["p"] > 0.8], key=lambda o: -o["p"])
    labels = []
    for k, o in enumerate(cluster):
        ly = 1.0 - 0.043 * k
        labels.append(rf"\draw[black!35,line width=0.3pt] (axis cs:{o['r']:.3f},{o['p']:.3f}) -- (axis cs:0.40,{ly:.3f});")
        labels.append(rf"\node[font=\tiny,anchor=west,inner sep=1.5pt] at (axis cs:0.40,{ly:.3f}) {{{o['name']}}};")
    direct = {"Gemma 2 9B": "north", "Llama 3.1 8B": "west", "Qwen2.5-Coder 7B": "west", "Issue-mention": "south"}
    for o in out:
        if o in cluster:
            continue
        labels.append(rf"\node[font=\tiny,anchor={direct.get(o['name'], 'west')},inner sep=3pt] at (axis cs:{o['r']:.3f},{o['p']:.3f}) {{{o['name']}}};")
    return rf"""\begin{{tikzpicture}}
\begin{{axis}}[width=0.86\linewidth,height=72mm,xmin=0,xmax={xmax},ymin={ymin},ymax=1.02,
 xlabel={{Recall for removable units}},ylabel={{Precision for removable units}},
 tick label style={{font=\footnotesize}},label style={{font=\footnotesize}},clip=false,
 legend cell align=left,legend style={{font=\scriptsize,at={{(0.02,0.03)}},anchor=south west,draw=none,fill=white,fill opacity=0.9,text opacity=1}}]
{chr(10).join(iso)}
{chr(10).join(marks)}
{chr(10).join(labels)}
\end{{axis}}
\end{{tikzpicture}}""", out


# ----------------------------------------------------------------------------- I: injections
def injection_table() -> list[dict]:
    d = pd.read_csv(P / "rq234/rq3_injection.csv")
    d = d[d.outcome != "error"]
    names = {"relop_flip": "Relational flip", "bool_negate": "Condition negation", "return_none": "Return \\code{None}",
             "const_perturb": "Integer perturbation", "comment_add": "Comment", "dead_local": "Unused assignment",
             "redundant_parens": "Redundant parentheses"}
    rows = []
    for (kind, op), g in d.groupby(["kind", "op"]):
        n = len(g)
        off = int((g.outcome == "official_tests").sum())
        env = int((g.outcome == "envelope_H").sum())
        rows.append({"kind": kind, "op": op, "name": names[op], "n": n, "official": off, "envelope": env,
                     "official_rate": off / n, "official_ci": wilson(off, n),
                     "combined_rate": (off + env) / n, "combined_ci": wilson(off + env, n)})
    for kind, g in d.groupby("kind"):
        n = len(g)
        off = int((g.outcome == "official_tests").sum())
        env = int((g.outcome == "envelope_H").sum())
        rows.append({"kind": kind, "op": "all", "name": f"All {kind}", "n": n, "official": off, "envelope": env,
                     "official_rate": off / n, "official_ci": wilson(off, n),
                     "combined_rate": (off + env) / n, "combined_ci": wilson(off + env, n)})
    pd.DataFrame(rows).to_csv(OUT / "injection_by_operator.csv", index=False)
    return rows


# ----------------------------------------------------------------------------- E: reduction work
WORK_BINS = [(2, 2, "2"), (3, 4, "3--4"), (5, 8, "5--8"), (9, 16, "9--16"), (17, 10_000, "$\\geq$17")]


def work_by_size() -> pd.DataFrame:
    a = pd.read_csv(P / "revision/v2_ablation.csv")
    t = pd.read_csv(P / "revision/trim_baseline.csv")
    m = a.merge(t[["record", "trim_runs"]], on="record")
    cols = {"plain_ddmin_runs": "Plain ddmin", "precheck_only_runs": "ddmin + precheck",
            "closure_only_runs": "Dependency-aware ddmin (SHIFT)", "trim_runs": "TRIM-style, diff-only",
            "loo_runs": "Leave-one-out withdrawals"}
    rows = []
    for lo, hi, name in WORK_BINS:
        s = m[(m.n_units >= lo) & (m.n_units <= hi)]
        for c, cn in cols.items():
            rows.append({"bin": name, "strategy": cn, "patches": len(s), "total": int(s[c].sum()),
                         "mean": float(s[c].mean()), "median": float(s[c].median())})
    w = pd.DataFrame(rows)
    w.to_csv(OUT / "reduction_work_by_size.csv", index=False)
    return w


def fig_work(w: pd.DataFrame) -> str:
    style = {"Plain ddmin": ("okgrey", "o", "dotted"),
             "ddmin + precheck": ("black!55", "diamond", "dotted"),
             "Dependency-aware ddmin (SHIFT)": ("okblue", "*", "densely dotted"),
             "TRIM-style, diff-only": ("okorange", "triangle*", "densely dotted")}
    plots = []
    for s, (c, m, ls) in style.items():
        q = w[w.strategy == s].reset_index(drop=True)
        co = " ".join(f"({i + 1},{r['mean']:.3f})" for i, r in q.iterrows())
        plots.append(rf"\addplot[{c},{ls},line width=1.1pt,mark={m},mark size=2pt,mark options={{solid}}] coordinates {{{co}}};")
        plots.append(rf"\addlegendentry{{{s.replace('ddmin', chr(92) + 'textsc{ddmin}')}}}")
    pn = w[w.strategy == "Plain ddmin"].patches.tolist()
    labels = ",".join(f"{{{b[2]}\\\\[-1pt]{{\\tiny $n={n}$}}}}" for b, n in zip(WORK_BINS, pn))
    return rf"""\begin{{tikzpicture}}
\begin{{semilogyaxis}}[width=0.80\linewidth,height=60mm,xmin=0.6,xmax=5.4,ymin=1,ymax=200,
 xtick={{1,2,3,4,5}},xticklabels={{{labels}}},xticklabel style={{align=center,font=\footnotesize}},
 xlabel={{Edit units per patch}},ylabel={{Mean reduction executions per patch}},
 log ticks with fixed point,tick label style={{font=\footnotesize}},label style={{font=\footnotesize}},
 ymajorgrids,grid style={{black!8}},
 legend cell align=left,legend style={{font=\scriptsize,at={{(0.03,0.97)}},anchor=north west,draw=none,fill=white,fill opacity=0.85,text opacity=1}}]
{chr(10).join(plots)}
\end{{semilogyaxis}}
\end{{tikzpicture}}"""


def fig_cost_violin(patches: pd.DataFrame) -> tuple[str, list[dict]]:
    p = patches[patches.status == "ok"]
    bins = [(1, 1, "1"), (2, 2, "2"), (3, 4, "3--4"), (5, 8, "5--8"), (9, 16, "9--16"), (17, 10_000, "$\\geq$17")]
    parts, labels, summ = [], [], []
    for i, (lo, hi, name) in enumerate(bins, start=1):
        v = p[(p.n_units >= lo) & (p.n_units <= hi)].oracle_calls.to_numpy(float)
        lv = np.log10(v)
        o = kde_outline(lv, 0, 3, 0.38, bw=0.45)
        if o is not None:
            parts.append(violin_path(i, o[0], o[1], "okblue"))
        else:
            parts.append(rf"\draw[okblue,line width=1.2pt] (axis cs:{i - 0.38},{lv[0]:.4f}) -- (axis cs:{i + 0.38},{lv[0]:.4f});")
        q1, med, q3 = np.percentile(v, [25, 50, 75])
        parts.append(rf"\draw[black,line width=1.6pt] (axis cs:{i},{np.log10(q1):.4f}) -- (axis cs:{i},{np.log10(q3):.4f});")
        parts.append(rf"\fill[white,draw=black] (axis cs:{i},{np.log10(med):.4f}) circle (1.5pt);")
        parts.append(rf"\node[font=\scriptsize,anchor=west] at (axis cs:{i + 0.08},{np.log10(med):.4f}) {{{med:g}}};")
        labels.append(f"{{{name}\\\\[-1pt]{{\\tiny $n={len(v)}$}}}}")
        summ.append({"bin": name, "n": int(len(v)), "q1": float(q1), "median": float(med), "q3": float(q3),
                     "max": float(v.max()), "p90": float(np.percentile(v, 90))})
    return rf"""\begin{{tikzpicture}}
\begin{{axis}}[width=0.80\linewidth,height=58mm,xmin=0.4,xmax=6.6,ymin=0.35,ymax=2.55,
 xtick={{1,2,3,4,5,6}},xticklabels={{{",".join(labels)}}},xticklabel style={{align=center,font=\footnotesize}},
 ytick={{0.4771,1,1.4771,2,2.3979}},yticklabels={{3,10,30,100,250}},yticklabel style={{font=\footnotesize}},
 xlabel={{Edit units per patch}},ylabel={{Core oracle executions (log scale)}},label style={{font=\footnotesize}},
 ymajorgrids,grid style={{black!8}},clip=false]
{chr(10).join(parts)}
\end{{axis}}
\end{{tikzpicture}}""", summ


# ----------------------------------------------------------------------------- F: RQ1 violins
def fig_rq1() -> tuple[str, list[dict]]:
    d = pd.read_csv(P / "rq1/rq1_paired.csv")
    metrics = [("n_src_files", "Source files"), ("src_blocks", "Source blocks"), ("src_churn", "Source churn"),
               ("dispersion", "Dispersion"), ("n_aux_files", "Auxiliary files")]
    rng = np.random.default_rng(SEED)
    parts, notes, summ = [], [], []
    for i, (m, name) in enumerate(metrics, start=1):
        r = d[f"{m}_r"].dropna().to_numpy()
        p = d.loc[d[f"{m}_r"].notna(), f"{m}_p_holm"].to_numpy()
        o = kde_outline(r, -1, 1, 0.38, bw=0.4)
        if o is not None:
            parts.append(violin_path(i, o[0], o[1], "okblue", horizontal=True, opacity=0.18))
        sig = [f"({x:.3f},{i + rng.uniform(-0.12, 0.12):.3f})" for x, q in zip(r, p) if q < 0.05]
        ns = [f"({x:.3f},{i + rng.uniform(-0.12, 0.12):.3f})" for x, q in zip(r, p) if q >= 0.05]
        if sig:
            parts.append(rf"\addplot[only marks,mark=*,mark size=1.1pt,okblue,forget plot] coordinates {{{' '.join(sig)}}};")
        if ns:
            parts.append(rf"\addplot[only marks,mark=o,mark size=1.1pt,okgrey,forget plot] coordinates {{{' '.join(ns)}}};")
        med = float(np.median(r))
        parts.append(rf"\draw[black,line width=1.3pt] (axis cs:{med:.3f},{i - 0.3}) -- (axis cs:{med:.3f},{i + 0.3});")
        less = int(((p < 0.05) & (r < 0)).sum())
        more = int(((p < 0.05) & (r > 0)).sum())
        notes.append(rf"\node[anchor=west,font=\scriptsize] at (axis cs:1.10,{i}) {{{less} / {more}}};")
        summ.append({"metric": name, "systems": int(len(r)), "median_r": med,
                     "q1": float(np.percentile(r, 25)), "q3": float(np.percentile(r, 75)),
                     "less": less, "more": more, "ns": int(len(r) - less - more)})
    labels = ",".join(n for _, n in metrics)
    return rf"""\begin{{tikzpicture}}
\begin{{axis}}[width=0.76\linewidth,height=66mm,xmin=-1.05,xmax=1.05,ymin=0.45,ymax={len(metrics)}.55,
 y dir=reverse,ytick={{1,2,3,4,5}},yticklabels={{{labels}}},xlabel={{Matched-pairs rank-biserial $r$ (agent $-$ reference)}},
 xtick={{-1,-0.5,0,0.5,1}},tick label style={{font=\footnotesize}},label style={{font=\footnotesize}},
 xmajorgrids,grid style={{black!8}},clip=false]
\draw[densely dotted,black!70,line width=0.8pt] (axis cs:0,0.45) -- (axis cs:0,{len(metrics)}.55);
{chr(10).join(parts)}
\node[anchor=west,font=\scriptsize\itshape] at (axis cs:1.10,0.45) {{less / more}};
{chr(10).join(notes)}
\end{{axis}}
\end{{tikzpicture}}""", summ



# ----------------------------------------------------------------------------- C: RQ1 construct reconciliation
def rq1_reconcile() -> dict:
    """Replicates the aggregate size construct of prior studies (ratio of summed changed lines) on the
    resolved agent-reference pairs of RQ1, and contrasts it with paired, per-patch views."""
    e = pd.read_csv(P / "rq1/edit_footprint.csv")
    sysinc = pd.read_csv(P / "rq1/systems.csv")
    inc = set(sysinc[sysinc.included].system)
    g = e[e.system == "gold"].set_index("instance_id")[["churn", "src_churn"]].add_suffix("_ref")
    a = e[e.system.isin(inc) & (e.empty_patch != True)].join(g, on="instance_id")
    r = a[a.resolved == True]
    s = r.src_churn.sort_values(ascending=False)
    cut = s.iloc[int(len(s) * 0.01)]
    d = r.src_churn - r.src_churn_ref
    keep = r[r.src_churn < cut]
    res = {"resolved_pairs": len(r), "systems": int(r.system.nunique()),
           "total_churn_ratio_of_sums_excess_pct": 100 * (r.churn.sum() / r.churn_ref.sum() - 1),
           "src_churn_ratio_of_sums_excess_pct": 100 * (r.src_churn.sum() / r.src_churn_ref.sum() - 1),
           "aux_share_agent_churn": 1 - r.src_churn.sum() / r.churn.sum(),
           "aux_share_ref_churn": 1 - r.src_churn_ref.sum() / r.churn_ref.sum(),
           "top1pct_share_agent_src_churn": float(s.head(int(len(s) * 0.01)).sum() / s.sum()),
           "src_ratio_of_sums_excess_without_top1pct": 100 * (keep.src_churn.sum() / keep.src_churn_ref.sum() - 1),
           "median_pair_total_ratio_excess_pct": 100 * ((r.churn / r.churn_ref.replace(0, np.nan)).median() - 1),
           "median_pair_src_ratio_excess_pct": 100 * ((r.src_churn / r.src_churn_ref.replace(0, np.nan)).median() - 1),
           "share_pairs_src_larger": float((d > 0).mean()), "share_pairs_src_smaller": float((d < 0).mean()),
           "share_pairs_src_equal": float((d == 0).mean())}
    (OUT / "rq1_construct_reconciliation.json").write_text(json.dumps(res, indent=1, default=float))
    return res

# ----------------------------------------------------------------------------- main
def main(argv) -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    units = pd.read_csv(P / "rq234/units.csv")
    patches = pd.read_csv(P / "rq234/patches.csv")
    stats_: dict = {}
    stats_["monotonicity"], _ = monotonicity()
    stats_["roles_by_system"], _ = roles(units, patches)
    size = by_size(units)
    stats_["removable_by_size"] = size.to_dict("records")
    stats_["size_adjusted"] = size_adjusted(units)
    stats_["rq1_reconciliation"] = rq1_reconcile()
    figs = {"fig_v4_size": fig_size(size)}
    figs["fig_v4_patch_violin"], stats_["patch_violin"] = fig_violin_patches(units, patches)
    figs["fig_v4_pr"], stats_["pr_points"] = fig_pr()
    stats_["injection"] = injection_table()
    w = work_by_size()
    stats_["reduction_work"] = w.to_dict("records")
    figs["fig_v4_work"] = fig_work(w)
    figs["fig_v4_cost_violin"], stats_["cost_violin"] = fig_cost_violin(patches)
    figs["fig_v4_rq1"], stats_["rq1_violin"] = fig_rq1()
    (OUT / "v4_stats.json").write_text(json.dumps(stats_, indent=1, default=float))
    for name, body in figs.items():
        (FIG / f"{name}.tex").write_text(body + "\n")
    if "--inline" in argv and TEX.exists():
        text = TEX.read_text()
        for name, body in figs.items():
            pat = re.compile(rf"(%<<GEN:{name}>>\n).*?(%<<END:{name}>>)", re.S)
            text, k = pat.subn(lambda mo: mo.group(1) + body + "\n" + mo.group(2), text)
            print(f"{name}: {'inlined' if k else 'marker not found'}")
        TEX.write_text(text)
    print(json.dumps(stats_["monotonicity"], indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
