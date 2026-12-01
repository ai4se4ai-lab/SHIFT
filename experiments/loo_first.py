"""v5 revision, amendment A19: leave-one-out-first (LOO-first) strategy.

Strategy (per patch with units U, requires relation R, full patch S = U):
  1. Preconditions: full patch (executed twice, as in SHIFT) and the empty configuration.
  2. The n leave-one-out withdrawals withdraw_R(S, u) = S minus up_R(u), where up_R(u) is u
     together with every unit that transitively requires u.
  3. Rej = {u : LOO verdict is a conclusive rejection}, i.e. any verdict other than
     ``valid`` or ``error`` (``goal_fail``, ``pres_fail`` and syntax-precheck ``invalid`` all
     count as rejections). kappa = cl_R(Rej), the downward closure (Rej plus every unit a
     member of Rej transitively requires).
  4. Evaluate kappa. If valid, run a withdrawal-minimality pass from kappa (exactly
     ``reduce_closed``: try withdraw_R(kappa, u) for u in kappa in sorted order, accept the
     first valid one and restart) and return the result. A19's side condition "no
     withdrawal-sensitive unit lies outside kappa" holds by construction (Rej is a subset of kappa).
  5. Otherwise (kappa invalid, including kappa empty) fall back to SHIFT's reduction from the
     full patch (``ddmin`` followed by ``reduce_closed``) in the same memoising session; the
     witness is SHIFT's.

Cost accounting (``loo_first_core_runs``) is identical to SHIFT's ``oracle_calls``: one Session
with the requires closure and the syntax pre-check, so every distinct closed configuration that
passes the pre-check and is first seen costs one oracle execution; cached configurations and
pre-check rejections cost nothing; the second full-patch run adds one execution. Thus
cost = 2 (full x2) + 1 (empty) + distinct executed LOO withdrawals + kappa (if new)
+ new minimality-pass configurations [+ new configurations of SHIFT's reduction on fallback,
which benefits from the LOO-first cache]. Under this accounting the replayed SHIFT pipeline
reproduces the record's ``oracle_calls`` (checked per record: ``shift_replay_ok``).
``plain_ddmin_runs`` and ``trim_runs`` are search-only costs (fresh accounting, no
preconditions); ``*_core_total`` columns add the 3 precondition runs for comparability.

Outcomes are looked up in the record's runs, the exhaustive follow-ups, the TRIM-baseline
executions and results/raw/revision/loo_first/<record>.json; configurations never executed
before are executed with the same oracle and verdict rule as shift.pipeline only with
--execute (otherwise the patch is reported as incomplete).
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

from shift.counterfactual.triage import (Session, ddmin, dependents_of,  # noqa: E402
                                         leave_one_out, reduce_closed)

REC = ROOT / "results/raw/shift/main/records"
FOLLOW = ROOT / "results/raw/revision/exhaustive_followup"
TRIM_NEW = ROOT / "results/raw/revision/trim"
NEW = ROOT / "results/raw/revision/loo_first"
TRIM_CSV = ROOT / "results/processed/revision/trim_baseline.csv"
OUT = ROOT / "results/processed/revision/v5/loo_first_main.csv"
JOBS = [ROOT / "results/processed/jobs/shift_jobs.jsonl",
        ROOT / "results/processed/replication/jobs/shift_jobs.jsonl"]

REJECT_EXCLUDED = {"valid", "error"}


class Missing(Exception):
    pass


# ----------------------------------------------------------------------------- pure logic
def withdraw(s, u, requires) -> frozenset:
    """withdraw_R(S, u) = S minus up_R(u)."""
    return frozenset(s) - ({u} | dependents_of(u, requires))


def kappa_of(loo: dict, requires: dict) -> frozenset:
    """Leave-one-out core: downward closure of the conclusively rejected units."""
    rej = {u for u, o in loo.items() if o not in REJECT_EXCLUDED}
    return Session(list(loo), lambda c: "error", requires=requires).close(rej)


def loo_first(sess: Session, repeats_full: int = 2, full_oracle=None) -> dict:
    """Run the LOO-first strategy on ``sess`` (preconditions assumed to hold, as for status ok).

    Returns witness, kappa, kappa outcome, fallback flag and the session's oracle cost."""
    units = list(sess.units)
    if sess.evaluate(units) != "valid":
        raise ValueError("full patch not valid")
    for _ in range(repeats_full - 1):
        sess.oracle_calls += 1
        if full_oracle is not None:
            full_oracle(sess.close(units))
    if sess.valid([]):
        raise ValueError("empty configuration valid")
    loo = leave_one_out(sess)
    kappa = kappa_of(loo, sess.requires)
    k_out = sess.evaluate(kappa)
    if k_out == "valid":
        w, fallback = reduce_closed(sess, kappa), False
    else:
        w, fallback = reduce_closed(sess, ddmin(sess, units)), True
    return {"witness": sorted(w), "kappa": sorted(kappa), "kappa_outcome": k_out,
            "fallback": fallback, "loo": loo, "oracle_calls": sess.oracle_calls}


