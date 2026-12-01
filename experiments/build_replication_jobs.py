"""v5 revision (amendment A18): confirmatory replication jobs.

Same eligibility rules as build_jobs.py, applied to the eight mini-swe-agent v2.0.0 systems
(2026-02) that are not in the execution panel. Reference patches are not re-run: the
replication reuses the main campaign's reference records.
Output: results/processed/replication/jobs/shift_jobs.jsonl, eligibility.csv
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments"))
from build_jobs import SUB, official_resolved  # noqa: E402

from shift.data.repos import load_dataset, read_file  # noqa: E402
from shift.patch.edits import decompose  # noqa: E402

REPLICATION = [
    "20260217_mini-v2.0.0_gemini-3-flash-high",
    "20260217_mini-v2.0.0_minimax-2-5-high",
    "20260217_mini-v2.0.0_claude-4-5-opus-high",
    "20260219_mini-v2.0.0_gpt-5-2-codex",
    "20260217_mini-v2.0.0_glm-5-high",
    "20260217_mini-v2.0.0_claude-4-5-sonnet-high",
    "20260226_mini-v2.0.0_gemini-3-pro-high",
    "20260217_mini-v2.0.0_claude-4-5-haiku-high",
]
OUT = ROOT / "results/processed/replication/jobs"


def main() -> int:
    df = load_dataset()
    main_jobs = [json.loads(l) for l in open(ROOT / "results/processed/validated/jobs/shift_jobs.jsonl")]
    iids = sorted({j["instance_id"] for j in main_jobs if j["label"] == "gold"})
    rows, jobs = [], []
    for iid in iids:
        inst = df.loc[iid]
        protected = set(re.findall(r"diff --git a/.* b/(.*)", inst.test_patch))
        for s in REPLICATION:
            pf = SUB / s / "logs" / iid / "patch.diff"
            res = official_resolved(s, iid)
            patch = pf.read_text(errors="surrogateescape") if pf.exists() else None
            reason = "ok"
            if patch is None:
                reason = "no_patch"
            elif res is not True:
                reason = "not_resolved_officially"
            elif not patch.strip():
                reason = "empty_patch"
            row = {"instance_id": iid, "label": s, "reason": reason}
            rows.append(row)
            if reason != "ok":
                continue
            try:
                dp = decompose(patch, inst.repo, lambda p: read_file(inst.repo, inst.base_commit, p))
            except Exception as e:  # noqa: BLE001
                row["reason"] = f"decompose_error:{type(e).__name__}"
                continue
            uids = [u.uid for u in dp.units if u.path not in protected]
            if not uids:
                row["reason"] = "only_test_patch_files"
                continue
            row["n_units"] = len(uids)
            jobs.append({"instance_id": iid, "label": s, "patch": patch, "repo": inst.repo})
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "shift_jobs.jsonl", "w") as fh:
        for j in jobs:
            fh.write(json.dumps(j) + "\n")
    el = pd.DataFrame(rows)
    el.to_csv(OUT / "eligibility.csv", index=False)
    print(el.groupby(["label", "reason"]).size().to_string())
    print(f"jobs={len(jobs)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
