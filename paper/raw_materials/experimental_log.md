# Experimental log for the v5 revision (provenance for check_paper.py)
Numbers of the main campaign are those of docs/JSS/v4/main.tex (passed as evidence). New v5 numbers and their files:

## A18 confirmatory replication (results/processed/revision/v5/replication_stats.json; log results/raw/shift_replication.log)
8 systems (gemini-3-flash-high, minimax-2-5-high, claude-4-5-opus-high, gpt-5-2-codex, glm-5-high, claude-4-5-sonnet-high,
gemini-3-pro-high 20260226, claude-4-5-haiku-high), 1,776 patches executed, 1,770 valid (4 empty configuration already valid, 1 full fails
preservation, 1 flaky); units 4,004; conclusive agent source units 3,956, removable 1,152 = 29.1% [23.5, 34.6]; per-system raw share 21.8% (minimax)
to 35.3% (gemini-3-pro 0226); median units per patch 1.
Size strata (agent, replication): 2 units 19.1% [14.5, 24.2] (151/791); 3-4 35.7% [30.0, 41.5]; 5-8 41.8% [31.0, 51.9]; >=9 59.3% [45.6, 70.9].
Reference strata: 12.3%, 32.0%, 35.9%, 61.2%.
R1 size-standardized difference +3.3 pp [-2.3, 9.9], p=0.25, 3,749 units in 212 instances: NOT confirmed. R1b GEE agent OR 1.10 [0.92, 1.31], p=0.30: NOT confirmed.
R2 GEE per doubling OR 1.99 [1.68, 2.35]: confirmed. R3: 201 of 95,846 comparable pairs violate (0.21%); 33 of 1,770 patches (1.9%) have a violating pair; 34 patches
with C, 32 with an executed violating pair, 2 (sympy-22456 haiku, sympy-24066 gpt-5.2-codex) with C only through a syntax-precheck 'invalid' withdrawal;
1 patch with a violating pair and no C (django-11138, gemini-3-pro, 19 units, 2 violating pairs of 2,661; adding u15 to a valid configuration fails);
monotone share of patches 98.1% (1,737/1,770); strict R3 criterion not met (one violating patch without C). Combined: 76 violating patches, 75 with C; C patches 77.
R4: 1,724 of 1,725 exhaustively checked witnesses have minimum cardinality: confirmed.
Pooled main+replication (exploratory, results/processed/revision/v5/pooled_size_adjusted.json): +4.8 pp [-0.3, 11.3], p_boot 0.067, 6,229 units, 251 instances; GEE agent OR 1.13 [0.96, 1.33]; size OR 2.06 [1.77, 2.40].
Roles in replication agent units: N 2,792, U 1,130, C 63, J 12, X 7.

## A20 second coder (results/processed/revision/v5/coding_agreement.json)
Mechanism: agreement 86.2%, kappa 0.80 [0.72, 0.88]. Value beyond tests: 78.3%, kappa 0.70 [0.61, 0.79]. Behavioral value yes/no: 92.1%, kappa 0.84 [0.74, 0.92].
Redundant-or-leftover: 94.1% agreement, kappa 0.54 [0.21, 0.79]; coder A 13 units, coder B 8. Required by issue: 86.8%, kappa 0.63 [0.47, 0.77]; A 40, B 30.
Post-stratified, coder B: redundant+leftover 5.7%, cosmetic 29.4%, generalize 41.3%; none 10.5%, readability 22.0%, plausible 44.0%, needed 22.0%.
Coder A (v4): redundant+leftover 8.9%, behavioral (plausible+needed) 62.7%, needed 29.2%. Fisher agent>reference behavioral value p=3.9e-5 (B), 9.1e-4 (A).

## A19 leave-one-out first (results/processed/revision/v5/loo_first_main.json, loo_first_replication.json)
Main: 1,674 patches, 797 multi-unit; 161 new executions in 17 records; theorem set (no J,C,X) 1,621/1,621 same witness; overall 1,665/1,674 (99.46%); multi-unit 788/797 (98.87%);
fallback 7 (0.42%; 0.88% multi); kappa valid in 790/797; minimality pass shrank kappa in 34 patches (all with C); core executions 6,465 vs SHIFT 9,006 vs plain ddmin 8,788 vs TRIM-style 6,873
(2 units 1,735/1,735/1,942/2,152; 3-4 1,716/1,995/2,105/1,875; 5-8 1,083/1,507/1,436/1,128; >=9 1,931/3,769/3,305/1,718); cheaper on 291, equal 499, dearer 7; 9 differing patches all with C.
Replication: 1,770 patches, 800 multi-unit; theorem set 1,725/1,725; overall 1,759/1,770 (99.38%); fallback 10; 91 new executions; 5,885 vs 8,160 (-28%); by size: 2: 1,812/1,812; 3-4: 1,720/1,984; 5-8: 1,112/1,627; >=9: 1,241/2,737.
Min-cardinality in patches with 3-8 units (main): 349 of 350 (1,253 of 1,603 patches have 1-2 units).

## SLR (paper/literature/slr: prisma.json, agreement_*.json, slr_counts.json, gap_analysis.md)
Sources OpenAlex (title/abstract), arXiv, Scopus; searched 2026-11-26; 8 queries; 2,502 identified, 924 duplicates, 1,572 screened; title/abstract double screening of 369 records
(301 sample + 68 Scopus round): 95.7% agreement, kappa 0.80; excluded 1,327; full texts 245; full-text double screening 49: 95.9%, kappa 0.89; excluded 78; included 167.
Full texts unavailable for 119 of 245 (decided from abstract and metadata). Snowballing not performed (OpenAlex quota). Protocol clarification C1 (preprints with published versions; 34 reinstated).

## A21 closure-free single revert (results/processed/revision/v5/single_revert.json)
3,444 patches, 8,332 units; 1,333 units with dependents (source 1,308); outcomes recorded 732, executed 589, precheck 12; goal_fail 986, valid 231, pres_fail 104, invalid 12.
Removable source units with dependents 217; baseline labels 125 needed (57.6%): goal_fail 83, pres_fail 41, precheck 1; 4.9% (4.86%) of 2,573 removable conclusive source units.
Reverse: 113 of 1,088 retained source units with dependents (10.4%) revert alone validly (N 110, J 3). Labels differ on 238 of 8,076 (2.9%); 146 patches (4.2%) differ in removable set.
Removable share SHIFT vs baseline: agents main 34.1/34.2, agents replication 29.1/29.0, reference 35.9/34.4, all 31.9/31.7 (agents combined 31.4/31.4).
Single revert vs SHIFT labels agree on 8,076-238 = 7,838 of 8,076 conclusive source units = 97.1% (derived: 1 - 238/8,076).

## Numbers quoted from related studies (from paper/literature/slr/extraction.jsonl key_results, abstract-level)
RECAP: median approach 121.78% more total changes than developer patches; RECAP cuts average total changes from +242.14% to +4.24%. SWE-ABS: rejects 2,184 (19.78%) previously passing patches. Over-editing study: 11% of agent code units unneeded.
