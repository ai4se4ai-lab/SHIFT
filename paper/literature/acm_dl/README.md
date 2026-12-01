# Post-cutoff ACM Digital Library check (2026-11-30)

The 13 queries in `queries.md` (Q1–Q8, N1–N5) were run by the author in the ACM Digital Library and exported as
BibTeX with the accompanying full-text PDFs. File mapping: `q1.bib`–`q8.bib` = Q1–Q8, `q10.bib`–`q14.bib` = N1–N5,
`q9.bib` is an empty export. The PDF archives and extracted texts (`*.zip`, `pdf/`, `txt/`) are git-ignored and are
not redistributed.

| File | Content |
|---|---|
| `dedup.py` | Parses the exports and matches them to the screened records and to the IEEE Xplore check; writes `hits.jsonl` |
| `screening_new_records.csv` | Decision, criterion, and reason for each of the 17 new records |
| `snippets.py` | Prints locator-tagged passages used for the full-text verification |

## Result

* 169 exported entries, 156 unique. 139 were already among the screened records, 32 of them reports of included studies.
* 17 new records: 16 excluded (W 8, I1 4, E1 2, E2 1, E3 1), 1 eligible: Cynthia, Muttakin, Roy, MSR 2026,
  "Beyond Bug Fixes: ... Post-Merge Code Quality Issues in Agent-Generated Pull Requests" (10.1145/3793302.3793615).
  Like the IEEE Xplore study, it entered the register (cutoff 30 November 2026, 184 studies).
* In the unified pipeline, "Harnessing evolution for multi-hunk program repair" (10.1109/ICSE.2019.00020) is a duplicate of
  an IEEE Xplore record, so the two libraries together contribute 75 new records (59 + 16).
* Six queries (Q1, Q2, Q4, Q6, Q7, Q8) contributed exactly 20 entries, ACM's default page size, so their result lists may be truncated.

## Full-text verification

The PDFs supplied full texts for 22 register studies that had been coded from abstracts. Their verification rows are in
`../v4_taxonomy/data/verification.csv` (version column "ACM DL full text"): all 13 capabilities for C2D2 and
Hashimoto et al., and K2/K4/K5/K8 for the other 20. CSlicer was verified through its ASE 2015 conference version,
which the register's TSE 2017 article extends. The rebuild (`../v4_taxonomy/scripts/build_all.py`) changed 17 coded values
in total and filled 38 values that abstracts had left unreported (`generated/verification_corrections.csv`).
Notable corrections: C2D2 and Yu 2012 state no guarantee (abstract coding had inferred one); ComUnt and the
hidden-dependency untangler use dependencies only as clustering features (present -> partial).
