"""Blinded coding packet for the manual coding sample (see docs/protocol/manual-coding-codebook.md).

Writes results/processed/revision/manual_coding/packet.md. Authorship (agent or reference), system,
role (U/C) and rule-based category are withheld. For each item the packet shows the issue statement,
all units of the same patch (witness-retained units marked), and the target unit.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "analysis" / "revision"))
from exhaustive_audit import _patch_text  # noqa: E402
from shift.data.repos import load_dataset, read_file  # noqa: E402
from shift.patch.edits import decompose  # noqa: E402

OUT = ROOT / "results/processed/revision/manual_coding"
REC = ROOT / "results/raw/shift/main/records"
ISSUE_CHARS, UNIT_LINES = 900, 5


def unit_text(u, max_lines=UNIT_LINES) -> str:
    lines = ["- " + l for l in u.removed] + ["+ " + l for l in u.added]
    more = len(lines) - max_lines
    lines = [l[:140] for l in lines[:max_lines]]
    return "\n".join(lines) + (f"\n  ... ({more} more lines)" if more > 0 else "")


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    s = pd.read_csv(ROOT / "results/processed/revision/manual_coding_sample.csv")
    df = load_dataset()
    out = ["# Blinded coding packet", "",
           "Codebook: docs/protocol/manual-coding-codebook.md. `[W]` marks units retained by the witness; "
           "`>>>` marks the target unit.", ""]
    for _, it in s.sort_values("item").iterrows():
        inst = df.loc[it.instance_id]
        patch = _patch_text(it.instance_id, it.label)
        dp = decompose(patch, inst["repo"], lambda p: read_file(inst["repo"], inst["base_commit"], p))
        rec = json.loads((REC / f"{it.label}__{it.instance_id}.json").read_text())
        witness = set(rec["minimal"])
        issue = " ".join(str(inst["problem_statement"]).split())[:ISSUE_CHARS]
        out += [f"## Item {it['item']}  ({it.instance_id})", "", f"**Issue:** {issue}", ""]
        target = next(u for u in dp.units if u.uid == it.uid)
        omitted = []
        for u in dp.units:
            tag = ">>> " if u.uid == it.uid else ""
            w = "[W] " if u.uid in witness else ""
            show = u.uid == it.uid or u.uid in witness or u.path == target.path or len(dp.units) <= 6
            if not show:
                omitted.append(f"{u.uid} {u.path}")
                continue
            lim = 30 if u.uid == it.uid else UNIT_LINES
            out += [f"{tag}{w}`{u.uid}` {u.path} (line {u.start})", "```", unit_text(u, lim), "```"]
        if omitted:
            out += [f"(other omitted units, not shown: {'; '.join(omitted)[:600]})"]
        out += [""]
    (OUT / "packet.md").write_text("\n".join(out))
    print(len(s), "items;", sum(len(x) for x in out), "chars")
    return 0


if __name__ == "__main__":
    sys.exit(main())
