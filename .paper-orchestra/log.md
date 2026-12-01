# paper-orchestra log

- 2026-11-26T09:42:46 initialized

## 2026-11-26 v5 revision (orchestrator log)
Inputs: docs/JSS/v4/main.tex. Independent review of v4: paper/reviews/round0_v4.{json,md} (5/10, major revision).
Running / done:
- A18 confirmatory replication: 8 new mini-swe-agent v2.0.0 systems, 1,776 resolved patches
  (results/raw/shift/replication, log results/raw/shift_replication.log). Analysis: analysis/revision/v5_replication.py
  (written before results; run only after all 1,776 records exist).
- A19 LOO-first: experiments/loo_first.py -> results/processed/revision/v5/loo_first_main.{csv,json}; rerun with
  --records-dir results/raw/shift/replication/records after replication completes.
- A20 second coder: results/processed/revision/manual_coding/codes_coderB.tsv -> kappa (to compute).
- SLR: paper/literature/slr (OpenAlex title+abstract, arXiv; 1,504 records); Scopus added with the author's key
  in paper/literature/slr_scopus (145 new records; merge + screen after round 1). Screening: A all (parts/A_1..4
  -> concatenate into decisions_A.jsonl), B seeded 20% sample (decisions_B.jsonl).
v5 manuscript plan (docs/JSS/v5/main.tex, two-file deliverable):
1. Abstract <= 250 words, less jargon, AI-coder caveat + kappa.
2. Intro findings paragraph cut to 4-5 findings; contributions add SLR taxonomy and confirmatory replication.
3. Related work rebuilt as a systematic review: method, PRISMA, kappa, taxonomy table, gaps -> positioning.
4. Evaluation: replication (RQ2), coder reliability (RQ2), LOO-first (RQ4).
5. Appendix: DSL grammar + Alg. 1, seeded-error check, planned studies, rule-based profile, baseline-bug narrative.
6. Merge Discussion + Implications, remove repetition and changelog prose.
7. Fix flagged inconsistencies (27% readability vs Table 6; -1.8 vs -3.3 pp; TRIM 795/797, 29 vs 32 unclosed; 21 vs 19 regressions).
8. Final sentence-level pass by parallel refiners (flow, semicolons), then a second independent review.

## 2026-11-26 RESULTS (v5), recorded before any manuscript text uses them
A18 confirmatory replication (8 new systems, 1,776 patches, 1,770 valid; analysis v5_replication.py, stats in
results/processed/revision/v5/replication_stats.json):
- R1 NOT confirmed: size-standardized agent-minus-reference +3.3 pp [-2.3, 9.9] (v4 post hoc: +6.5 [1.2, 13.8]).
- R1b NOT confirmed: GEE agent OR 1.10 [0.92, 1.31].
- R2 CONFIRMED: size OR per doubling 1.99 [1.68, 2.35] (v4: 2.07).
- R3 NOT confirmed in strict form: 33/1770 patches (1.9%) have a violating pair (<=5% ok) BUT 1 violating patch
  has no C role (django-11138, gemini-3-pro: u14,u15 compensate pairwise; each individually removable).
  Also 2 of 34 C patches (sympy-22456, sympy-24066) have C only via a syntax-precheck 'invalid' withdrawal, so no
  executed violating pair: C certifies interference OR an incomplete requires relation. Pairs violating 201/95,846.
- R4 CONFIRMED: min cardinality 1724/1725 exhaustively checked.
- Pooled (main+replication, exploratory, post hoc): +4.8 pp [-0.3, 11.3], p_boot 0.067; GEE agent OR 1.13 [0.96,1.33];
  size OR 2.06 [1.77, 2.40]. results/processed/revision/v5/pooled_size_adjusted.json
- Replication pooled removable share: agents 29.1% [23.5, 34.6] (3,956 units) vs reference 35.9%.
NEW CLAIM POLICY: the +6.5 pp agent excess is NOT a finding. Say: direction positive in all three estimates, never
reliably nonzero; size is the robust predictor. Abstract/intro/discussion/conclusion must be rewritten accordingly.
A19 LOO-first (main): 1,621/1,621 theorem-set patches identical witness; 6,465 vs 9,006 core executions (-28%,
-49% for >=9 units); 9 differing patches all have C. Replication replay running (loo_first_replication.csv).
A20 second coder: kappa mechanism .80 [.72,.88], value .70 [.61,.79], behavioral-value yes/no .84 [.74,.92],
redundant-or-leftover .54 [.21,.79], required-by-issue .63 [.47,.77]. Shares B: redundant+leftover 5.7% (A 8.9%),
behavioral value (plausible+needed) 66% (A 63%), needed 22% (A 29%). Fisher agent>ref behavioral value p<.001 under both.
Exhaustive min-card among >=3 units: 349/350 (1,253 of 1,603 patches have <=2 units = trivial).
SLR: 1,572 records; ta kappa .80 on 369 double-screened; 245 to full text; FT batches 1-5 done by A, B on 49-sample.
Key novelty threats found: Delta Residue Attribution ("How Much Do Coding Agents Over-Edit", 2026, single reverts,
11% unneeded), TRIM, Boundary Contracts, RECAP, Deletion avoidance, RucTangle, SWE-ABS/PROBE, PatchDiff, UTBoost.
- 2026-11-26T15:46:53 phase intake -> done