def shift_replay(sess: Session, repeats_full: int = 2) -> tuple[list[str], int]:
    """SHIFT's triage sequence (preconditions, LOO, ddmin + reduce_closed) on a fresh session."""
    units = list(sess.units)
    sess.evaluate(units)
    sess.oracle_calls += repeats_full - 1
    sess.evaluate([])
    leave_one_out(sess)
    return reduce_closed(sess, ddmin(sess, units)), sess.oracle_calls


# ----------------------------------------------------------------------------- replay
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


def observed(name: str, r: dict) -> dict:
    obs = {}
    for x in r["runs"]:
        obs.setdefault(frozenset(x["cfg"]), x["outcome"])
    for f in (FOLLOW / f"{name}.json", TRIM_NEW / f"{name}.json", NEW / f"{name}.json"):
        if f.exists():
            for e in json.loads(f.read_text())["executed"]:
                obs.setdefault(frozenset(e["cfg"]), e["outcome"])
    return obs


def _trim_runs() -> dict:
    if not TRIM_CSV.exists():
        return {}
    import pandas as pd
    t = pd.read_csv(TRIM_CSV)
    t = t[t.complete == True]  # noqa: E712
    return dict(zip(t.record, t.trim_runs.astype(int)))


def replay(name: str, rec_dir: str, execute: bool, trim: dict) -> dict:
    from shift.data.repos import load_dataset, read_file
    from shift.patch.edits import decompose, syntax_ok
    r = json.loads((Path(rec_dir) / f"{name}.json").read_text())
    ids = [u["uid"] for u in r["units"]]
    req = {a: set(b) for a, b in (r.get("requires") or {}).items()}
    obs = observed(name, r)
    inst = load_dataset().loc[r["instance_id"]].to_dict()
    patch = _patch_text(r["instance_id"], r["patch_label"])
    dp = decompose(patch, inst["repo"], lambda p: read_file(inst["repo"], inst["base_commit"], p))
    known = {u["uid"]: (u["path"], u["start"]) for u in r["units"]}
    assert all(known.get(u.uid, (u.path, u.start)) == (u.path, u.start) for u in dp.units), name
    pre = lambda cfg: syntax_ok(dp.apply(cfg))  # noqa: E731
    new = {"n": 0}
    pending: list = []

    def oracle(cfg):
        if cfg in obs:
            return obs[cfg]
        if not execute:
            pending.append(sorted(cfg))
            raise Missing
        out = _execute(name, inst, dp, cfg)
        obs[cfg] = out
        new["n"] += 1
        return out

    # SHIFT replay check (all its configurations are in the record)
    s0 = Session(ids, oracle, requires=req, precheck=pre)
    try:
        m0, c0 = shift_replay(s0)
    except Missing:
        m0, c0 = None, None
    sess = Session(ids, oracle, requires=req, precheck=pre)
    try:
        res = loo_first(sess)
    except Missing:
        return {"record": name, "complete": False, "missing_first": " ".join(pending[0])}
    labels = r["labels"]
    sw = sorted(r["minimal"])
    roles = set(labels.values())
    abl = r.get("ablations") or {}
    pdr = abl.get("plain_ddmin", {}).get("oracle_calls")
    return {"record": name, "complete": True,
            "label": "gold" if r["patch_label"] == "gold" else "system",
            "system": r["patch_label"], "instance_id": r["instance_id"],
            "n_units": len(ids), "has_requires": bool(req),
            "has_J": "J" in roles, "has_C": "C" in roles, "has_X": "X" in roles,
            "roles": "".join(labels[u] for u in ids),
            "n_rejected": sum(o not in REJECT_EXCLUDED for o in res["loo"].values()),
            "kappa_size": len(res["kappa"]), "kappa": " ".join(res["kappa"]),
            "kappa_outcome": res["kappa_outcome"], "kappa_valid": res["kappa_outcome"] == "valid",
            "fallback": res["fallback"],
            "minimality_pass_shrank": (not res["fallback"]) and res["witness"] != res["kappa"],
            "loo_first_witness": " ".join(res["witness"]), "shift_witness": " ".join(sw),
            "loo_first_size": len(res["witness"]), "shift_size": len(sw),
            "equals_shift_witness": res["witness"] == sw,
            "loo_first_core_runs": res["oracle_calls"], "shift_core_runs": r["oracle_calls"],
            "shift_replay_ok": (m0 == sw and c0 == r["oracle_calls"]),
            "plain_ddmin_runs": pdr, "plain_ddmin_core_total": None if pdr is None else pdr + 3,
            "trim_runs": trim.get(name), "trim_core_total": None if trim.get(name) is None else trim[name] + 3,
            "new_executions": new["n"]}


