#!/usr/bin/env python3
"""Draw the stratified sample for the second-pass consistency check (seed 2026).
Strata: evidence tier x stream; 30 studies; ids written to data/second_pass_sample.json."""
import json, random
from collections import defaultdict
from common import *
rows = rd_csv(GEN / "coding_matrix.csv")
strata = defaultdict(list)
for r in rows:
    strata[(r["evidence_tier"], r["stream"])].append(r["study_id"])
rng = random.Random(2026); n = 30; total = len(rows); pick = []
for k in sorted(strata):
    ids = sorted(strata[k]); m = max(1, round(n * len(ids) / total))
    pick += rng.sample(ids, min(m, len(ids)))
pick = sorted(pick)[:n] if len(pick) > n else sorted(pick)
(DATA / "second_pass_sample.json").write_text(json.dumps({"seed": 2026, "n": len(pick), "ids": pick}, indent=1))
print(len(pick))
