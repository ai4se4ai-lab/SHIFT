"""v5 revision, amendment A21: closure-free single-revert baseline (DRA-style).

For every ok record and every unit u with dependents (the up-set of u under the recorded
``requires`` relation contains other units), evaluate V_u = U minus {u} WITHOUT removing the
dependents. The baseline labels u 'needed' unless V_u is valid. Units without dependents
coincide with SHIFT's leave-one-out withdrawal and are not re-run.

Outcome lookup order: (1) the record's runs / ablation runs (config equal as a set);
(2) results/raw/revision/{exhaustive_followup,trim,loo_first} stores; (3) syntax pre-check
(V_u does not parse -> 'invalid', never executed); (4) execution with the oracle (--execute),
stored in results/raw/revision/single_revert/<record>.json (resumable).
Outputs: results/processed/revision/v5/single_revert_units.csv, single_revert.json, single_revert.csv
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

from shift.counterfactual.triage import dependents_of  # noqa: E402

MAIN = ROOT / "results/raw/shift/main/records"
REPL = ROOT / "results/raw/shift/replication/records"
STORES = [ROOT / "results/raw/revision" / d for d in ("exhaustive_followup", "trim", "loo_first")]
NEW = ROOT / "results/raw/revision/single_revert"
OUTDIR = ROOT / "results/processed/revision/v5"
JOBS = [ROOT / "results/processed/jobs/shift_jobs.jsonl",
        ROOT / "results/processed/replication/jobs/shift_jobs.jsonl"]
REMOVABLE = {"U", "C"}
B, SEED = 10_000, 2026


# ----------------------------------------------------------------------------- pure logic
def units_with_dependents(uids, requires) -> dict:
    """uid -> set of dependents (transitive up-set minus u), only for units that have some."""
    out = {}
    for u in uids:
        d = dependents_of(u, requires) - {u}
        if d:
            out[u] = d
    return out


def variant(uids, u) -> frozenset:
    """V_u: every other unit kept, dependents included (no closure)."""
    return frozenset(uids) - {u}


def baseline_label(outcome: str) -> str:
    return "unneeded" if outcome == "valid" else "needed"


# ----------------------------------------------------------------------------- lookup
class Missing(Exception):
    pass


def observed(name: str, r: dict) -> dict:
    obs = {}
    for x in r["runs"]:
        obs.setdefault(frozenset(x["cfg"]), x["outcome"])
    for ab in (r.get("ablations") or {}).values():
        for x in (ab.get("runs") or []) if isinstance(ab, dict) else []:
            if isinstance(x, dict) and "cfg" in x and "outcome" in x:
                obs.setdefault(frozenset(x["cfg"]), x["outcome"])
    for d in STORES:
        f = d / f"{name}.json"
        if f.exists():
            for e in json.loads(f.read_text())["executed"]:
                obs.setdefault(frozenset(e["cfg"]), e["outcome"])
    return obs


def own_store(name: str) -> dict:
    f = NEW / f"{name}.json"
    if not f.exists():
        return {}
    return {frozenset(e["cfg"]): e for e in json.loads(f.read_text())["executed"]}


_JOBS = None


def _patch_text(instance_id, label):
    global _JOBS
    if _JOBS is None:
        _JOBS = {}
        for f in JOBS:
            if f.exists():
                for line in f.open():
                    j = json.loads(line)
                    _JOBS.setdefault((j["instance_id"], j["label"]), j["patch"])
    return _JOBS.get((instance_id, label))


def _execute(name, inst, dp, cfg):
    from shift.oracle.runner import InstanceOracle
    with InstanceOracle(inst, timeout=900) as orc:
        orc.write_config(dp.apply(cfg), orc.protected_paths())
        rr = orc.run_tests(None)
        v = orc.verdict(rr, inst["FAIL_TO_PASS"], inst["PASS_TO_PASS"])
    out = "valid" if v.valid else ("error" if rr.timed_out else ("goal_fail" if not v.goal_ok else "pres_fail"))
    NEW.mkdir(parents=True, exist_ok=True)
    f = NEW / f"{name}.json"
    d = json.loads(f.read_text()) if f.exists() else {"record": name, "executed": []}
    d["executed"].append({"cfg": sorted(cfg), "outcome": out, "sec": round(rr.seconds, 2)})
    f.write_text(json.dumps(d))
    print(name, "minus", sorted(set(inst["_all"]) - set(cfg)), out, flush=True)
    return out, rr.seconds


def _is_import(added) -> bool:
    ls = [x.strip() for x in added if x.strip()]
    return bool(ls) and all(x.startswith(("import ", "from ")) for x in ls)


def process(args) -> dict:
    name, rec_dir, execute = args
    from shift.data.repos import load_dataset, read_file
    from shift.patch.edits import decompose, syntax_ok
    r = json.loads((Path(rec_dir) / f"{name}.json").read_text())
    uids = [u["uid"] for u in r["units"]]
    req = {a: set(b) for a, b in (r.get("requires") or {}).items()}
    dep = units_with_dependents(uids, req)
    rows, new, sec = [], 0, 0.0
    group = "reference" if r["patch_label"] == "gold" else (
        "agent_replication" if "replication" in str(rec_dir) else "agent_main")
    base = {"record": name, "label": "gold" if r["patch_label"] == "gold" else "system",
            "group": group, "instance_id": r["instance_id"]}
    allunits = {u["uid"]: u for u in r["units"]}
    if dep:
        obs, own = observed(name, r), own_store(name)
        inst = load_dataset().loc[r["instance_id"]].to_dict()
        inst["_all"] = uids
        dp = decompose(_patch_text(r["instance_id"], r["patch_label"]), inst["repo"],
                       lambda p: read_file(inst["repo"], inst["base_commit"], p))
    for u in uids:
        if u not in dep:
            continue
        cfg = variant(uids, u)
        if cfg in obs:
            out, src = obs[cfg], "recorded"
        elif cfg in own:
            out, src = own[cfg]["outcome"], "executed"
        elif not syntax_ok(dp.apply(cfg)):
            out, src = "invalid", "precheck"
        elif execute:
            out, s = _execute(name, inst, dp, cfg)
            src, new, sec = "executed", new + 1, sec + s
        else:
            out, src = "unknown", "pending"
        added = list(dp.unit(u).added)
        rows.append({**base, "uid": u, "kind": allunits[u]["kind"], "shift_label": r["labels"][u],
                     "n_dependents": len(dep[u]), "outcome": out, "baseline_label": baseline_label(out),
                     "outcome_source": src, "is_import": _is_import(added),
                     "path": allunits[u]["path"], "dependents": " ".join(sorted(dep[u])),
                     "added_head": " | ".join(x.strip() for x in added[:2])[:160]})
    allu = [{**base, "uid": u["uid"], "kind": u["kind"], "shift_label": r["labels"][u["uid"]],
             "has_dep": u["uid"] in dep} for u in r["units"]]
    return {"rows": rows, "units": allu, "new": new, "sec": sec}


# ----------------------------------------------------------------------------- summary
def _boot(num, den, rng):
    import numpy as np
    num, den = np.asarray(num, float), np.asarray(den, float)
    idx = rng.integers(0, len(num), size=(B, len(num)))
    r = num[idx].sum(1) / den[idx].sum(1)
    lo, hi = np.nanpercentile(r, [2.5, 97.5])
    return float(num.sum() / den.sum()), float(lo), float(hi)


def summarise(D, A, new, wall, oracle_sec) -> dict:
    """D: units with dependents (DataFrame); A: all units (DataFrame)."""
    import numpy as np
    rng = np.random.default_rng(SEED)
    A = A.copy()
    D = D.copy()
    A["rem"] = A.shift_label.isin(REMOVABLE)
    S = A[(A.kind == "source") & (A.shift_label != "X")].copy()
    key = list(zip(D.record, D.uid))
    bl = dict(zip(key, D.baseline_label))
    S["base_rem"] = [(bl[(r, u)] == "unneeded") if (r, u) in bl else rem
                     for r, u, rem in zip(S.record, S.uid, S.rem)]
    Ds = D[(D.kind == "source") & (D.shift_label != "X")]
    Dr = Ds[Ds.shift_label.isin(REMOVABLE)]
    needed = Dr[Dr.baseline_label == "needed"]
    by_out = needed.groupby(needed.apply(
        lambda x: "invalid_precheck" if x.outcome_source == "precheck" else
        ("invalid_recorded" if x.outcome == "invalid" else x.outcome), axis=1)).size().to_dict()
    n_rem = int(S.rem.sum())
    s = {
        "patches": int(A.record.nunique()), "units_total": int(len(A)),
        "units_with_dependents": {"total": int(len(D)), "by_kind": D.kind.value_counts().to_dict()},
        "source_units_with_dependents_conclusive": int(len(Ds)),
        "shift_removable_conclusive_source_units": n_rem,
        "removable_with_dependents": int(len(Dr)),
        "removable_with_dependents_baseline_needed": {
            "n": int(len(needed)), "share": round(len(needed) / len(Dr), 4) if len(Dr) else None,
            "by_outcome": by_out,
            "share_of_all_shift_removable": round(len(needed) / n_rem, 4) if n_rem else None},
        "outcome_source_all_units_with_dependents": D.outcome_source.value_counts().to_dict(),
        "outcome_all_units_with_dependents": D.outcome.value_counts().to_dict(),
        "removable_share": {},
    }
    for g, sub in list(S.groupby("group")) + [("agent_all", S[S.group != "reference"]), ("all", S)]:
        c = sub.groupby("instance_id").agg(shift=("rem", "sum"), base=("base_rem", "sum"), n=("rem", "size"))
        e1 = _boot(c["shift"], c["n"], rng)
        e2 = _boot(c["base"], c["n"], rng)
        s["removable_share"][g] = {
            "conclusive_source_units": int(len(sub)), "instances": int(len(c)),
            "shift": {"removable": int(sub.rem.sum()), "share": e1[0], "lo": e1[1], "hi": e1[2]},
            "baseline": {"removable": int(sub.base_rem.sum()), "share": e2[0], "lo": e2[1], "hi": e2[2]}}
    rev = D[(D.baseline_label == "unneeded") & D.shift_label.isin(["N", "J"])]
    s["reverse_direction"] = {
        "n_all_kinds_conclusive": int(len(rev)),
        "n_source": int((rev.kind == "source").sum()),
        "units": rev[["record", "uid", "kind", "shift_label", "outcome", "outcome_source"]].to_dict("records")}
    S2 = S.copy()
    S2["diff"] = S2.rem != S2.base_rem
    pd_ = S2.groupby("record")["diff"].any()
    s["patches_with_different_removable_set"] = {"source_units": int(pd_.sum()),
                                                 "share_of_patches": round(float(pd_.sum()) / A.record.nunique(), 4)}
    imp = needed[needed.is_import]
    ex = []
    for _, x in imp.sort_values(["n_dependents", "record"], ascending=[False, True]) \
            .drop_duplicates("instance_id").head(3).iterrows():
        how = ("does not parse" if x.outcome_source == "precheck" else
               "fails the goal tests" if x.outcome == "goal_fail" else "breaks preserved tests")
        ex.append({"record": x.record, "unit": x.uid, "path": x.path, "added": x.added_head,
                   "shift_label": x.shift_label, "outcome": x.outcome, "n_dependents": int(x.n_dependents),
                   "dependents": x.dependents,
                   "why": f"{x.uid} adds an import ({x.added_head}) used by {x.dependents}. Reverting only {x.uid} "
                          f"leaves those branches in place and the variant {how}, so the baseline calls it needed; "
                          f"SHIFT withdraws the import with its dependents, the remainder is valid, label {x.shift_label}."})
    s["examples_import"] = ex
    s["new_executions"] = new
    s["wall_seconds_this_run"] = round(wall, 1)
    s["oracle_seconds_all_stored_executions"] = round(oracle_sec, 1)
    s["pending_unknown"] = int((D.outcome_source == "pending").sum())
    return s


def main(argv=None) -> int:
    import pandas as pd
    t0 = time.time()
    ap = argparse.ArgumentParser()
    ap.add_argument("--records-dir", action="append", help="repeatable; default main + replication")
    ap.add_argument("--out", default=str(OUTDIR / "single_revert.json"))
    ap.add_argument("--execute", action="store_true")
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args(argv)
    dirs = a.records_dir or [str(MAIN), str(REPL)]
    workers = min(a.workers, 3)
    jobs = []
    for d in dirs:
        for p in sorted(Path(d).glob("*.json")):
            if json.loads(p.read_text())["status"] == "ok":
                jobs.append((p.stem, d, a.execute))
    with cf.ProcessPoolExecutor(workers) as ex:
        res = list(ex.map(process, jobs, chunksize=4))
    D = pd.DataFrame([x for r in res for x in r["rows"]])
    A = pd.DataFrame([x for r in res for x in r["units"]])
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    D.to_csv(out.with_name(out.stem + "_units.csv"), index=False)
    osec = 0.0
    if NEW.exists():
        for f in NEW.glob("*.json"):
            osec += sum(e.get("sec", 0) for e in json.loads(f.read_text())["executed"])
    s = summarise(D, A, sum(r["new"] for r in res), time.time() - t0, osec)
    s["records_dirs"] = [str(Path(d).resolve().relative_to(ROOT)) for d in dirs]
    out.write_text(json.dumps(s, indent=2, default=str))
    rows = []
    for g, v in s["removable_share"].items():
        rows.append({"group": g, "units": v["conclusive_source_units"], "instances": v["instances"],
                     **{f"shift_{k}": v["shift"][k] for k in ("removable", "share", "lo", "hi")},
                     **{f"baseline_{k}": v["baseline"][k] for k in ("removable", "share", "lo", "hi")}})
    pd.DataFrame(rows).to_csv(out.with_suffix(".csv"), index=False)
    print(json.dumps({k: s[k] for k in ("patches", "new_executions", "pending_unknown")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