def _execute(name, inst, dp, cfg) -> str:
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
    print(name, sorted(cfg), out, flush=True)
    return out


def _job(args):
    return replay(*args)


# ----------------------------------------------------------------------------- summary
def _bins(n):
    return "2" if n == 2 else "3-4" if n <= 4 else "5-8" if n <= 8 else ">=9"


def _cost(df):
    out = {"patches": int(len(df))}
    for col, key in (("loo_first_core_runs", "loo_first"), ("shift_core_runs", "shift"),
                     ("plain_ddmin_core_total", "plain_ddmin_core_total"),
                     ("plain_ddmin_runs", "plain_ddmin_search_only"),
                     ("trim_core_total", "trim_core_total"), ("trim_runs", "trim_search_only")):
        v = df[col].dropna()
        out[key] = {"n": int(len(v)), "total": int(v.sum()) if len(v) else None,
                    "median": float(v.median()) if len(v) else None}
    both = df.dropna(subset=["trim_runs"])
    out["on_trim_subset"] = {"n": int(len(both)),
                             "loo_first_total": int(both.loo_first_core_runs.sum()),
                             "shift_total": int(both.shift_core_runs.sum()),
                             "trim_core_total": int(both.trim_core_total.sum()) if len(both) else None}
    out["loo_first_cheaper_than_shift"] = int((df.loo_first_core_runs < df.shift_core_runs).sum())
    out["loo_first_equal_shift"] = int((df.loo_first_core_runs == df.shift_core_runs).sum())
    out["loo_first_dearer_than_shift"] = int((df.loo_first_core_runs > df.shift_core_runs).sum())
    return out


def _agree(df):
    return {"n": int(len(df)), "agree": int(df.equals_shift_witness.sum()),
            "rate": round(float(df.equals_shift_witness.mean()), 4) if len(df) else None,
            "fallback": int(df.fallback.sum()),
            "fallback_rate": round(float(df.fallback.mean()), 4) if len(df) else None}


