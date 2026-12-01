"""v5 revision (amendment A18): confirmatory replication of the size-adjusted removability result.

Applies the unchanged v4 analysis code (analysis/revision/v4_analysis.py) to the replication
records (results/raw/shift/replication/records: eight new mini-swe-agent v2.0.0 systems) together
with the reference records of the main campaign, which are reused unchanged.

Prespecified decisions (docs/protocol/evaluation-plan.md, A18):
  R1  size-standardized agent-minus-reference difference, 95% interval above 0      (primary)
  R1b GEE odds ratio for agent > 1, 95% CI excluding 1                                (secondary)
  R2  GEE odds ratio per doubling of patch size > 1, CI excluding 1
  R3  no replication patch with a violating pair but no C role, and <= 5% of patches with any violation
  R4  >= 99% of exhaustively checked replication witnesses have minimum cardinality

Outputs: results/processed/revision/v5/replication_stats.json, replication_*.csv
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "analysis"))
sys.path.insert(0, str(ROOT / "analysis" / "revision"))
import v4_analysis as v4  # noqa: E402
from shift_records import load_records, patch_table, unit_table  # noqa: E402

OUT = ROOT / "results/processed/revision/v5"
REP = "replication"


def tables():
    rep = [r for r in load_records(REP)]
    gold = [r for r in load_records("main") if r.get("patch_label", r.get("label")) == "gold"]
    recs = rep + gold
    return rep, unit_table(recs), patch_table(recs)


def pooled(units: pd.DataFrame) -> dict:
    rng = np.random.default_rng(v4.SEED)
    out = {}
    u = units[(units.shift_label != "X") & (units.kind == "source")]
    for name, sub in (("agent", u[u.label != "gold"]), ("reference", u[u.label == "gold"])):
        g = sub.assign(rem=sub.shift_label.isin(v4.REMOVABLE)).groupby("instance_id").rem.agg(["sum", "size"])
        est, lo, hi = v4.boot_ratio(g["sum"].to_numpy(float), g["size"].to_numpy(float), rng)
        out[name] = {"units": len(sub), "removable": int(sub.shift_label.isin(v4.REMOVABLE).sum()),
                     "share": est, "lo": lo, "hi": hi}
    return out


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    rep, units, patches = tables()
    s: dict = {"records": len(rep), "status": pd.Series([r["status"] for r in rep]).value_counts().to_dict()}
    agents = patches[(patches.label != "gold") & (patches.status == "ok")]
    s["agent_patches_ok"] = len(agents)
    s["systems"] = agents.label.value_counts().to_dict()
    s["pooled"] = pooled(units)
    s["by_size"] = v4.by_size(units).to_dict(orient="records")
    sa = v4.size_adjusted(units)
    s["size_adjusted"] = sa
    # role distribution of replication agent units
    au = units[units.label != "gold"]
    s["roles_agent"] = au.shift_label.value_counts().to_dict()
    s["median_units_agent"] = float(agents.n_units.median())
    s["median_units_reference"] = float(patches[(patches.label == "gold") & (patches.status == "ok")].n_units.median())
    # monotonicity audit on the replication records (v4 code, pointed at the replication directory)
    v4.RECORDS = ROOT / "results/raw/shift" / REP / "records"
    v4.OUT = OUT
    mono, m = v4.monotonicity()
    m.to_csv(OUT / "replication_monotonicity.csv", index=False)
    s["monotonicity"] = mono
    # minimum cardinality against the exhaustive ablation (patches with <= 8 units)
    ex = agents.dropna(subset=["abl_exh_minsize"])
    s["exhaustive"] = {"patches": len(ex), "minimum_cardinality": int((ex.minimal_size == ex.abl_exh_minsize).sum())}
    # decisions
    gee = sa.get("gee", {})
    s["decisions"] = {
        "R1_size_standardized_diff_above_0": bool(sa["ci"][0] > 0),
        "R1b_gee_agent_or_above_1": bool(gee and gee["agent"]["lo"] > 1),
        "R2_gee_size_or_above_1": bool(gee and gee["log2_units"]["lo"] > 1),
        "R3_monotonicity": bool(mono["violation_patches_without_C"] == 0
                                and mono["patches_with_violation"] <= 0.05 * mono["patches"]),
        "R4_minimum_cardinality": bool(len(ex) and s["exhaustive"]["minimum_cardinality"] >= 0.99 * len(ex)),
    }
    units.to_csv(OUT / "replication_units.csv", index=False)
    patches.to_csv(OUT / "replication_patches.csv", index=False)
    (OUT / "replication_stats.json").write_text(json.dumps(s, indent=1, default=float))
    print(json.dumps(s["decisions"], indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
