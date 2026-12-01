"""RQ2 size figure for the v6 manuscript (no new executions).

Two panels, written as one pgfplots/TikZ picture:
  (a) Removable share of conclusive source units by patch size (multi-unit patches) for agent
      patches of the main campaign, agent patches of the prespecified replication, and reference
      patches, with 95% instance-cluster bootstrap intervals (10,000 resamples, seed 2026), overlaid
      with the predicted probabilities of the logistic GEE of each campaign
      (removable ~ agent + log2(units per patch), exchangeable, clustered by instance).
  (b) Composition: share of each group's conclusive source units that lies in each size stratum,
      including single-unit patches, which cannot contain a removable unit.

Writes results/processed/revision/v6/size_figure.tex and size_figure.json, and with --inline
replaces the block between %<<GEN:fig_v6_size>> and %<<END:fig_v6_size>> in docs/JSS/v4/main.tex.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
P = ROOT / "results/processed"
OUT = P / "revision/v6"
TEX = ROOT / "docs/JSS/v4/main.tex"
B, SEED = 10_000, 2026
REMOVABLE = {"U", "C"}
BINS = [(1, 1, "1"), (2, 2, "2"), (3, 4, "3--4"), (5, 8, "5--8"), (9, 10_000, "$\\geq$9")]
# representative x position (log2 scale) of each multi-unit stratum: geometric centre of the observed sizes
GROUPS = [("main", "Agent, main campaign", "okblue", "*"),
          ("repl", "Agent, replication", "okorange", "triangle*"),
          ("ref", "Reference", "okverm", "square*")]


def load() -> pd.DataFrame:
    m = pd.read_csv(P / "rq234/units.csv")
    r = pd.read_csv(P / "revision/v5/replication_units.csv")
    m["group"] = np.where(m.label == "gold", "ref", "main")
    r = r[r.label != "gold"].assign(group="repl")
    u = pd.concat([m, r], ignore_index=True)
    u = u[(u.shift_label != "X") & (u.kind == "source")].copy()
    u["rem"] = u.shift_label.isin(REMOVABLE).astype(float)
    u["bin"] = -1
    for k, (lo, hi, _) in enumerate(BINS):
        u.loc[(u.n_units_patch >= lo) & (u.n_units_patch <= hi), "bin"] = k
    return u


def boot(g: pd.DataFrame, rng) -> tuple[float, float, float]:
    s = g.groupby("instance_id").rem.agg(["sum", "size"])
    num, den = s["sum"].to_numpy(float), s["size"].to_numpy(float)
    est = num.sum() / den.sum()
    idx = rng.integers(0, len(num), (B, len(num)))
    bs = num[idx].sum(1) / den[idx].sum(1)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return float(est), float(lo), float(hi)


def gee(u: pd.DataFrame) -> dict:
    u = u[u.n_units_patch >= 2]
    X = pd.DataFrame({"const": 1.0, "agent": (u.group != "ref").astype(float),
                      "log2_units": np.log2(u.n_units_patch)})
    codes = u.instance_id.astype("category").cat.codes
    f = sm.GEE(u.rem, X, groups=codes, family=sm.families.Binomial(),
               cov_struct=sm.cov_struct.Exchangeable()).fit()
    return {k: float(v) for k, v in f.params.items()} | {
        "or_agent": float(np.exp(f.params["agent"])), "or_log2": float(np.exp(f.params["log2_units"]))}


def main(argv) -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    u = load()
    rng = np.random.default_rng(SEED)
    # x positions: mean log2 size of the units in each stratum (pooled), so points sit where the data are
    xpos = {k: float(np.log2(u[u.bin == k].n_units_patch).mean()) for k in range(len(BINS))}
    pts, comp = {}, {}
    for g, *_ in GROUPS:
        ug = u[u.group == g]
        comp[g] = [float((ug.bin == k).mean()) for k in range(len(BINS))]
        pts[g] = []
        for k in range(1, len(BINS)):
            s = ug[ug.bin == k]
            est, lo, hi = boot(s, rng)
            pts[g].append({"bin": BINS[k][2], "x": xpos[k], "units": int(len(s)), "share": est, "lo": lo, "hi": hi})
    models = {"main": gee(u[u.group.isin(["main", "ref"])]), "repl": gee(u[u.group.isin(["repl", "ref"])])}

    def curve(mod, agent):
        xs = np.linspace(1, 5.4, 40)
        eta = mod["const"] + mod["agent"] * agent + mod["log2_units"] * xs
        return " ".join(f"({x:.3f},{100 / (1 + np.exp(-e)):.2f})" for x, e in zip(xs, eta))

    dx = {"main": -0.07, "repl": 0.0, "ref": 0.07}
    a = []
    for g, name, col, mark in GROUPS:
        coords = " ".join(f"({p['x'] + dx[g]:.3f},{100 * p['share']:.2f})" for p in pts[g])
        a.append(rf"\addplot[{col},only marks,mark={mark},mark size=1.9pt] coordinates {{{coords}}};")
        a.append(rf"\addlegendentry{{{name}}}")
        for p in pts[g]:
            a.append(rf"\draw[{col},line width=0.7pt] (axis cs:{p['x'] + dx[g]:.3f},{100 * p['lo']:.2f}) -- (axis cs:{p['x'] + dx[g]:.3f},{100 * p['hi']:.2f});")
    a.append(rf"\addplot[okblue,thin,forget plot] coordinates {{{curve(models['main'], 1)}}};")
    a.append(rf"\addplot[okorange,thin,dashed,forget plot] coordinates {{{curve(models['repl'], 1)}}};")
    a.append(rf"\addplot[okverm,thin,forget plot] coordinates {{{curve(models['main'], 0)}}};")
    a.append(rf"\addplot[okverm,thin,dashed,forget plot] coordinates {{{curve(models['repl'], 0)}}};")
    ticks = ",".join(f"{xpos[k]:.3f}" for k in range(1, len(BINS)))
    labels = ",".join(BINS[k][2] for k in range(1, len(BINS)))

    # panel (b): horizontal stacked bars, one per group
    shades = ["black!8", "black!22", "black!38", "black!55", "black!75"]
    b = []
    for k in range(len(BINS)):
        coords = " ".join(f"({100 * comp[g][k]:.2f},{i})" for i, (g, *_) in enumerate(GROUPS))
        b.append(rf"\addplot[fill={shades[k]},draw=white] coordinates {{{coords}}};")
        b.append(rf"\addlegendentry{{{BINS[k][2]}}}")
    ylabels = ",".join("{" + name + "}" for _, name, *_ in GROUPS)
    tex = rf"""\begin{{tikzpicture}}