def summarise(R) -> dict:
    C = R[R.complete].copy()
    for c in ("has_J", "has_C", "has_X", "fallback", "kappa_valid", "equals_shift_witness",
              "minimality_pass_shrank", "shift_replay_ok"):
        C[c] = C[c].astype(bool)
    multi = C[C.n_units >= 2]
    pred = C[~C.has_J & ~C.has_C & ~C.has_X]
    fails = pred[~pred.equals_shift_witness | pred.fallback]
    diag = []
    for _, x in fails.iterrows():
        why = ("kappa invalid (" + x.kappa_outcome + ") although no J/C/X role: non-monotone or flaky"
               if not x.kappa_valid else
               "kappa valid but minimality pass changed it" if x.minimality_pass_shrank else
               "kappa differs from SHIFT witness")
        diag.append({"record": x.record, "roles": x.roles, "kappa": x.kappa,
                     "shift_witness": x.shift_witness, "loo_first_witness": x.loo_first_witness,
                     "diagnosis": why})
    J, Cc = C[C.has_J], C[C.has_C]
    jdiff = J[~J.equals_shift_witness]
    return {
        "patches": int(len(R)), "complete": int(len(C)), "incomplete": int((~R.complete).sum()),
        "multi_unit_patches": int(len(multi)),
        "shift_replay_ok": int(C.shift_replay_ok.sum()),
        "fallback_rate_all": round(float(C.fallback.mean()), 4),
        "fallback_rate_multi": round(float(multi.fallback.mean()), 4),
        "kappa_valid_multi": int(multi.kappa_valid.sum()),
        "minimality_pass_shrank": int(C.minimality_pass_shrank.sum()),
        "agreement": {"overall": _agree(C), "multi_unit": _agree(multi),
                      "no_J_no_C_no_X (theorem set)": _agree(pred),
                      "no_J_no_C_with_X": _agree(C[~C.has_J & ~C.has_C & C.has_X]),
                      "has_J": _agree(J), "has_C": _agree(Cc),
                      "has_J_and_C": _agree(C[C.has_J & C.has_C]),
                      "by_label": {k: _agree(g) for k, g in C.groupby("label")}},
        "J_patches_witness_differs": {
            "n": int(len(jdiff)),
            "loo_first_smaller": int((jdiff.loo_first_size < jdiff.shift_size).sum()),
            "loo_first_larger": int((jdiff.loo_first_size > jdiff.shift_size).sum()),
            "same_size": int((jdiff.loo_first_size == jdiff.shift_size).sum())},
        "cost_multi_unit": _cost(multi),
        "cost_by_size_bin": {b: _cost(g) for b, g in multi.groupby(multi.n_units.map(_bins))},
        "new_executions": int(R.new_executions.fillna(0).sum()),
        "theorem_prediction_failures": diag,
        "accounting": ("core runs = oracle executions in one memoising session with requires closure "
                       "and syntax pre-check, as SHIFT's oracle_calls: full patch x2 + empty + distinct "
                       "executed LOO withdrawals + kappa + minimality-pass configs (+ SHIFT reduction on "
                       "fallback, reusing the cache); cached configs and pre-check rejections are free. "
                       "plain_ddmin/trim *_core_total = their search-only oracle calls + 3 preconditions."),
    }


def main(argv=None) -> int:
    import pandas as pd
    ap = argparse.ArgumentParser()
    ap.add_argument("--records-dir", default=str(REC))
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--execute", action="store_true")
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args(argv)
    if a.execute:
        a.workers = min(a.workers, 3)
    names = [p.stem for p in sorted(Path(a.records_dir).glob("*.json"))
             if json.loads(p.read_text())["status"] == "ok"]
    trim = _trim_runs()
    with cf.ProcessPoolExecutor(a.workers) as ex:
        rows = list(ex.map(_job, [(n, a.records_dir, a.execute, trim) for n in names]))
    R = pd.DataFrame(rows)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    R.to_csv(out, index=False)
    s = summarise(R) if R.complete.any() else {"patches": len(R), "complete": 0}
    s["records_dir"] = str(Path(a.records_dir).resolve().relative_to(ROOT))
    out.with_suffix(".json").write_text(json.dumps(s, indent=2, default=str))
    print(json.dumps({k: s[k] for k in ("patches", "complete", "incomplete", "new_executions") if k in s}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
