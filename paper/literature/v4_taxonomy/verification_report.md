# Verification report (self-audit, 2026-11-28)

All passes below were performed by the same AI session that produced the revision. They are self-audits, not
independent review.

## 1. Discrepancies found and resolved

| # | Discrepancy | Resolution |
|---|---|---|
| 1 | Stored flow: 2,502 identified - 924 duplicates = 1,578, but 1,572 screened | Six raw OpenAlex hits have no title (five IJDMS 2013 issue DOIs, journal-issue DOI 10.1002/smr.v31.4) and were skipped by the dedup step without being counted. Rebuilt ids are identical to `../slr/records.jsonl`. |
| 2 | Stored full-text exclusion reasons sum to 88, but 78 exclusions | Reasons overlap; one primary reason per record (precedence E5 > E4 > E3 > W > I3 > I2 > E1 > I1 > E2) now sums exactly. |
| 3 | "Full text assessed: 245" in the stored flow | 119 of these were decided on abstracts; the flow now separates them. |
| 4 | Scopus records possibly double counted (`../slr_scopus/`) | Scopus hits are already inside `../slr/raw/`; `../slr_scopus/` is an earlier standalone run, not a fourth source. |
| 5 | Preprint/published and extension pairs counted twice | Five version families, 188 reports, 182 studies. |
| 6 | Historical counterfactual code for four whole-patch test-strengthening studies (SWE-ABS, PatchDiff, PROBE, reward-hackability audit) | Rule M1: executing mutants or comparing whole patches is not withdrawal of parts. Seven corrections in `generated/verification_corrections.csv`. |
| 7 | Historical I1 exclusion of Rondon et al. (agent repair at Google) contradicts I1 part (b) | Corrected with a recorded reason; the historical decision is preserved. |
| 8 | Seven eligible studies cited by the manuscript were missed by every query | Added through the known-paper route (AM5); recall is reported, not hidden. |
| 9 | Manuscript v4 claimed a size-adjusted agent excess (+6.5 pp) as a finding | The prespecified replication (existing data, re-run byte-identically) did not confirm it (+3.3 pp, CI includes 0). Abstract, introduction, RQ2, discussion, and conclusion now say so. |
| 10 | Manuscript v4: "every violation is flagged by a C role" | True in the main campaign; the replication has one violating patch without a C role and two C roles from precheck rejections. Corollary interpretation and RQ4 updated. |
| 11 | Manuscript v4 did not cite DRA, Boundary Contracts, delegation or runtime contracts | Added after full-text verification; DRA is treated as the nearest competitor. |
| 12 | Prose semicolons and changelog phrasing in v4 | Removed in a sentence-level pass. |

## 2. Checks run

* `scripts/build_all.py`: 31 programmatic checks (flow conservation per stream, primary-reason sums, agreement with
  the stored PRISMA counts as historically decided, unique study ids, report-to-study mapping, extraction alignment,
  classifiability). All pass.
* `scripts/registers.py`: cross-references between findings, gaps, properties, requirements, components, and cited
  studies. All pass.
* `scripts/check_manuscript.py`: 58 numbers quoted in `docs/JSS/v4/main.tex` equal the generated or result values.
* Re-execution of `analysis/revision/coding_agreement.py` and `analysis/revision/v5_replication.py` reproduced
  `coding_agreement.json`, `replication_stats.json`, and `pooled_size_adjusted.json` byte for byte.
* Bibliographic metadata of every added reference checked against arXiv, OpenAlex, or the DOI record.
* LaTeX build in a temporary directory with bibliography: no undefined references or citations; the new flowchart,
  taxonomy tree, capability table, traceability diagram, and approach diagram were rendered and inspected.
* Credential scan: the Elsevier key value occurs in no file of this artifact, the manuscript, or the bibliography.

## 3. Remaining scientific limitations

* **Screening and coding are AI-only.** Agreement values (kappa 0.80 and 0.89 historically, 0.44-1.00 in the second
  pass) are consistency checks between AI sessions.
* **Abstract-level evidence.** 66 of 182 studies are coded from abstracts (88 before the post-cutoff ACM Digital Library
  full texts of 2026-11-30); 2 of the 12 stated guarantees (GenSlice, the termination-aware oracle) are known only
  from abstracts. C2D2, Hashimoto et al. 2018, and CSlicer (ASE 2015 version) are now read in full text; C2D2 and
  Yu 2012 state no guarantee, contrary to the abstract-level coding. GenSlice remains unread, so gaps G1 and G3
  stay provisional for that method. See `../acm_dl/README.md`.
* **Unverifiable historical full-text claims.** For 66 studies screener A reported full-text access; this was not
  re-verified.
* **Search coverage.** No direct IEEE Xplore or ACM Digital Library search; one snowballing round; four amendment
  records remain undetermined; Petersen et al. (2015) and Wohlin (2014) were inaccessible and used only as leads.
* **Retrospective requirements.** The requirements were derived after SHIFT existed; the capability table codes SHIFT
  by the same rules, and three requirements (R10-R12) are unsupported.
* **Open empirical questions.** No deployment-available oracle (OV1), no human validation (OV2), no review study
  (OV3); the leave-one-out-first savings are replay counts, not wall time.