\begin{{axis}}[name=pa,width=0.56\linewidth,height=60mm,xmin=0.7,xmax=5.4,ymin=0,ymax=90,
 xtick={{{ticks}}},xticklabels={{{labels}}},xlabel={{Edit units per patch}},ylabel={{Removable source units (\%)}},
 title={{\textbf{{(a)}} Removability grows with size}},title style={{font=\footnotesize}},
 tick label style={{font=\footnotesize}},label style={{font=\footnotesize}},ymajorgrids,grid style={{black!8}},
 legend cell align=left,legend style={{font=\scriptsize,at={{(0.03,0.97)}},anchor=north west,draw=none,fill=white,fill opacity=0.85,text opacity=1}}]
{chr(10).join(a)}
\end{{axis}}
\begin{{axis}}[at={{(pa.east)}},anchor=west,xshift=14mm,width=0.40\linewidth,height=60mm,xbar stacked,bar width=9pt,
 xmin=0,xmax=100,ymin=-0.6,ymax=2.6,ytick={{0,1,2}},yticklabels={{{ylabels}}},y dir=reverse,
 xlabel={{Share of conclusive source units (\%)}},title={{\textbf{{(b)}} Where the units lie}},title style={{font=\footnotesize}},
 tick label style={{font=\footnotesize}},yticklabel style={{font=\scriptsize,align=right,text width=17mm}},label style={{font=\footnotesize}},
 legend columns=5,legend style={{font=\scriptsize,at={{(0.5,-0.32)}},anchor=north,draw=none,/tikz/every even column/.append style={{column sep=2pt}}}},
 legend image code/.code={{\fill[#1] (0cm,-0.08cm) rectangle (0.3cm,0.12cm);}}]
{chr(10).join(b)}
\end{{axis}}
\end{{tikzpicture}}"""
    (OUT / "size_figure.tex").write_text(tex)
    (OUT / "size_figure.json").write_text(json.dumps({"points": pts, "composition": comp, "gee": models,
                                                      "xpos": xpos}, indent=1))
    print(json.dumps({"gee": models, "composition": comp}, indent=1))
    if "--inline" in argv:
        s = TEX.read_text()
        a0, a1 = s.index("%<<GEN:fig_v6_size>>"), s.index("%<<END:fig_v6_size>>")
        TEX.write_text(s[:a0] + "%<<GEN:fig_v6_size>>\n" + tex + "\n" + s[a1:])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
